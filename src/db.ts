import fs from "node:fs";
import path from "node:path";

export type SchoolId = "vyakarana" | "nyaya" | "mimamsa" | "desika";

export interface CyElementData {
  id: string;
  label?: string;
  tier?: string;
  role?: string;
  prakriti?: string;
  source?: string;
  target?: string;
  type?: string;
  relation?: string;
  [key: string]: unknown;
}

export interface CyPosition {
  x: number;
  y: number;
}

export interface CyElement {
  group?: "nodes" | "edges";
  data: CyElementData;
  position?: CyPosition;
}

export interface SentenceRecord {
  id: number;
  school: SchoolId;
  text: string;
  raw_sb_words: string | null;
  sb_sentence?: string | null;
  traditional_view?: string | null;
  model_raw_sb_words: string | null;
  model_name: string | null;
  model_generated_at: string | null;
  verified: number;
  created_at: string;
}

interface StoredElement {
  id: string;
  sentence_id: number;
  kind: "node" | "edge";
  data: CyElementData;
  position: CyPosition | null;
}

interface SeedData {
  sentences: Array<Omit<SentenceRecord, "school"> & { school?: SchoolId }>;
  elements: StoredElement[];
}

interface GeneratedBracketEntry {
  school?: SchoolId;
  sentence: string;
  sb_words: string;
  sb_sentence?: string | null;
  traditional_view?: string | null;
  model_name: string;
  generated_at: string;
}

const sentencesStore = new Map<number, SentenceRecord>();
const elementsStore = new Map<number, StoredElement[]>();
let generatedHistory: GeneratedBracketEntry[] = [];
let nextSentenceId = 1;

export function normalizeSchool(raw: unknown): SchoolId {
  if (raw === "nyaya") return "nyaya";
  if (raw === "mimamsa") return "mimamsa";
  if (raw === "desika") return "desika";
  return "vyakarana";
}

function cloneElement(el: StoredElement): CyElement {
  const out: CyElement = { data: structuredClone(el.data) };
  if (el.position) {
    out.position = structuredClone(el.position);
  }
  return out;
}

function kindOf(data: CyElementData): "node" | "edge" {
  return data.source !== undefined && data.target !== undefined ? "edge" : "node";
}

export function initDb(): void {
  if (sentencesStore.size > 0) return;
  const seedPath = path.join(process.cwd(), "seed_data.json");
  if (fs.existsSync(seedPath)) {
    try {
      const raw = fs.readFileSync(seedPath, "utf-8");
      const seed = JSON.parse(raw) as SeedData;
      for (const s of seed.sentences) {
        const school = normalizeSchool(s.school);
        sentencesStore.set(s.id, { ...s, school });
        if (!elementsStore.has(s.id)) {
          elementsStore.set(s.id, []);
        }
        if (s.id >= nextSentenceId) {
          nextSentenceId = s.id + 1;
        }
      }
      for (const el of seed.elements) {
        const list = elementsStore.get(el.sentence_id);
        if (list) {
          list.push({
            id: el.id,
            sentence_id: el.sentence_id,
            kind: el.kind,
            data: structuredClone(el.data),
            position: el.position ? structuredClone(el.position) : null,
          });
        }
      }
    } catch (err) {
      console.warn("[db] Failed to load seed_data.json:", err);
    }
  }
  const bracketPath = path.join(process.cwd(), "saved_bracket_data.json");
  if (fs.existsSync(bracketPath)) {
    try {
      const existing = JSON.parse(fs.readFileSync(bracketPath, "utf-8")) as {
        generated_history?: GeneratedBracketEntry[];
      };
      if (Array.isArray(existing.generated_history)) {
        generatedHistory = existing.generated_history;
      }
    } catch {
      // ignore malformed bracket file
    }
  } else {
    persistDbToDisk();
  }
}

export function hasSentencesForSchool(school: SchoolId): boolean {
  for (const s of sentencesStore.values()) {
    if (s.school === school) return true;
  }
  return false;
}

