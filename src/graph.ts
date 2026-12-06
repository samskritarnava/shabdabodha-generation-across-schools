import type { CyElement, CyElementData, CyPosition } from "./db.js";

const REL_PREFIX = "सम्बन्ध-";
const AUTO_DERIVED_RELATIONS = new Set([
  "मुख्य-विशेष्य",
  "वाक्यार्थबोध",
  "शाब्दबोध",
  "प्रकारतानिरूपितविशेष्यता-",
]);

const NOUN_KARAKA_ROLES = new Set([
  "कर्तृ",
  "कर्म",
  "गौणकर्म",
  "मुख्यकर्म",
  "अपादान",
  "अधिकरण",
  "निर्धारण",
  "विशेषण",
  "करण",
  "सम्प्रदान",
  "सम्बन्ध",
  "अङ्गविकार",
  "हेतु",
]);

const INSTRUMENTAL_AFFIXES = new Set(["टा", "आ", "ना", "या", "एन", "एण", "भ्याम्", "भिस्", "ऐः"]);
const STRICT_NOMINATIVE_AFFIXES = new Set(["सु", "जस्", "सुँ", "स्", "ः", "अः", "शि"]);
const NOMINATIVE_AFFIXES = new Set(["सु", "औ", "जस्", "सुँ", "स्", "ः", "अः", "शि"]);
const NOMINATIVE_CASE_AFFIXES = new Set(["सु", "औ", "जस्", "सुँ", "स्", "ः", "अः", "शि"]);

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

const SB_CODE_ALIASES: Record<string, string[]> = {
  "प्रपु": ["प्रथमपुरुष"],
  "प्रथमपुरुष": ["प्रथमपुरुष", "प्रपु"],
  "मपु": ["मध्यमपुरुष"],
  "मध्यमपुरुष": ["मध्यमपुरुष", "मपु"],
  "उपु": ["उत्तमपुरुष"],
  "उत्तमपुरुष": ["उत्तमपुरुष", "उपु"],
  "एव": ["एकवचन"],
  "एकवचन": ["एकवचन", "एव"],
  "द्विव": ["द्विवचन"],
  "द्विवचन": ["द्विवचन", "द्विव"],
  "बव": ["बहुवचन"],
  "बहुवचन": ["बहुवचन", "बव"],
  "वर्तमान": ["वर्तमानकाल", "लट्"],
  "वर्तमानकाल": ["वर्तमानकाल", "वर्तमान", "लट्"],
  "भूत": ["भूतकाल", "लङ्", "लिट्", "लुङ्"],
  "भूतकाल": ["भूतकाल", "भूत", "लङ्", "लिट्", "लुङ्"],
  "भविष्यत्": ["भविष्यत्काल", "लृट्"],
  "भविष्य": ["भविष्यत्काल", "लृट्"],
  "भविष्यत्काल": ["भविष्यत्काल", "भविष्यत्", "लृट्"],
  "आज्ञा": ["आज्ञा", "लोट्"],
  "लोट्": ["लोट्", "आज्ञा"],
  "विधि": ["विधि", "विधिलिङ्"],
  "विधिलिङ्": ["विधिलिङ्", "विधि"],
  "निर्धारण": ["निर्धारण", "अधिकरण"],
  "अधिकरण": ["अधिकरण", "निर्धारण"],
};

const ROOT_BHAVA_ALIASES: Record<string, string[]> = {
  "गम्": ["गमन", "गति"],
  "आगम्": ["आगमन"],
  "अनुगम्": ["अनुगमन"],
  "ब्रू": ["वचन", "ब्रवण", "कथन"],
  "वच्": ["वचन"],
  "वद्": ["वदन", "उक्ति"],
  "कथ्": ["कथन"],
  "वृत्": ["वर्तन"],
  "पठ्": ["पठन", "पाठ"],
  "लिख्": ["लेखन"],
  "कृ": ["करण", "कृति"],
  "दा": ["दान"],
  "प्रदा": ["प्रदान"],
  "दृश्": ["दर्शन"],
  "भू": ["भवन", "सत्ता"],
  "अस्": ["अस्तित्व", "भवन", "सत्ता"],
  "खाद्": ["खादन", "भक्षण"],
  "भक्ष्": ["भक्षण"],
  "भुज्": ["भोजन"],
  "पा": ["पान"],
  "स्था": ["स्थान", "स्थिति"],
  "उत्था": ["उत्थान"],
  "श्रु": ["श्रवण"],
  "ज्ञा": ["ज्ञान"],
  "चिन्त्": ["चिन्तन"],
  "हन्": ["हनन", "वध"],
  "त्यज्": ["त्यजन", "त्याग"],
  "लभ्": ["लभन", "लाभ"],
  "नी": ["नयन"],
  "आनी": ["आनयन"],
  "वह्": ["वहन"],
  "पच्": ["पचन", "पाक"],
  "जन्": ["जनन", "जन्म"],
  "मृ": ["मरण"],
  "धाव्": ["धावन"],
  "हस्": ["हसन"],
  "रुद्": ["रोदन"],
  "सेव्": ["सेवन"],
  "या": ["यान"],
  "चल्": ["चलन"],
  "क्रीड्": ["क्रीडन"],
  "खेल्": ["खेलन"],
  "रक्ष्": ["रक्षण"],
  "पूज्": ["पूजन"],
  "प्रच्छ्": ["पृच्छा", "प्रच्छन"],
  "स्मृ": ["स्मरण"],
  "नम्": ["नमन"],
  "स्तु": ["स्तवन", "स्तुति"],
  "जि": ["जयन", "जय"],
  "नृत्": ["नर्तन"],
  "पत्": ["पतन"],
  "प्रविश्": ["प्रवेशन", "प्रवेश"],
  "उपदिश्": ["उपदेशन", "उपदेश"],
  "विश्": ["वेशन", "प्रवेश"],
  "स्पृश्": ["स्पर्शन"],
  "भज्": ["भजन"],
  "शक्": ["शकन"],
  "कुप्य्": ["कोपन"],
  "क्रुध्": ["क्रोधन"],
  "तप्": ["तपन"],
  "प्रत्यया": ["प्रत्यायन"],
};

