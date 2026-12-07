import path from "node:path";
import express from "express";
import * as db from "./src/db.js";
import {
  buildCytoscapeElements,
  graphToSbWords,
  normalizeDisplayElements,
} from "./src/graph.js";
import { chatWithWorkbenchAssistant, generateSbWords, type ChatTurn, type WorkbenchContext } from "./src/gemini.js";

const app = express();
app.use(express.json({ limit: "2mb" }));
app.use(express.static(path.join(process.cwd(), "public")));

db.initDb();

function seedNyayaDefaultsIfEmpty(): void {
  if (db.hasSentencesForSchool("nyaya")) return;
  const starterSamples = [
    {
      sentence: "रामः वनम् गच्छति।",
      sb_words:
        "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-गम्_प्रनि-गमन_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कृति_वि)",
      sb_sentence:
        "((वर्तमानत्व_प्रनि-(((प्रकृ-वन_प्रनि-कर्मत्व_वि)_प्रनि-गमन_वि)_प्रनि-कृति_वि)_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_वि)_वि)",
      traditional_view:
        "वननिष्ठकर्मतानिरूपक-गमनानुकूल-वर्तमानकालीन-कृतिमान् एकत्वविशिष्टः रामः",
      verified: true,
    },
    {
      sentence: "देवदत्तेन ग्रामः गम्यते।",
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-टा_प्रनि-कृति_वि)\n(प्रकृ-ग्राम_प्रनि-त्यर्थ-ग्राम_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-गम्_प्रनि-गमन_वि)(प्रकृ-ते_प्रनि-फल_वि)(प्रकृ-ते_प्रनि-वर्तमानत्व_वि)",
      sb_sentence:
        "(((वर्तमानत्व_प्रनि-((प्रकृ-देवदत्त_प्रनि-कृति_वि)_प्रनि-गमन_वि)_वि)_प्रनि-फल_वि)_प्रनि-((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-ग्राम_प्रनि-त्यर्थ-ग्राम_वि)_वि)_वि)",
      traditional_view:
        "देवदत्तवृत्तिकृतिजन्य-वर्तमानकालीन-गमनजन्य-फलशाली एकत्वविशिष्टः ग्रामः",
      verified: false,
    },
  ];
  for (const sample of starterSamples) {
    const elements = buildCytoscapeElements(
      sample.sb_words,
      sample.sentence,
      sample.sb_sentence,
      sample.traditional_view,
      "nyaya"
    );
    if (elements.length === 0) continue;
    const sid = db.createSentence(
      sample.sentence,
      sample.sb_words,
      null,
      null,
      sample.sb_sentence,
      sample.traditional_view,
      "nyaya"
    );
    db.bulkInsertElements(sid, elements);
    if (sample.verified) {
      db.setVerified(sid, true);
    }
  }
}

seedNyayaDefaultsIfEmpty();