function persistDbToDisk(): void {
  try {
    const sentences = Array.from(sentencesStore.values()).sort((a, b) => a.id - b.id);
    const elements: StoredElement[] = [];
    for (const s of sentences) {
      const list = elementsStore.get(s.id) ?? [];
      for (const el of list) {
        elements.push(el);
      }
    }
    const seedPath = path.join(process.cwd(), "seed_data.json");
    const tmpSeedPath = path.join(process.cwd(), "seed_data.json.tmp");
    fs.writeFileSync(tmpSeedPath, JSON.stringify({ sentences, elements }, null, 2), "utf-8");
    fs.renameSync(tmpSeedPath, seedPath);

    const bracketPath = path.join(process.cwd(), "saved_bracket_data.json");
    const tmpBracketPath = path.join(process.cwd(), "saved_bracket_data.json.tmp");
    const bracketExport = {
      updated_at: new Date().toISOString(),
      sentences: sentences.map((s) => ({
        id: s.id,
        school: s.school,
        sentence: s.text,
        verified: Boolean(s.verified),
        sb_words: s.raw_sb_words,
        sb_sentence: s.sb_sentence ?? null,
        traditional_view: s.traditional_view ?? null,
        model_raw_sb_words: s.model_raw_sb_words,
        model_name: s.model_name,
        created_at: s.created_at,
      })),
      generated_history: generatedHistory,
    };
    fs.writeFileSync(tmpBracketPath, JSON.stringify(bracketExport, null, 2), "utf-8");
    fs.renameSync(tmpBracketPath, bracketPath);
  } catch (err) {
    console.warn("[db] Failed to persist data to disk:", err);
  }
}

export function recordGeneratedBracketData(entry: {
  school?: SchoolId;
  sentence: string;
  sb_words: string;
  sb_sentence?: string;
  traditional_view?: string;
  model_name: string;
}): void {
  generatedHistory.unshift({
    school: entry.school ?? "vyakarana",
    sentence: entry.sentence,
    sb_words: entry.sb_words,
    sb_sentence: entry.sb_sentence ?? null,
    traditional_view: entry.traditional_view ?? null,
    model_name: entry.model_name,
    generated_at: new Date().toISOString(),
  });
  if (generatedHistory.length > 100) {
    generatedHistory = generatedHistory.slice(0, 100);
  }
  persistDbToDisk();
}

export function createSentence(
  text: string,
  rawSbWords: string,
  modelRawSbWords: string | null = null,
  modelName: string | null = null,
  sbSentence: string | null = null,
  traditionalView: string | null = null,
  school: SchoolId = "vyakarana"
): number {
  const id = nextSentenceId++;
  const now = new Date().toISOString().replace("T", " ").slice(0, 19);
  sentencesStore.set(id, {
    id,
    school,
    text,
    raw_sb_words: rawSbWords,
    sb_sentence: sbSentence,
    traditional_view: traditionalView,
    model_raw_sb_words: modelRawSbWords,
    model_name: modelRawSbWords ? modelName : null,
    model_generated_at: modelRawSbWords ? now : null,
    verified: 0,
    created_at: now,
  });
  elementsStore.set(id, []);
  persistDbToDisk();
  return id;
}

export function listSentences(school?: SchoolId) {
  return Array.from(sentencesStore.values())
    .filter((s) => !school || s.school === school)
    .sort((a, b) => b.id - a.id)
    .map((s) => ({
      id: s.id,
      school: s.school,
      text: s.text,
      verified: s.verified,
      created_at: s.created_at,
      has_model_output: s.model_raw_sb_words !== null ? 1 : 0,
    }));
}

export function getSentence(sentenceId: number): SentenceRecord | null {
  const s = sentencesStore.get(sentenceId);
  return s ? { ...s } : null;
}

export function deleteSentence(sentenceId: number): void {
  sentencesStore.delete(sentenceId);
  elementsStore.delete(sentenceId);
  persistDbToDisk();
}

export function setVerified(sentenceId: number, verified: boolean): void {
  const s = sentencesStore.get(sentenceId);
  if (s) {
    s.verified = verified ? 1 : 0;
    persistDbToDisk();
  }
}

export function updateRawSbWords(sentenceId: number, rawSbWords: string): void {
  const s = sentencesStore.get(sentenceId);
  if (s) {
    s.raw_sb_words = rawSbWords;
    persistDbToDisk();
  }
}

export function updateTraditionalView(sentenceId: number, traditionalView: string | null): void {
  const s = sentencesStore.get(sentenceId);
  if (s) {
    s.traditional_view = traditionalView;
    persistDbToDisk();
  }
}

export function bulkInsertElements(sentenceId: number, elements: CyElement[]): void {
  let list = elementsStore.get(sentenceId);
  if (!list) {
    list = [];
    elementsStore.set(sentenceId, list);
  }
  for (const el of elements) {
    const d = structuredClone(el.data);
    const stored: StoredElement = {
      id: d.id,
      sentence_id: sentenceId,
      kind: kindOf(d),
      data: d,
      position: el.position ? structuredClone(el.position) : null,
    };
    const existingIdx = list.findIndex((item) => item.id === d.id);
    if (existingIdx >= 0) {
      list[existingIdx] = stored;
    } else {
      list.push(stored);
    }
  }
  persistDbToDisk();
}

