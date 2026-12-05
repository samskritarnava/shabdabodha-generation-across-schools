import type { CyElement, CyElementData, CyPosition } from "./db.js";

const REL_PREFIX = "सम्बन्ध-";
const AUTO_DERIVED_RELATIONS = new Set(["मुख्य-विशेष्य", "प्रकारतानिरूपितविशेष्यता-"]);

const NOUN_KARAKA_ROLES = new Set([
  "कर्तृ",
  "कर्म",
  "गौणकर्म",
  "मुख्यकर्म",
  "अपादान",
  "अधिकरण",
  "विशेषण",
  "करण",
  "सम्प्रदान",
  "सम्बन्ध",
  "अङ्गविकार",
  "निर्धारण",
  "हेतु",
]);

const INSTRUMENTAL_AFFIXES = new Set(["टा", "आ", "एन", "एण", "भ्याम्", "भिस्", "ऐः"]);
const NOMINATIVE_AFFIXES = new Set(["सु", "औ", "जस्", "अः", "म"]);

const LAKARA_ROLES = new Set([
  "लट्",
  "लङ्",
  "लृट्",
  "लोट्",
  "विधिलिङ्",
  "लिट्",
  "लुङ्",
  "लृङ्",
  "आशीर्लिङ्",
  "आज्ञा",
  "विधि",
]);

function isVerbRootRole(role: string): boolean {
  return role.includes("व्यापार") || role.includes("फल");
}

function isVerbInflectionRole(role: string): boolean {
  return (
    role.includes("पुरुष") ||
    role.includes("वचन") ||
    role.includes("काल") ||
    LAKARA_ROLES.has(role)
  );
}

function isPassiveVerbWord(word: string): boolean {
  const clean = word.replace(/[।॥.?!,\s]+$/g, "");
  return /(?:यते|यन्ते|यसे|येथे|यध्वे|ये|यावहे|यामहे|यताम्|यन्ताम्|येत|येताम्|येरन्|यत|यन्त)$/.test(clean);
}

interface ParsedToken {
  raw: string;
  prakriti: string;
  role: string;
  displayLabel: string;
  relSpecs: string[];
}

function parseEntryTokens(entry: string): ParsedToken[] {
  const tokens = Array.from(entry.matchAll(/\(([^)]+)\)/g), (m) => m[1]);
  return tokens.map((tok) => {
    const parts = tok.split("_");
    const prakritiPart = parts.find((x) => x.startsWith("प्रकृ-"));
    const prakriti = prakritiPart ? prakritiPart.slice("प्रकृ-".length) : "";

    let role = "त्यर्थ";
    if (!tok.includes("प्रनि-त्यर्थ-")) {
      const praniPart = parts.find((x) => x.startsWith("प्रनि-"));
      role = praniPart ? praniPart.slice("प्रनि-".length) : "त्यर्थ";
    }

    const relSpecs = parts
      .filter((x) => x.startsWith(REL_PREFIX))
      .map((x) => x.slice(REL_PREFIX.length));

    let displayLabel: string;
    if (role === "त्यर्थ" && tok.includes("प्रनि-त्यर्थ-")) {
      displayLabel = tok.split("प्रनि-त्यर्थ-")[1].split("_")[0];
    } else if (isVerbRootRole(role)) {
      displayLabel = prakriti || role;
    } else {
      displayLabel = role || prakriti;
    }

    return { raw: tok, prakriti, role, displayLabel, relSpecs };
  });
}