function seedMimamsaDefaultsIfEmpty(): void {
  if (db.hasSentencesForSchool("mimamsa")) return;
  const starterSamples = [
    {
      sentence: "देवदत्तः तण्डुलं पचति।",
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-भावना_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_वि)_प्रनि-(((प्रकृ-तण्डुल_प्रनि-कर्मत्व_वि)_प्रनि-पाक_वि)_प्रनि-भावना_वि)_वि)_वि)",
      traditional_view:
        "देवदत्तसमवेता तण्डुलकर्मक-पाकानुकूला वर्तमानकालिनी भावना",
      verified: true,
    },
    {
      sentence: "स्वर्गकामः यजेत।",
      sb_words:
        "(प्रकृ-स्वर्गकाम_प्रनि-त्यर्थ-स्वर्गकाम_वि)(प्रकृ-सु_प्रनि-साध्यत्व_वि)\n(प्रकृ-यज्_प्रनि-याग_वि)(प्रकृ-लिङ्_प्रनि-शाब्दीभावना_वि)(प्रकृ-लिङ्_प्रनि-आर्थीभावना_वि)",
      sb_sentence:
        "(शाब्दीभावना_प्रनि-((प्रकृ-स्वर्गकाम_प्रनि-साध्यत्व_वि)_प्रनि-((प्रकृ-यज्_प्रनि-याग_वि)_प्रनि-आर्थीभावना_वि)_वि)_वि)",
      traditional_view:
        "प्रवर्तनाविषयीभूता यागकरणा स्वर्गसाध्यिका आर्थीभावना",
      verified: false,
    },
  ];
  for (const sample of starterSamples) {
    const elements = buildCytoscapeElements(
      sample.sb_words,
      sample.sentence,
      sample.sb_sentence,
      sample.traditional_view,
      "mimamsa"
    );
    if (elements.length === 0) continue;
    const sid = db.createSentence(
      sample.sentence,
      sample.sb_words,
      null,
      null,
      sample.sb_sentence,
      sample.traditional_view,
      "mimamsa"
    );
    db.bulkInsertElements(sid, elements);
    if (sample.verified) {
      db.setVerified(sid, true);
    }
  }
}

seedMimamsaDefaultsIfEmpty();

function seedDesikaDefaultsIfEmpty(): void {
  if (db.hasSentencesForSchool("desika")) return;
  const starterSamples = [
    {
      sentence: "देवदत्तः तण्डुलं पचति।",
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)\n(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)(प्रकृ-अम्_प्रनि-कर्मत्व_वि)\n(प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ति_प्रनि-वर्तमानत्व_वि)(प्रकृ-ति_प्रनि-कर्तृ_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)_वि)_प्रनि-(((प्रकृ-तण्डुल_प्रनि-कर्मत्व_वि)_प्रनि-पाक_वि)_प्रनि-(प्रकृ-ति_प्रनि-कर्तृ_वि)_वि)_वि)_वि)",
      traditional_view:
        "देवदत्ताभिन्नः तण्डुलकर्मकपाककर्ता",
      verified: true,
    },
    {
      sentence: "देवदत्तेन पच्यते तण्डुलः।",
      sb_words:
        "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-टा_प्रनि-कर्तृत्व_वि)\n(प्रकृ-पच्_प्रनि-पाक_वि)(प्रकृ-ते_प्रनि-वर्तमानत्व_वि)(प्रकृ-ते_प्रनि-कर्म_वि)\n(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)(प्रकृ-सु_प्रनि-एकत्व_वि)",
      sb_sentence:
        "(वर्तमानत्व_प्रनि-(((प्रकृ-सु_प्रनि-एकत्व_वि)_प्रनि-(प्रकृ-तण्डुल_प्रनि-त्यर्थ-तण्डुल_वि)_वि)_प्रनि-(((प्रकृ-देवदत्त_प्रनि-कर्तृत्व_वि)_प्रनि-पाक_वि)_प्रनि-(प्रकृ-ते_प्रनि-कर्म_वि)_वि)_वि)_वि)",
      traditional_view:
        "तण्डुलाभिन्नं देवदत्तकर्तृकपाककर्म",
      verified: false,
    },
  ];
  for (const sample of starterSamples) {
    const elements = buildCytoscapeElements(
      sample.sb_words,
      sample.sentence,
      sample.sb_sentence,
      sample.traditional_view,
      "desika"
    );
    if (elements.length === 0) continue;
    const sid = db.createSentence(
      sample.sentence,
      sample.sb_words,
      null,
      null,
      sample.sb_sentence,
      sample.traditional_view,
      "desika"
    );
    db.bulkInsertElements(sid, elements);
    if (sample.verified) {
      db.setVerified(sid, true);
    }
  }
}

seedDesikaDefaultsIfEmpty();