export function upsertElement(sentenceId: number, element: CyElement): void {
  bulkInsertElements(sentenceId, [element]);
}

export function replaceElements(sentenceId: number, elements: CyElement[]): void {
  elementsStore.set(sentenceId, []);
  bulkInsertElements(sentenceId, elements);
}

export function getElements(sentenceId: number): CyElement[] {
  const list = elementsStore.get(sentenceId) ?? [];
  return list.map(cloneElement);
}

export function tokenSegmentConflict(
  sentenceId: number,
  source: string,
  target: string,
  excludeEdgeId?: string
): string | null {
  const elements = getElements(sentenceId);
  const nodes = new Map<string, CyElementData>();
  for (const el of elements) {
    if (el.data.source === undefined) {
      nodes.set(el.data.id, el.data);
    }
  }
  const srcNode = nodes.get(source);
  const tgtNode = nodes.get(target);
  if (!srcNode || !tgtNode) return null;

  let tokenId: string;
  if (srcNode.tier === "pada" && tgtNode.tier !== "pada") {
    tokenId = target;
  } else if (tgtNode.tier === "pada" && srcNode.tier !== "pada") {
    tokenId = source;
  } else {
    return null;
  }

  for (const el of elements) {
    const d = el.data;
    if (d.source === undefined || d.relation !== "segment") continue;
    if (excludeEdgeId && d.id === excludeEdgeId) continue;
    if (tokenId === d.source || tokenId === d.target) {
      return tokenId;
    }
  }
  return null;
}

export function patchElementData(
  sentenceId: number,
  elementId: string,
  patch: Partial<CyElementData>
): boolean {
  const list = elementsStore.get(sentenceId);
  if (!list) return false;
  const item = list.find((el) => el.id === elementId);
  if (!item) return false;
  item.data = { ...item.data, ...patch };
  item.kind = kindOf(item.data);
  persistDbToDisk();
  return true;
}

export function patchElementPosition(
  sentenceId: number,
  elementId: string,
  position: CyPosition
): void {
  const list = elementsStore.get(sentenceId);
  if (!list) return;
  const item = list.find((el) => el.id === elementId);
  if (item) {
    item.position = { x: position.x, y: position.y };
    persistDbToDisk();
  }
}

export function deleteElementCascade(sentenceId: number, elementId: string): string[] {
  const list = elementsStore.get(sentenceId);
  if (!list) return [];
  const targetRow = list.find((r) => r.id === elementId);
  if (!targetRow) return [];

  const removedIds = new Set<string>([elementId]);
  if (targetRow.kind === "node") {
    for (const r of list) {
      if (r.kind !== "edge") continue;
      if (r.data.source === elementId || r.data.target === elementId) {
        removedIds.add(r.id);
      }
    }
  }

  elementsStore.set(
    sentenceId,
    list.filter((r) => !removedIds.has(r.id))
  );
  persistDbToDisk();
  return Array.from(removedIds);
}

export function exportAllSentences(school?: SchoolId) {
  return Array.from(sentencesStore.values())
    .filter((s) => !school || s.school === school)
    .sort((a, b) => a.id - b.id)
    .map((s) => ({
      id: s.id,
      school: s.school,
      sentence: s.text,
      verified: Boolean(s.verified),
      sb_words: s.raw_sb_words,
      sb_sentence: s.sb_sentence ?? null,
      traditional_view: s.traditional_view ?? null,
      model_raw_sb_words: s.model_raw_sb_words,
      model_name: s.model_name,
      created_at: s.created_at,
      elements: getElements(s.id),
    }));
}

export function listCorrectionPairs(verifiedOnly = true, school?: SchoolId) {
  return Array.from(sentencesStore.values())
    .filter(
      (s) =>
        (!school || s.school === school) &&
        s.model_raw_sb_words !== null &&
        (!verifiedOnly || s.verified === 1)
    )
    .sort((a, b) => a.id - b.id)
    .map((s) => ({
      id: s.id,
      school: s.school,
      text: s.text,
      model_raw_sb_words: s.model_raw_sb_words,
      raw_sb_words: s.raw_sb_words,
      model_name: s.model_name,
      model_generated_at: s.model_generated_at,
      verified: s.verified,
      created_at: s.created_at,
    }));
}