function detectVoiceForVerbEntry(
  allParsedEntries: ParsedToken[][],
  verbEntry: ParsedToken[],
  verbWordText: string
): "कर्तृ" | "कर्म" {
  if (verbEntry.some((t) => t.role === "कर्म")) return "कर्म";
  if (verbEntry.some((t) => t.role === "कर्तृ")) return "कर्तृ";

  let hasInstrumentalKartri = false;
  let hasNominativeKartri = false;
  let hasNominativeKarma = false;
  for (const entryTokens of allParsedEntries) {
    if (entryTokens === verbEntry) continue;
    for (const t of entryTokens) {
      if (t.role === "कर्तृ") {
        if (INSTRUMENTAL_AFFIXES.has(t.prakriti)) hasInstrumentalKartri = true;
        if (NOMINATIVE_AFFIXES.has(t.prakriti)) hasNominativeKartri = true;
      }
      if (
        (t.role === "कर्म" || t.role === "मुख्यकर्म") &&
        NOMINATIVE_AFFIXES.has(t.prakriti)
      ) {
        hasNominativeKarma = true;
      }
    }
  }
  if (hasInstrumentalKartri) return "कर्म";
  if (hasNominativeKartri) return "कर्तृ";
  if (hasNominativeKarma) return "कर्म";

  if (verbWordText && isPassiveVerbWord(verbWordText)) {
    return "कर्म";
  }

  return "कर्तृ";
}