function resyncSbWords(sentenceId: number): string {
  const s = db.getSentence(sentenceId);
  const school: db.SchoolId = s?.school ?? "vyakarana";
  const elements = db.getElements(sentenceId);
  const newSbWords = graphToSbWords(elements, school);
  db.updateRawSbWords(sentenceId, newSbWords);
  return newSbWords;
}

app.get(["/", "/vyakarana", "/nyaya", "/mimamsa", "/desika"], (_req, res) => {
  res.sendFile(path.join(process.cwd(), "public", "index.html"));
});

app.post("/api/generate_sb_words", async (req, res) => {
  try {
    const sentence = typeof req.body?.sentence === "string" ? req.body.sentence : "";
    const school = db.normalizeSchool(req.body?.school);
    const result = await generateSbWords(sentence, school);
    db.recordGeneratedBracketData({
      school,
      sentence: sentence.trim(),
      sb_words: result.sb_words,
      sb_sentence: result.sb_sentence,
      traditional_view: result.traditional_view,
      model_name: result.model_name,
    });
    res.json({ ...result, school });
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    const status = message.includes("GEMINI_API_KEY is not configured") ? 503 : 400;
    res.status(status).json({ error: message });
  }
});

app.post("/api/chat", async (req, res) => {
  try {
    const message = typeof req.body?.message === "string" ? req.body.message : "";
    const history = Array.isArray(req.body?.history) ? (req.body.history as ChatTurn[]) : [];
    const context =
      req.body?.context && typeof req.body.context === "object"
        ? (req.body.context as WorkbenchContext)
        : undefined;
    const result = await chatWithWorkbenchAssistant(message, history, context);
    res.json(result);
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    const status = message.includes("GEMINI_API_KEY is not configured") ? 503 : 400;
    res.status(status).json({ error: message });
  }
});

app.get("/api/sentences", (req, res) => {
  const school = req.query.school ? db.normalizeSchool(req.query.school) : undefined;
  res.json(db.listSentences(school));
});

app.post("/api/sentences", (req, res) => {
  try {
    const body = req.body ?? {};
    const school = db.normalizeSchool(body.school);
    const sbWords = typeof body.sb_words === "string" ? body.sb_words : "";
    const sentenceText = typeof body.sentence === "string" ? body.sentence : "";
    const sbSentence = typeof body.sb_sentence === "string" ? body.sb_sentence : "";
    const explicitTraditionalView =
      typeof body.traditional_view === "string" ? body.traditional_view.trim() : "";
    const elements = buildCytoscapeElements(
      sbWords,
      sentenceText,
      sbSentence,
      explicitTraditionalView,
      school
    );
    if (elements.length === 0) {
      res.status(400).json({ error: "Could not parse any words out of sb_words — check the format." });
      return;
    }
    const vakyarthaNode = elements.find((el) => el.data.source === undefined && el.data.tier === "vakyartha");
    const resolvedTraditionalView =
      explicitTraditionalView ||
      (vakyarthaNode?.data.label && vakyarthaNode.data.label !== "वाक्यार्थ"
        ? vakyarthaNode.data.label
        : "") ||
      null;
    const modelRawSbWords = body.model_raw_sb_words || null;
    const modelName = body.model_name || null;
    const sid = db.createSentence(
      sentenceText,
      sbWords,
      modelRawSbWords,
      modelName,
      sbSentence || null,
      resolvedTraditionalView,
      school
    );
    db.bulkInsertElements(sid, elements);
    res.json({
      id: sid,
      school,
      elements,
      sb_sentence: sbSentence || null,
      traditional_view: resolvedTraditionalView,
    });
  } catch (err) {
    console.error("Error in POST /api/sentences:", err);
    res.status(400).json({ error: err instanceof Error ? err.message : String(err) });
  }
});

app.delete("/api/sentences/:sentenceId", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  db.deleteSentence(sentenceId);
  res.json({ ok: true });
});