function toAnukulaVyapara(bhava: string): string {
  const clean = bhava.replace(/[ः।॥\s]+$/g, "").trim();
  if (!clean) return "";
  if (clean.includes("व्यापार")) return clean;
  if (clean.endsWith("्")) {
    return `${clean.slice(0, -1)}नानुकूलव्यापार`;
  }
  const lastCode = clean.charCodeAt(clean.length - 1);
  // Inherent 'अ' (consonant or anusvara/visarga absent)
  if ((lastCode >= 0x0915 && lastCode <= 0x0939) || (lastCode >= 0x0958 && lastCode <= 0x095f)) {
    return `${clean}ानुकूलव्यापार`;
  }
  if (clean.endsWith("आ") || clean.endsWith("\u093e")) {
    return `${clean}नुकूलव्यापार`;
  }
  if (clean.endsWith("\u093f")) {
    return `${clean.slice(0, -1)}्यनुकूलव्यापार`;
  }
  return `${clean}ानुकूलव्यापार`;
}

function collectAtomTexts(ast: SbAst | null): string[] {
  if (!ast) return [];
  if (ast.kind === "atom") return [ast.text];
  return [...collectAtomTexts(ast.left), ...collectAtomTexts(ast.right)];
}

function resolveVerbDisplayLabel(
  prakriti: string,
  role: string,
  explicitDisplay: string,
  sbAtoms: string[]
): string {
  if (explicitDisplay && explicitDisplay !== prakriti && explicitDisplay !== role) {
    return explicitDisplay;
  }
  if (role.length > "व्यापार".length && role.includes("व्यापार")) {
    return role;
  }
  if (!role.includes("व्यापार")) {
    return prakriti || role;
  }
  const aliasBhava = ROOT_BHAVA_ALIASES[prakriti]?.[0];
  if (aliasBhava) {
    return toAnukulaVyapara(aliasBhava);
  }
  const cleanRoot = prakriti.replace(/्$/, "");
  const matchedAtom = sbAtoms.find((atom) => {
    const clean = atom.replace(/^प्रकृ[-_]/, "").replace(/[।॥\s]+$/g, "").trim();
    if (!clean || clean === prakriti) return false;
    return cleanRoot.length >= 2 && (clean.startsWith(cleanRoot) || clean.includes(cleanRoot));
  });
  if (matchedAtom) {
    return toAnukulaVyapara(matchedAtom);
  }
  if (prakriti.endsWith("्") && cleanRoot.length >= 2) {
    return `${cleanRoot}नानुकूलव्यापार`;
  }
  return prakriti || role;
}

function isVerbRootRole(role: string): boolean {
  return role.includes("व्यापार") || role.includes("फल") || role.includes("मुख्यविशेष्य");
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
  return /(?:यते|येते|यन्ते|यसे|येथे|यध्वे|ये|यावहे|यामहे|यताम्|येताम्|यन्ताम्|येत|येरन्|यत|यन्त|येवहि|येमहि)$/.test(clean);
}

interface ParsedToken {
  raw: string;
  prakriti: string;
  role: string;
  displayLabel: string;
  relSpecs: string[];
  isNominativeSuffix?: boolean;
}

interface BuiltNodeMeta {
  nodeId: string;
  wIdx: number;
  padaId: string;
  prakriti: string;
  role: string;
  displayLabel: string;
  isVerbEntry: boolean;
  isNominativeSuffix: boolean;
}

