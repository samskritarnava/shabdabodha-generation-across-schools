import type { CyElement, CyElementData, CyPosition } from "./db.js";

const REL_PREFIX = "सम्बन्ध-";
const AUTO_DERIVED_RELATIONS = new Set(["मुख्य-विशेष्य", "प्रकारतानिरूपितविशेष्यता-"]);

const NOUN_KARAKA_ROLES = new Set([
  "कर्तृ",
  "कर्म",
  "अपादान",
  "अधिकरण",
  "विशेषण",
  "करण",
  "सम्प्रदान",
]);
const VERB_SUFFIX_ROLES = new Set(["प्रथमपुरुष", "वर्तमानकाल", "एकवचन"]);

export function buildCytoscapeElements(sbWordsStr: string): CyElement[] {
  const sbStr = (sbWordsStr || "").replace(/\\n/g, "\n");
  const entries = sbStr
    .split("\n")
    .map((w) => w.trim())
    .filter(Boolean);

  const cyElements: CyElement[] = [];
  const Y_PADA = 60;
  const Y_PADARTHA = 240;
  const Y_VAKYARTHA = 420;
  const X_GAP = 160;
  let nodeIndex = 0;
  let vyaparaNodeId: string | null = null;
  const verbSuffixes: string[] = [];
  const nounKarakas: Array<[string, string]> = [];
  const pendingRelations: Array<[string, string, string]> = [];

  for (let wIdx = 0; wIdx < entries.length; wIdx++) {
    const entry = entries[wIdx];
    const tokens = Array.from(entry.matchAll(/\(([^)]+)\)/g), (m) => m[1]);
    if (tokens.length === 0) continue;

    const tyarthaToken = tokens.find((t) => t.includes("प्रनि-त्यर्थ-"));
    const wordLabel = tyarthaToken
      ? tyarthaToken.split("प्रनि-त्यर्थ-")[1].split("_")[0]
      : `word_${wIdx}`;

    const padaId = `pada_${wIdx}`;
    const xPos = 120 + wIdx * X_GAP * 2;
    cyElements.push({
      data: { id: padaId, label: wordLabel, tier: "pada" },
      position: { x: xPos, y: Y_PADA },
    });

    for (let sIdx = 0; sIdx < tokens.length; sIdx++) {
      const tok = tokens[sIdx];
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

      const nodeId = `node_${nodeIndex++}`;
      const displayLabel =
        role === "त्यर्थ" && tok.includes("प्रनि-त्यर्थ-")
          ? tok.split("प्रनि-त्यर्थ-")[1].split("_")[0]
          : prakriti;
      const subX = xPos - 80 + sIdx * (160 / Math.max(1, tokens.length - 1));

      const nodeData: CyElementData = {
        id: nodeId,
        label: displayLabel,
        role: `(${role})`,
        tier: "padartha",
      };
      if (role === "त्यर्थ" && prakriti && prakriti !== displayLabel) {
        nodeData.prakriti = prakriti;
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

      for (const spec of relSpecs) {
        const dashIdx = spec.indexOf("-");
        if (dashIdx !== -1) {
          const relation = spec.slice(0, dashIdx).trim();
          const targetLabel = spec.slice(dashIdx + 1).trim();
          if (relation && targetLabel) {
            pendingRelations.push([nodeId, relation, targetLabel]);
          }
        }
      }

      if (role.includes("व्यापार")) {
        vyaparaNodeId = nodeId;
      } else if (NOUN_KARAKA_ROLES.has(role)) {
        nounKarakas.push([nodeId, role]);
      } else if (VERB_SUFFIX_ROLES.has(role)) {
        verbSuffixes.push(nodeId);
      }
    }
  }

  const vRootId = "vakyartha_root";
  cyElements.push({
    data: {
      id: vRootId,
      label: "वाक्यार्थ",
      role: "(सम्पूर्ण अर्थ)",
      tier: "vakyartha",
    },
    position: { x: 320, y: Y_VAKYARTHA },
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

      if (roleRaw === "त्यर्थ") {
        const prakriti = (tnode.prakriti || label).trim();
        lineTokens.push(`(प्रकृ-${prakriti}_प्रनि-त्यर्थ-${label}${relSuffix}_वि)`);
      } else {
        lineTokens.push(`(प्रकृ-${label}_प्रनि-${roleRaw}${relSuffix}_वि)`);
      }
    }
    if (lineTokens.length > 0) {
      lines.push(lineTokens.join(""));
    }
  }

  return lines.join("\n");
}