app.get("/api/sentences/:sentenceId/elements", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  const s = db.getSentence(sentenceId);
  if (!s) {
    res.status(404).json({ error: "Sentence not found" });
    return;
  }
  const { elements, traditionalView } = normalizeDisplayElements(
    db.getElements(sentenceId),
    s.sb_sentence ?? "",
    s.traditional_view ?? "",
    s.school
  );
  res.json({
    school: s.school,
    sentence: s.text,
    verified: Boolean(s.verified),
    elements,
    raw_sb_words: s.raw_sb_words,
    sb_sentence: s.sb_sentence ?? null,
    traditional_view: traditionalView || null,
    model_raw_sb_words: s.model_raw_sb_words,
  });
});

app.post("/api/sentences/:sentenceId/sync_sb_words", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  if (!db.getSentence(sentenceId)) {
    res.status(404).json({ error: "Sentence not found" });
    return;
  }
  res.json({ ok: true, raw_sb_words: resyncSbWords(sentenceId) });
});

app.post("/api/sentences/:sentenceId/verify", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  if (!db.getSentence(sentenceId)) {
    res.status(404).json({ error: "Sentence not found" });
    return;
  }
  const verified = req.body?.verified !== undefined ? Boolean(req.body.verified) : true;
  db.setVerified(sentenceId, verified);
  const updatedSbWords = resyncSbWords(sentenceId);
  res.json({ ok: true, verified, raw_sb_words: updatedSbWords });
});

app.get("/api/sentences/:sentenceId/export", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  const s = db.getSentence(sentenceId);
  if (!s) {
    res.status(404).json({ error: "Sentence not found" });
    return;
  }
  const { elements, traditionalView } = normalizeDisplayElements(
    db.getElements(sentenceId),
    s.sb_sentence ?? "",
    s.traditional_view ?? "",
    s.school
  );
  const payload = {
    id: s.id,
    school: s.school,
    sentence: s.text,
    verified: Boolean(s.verified),
    sb_words: s.raw_sb_words,
    raw_sb_words: s.raw_sb_words,
    sb_sentence: s.sb_sentence ?? null,
    traditional_view: traditionalView || null,
    model_raw_sb_words: s.model_raw_sb_words,
    model_name: s.model_name,
    elements,
  };
  if (req.query.download === "1") {
    res.setHeader(
      "Content-Disposition",
      `attachment; filename="sentence_${sentenceId}_${s.school}_shabdabodha.json"`
    );
  }
  res.json(payload);
});

app.get("/api/export/all", (req, res) => {
  const school = req.query.school ? db.normalizeSchool(req.query.school) : undefined;
  const payload = {
    exported_at: new Date().toISOString(),
    school: school ?? "all",
    sentences: db.exportAllSentences(school),
  };
  if (req.query.download === "1") {
    res.setHeader(
      "Content-Disposition",
      'attachment; filename="shabdabodha_bracket_dataset.json"'
    );
  }
  res.json(payload);
});

app.get("/api/export/corrections", (req, res) => {
  const verifiedOnly = req.query.include_unverified !== "1";
  const school = req.query.school ? db.normalizeSchool(req.query.school) : undefined;
  res.json(db.listCorrectionPairs(verifiedOnly, school));
});

app.put("/api/sentences/:sentenceId/elements", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  if (!db.getSentence(sentenceId)) {
    res.status(404).json({ error: "Sentence not found" });
    return;
  }
  try {
    const elements = req.body?.elements as db.CyElement[] | undefined;
    if (!Array.isArray(elements)) {
      res.status(400).json({ error: "elements array is required" });
      return;
    }
    db.replaceElements(sentenceId, elements);
    const vNode = elements.find((el) => el.data.source === undefined && el.data.tier === "vakyartha");
    if (vNode && typeof vNode.data.label === "string" && vNode.data.label.trim()) {
      db.updateTraditionalView(sentenceId, vNode.data.label.trim());
    }
    const rawSbWords = resyncSbWords(sentenceId);
    res.json({ ok: true, elements: db.getElements(sentenceId), raw_sb_words: rawSbWords });
  } catch (err) {
    console.error("Error in PUT /api/sentences/:id/elements:", err);
    res.status(400).json({ error: err instanceof Error ? err.message : String(err) });
  }
});