export function buildCytoscapeElements(
  sbWordsStr: string,
  sentenceText = ""
): CyElement[] {
  const sbStr = (sbWordsStr || "").replace(/\\n/g, "\n");
  const entries = sbStr
    .split("\n")
    .map((w) => w.trim())
    .filter(Boolean);

  const parsedEntries = entries
    .map(parseEntryTokens)
    .filter((tokens) => tokens.length > 0);

  if (parsedEntries.length === 0) return [];

  const sentenceWords = sentenceText
    .trim()
    .split(/\s+/)
    .map((w) => w.replace(/[।॥.]+$/g, ""))
    .filter(Boolean);

  const cyElements: CyElement[] = [];
  const Y_PADA = 60;
  const Y_PADARTHA = 240;
  const Y_VAKYARTHA = 420;
  let nodeIndex = 0;
  let vyaparaNodeId: string | null = null;
  const verbSuffixes: string[] = [];
  const nounKarakas: Array<[string, string]> = [];
  const pendingRelations: Array<[string, string, string]> = [];

  let cursorX = 80;

  for (let wIdx = 0; wIdx < parsedEntries.length; wIdx++) {
    const tokens = parsedEntries[wIdx];
    const isVerbEntry = tokens.some(
      (t) => isVerbRootRole(t.role) || isVerbInflectionRole(t.role)
    );
    const hasExplicitVoiceToken = tokens.some(
      (t) => t.role === "कर्तृ" || t.role === "कर्म"
    );

    const sentenceWord =
      sentenceWords.length === parsedEntries.length ? sentenceWords[wIdx] : "";

    // If this is a verb entry with inflection/root tokens and no explicit
    // कर्तृ/कर्म voice token yet, synthesize the voice role token from the
    // sentence & verb structure so Active (कर्तृ) vs Passive (कर्म) is visible
    // alongside person, number, and tense.
    const workingTokens: ParsedToken[] = [...tokens];
    if (isVerbEntry && !hasExplicitVoiceToken) {
      const voiceRole = detectVoiceForVerbEntry(parsedEntries, tokens, sentenceWord);
      const inflectionSample = tokens.find((t) => isVerbInflectionRole(t.role));
      const voicePrakriti =
        inflectionSample?.prakriti || (voiceRole === "कर्म" ? "ते" : "ति");
      const rootIdx = workingTokens.findIndex((t) => isVerbRootRole(t.role));
      const insertAt = rootIdx >= 0 ? rootIdx + 1 : 0;
      workingTokens.splice(insertAt, 0, {
        raw: `प्रकृ-${voicePrakriti}_प्रनि-${voiceRole}_वि`,
        prakriti: voicePrakriti,
        role: voiceRole,
        displayLabel: voiceRole,
        relSpecs: [],
      });
    }

    const tyarthaToken = workingTokens.find((t) => t.role === "त्यर्थ");
    const rootToken = workingTokens.find((t) => isVerbRootRole(t.role));
    const wordLabel =
      sentenceWord ||
      tyarthaToken?.displayLabel ||
      rootToken?.prakriti ||
      workingTokens[0]?.prakriti ||
      `word_${wIdx}`;

    const TOKEN_GAP = 115;
    const groupSpan = Math.max(180, (workingTokens.length - 1) * TOKEN_GAP);
    const xPos = cursorX + groupSpan / 2;
    cursorX += groupSpan + 110;

    const padaId = `pada_${wIdx}`;
    cyElements.push({
      data: {
        id: padaId,
        label: wordLabel,
        tier: "pada",
        ...(isVerbEntry
          ? {
              voice: workingTokens.some((t) => t.role === "कर्म")
                ? "कर्मवाच्य (Passive)"
                : "कर्तृवाच्य (Active)",
            }
          : {}),
      },
      position: { x: xPos, y: Y_PADA },
    });

    for (let sIdx = 0; sIdx < workingTokens.length; sIdx++) {
      const tok = workingTokens[sIdx];
      const nodeId = `node_${nodeIndex++}`;
      const subX =
        workingTokens.length === 1
          ? xPos
          : xPos - groupSpan / 2 + sIdx * (groupSpan / (workingTokens.length - 1));

      const nodeData: CyElementData = {
        id: nodeId,
        label: tok.displayLabel,
        role: `(${tok.role})`,
        tier: "padartha",
      };
      if (tok.prakriti && tok.prakriti !== tok.displayLabel) {
        nodeData.prakriti = tok.prakriti;
      }

      cyElements.push({
        data: nodeData,
        position: { x: subX, y: Y_PADARTHA },
      });
      cyElements.push({
        data: {
          id: `edge_seg_${nodeId}`,
          source: padaId,
          target: nodeId,
          type: "gray",
          relation: "segment",
        },
      });

      for (const spec of tok.relSpecs) {
        const dashIdx = spec.indexOf("-");
        if (dashIdx !== -1) {
          const relation = spec.slice(0, dashIdx).trim();
          const targetLabel = spec.slice(dashIdx + 1).trim();
          if (relation && targetLabel) {
            pendingRelations.push([nodeId, relation, targetLabel]);
          }
        }
      }

      if (isVerbRootRole(tok.role)) {
        if (!vyaparaNodeId || tok.role.includes("व्यापार")) {
          vyaparaNodeId = nodeId;
        }
      } else if (isVerbInflectionRole(tok.role)) {
        verbSuffixes.push(nodeId);
      } else if (
        NOUN_KARAKA_ROLES.has(tok.role) ||
        tok.role === "कर्तृ" ||
        tok.role === "कर्म"
      ) {
        nounKarakas.push([nodeId, tok.role]);
      }
    }
  }

  const vRootId = "vakyartha_root";
  const centerX = Math.max(320, Math.round(cursorX / 2) - 40);
  cyElements.push({
    data: {
      id: vRootId,
      label: "वाक्यार्थ",
      role: "(सम्पूर्ण अर्थ)",
      tier: "vakyartha",
    },
    position: { x: centerX, y: Y_VAKYARTHA },
  });

  if (vyaparaNodeId) {
    cyElements.push({
      data: {
        id: `rel_v_${vyaparaNodeId}`,
        source: vyaparaNodeId,
        target: vRootId,
        type: "maroon",
        relation: "मुख्य-विशेष्य",
      },
    });
    for (const [kid] of nounKarakas) {
      cyElements.push({
        data: {
          id: `rel_k_${kid}`,
          source: kid,
          target: vyaparaNodeId,
          type: "maroon",
          relation: "प्रकारतानिरूपितविशेष्यता-",
        },
      });
    }
    for (const sid of verbSuffixes) {
      cyElements.push({
        data: {
          id: `rel_s_${sid}`,
          source: sid,
          target: vyaparaNodeId,
          type: "maroon",
          relation: "प्रकारतानिरूपितविशेष्यता-",
        },
      });
    }
  }

  if (pendingRelations.length > 0) {
    const labelToNodeId = new Map<string, string>();
    for (const el of cyElements) {
      const d = el.data;
      if (d.source === undefined && d.label && !labelToNodeId.has(d.label)) {
        labelToNodeId.set(d.label, d.id);
      }
    }
    let relIdx = 0;
    for (const [srcId, relation, targetLabel] of pendingRelations) {
      const tgtId = labelToNodeId.get(targetLabel);
      if (tgtId && tgtId !== srcId) {
        cyElements.push({
          data: {
            id: `rel_custom_${srcId}_${relIdx}`,
            source: srcId,
            target: tgtId,
            type: "maroon",
            relation,
          },
        });
        relIdx++;
      }
    }
  }

  return cyElements;
}