function parseEntryTokens(entry: string): ParsedToken[] {
  const tokens = Array.from(entry.matchAll(/\(([^)]+)\)/g), (m) => m[1]);
  return tokens.map((tok) => {
    const parts = tok.split("_");
    const prakritiPart = parts.find((x) => x.startsWith("प्रकृ-") || x.startsWith("प्रकृ"));
    let prakriti = "";
    if (prakritiPart) {
      if (prakritiPart.startsWith("प्रकृ-")) {
        prakriti = prakritiPart.slice("प्रकृ-".length);
      } else if (parts[0] === "प्रकृ" && parts[1]) {
        prakriti = parts[1];
      }
    }

    let role = "त्यर्थ";
    let explicitDisplay = "";
    if (!tok.includes("प्रनि-त्यर्थ-") && !tok.includes("प्रनि_त्यर्थ_")) {
      const praniPart = parts.find((x) => x.startsWith("प्रनि-"));
      if (praniPart) {
        const rawRoleVal = praniPart.slice("प्रनि-".length);
        if (rawRoleVal.startsWith("व्यापार-") && rawRoleVal.length > "व्यापार-".length) {
          role = "व्यापार";
          explicitDisplay = rawRoleVal.slice("व्यापार-".length);
        } else {
          role = rawRoleVal;
        }
      } else {
        const praniIdx = parts.indexOf("प्रनि");
        if (praniIdx !== -1 && parts[praniIdx + 1]) {
          role = parts[praniIdx + 1];
        }
      }
    }

    const relSpecs = parts
      .filter((x) => x.startsWith(REL_PREFIX))
      .map((x) => x.slice(REL_PREFIX.length));

    let displayLabel: string;
    if (role === "त्यर्थ" && tok.includes("प्रनि-त्यर्थ-")) {
      displayLabel = tok.split("प्रनि-त्यर्थ-")[1].split("_")[0];
    } else if (role === "त्यर्थ" && tok.includes("प्रनि_त्यर्थ_")) {
      displayLabel = tok.split("प्रनि_त्यर्थ_")[1].split("_")[0];
    } else if (explicitDisplay) {
      displayLabel = explicitDisplay;
    } else if (isVerbRootRole(role) || role === "विशेषण") {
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
  verbWordText: string,
  sbSentenceStr = ""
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
        STRICT_NOMINATIVE_AFFIXES.has(t.prakriti)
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
  if (
    verbEntry.some((t) => isPassiveVerbWord(t.prakriti) || t.prakriti === "यक्") ||
    /(?:प्रपु|मपु|उपु|एव|द्विव|बव)[-_](?:प्रनि[-_])?कर्म(?:_वि)?/.test(sbSentenceStr)
  ) {
    return "कर्म";
  }

  return "कर्तृ";
}

type SbAst =
  | { kind: "pair"; left: SbAst; right: SbAst }
  | { kind: "atom"; text: string };

function stripBalancedOuterParens(s: string): string {
  let out = s.trim();
  while (out.startsWith("(") && out.endsWith(")")) {
    let depth = 0;
    let closesAtEnd = true;
    for (let i = 0; i < out.length; i++) {
      if (out[i] === "(") depth++;
      else if (out[i] === ")") {
        depth--;
        if (depth === 0 && i < out.length - 1) {
          closesAtEnd = false;
          break;
        }
      }
    }
    if (!closesAtEnd || depth !== 0) break;
    out = out.slice(1, -1).trim();
  }
  return out;
}

function stripTrailingVi(s: string): string {
  let out = s.trim();
  if (out.endsWith("_वि")) {
    out = out.slice(0, -"_वि".length).trim();
  } else if (out.endsWith("-वि")) {
    out = out.slice(0, -"-वि".length).trim();
  }
  return out;
}

function findDepthZeroMarker(s: string, marker: string): number {
  let depth = 0;
  for (let i = 0; i <= s.length - marker.length; i++) {
    const ch = s[i];
    if (ch === "(") depth++;
    else if (ch === ")") depth--;
    else if (depth === 0 && s.startsWith(marker, i)) {
      return i;
    }
  }
  return -1;
}

function parseSbSentence(raw: string): SbAst | null {
  const cleaned = raw.trim();
  if (!cleaned) return null;

  const parseInner = (expr: string): SbAst => {
    const inner = stripBalancedOuterParens(expr);
    let splitIdx = findDepthZeroMarker(inner, "_प्रनि-");
    let markerLen = "_प्रनि-".length;
    if (splitIdx === -1) {
      splitIdx = findDepthZeroMarker(inner, "_प्रनि_");
      markerLen = "_प्रनि_".length;
    }
    if (splitIdx !== -1) {
      const leftRaw = inner.slice(0, splitIdx).trim();
      const rightRaw = stripTrailingVi(inner.slice(splitIdx + markerLen));
      if (leftRaw && rightRaw) {
        return {
          kind: "pair",
          left: parseInner(leftRaw),
          right: parseInner(rightRaw),
        };
      }
    }
    return { kind: "atom", text: stripTrailingVi(inner) };
  };

  return parseInner(cleaned);
}

function roleMatches(nodeRole: string, target: string): boolean {
  if (nodeRole === target) return true;
  const aliases = SB_CODE_ALIASES[target];
  if (aliases && aliases.includes(nodeRole)) return true;
  return false;
}

function verbScore(node: BuiltNodeMeta, actionText: string): number {
  const cleanAction = actionText.replace(/[।॥.?!,\s]+$/g, "").trim();
  const root = node.prakriti.replace(/्$/, "");
  if (node.prakriti === cleanAction || node.displayLabel === cleanAction) return 100;
  const mapped = ROOT_BHAVA_ALIASES[node.prakriti];
  if (mapped && mapped.includes(cleanAction)) return 90;
  if (cleanAction.startsWith(root) && root.length >= 2) return 70;
  if (root && cleanAction.includes(root)) return 50;
  return isVerbRootRole(node.role) ? 10 : 0;
}

function applySbSentenceLinks(
  ast: SbAst,
  allNodes: BuiltNodeMeta[],
  addEdge: (srcId: string, tgtId: string, relation: string) => void
): string | null {
  const nodesByWord = new Map<number, BuiltNodeMeta[]>();
  for (const n of allNodes) {
    const list = nodesByWord.get(n.wIdx) ?? [];
    list.push(n);
    nodesByWord.set(n.wIdx, list);
  }

  const verbRootNodes = allNodes.filter((n) => isVerbRootRole(n.role));
  const verbInflectionNodes = allNodes.filter((n) => isVerbInflectionRole(n.role));
  const verbVoiceNodes = allNodes.filter(
    (n) => n.isVerbEntry && (n.role === "कर्तृ" || n.role === "कर्म")
  );

  const usedTyarthaNodes = new Set<string>();
  const outgoingTargets = new Map<string, Set<string>>();
  const recordEdge = (srcId: string, tgtId: string, relation: string) => {
    addEdge(srcId, tgtId, relation);
    const set = outgoingTargets.get(srcId) ?? new Set<string>();
    set.add(tgtId);
    outgoingTargets.set(srcId, set);
  };

  const findStemNode = (stem: string): BuiltNodeMeta | null => {
    const cleanStem = stem.replace(/^प्रकृ[-_]/, "").trim();
    const candidates = allNodes.filter(
      (n) =>
        n.prakriti === cleanStem ||
        n.displayLabel === cleanStem ||
        (n.role === "त्यर्थ" && n.displayLabel === cleanStem)
    );
    if (candidates.length === 0) return null;
    const preferred =
      candidates.find((n) => n.prakriti === cleanStem && n.role === "त्यर्थ" && !usedTyarthaNodes.has(n.nodeId)) ||
      candidates.find((n) => n.prakriti === cleanStem && !usedTyarthaNodes.has(n.nodeId)) ||
      candidates.find((n) => n.role === "त्यर्थ" && !usedTyarthaNodes.has(n.nodeId)) ||
      candidates.find((n) => !usedTyarthaNodes.has(n.nodeId)) ||
      candidates[0];
    usedTyarthaNodes.add(preferred.nodeId);
    return preferred;
  };

  const findVerbActionNode = (text: string): BuiltNodeMeta | null => {
    if (verbRootNodes.length === 0) return null;
    let best = verbRootNodes[0];
    let bestScore = -1;
    for (const v of verbRootNodes) {
      const s = verbScore(v, text);
      if (s > bestScore) {
        bestScore = s;
        best = v;
      }
    }
    return best;
  };

  const resolveCodeAtoms = (text: string): BuiltNodeMeta[] => {
    const parts = text.split(/[-_]/).map((p) => p.trim()).filter(Boolean);
    const matched: BuiltNodeMeta[] = [];
    for (const part of parts) {
      const candidates = SB_CODE_ALIASES[part] || [part];
      const found =
        verbInflectionNodes.find((n) => candidates.includes(n.role)) ||
        allNodes.find((n) => candidates.includes(n.role));
      if (found) matched.push(found);
    }
    return matched;
  };

  const resolveAtomNode = (text: string, preferVerb = false): BuiltNodeMeta | null => {
    const clean = text.trim();
    if (!clean) return null;
    if (clean.startsWith("प्रकृ-") || clean.startsWith("प्रकृ_")) {
      return findStemNode(clean);
    }
    if (clean.startsWith("त्यर्थ-")) {
      return findStemNode(clean.slice("त्यर्थ-".length));
    }

    const codeMatches = resolveCodeAtoms(clean);
    if (codeMatches.length > 0) {
      return codeMatches[0];
    }

    if (clean === "कर्तृ" || clean === "कर्म") {
      const vMatch = verbVoiceNodes.find((n) => n.role === clean);
      if (vMatch) return vMatch;
      const anyMatch = allNodes.find((n) => n.role === clean);
      if (anyMatch) return anyMatch;
    }

    const exact = allNodes.find(
      (n) => n.displayLabel === clean || n.prakriti === clean || roleMatches(n.role, clean)
    );
    if (exact && !preferVerb) return exact;

    if (preferVerb || !exact) {
      const verbNode = findVerbActionNode(clean);
      if (verbNode) return verbNode;
    }
    return exact || null;
  };

  const bridgeThroughLocalKaraka = (srcId: string, tgtId: string) => {
    const srcMeta = allNodes.find((n) => n.nodeId === srcId);
    const tgtMeta = allNodes.find((n) => n.nodeId === tgtId);
    if (srcMeta && tgtMeta && srcMeta.wIdx !== tgtMeta.wIdx) {
      const sameWord = nodesByWord.get(srcMeta.wIdx) ?? [];
      const nominativeSuffix = sameWord.find(
        (n) =>
          n.nodeId !== srcId &&
          n.isNominativeSuffix &&
          n.role === "त्यर्थ"
      );
      if (nominativeSuffix) {
        recordEdge(srcId, nominativeSuffix.nodeId, "प्रकारतानिरूपितविशेष्यता-");
        recordEdge(nominativeSuffix.nodeId, tgtId, "प्रकारतानिरूपितविशेष्यता-");
        return;
      }
      if (
        srcMeta.role === "त्यर्थ" &&
        tgtMeta.isVerbEntry &&
        (tgtMeta.role === "कर्तृ" || tgtMeta.role === "कर्म")
      ) {
        const localKaraka = sameWord.find(
          (n) => n.nodeId !== srcId && n.role === tgtMeta.role
        );
        if (localKaraka) {
          recordEdge(srcId, localKaraka.nodeId, "प्रकारतानिरूपितविशेष्यता-");
          recordEdge(localKaraka.nodeId, tgtId, "प्रकारतानिरूपितविशेष्यता-");
          return;
        }
      }
    }
    recordEdge(srcId, tgtId, "प्रकारतानिरूपितविशेष्यता-");
  };

  const evaluate = (node: SbAst): string | null => {
    if (node.kind === "atom") {
      return resolveAtomNode(node.text, true)?.nodeId ?? null;
    }

    const { left, right } = node;

    // Leaf pattern 1: (प्रकृ-<stem>_प्रनि-<role>_वि)
    if (
      left.kind === "atom" &&
      (left.text.startsWith("प्रकृ-") || left.text.startsWith("प्रकृ_")) &&
      right.kind === "atom"
    ) {
      const stem = left.text.replace(/^प्रकृ[-_]/, "").trim();
      const roleText = right.text.trim();

      if (roleText.startsWith("त्यर्थ-") || roleText.startsWith("त्यर्थ_")) {
        return findStemNode(stem)?.nodeId ?? null;
      }

      // Single token in sb_words already carries both prakriti and role (e.g. प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)
      const singleToken = allNodes.find(
        (n) => n.prakriti === stem && roleMatches(n.role, roleText)
      );
      if (singleToken) {
        return singleToken.nodeId;
      }

      const stemNode = findStemNode(stem);
      if (!stemNode) {
        return resolveAtomNode(roleText, false)?.nodeId ?? null;
      }

      const sameWord = nodesByWord.get(stemNode.wIdx) ?? [];
      const roleNode =
        sameWord.find((n) => n.nodeId !== stemNode.nodeId && roleMatches(n.role, roleText)) ||
        sameWord.find((n) => n.nodeId !== stemNode.nodeId && n.role !== "त्यर्थ");

      if (roleNode && roleNode.nodeId !== stemNode.nodeId) {
        recordEdge(stemNode.nodeId, roleNode.nodeId, "प्रकारतानिरूपितविशेष्यता-");
        return roleNode.nodeId;
      }

      // In nominative cases (active कर्तृ or passive कर्म), the suffix stays त्यर्थ;
      // link stem -> nominative suffix -> verbal कर्तृ/कर्म node when available.
      const normalizedVoiceRole = roleText === "मुख्यकर्म" ? "कर्म" : roleText;
      if (normalizedVoiceRole === "कर्तृ" || normalizedVoiceRole === "कर्म") {
        const nomSuffix = sameWord.find(
          (n) => n.nodeId !== stemNode.nodeId && n.isNominativeSuffix && n.role === "त्यर्थ"
        );
        const verbVoice = verbVoiceNodes.find((n) => n.role === normalizedVoiceRole);
        if (verbVoice && (nomSuffix || stemNode.isNominativeSuffix)) {
          if (nomSuffix) {
            recordEdge(stemNode.nodeId, nomSuffix.nodeId, "प्रकारतानिरूपितविशेष्यता-");
            recordEdge(nomSuffix.nodeId, verbVoice.nodeId, "प्रकारतानिरूपितविशेष्यता-");
          } else {
            recordEdge(stemNode.nodeId, verbVoice.nodeId, "प्रकारतानिरूपितविशेष्यता-");
          }
          return verbVoice.nodeId;
        }
      }
      return stemNode.nodeId;
    }

    // Leaf pattern 2: (प्रपु-एव_प्रनि-कर्तृ_वि) or (प्रपु-एव_प्रनि-कर्म_वि)
    if (left.kind === "atom" && right.kind === "atom") {
      const codeNodes = resolveCodeAtoms(left.text);
      if (codeNodes.length > 0) {
        const targetNode = resolveAtomNode(right.text, true);
        if (targetNode) {
          for (const cn of codeNodes) {
            if (cn.nodeId !== targetNode.nodeId) {
              recordEdge(cn.nodeId, targetNode.nodeId, "प्रकारतानिरूपितविशेष्यता-");
            }
          }
          return targetNode.nodeId;
        }
      }
    }

    // General binary bracket: (left _प्रनि- right _वि) => head(left) -> head(right), head = head(right)
    let leftNodes: string[] = [];
    if (left.kind === "atom") {
      const codeNodes = resolveCodeAtoms(left.text);
      if (codeNodes.length > 0) {
        leftNodes = codeNodes.map((n) => n.nodeId);
      } else {
        const single = evaluate(left);
        if (single) leftNodes = [single];
      }
    } else {
      const leftHead = evaluate(left);
      if (leftHead) leftNodes = [leftHead];
    }

    const rightHead = evaluate(right);
    if (rightHead) {
      for (const lid of leftNodes) {
        if (lid !== rightHead) {
          bridgeThroughLocalKaraka(lid, rightHead);
        }
      }
      return rightHead;
    }
    return leftNodes[0] ?? null;
  };

  const rootHeadId = evaluate(ast);
  const primaryVerbRoot = verbRootNodes[0]?.nodeId || null;
  const primaryVerbVoice = verbVoiceNodes[0]?.nodeId || null;

  // Ensure verbal person/number stay attached to the verb's कर्तृ/कर्म node,
  // and tense/lakara + voice node stay attached to the verbal root.
  for (const infNode of verbInflectionNodes) {
    if (outgoingTargets.has(infNode.nodeId)) continue;
    const isPersonOrNumber = infNode.role.includes("पुरुष") || infNode.role.includes("वचन");
    const targetId = isPersonOrNumber && primaryVerbVoice ? primaryVerbVoice : primaryVerbRoot;
    if (targetId && targetId !== infNode.nodeId) {
      recordEdge(infNode.nodeId, targetId, "प्रकारतानिरूपितविशेष्यता-");
    }
  }
  if (primaryVerbVoice && primaryVerbRoot && !outgoingTargets.has(primaryVerbVoice)) {
    recordEdge(primaryVerbVoice, primaryVerbRoot, "प्रकारतानिरूपितविशेष्यता-");
  }

  return rootHeadId || primaryVerbRoot;
}

export function buildCytoscapeElements(
  sbWordsStr: string,
  sentenceText = "",
  sbSentenceStr = "",
  traditionalView = ""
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
  let verbVoiceNodeId: string | null = null;
  const nounKarakas: Array<[string, string]> = [];
  const pendingRelations: Array<[string, string, string]> = [];
  const allNodeMetas: BuiltNodeMeta[] = [];

  let cursorX = 80;

  const sbAst = sbSentenceStr ? parseSbSentence(sbSentenceStr) : null;
  const sbAtoms = collectAtomTexts(sbAst);

  const isEntryVerb = (tokens: ParsedToken[]) =>
    tokens.some((t) => isVerbRootRole(t.role) || isVerbInflectionRole(t.role));

  const sentenceIsPassive = parsedEntries.some((tokens, idx) => {
    if (!isEntryVerb(tokens)) return false;
    const sw = sentenceWords.length === parsedEntries.length ? sentenceWords[idx] : "";
    return detectVoiceForVerbEntry(parsedEntries, tokens, sw, sbSentenceStr) === "कर्म";
  });

  const hasExplicitStrictNominative = parsedEntries.some(
    (tokens) =>
      !isEntryVerb(tokens) &&
      tokens.some((t) => STRICT_NOMINATIVE_AFFIXES.has(t.prakriti) || t.prakriti === "औ")
  );

  for (let wIdx = 0; wIdx < parsedEntries.length; wIdx++) {
    const tokens = parsedEntries[wIdx];
    const isVerbEntry = isEntryVerb(tokens);
    const hasExplicitVoiceToken = tokens.some(
      (t) => t.role === "कर्तृ" || t.role === "कर्म"
    );

    const sentenceWord =
      sentenceWords.length === parsedEntries.length ? sentenceWords[wIdx] : "";

    const workingTokens: ParsedToken[] = tokens.map((t) => ({ ...t }));

    // In nominative cases (active कर्तृ or passive कर्म with सु/औ/जस्), the suffix
    // does not denote कर्तृ/कर्म; keep the stem meaning (e.g. पितृ) for both root and suffix.
    if (!isVerbEntry) {
      const stemToken =
        workingTokens.find((t) => t.role === "त्यर्थ" && !NOMINATIVE_CASE_AFFIXES.has(t.prakriti)) ||
        workingTokens.find((t) => !NOMINATIVE_CASE_AFFIXES.has(t.prakriti));
      const stemMeaning = stemToken?.displayLabel || stemToken?.prakriti || "";
      for (const tok of workingTokens) {
        const isStrictNom = STRICT_NOMINATIVE_AFFIXES.has(tok.prakriti);
        const isDualNom =
          tok.prakriti === "औ" &&
          (tok.role === "कर्तृ" ||
            tok.role === "त्यर्थ" ||
            (sentenceIsPassive && (tok.role === "कर्म" || tok.role === "मुख्यकर्म")));
        const isNeuterPassiveNom =
          sentenceIsPassive &&
          !hasExplicitStrictNominative &&
          tok.prakriti === "अम्" &&
          (tok.role === "कर्म" || tok.role === "मुख्यकर्म");
        const isNominativeToken = isStrictNom || isDualNom || isNeuterPassiveNom;

        if (isNominativeToken) {
          if (
            tok.role === "कर्तृ" ||
            tok.role === "कर्म" ||
            tok.role === "मुख्यकर्म" ||
            tok.role === "गौणकर्म"
          ) {
            tok.role = "त्यर्थ";
            if (stemMeaning) {
              tok.displayLabel = stemMeaning;
            }
          }
          if (tok.role === "त्यर्थ" && tok !== stemToken) {
            tok.isNominativeSuffix = true;
          }
        }
      }
    }

    if (isVerbEntry && !hasExplicitVoiceToken) {
      const voiceRole = detectVoiceForVerbEntry(parsedEntries, tokens, sentenceWord, sbSentenceStr);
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

      if (isVerbRootRole(tok.role)) {
        tok.displayLabel = resolveVerbDisplayLabel(
          tok.prakriti,
          tok.role,
          tok.displayLabel,
          sbAtoms
        );
      }

      const isFiniteVerbHead = isVerbRootRole(tok.role) && (tok.role.includes("व्यापार") || tok.role.includes("मुख्यविशेष्य"));
      const nodeData: CyElementData = {
        id: nodeId,
        label: tok.displayLabel,
        role: isFiniteVerbHead ? "(मुख्यविशेष्य)" : `(${tok.role})`,
        tier: "padartha",
      };
      if (isFiniteVerbHead) {
        nodeData.mukhyaVisheshya = true;
      }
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
          constituent: tok.prakriti || tok.displayLabel,
        },
      });

      allNodeMetas.push({
        nodeId,
        wIdx,
        padaId,
        prakriti: tok.prakriti,
        role: tok.role,
        displayLabel: tok.displayLabel,
        isVerbEntry,
        isNominativeSuffix: Boolean(tok.isNominativeSuffix),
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
      } else if (isVerbEntry && (tok.role === "कर्तृ" || tok.role === "कर्म")) {
        verbVoiceNodeId = nodeId;
        nounKarakas.push([nodeId, tok.role]);
      } else if (NOUN_KARAKA_ROLES.has(tok.role)) {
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
      role: "(वाक्यार्थ)",
      tier: "vakyartha",
    },
    position: { x: centerX, y: Y_VAKYARTHA },
  });

  const seenEdges = new Set<string>();
  let autoEdgeIdx = 0;
  const addAutoEdge = (source: string, target: string, relation: string) => {
    const key = `${source}|${target}|${relation}`;
    if (source === target || seenEdges.has(key)) return;
    seenEdges.add(key);
    cyElements.push({
      data: {
        id: `rel_auto_${autoEdgeIdx++}`,
        source,
        target,
        type: "maroon",
        relation,
      },
    });
  };

  if (sbAst) {
    const rootHeadId = applySbSentenceLinks(sbAst, allNodeMetas, addAutoEdge);
    if (rootHeadId) {
      addAutoEdge(rootHeadId, vRootId, "वाक्यार्थबोध");
    }
  } else if (vyaparaNodeId) {
    // Fallback when only sb_words is supplied without sb_sentence bracketing
    addAutoEdge(vyaparaNodeId, vRootId, "वाक्यार्थबोध");

    for (const n of allNodeMetas) {
      if (n.role === "त्यर्थ" && !n.isNominativeSuffix) {
        const sameWord = allNodeMetas.filter(
          (m) => m.wIdx === n.wIdx && m.nodeId !== n.nodeId
        );
        if (sameWord.length > 0) {
          const preferredTarget =
            sameWord.find((m) => m.isNominativeSuffix) ||
            sameWord.find((m) => m.role !== "त्यर्थ") ||
            sameWord[0];
          addAutoEdge(n.nodeId, preferredTarget.nodeId, "प्रकारतानिरूपितविशेष्यता-");
        }
      }
    }

    for (const [kid] of nounKarakas) {
      addAutoEdge(kid, vyaparaNodeId, "प्रकारतानिरूपितविशेष्यता-");
    }
    for (const n of allNodeMetas) {
      if (!n.isVerbEntry && n.isNominativeSuffix && n.role === "त्यर्थ" && verbVoiceNodeId) {
        addAutoEdge(n.nodeId, verbVoiceNodeId, "प्रकारतानिरूपितविशेष्यता-");
      }
    }
    for (const sid of verbSuffixes) {
      const meta = allNodeMetas.find((n) => n.nodeId === sid);
      const isPersonOrNumber =
        meta && (meta.role.includes("पुरुष") || meta.role.includes("वचन"));
      const targetId =
        isPersonOrNumber && verbVoiceNodeId ? verbVoiceNodeId : vyaparaNodeId;
      addAutoEdge(sid, targetId, "प्रकारतानिरूपितविशेष्यता-");
    }
  }

  if (pendingRelations.length > 0) {
    const labelToNodeId = new Map<string, string>();
    for (const el of cyElements) {
      const d = el.data;
      if (d.source === undefined) {
        if (d.label && !labelToNodeId.has(d.label)) {
          labelToNodeId.set(d.label, d.id);
        }
        if (d.prakriti && !labelToNodeId.has(d.prakriti)) {
          labelToNodeId.set(d.prakriti, d.id);
        }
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

  const vRootEl = cyElements.find((el) => el.data.id === vRootId);
  if (vRootEl) {
    const resolvedTraditional =
      (traditionalView && traditionalView.trim()) ||
      synthesizeTraditionalView(cyElements, sbSentenceStr);
    if (resolvedTraditional) {
      vRootEl.data.label = resolvedTraditional;
    }
  }

  return cyElements;
}

function toAbhinna(stem: string): string {
  const clean = stem.replace(/[ः।॥\s]+$/g, "").trim();
  if (!clean) return "";
  if (clean.endsWith("्")) return `${clean}भिन्न`;
  const last = clean.charCodeAt(clean.length - 1);
  if ((last >= 0x0915 && last <= 0x0939) || (last >= 0x0958 && last <= 0x095f)) {
    return `${clean}ाभिन्न`;
  }
  return `${clean}भिन्न`;
}

function tenseRoleToAdjective(role: string): string {
  if (role.includes("वर्तमान") || role === "लट्") return "वर्तमानकालिकः";
  if (role.includes("भूत") || role === "लङ्" || role === "लिट्" || role === "लुङ्") return "भूतकालिकः";
  if (role.includes("भविष्य") || role === "लृट्") return "भविष्यत्कालिकः";
  if (role.includes("आज्ञा") || role === "लोट्") return "आज्ञार्थकः";
  if (role.includes("विधि") || role === "विधिलिङ्") return "विध्यर्थकः";
  return "";
}

function combinePersonNumber(person: string, num: string): string {
  if (!person && !num) return "";
  if (person && num === "एकवचन") return `${person.slice(0, -1)}षैकवचन`;
  if (person && num) return `${person}${num}`;
  return person || num;
}

export function synthesizeTraditionalView(
  elements: CyElement[],
  sbSentenceStr = ""
): string {
  const nodes = new Map<string, CyElementData>();
  const incoming = new Map<string, Array<{ source: string; relation: string }>>();
  const outgoing = new Map<string, Array<{ target: string; relation: string }>>();
  const nodeToPada = new Map<string, string>();
  const padaToNodes = new Map<string, string[]>();

  for (const el of elements) {
    const d = el.data;
    if (d.source === undefined) {
      nodes.set(d.id, d);
    }
  }
  for (const el of elements) {
    const d = el.data;
    if (!d.source || !d.target) continue;
    const rel = d.relation || "";
    const inList = incoming.get(d.target) ?? [];
    inList.push({ source: d.source, relation: rel });
    incoming.set(d.target, inList);
    const outList = outgoing.get(d.source) ?? [];
    outList.push({ target: d.target, relation: rel });
    outgoing.set(d.source, outList);

    if (rel === "segment") {
      const sNode = nodes.get(d.source);
      const tNode = nodes.get(d.target);
      if (sNode?.tier === "pada" && tNode?.tier === "padartha") {
        nodeToPada.set(d.target, d.source);
        const list = padaToNodes.get(d.source) ?? [];
        list.push(d.target);
        padaToNodes.set(d.source, list);
      }
    }
  }

  const cleanRole = (d?: CyElementData) =>
    (d?.role || "").replace(/^[() ]+|[() ]+$/g, "");

  const vakyarthaNode = Array.from(nodes.values()).find((n) => n.tier === "vakyartha");
  const isHeadVerbNode = (n?: CyElementData) => {
    if (!n || n.tier !== "padartha") return false;
    const r = cleanRole(n);
    return r.includes("व्यापार") || r.includes("मुख्यविशेष्य") || Boolean(n.mukhyaVisheshya);
  };
  let vyaparaNode =
    (vakyarthaNode &&
      (incoming.get(vakyarthaNode.id) ?? [])
        .map((e) => nodes.get(e.source))
        .find((n) => isHeadVerbNode(n))) ||
    Array.from(nodes.values()).find((n) => isHeadVerbNode(n));

  if (!vyaparaNode) return "";

  const vyaparaPadaId = nodeToPada.get(vyaparaNode.id);
  const verbEntryIds = new Set(vyaparaPadaId ? (padaToNodes.get(vyaparaPadaId) ?? []) : [vyaparaNode.id]);

  // Extract tense adjective
  let tenseAdj = "";
  for (const id of verbEntryIds) {
    const r = cleanRole(nodes.get(id));
    tenseAdj = tenseRoleToAdjective(r);
    if (tenseAdj) break;
  }
  if (!tenseAdj && sbSentenceStr) {
    if (sbSentenceStr.includes("वर्तमान")) tenseAdj = "वर्तमानकालिकः";
    else if (sbSentenceStr.includes("भूत")) tenseAdj = "भूतकालिकः";
    else if (sbSentenceStr.includes("भविष्य")) tenseAdj = "भविष्यत्कालिकः";
  }

  // Find voice node on the verb entry (कर्तृ or कर्म)
  const voiceNodeId = Array.from(verbEntryIds).find((id) => {
    const r = cleanRole(nodes.get(id));
    return r === "कर्तृ" || r === "कर्म";
  });

  // Find person & number + nominative stem linked into voiceNodeId
  let person = "";
  let number = "";
  let nomStem = "";
  if (voiceNodeId) {
    for (const edge of incoming.get(voiceNodeId) ?? []) {
      const src = nodes.get(edge.source);
      if (!src || src.tier !== "padartha") continue;
      const r = cleanRole(src);
      if (r.includes("पुरुष")) person = r;
      else if (r.includes("वचन")) number = r;
      else if (r === "त्यर्थ" && src.label) {
        nomStem = src.label;
      }
    }
    if (!person || !number) {
      for (const id of verbEntryIds) {
        const r = cleanRole(nodes.get(id));
        if (!person && r.includes("पुरुष")) person = r;
        if (!number && r.includes("वचन")) number = r;
      }
    }
  }

  const collectModifierChain = (targetId: string, visited = new Set<string>()): string => {
    if (visited.has(targetId)) return "";
    visited.add(targetId);
    const parts: string[] = [];
    for (const edge of incoming.get(targetId) ?? []) {
      if (edge.relation === "segment") continue;
      const src = nodes.get(edge.source);
      if (!src || src.tier !== "padartha") continue;
      const r = cleanRole(src);
      if (r === "विशेषण") {
        const sub = collectModifierChain(src.id, visited);
        parts.push(`${sub ? sub + "-" : ""}${src.label || src.prakriti || ""}विशिष्ट`);
      } else if (r === "अङ्गविकार") {
        const stem = collectStemForKaraka(src.id);
        parts.push(`${stem || src.label || ""}विकारविशिष्ट`);
      }
    }
    return parts.join("-");
  };

  const collectStemForKaraka = (karakaId: string): string => {
    for (const edge of incoming.get(karakaId) ?? []) {
      if (edge.relation === "segment") continue;
      const src = nodes.get(edge.source);
      if (src && src.tier === "padartha" && cleanRole(src) === "त्यर्थ" && src.label) {
        const mod = collectModifierChain(src.id);
        return mod ? `${mod}-${src.label}` : src.label;
      }
    }
    const kPada = nodeToPada.get(karakaId);
    if (kPada) {
      for (const siblingId of padaToNodes.get(kPada) ?? []) {
        const sib = nodes.get(siblingId);
        if (sib && cleanRole(sib) === "त्यर्थ" && sib.label) {
          return sib.label;
        }
      }
    }
    return "";
  };

  const karakaChunks: string[] = [];
  for (const edge of incoming.get(vyaparaNode.id) ?? []) {
    if (edge.relation === "segment") continue;
    if (edge.source === voiceNodeId || verbEntryIds.has(edge.source)) continue;
    const src = nodes.get(edge.source);
    if (!src || src.tier !== "padartha") continue;
    const r = cleanRole(src);
    if (r === "अङ्गविकार" || r === "निर्धारण") continue;
    const stem = collectStemForKaraka(src.id) || (src.label && src.label !== r ? src.label : "");
    if (!stem && !NOUN_KARAKA_ROLES.has(r)) continue;
    if (r === "कर्म" || r === "मुख्यकर्म" || r === "गौणकर्म" || r === "कर्तृ") {
      karakaChunks.push(`${stem}${r}कः`);
    } else if (NOUN_KARAKA_ROLES.has(r)) {
      karakaChunks.push(`${stem}-${r}कः`);
    }
  }

  let voiceChunk = "";
  if (voiceNodeId) {
    const vRole = cleanRole(nodes.get(voiceNodeId));
    const pn = combinePersonNumber(person, number);
    const nomPrefix = nomStem ? toAbhinna(nomStem) : "";
    const parts = [nomPrefix, pn, `${vRole}कः`].filter(Boolean);
    voiceChunk = parts.join("-");
  }

  const rawVyapara = (vyaparaNode.label || vyaparaNode.prakriti || "").replace(/ः+$/, "").trim();
  const expandedVyapara = rawVyapara
    ? resolveVerbDisplayLabel(vyaparaNode.prakriti || rawVyapara, "व्यापार", rawVyapara, [])
    : "";
  const vyaparaBase = expandedVyapara.replace(/ः+$/, "").trim();
  const vyaparaHead = vyaparaBase ? `${vyaparaBase}ः` : "";

  return [tenseAdj, ...karakaChunks, voiceChunk, vyaparaHead].filter(Boolean).join(" ");
}

export function normalizeDisplayElements(
  elements: CyElement[],
  sbSentenceStr = "",
  storedTraditionalView = ""
): { elements: CyElement[]; traditionalView: string } {
  const cloned: CyElement[] = elements.map((el) => ({
    ...el,
    data: { ...el.data },
    ...(el.position ? { position: { ...el.position } } : {}),
  }));

  const vNode = cloned.find((el) => el.data.source === undefined && el.data.tier === "vakyartha");
  const vId = vNode?.data.id;

  // Rewrite legacy मुख्य-विशेष्य edge into वाक्यार्थबोध when pointing to वाक्यार्थ
  if (vId) {
    for (const el of cloned) {
      if (el.data.source !== undefined && el.data.target === vId && el.data.relation === "मुख्य-विशेष्य") {
        el.data.relation = "वाक्यार्थबोध";
      }
    }
  }

  // Ensure finite verb head node is explicitly marked as (मुख्यविशेष्य)
  for (const el of cloned) {
    if (el.data.source !== undefined || el.data.tier !== "padartha") continue;
    const roleRaw = (el.data.role || "").replace(/^[() ]+|[() ]+$/g, "");
    if (roleRaw.includes("व्यापार") || roleRaw === "मुख्यविशेष्य" || el.data.mukhyaVisheshya) {
      const rawLbl = (el.data.label || el.data.prakriti || "").trim();
      const prak = (el.data.prakriti || rawLbl).trim();
      if (rawLbl && !rawLbl.includes("व्यापार")) {
        if (!el.data.prakriti) el.data.prakriti = rawLbl;
        el.data.label = resolveVerbDisplayLabel(prak, "व्यापार", rawLbl, []);
      }
      el.data.role = "(मुख्यविशेष्य)";
      el.data.mukhyaVisheshya = true;
    }
  }

  const traditionalView =
    (storedTraditionalView && storedTraditionalView.trim()) ||
    (vNode?.data.label && vNode.data.label !== "वाक्यार्थ" ? vNode.data.label.trim() : "") ||
    synthesizeTraditionalView(cloned, sbSentenceStr);

  if (vNode) {
    vNode.data.role = "(वाक्यार्थ)";
    if (traditionalView && (!vNode.data.label || vNode.data.label === "वाक्यार्थ")) {
      vNode.data.label = traditionalView;
    }
  }

  return { elements: cloned, traditionalView };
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
      const serializedRole =
        roleRaw === "मुख्यविशेष्य" || tnode.mukhyaVisheshya ? "व्यापार" : roleRaw;
      if (serializedRole === "त्यर्थ") {
        lineTokens.push(`(प्रकृ-${prakriti}_प्रनि-त्यर्थ-${label}${relSuffix}_वि)`);
      } else {
        lineTokens.push(`(प्रकृ-${prakriti}_प्रनि-${serializedRole}${relSuffix}_वि)`);
      }
    }
    if (lineTokens.length > 0) {
      lines.push(lineTokens.join(""));
    }
  }

  return lines.join("\n");
}