app.post("/api/sentences/:sentenceId/elements", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  try {
    const element = req.body?.element as db.CyElement | undefined;
    if (!element || !element.data || !element.data.id) {
      res.status(400).json({ error: "element.data.id is required" });
      return;
    }
    if (element.data.source !== undefined) {
      const existingElements = db.getElements(sentenceId);
      for (const endpoint of ["source", "target"] as const) {
        const nid = element.data[endpoint];
        if (!existingElements.some((el) => el.data.source === undefined && el.data.id === nid)) {
          res.status(400).json({ error: `${endpoint} node '${nid}' does not exist in this sentence` });
          return;
        }
      }
      if (element.data.relation === "segment" && element.data.source && element.data.target) {
        const conflict = db.tokenSegmentConflict(
          sentenceId,
          element.data.source,
          element.data.target
        );
        if (conflict) {
          res.status(400).json({
            error: `Node '${conflict}' is already linked to a word via a segment edge — a token can only belong to one word.`,
          });
          return;
        }
      }
    }
    db.upsertElement(sentenceId, element);
    const rawSbWords = resyncSbWords(sentenceId);
    res.json({ ok: true, raw_sb_words: rawSbWords });
  } catch (err) {
    console.error("Error in POST /api/sentences/:id/elements:", err);
    res.status(400).json({ error: err instanceof Error ? err.message : String(err) });
  }
});

app.put("/api/sentences/:sentenceId/elements/:elementId", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  const { elementId } = req.params;
  try {
    const body = req.body ?? {};
    if (body.data) {
      const existing = db.getElements(sentenceId).find((el) => el.data.id === elementId);
      if (existing && existing.data.source !== undefined) {
        const merged = { ...existing.data, ...body.data };
        if (merged.relation === "segment" && merged.source && merged.target) {
          const conflict = db.tokenSegmentConflict(
            sentenceId,
            merged.source,
            merged.target,
            elementId
          );
          if (conflict) {
            res.status(400).json({
              error: `Node '${conflict}' is already linked to a word via a segment edge — a token can only belong to one word.`,
            });
            return;
          }
        }
      }
      db.patchElementData(sentenceId, elementId, body.data);
      const updated = db.getElements(sentenceId).find((el) => el.data.id === elementId);
      if (updated && updated.data.tier === "vakyartha" && typeof updated.data.label === "string") {
        db.updateTraditionalView(sentenceId, updated.data.label.trim() || null);
      }
    }
    if (body.position) {
      db.patchElementPosition(sentenceId, elementId, body.position);
    }
    const rawSbWords = resyncSbWords(sentenceId);
    res.json({ ok: true, raw_sb_words: rawSbWords });
  } catch (err) {
    console.error("Error in PUT /api/sentences/:id/elements/:eid:", err);
    res.status(400).json({ error: err instanceof Error ? err.message : String(err) });
  }
});

app.delete("/api/sentences/:sentenceId/elements/:elementId", (req, res) => {
  const sentenceId = Number(req.params.sentenceId);
  const { elementId } = req.params;
  try {
    const removed = db.deleteElementCascade(sentenceId, elementId);
    const rawSbWords = resyncSbWords(sentenceId);
    res.json({ ok: true, removed, raw_sb_words: rawSbWords });
  } catch (err) {
    console.error("Error in DELETE /api/sentences/:id/elements/:eid:", err);
    res.status(400).json({ error: err instanceof Error ? err.message : String(err) });
  }
});

const port = Number(process.env.PORT) || 3000;
app.listen(port, "0.0.0.0", () => {
  console.log(`Sanskrit Shabdabodha Workbench listening on http://0.0.0.0:${port}`);
});