export function graphToSbWords(elements: CyElement[]): string {
  const nodes = new Map<string, CyElementData>();
  const positions = new Map<string, CyPosition>();

  for (const el of elements) {
    const d = el.data;
    if (d.source === undefined) {
      nodes.set(d.id, d);
      if (el.position) {
        positions.set(d.id, el.position);
      }
    }
  }

  const padaToTokens = new Map<string, string[]>();
  const nodeRelations = new Map<string, Array<[string, string]>>();

  for (const el of elements) {
    const d = el.data;
    if (d.source === undefined) continue;
    const src = d.source;
    const tgt = d.target;
    if (!src || !tgt) continue;
    const srcNode = nodes.get(src);
    const tgtNode = nodes.get(tgt);
    if (!srcNode || !tgtNode) continue;

    const relation = d.relation;
    if (relation === "segment") {
      let padaId: string;
      let tokenId: string;
      if (srcNode.tier === "pada" && tgtNode.tier !== "pada") {
        padaId = src;
        tokenId = tgt;
      } else if (tgtNode.tier === "pada" && srcNode.tier !== "pada") {
        padaId = tgt;
        tokenId = src;
      } else {
        continue;
      }
      const list = padaToTokens.get(padaId) ?? [];
      list.push(tokenId);
      padaToTokens.set(padaId, list);
    } else if (relation && !AUTO_DERIVED_RELATIONS.has(relation)) {
      const targetLabel = (tgtNode.label || "").trim();
      if (targetLabel) {
        const list = nodeRelations.get(src) ?? [];
        list.push([relation.trim(), targetLabel]);
        nodeRelations.set(src, list);
      }
    }
  }

  const orderedPadaIds = Array.from(padaToTokens.keys()).sort(
    (a, b) => (positions.get(a)?.x ?? 0) - (positions.get(b)?.x ?? 0)
  );

  const lines: string[] = [];
  for (const padaId of orderedPadaIds) {
    const tokenIds = [...(padaToTokens.get(padaId) ?? [])].sort(
      (a, b) => (positions.get(a)?.x ?? 0) - (positions.get(b)?.x ?? 0)
    );
    const lineTokens: string[] = [];
    for (const tid of tokenIds) {
      const tnode = nodes.get(tid);
      if (!tnode) continue;
      const label = (tnode.label || "").trim();
      const roleRaw = (tnode.role || "").replace(/^[() ]+|[() ]+$/g, "");
      if (!label || !roleRaw) continue;

      const relSuffix = (nodeRelations.get(tid) ?? [])
        .map(([r, t]) => `_${REL_PREFIX}${r}-${t}`)
        .join("");

      const prakriti = (tnode.prakriti || label).trim();
      if (roleRaw === "त्यर्थ") {
        lineTokens.push(`(प्रकृ-${prakriti}_प्रनि-त्यर्थ-${label}${relSuffix}_वि)`);
      } else {
        lineTokens.push(`(प्रकृ-${prakriti}_प्रनि-${roleRaw}${relSuffix}_वि)`);
      }
    }
    if (lineTokens.length > 0) {
      lines.push(lineTokens.join(""));
    }
  }

  return lines.join("\n");
}
