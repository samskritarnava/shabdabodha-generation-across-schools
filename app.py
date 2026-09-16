import re
import json
import traceback
from flask import Flask, render_template_string, request, jsonify

import database as db
import gemini_client

app = Flask(__name__)
db.init_db()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Sanskrit Shabdabodha Expert Curation Workbench</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.26.0/cytoscape.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.21/lodash.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/cytoscape-edgehandles@4.0.1/cytoscape-edgehandles.min.js"></script>
<script>
  // cytoscape-edgehandles' browser bundle self-registers on load (it calls
  // cytoscape('core', 'edgehandles', impl) internally) but only if it managed
  // to execute at all — it needs a global Lodash (`_`) to be present *before*
  // it loads, or it throws immediately and never registers. If for any reason
  // (missing/failed script, load-order change, CDN swap) it still isn't
  // registered by the time we get here, fail loudly instead of silently
  // hitting "cy.edgehandles is not a function" deep inside initCytoscape().
  if (typeof cytoscape === 'undefined') {
    console.error('cytoscape.js failed to load.');
  } else if (typeof cytoscape.prototype.edgehandles !== 'function' && typeof window.cytoscapeEdgehandles === 'function') {
    // Manual fallback registration for plain HTML/JS usage.
    cytoscape.use(window.cytoscapeEdgehandles);
  }
</script>

<style>
  :root {
    --bg:      #F4F6F9;
    --surface: #FFFFFF;
    --border:  #DCE2EE;
    --accent:  #1A56C6;
    --maroon:  #A0003B;
    --gray:    #7F8C8D;
    --text:    #1C2434;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', sans-serif; background: var(--bg); color: var(--text); height: 100vh; display: flex; flex-direction: column; }
  header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 14px 24px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
  header .title-area h1 { font-size: 18px; font-weight: 600; font-family: 'Noto Sans Devanagari', sans-serif; color: var(--accent); }
  header .title-area p { font-size: 12px; color: var(--gray); }
  header .actions { display: flex; gap: 8px; flex-wrap: wrap; }
  .workspace { flex: 1; display: grid; grid-template-columns: 330px 1fr 330px; overflow: hidden; }
  .panel { background: var(--surface); border-right: 1px solid var(--border); display: flex; flex-direction: column; overflow-y: auto; padding: 18px; }
  .panel-right { border-right: none; border-left: 1px solid var(--border); }
  .canvas-container { position: relative; background: #FAFAFA; height: 100%; width: 100%; }
  #cy { width: 100%; height: 100%; position: absolute; top: 0; left: 0; z-index: 1; }
  .tier-bg-label { position: absolute; left: 15px; font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; pointer-events: none; z-index: 0; color: rgba(0,0,0,0.35); }
  h2 { font-size: 12px; text-transform: uppercase; color: var(--gray); margin-bottom: 10px; letter-spacing: 0.04em; }
  h2.spaced { margin-top: 22px; }
  label { display: block; font-size: 12px; font-weight: 500; margin-bottom: 6px; }
  textarea, input, select { width: 100%; border: 1px solid var(--border); border-radius: 6px; padding: 8px 10px; font-size: 13px; margin-bottom: 12px; font-family: inherit; }
  textarea { height: 110px; resize: vertical; font-family: monospace; font-size: 11px; }
  .btn { background: var(--accent); color: white; border: none; padding: 9px 14px; border-radius: 6px; cursor: pointer; font-weight: 500; font-size: 13px; transition: background 0.15s; }
  .btn:hover { background: #1344A3; }
  .btn:disabled { opacity: .5; cursor: not-allowed; }
  .btn-block { width: 100%; margin-bottom: 10px; }
  .btn-danger { background: #C0392B; }
  .btn-danger:hover { background: #962D22; }
  .btn-sec { background: #E4E9F2; color: var(--text); }
  .btn-sec:hover { background: #D3D9E5; }
  .btn-green { background: #2E7D32; }
  .btn-green:hover { background: #235F27; }
  .btn.active { outline: 2px solid #ffffff88; box-shadow: 0 0 0 2px var(--accent); }
  .example-card { background: #F0F4FC; border: 1px solid #D2E0F9; border-radius: 6px; padding: 9px 10px; margin-bottom: 8px; cursor: pointer; font-size: 13px; font-family: 'Noto Sans Devanagari', sans-serif; color: var(--accent); }
  .example-card:hover { background: #E2ECFC; }
  .sentence-card { display: flex; justify-content: space-between; align-items: center; gap: 6px; background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 8px 10px; margin-bottom: 8px; font-size: 13px; cursor: pointer; }
  .sentence-card:hover { border-color: var(--accent); }
  .sentence-card.active { border-color: var(--accent); background: #EEF3FF; }
  .sentence-card .txt { font-family: 'Noto Sans Devanagari', sans-serif; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; }
  .sentence-card .badge { font-size: 11px; color: var(--gray); flex-shrink: 0; }
  .sentence-card .badge.verified { color: #2E7D32; }
  .sentence-card .del { color: #C62828; cursor: pointer; flex-shrink: 0; }
  .kv-row { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 8px; padding-bottom: 4px; border-bottom: 1px dashed var(--border); }
  .kv-row span:first-child { color: var(--gray); }
  .hint { font-size: 11px; color: var(--gray); background: #F0F4FF; border: 1px solid #D2E0F9; border-radius: 6px; padding: 8px 10px; margin-bottom: 12px; }
  .mode-badge { position: absolute; top: 15px; right: 15px; z-index: 10; background: rgba(0,0,0,0.8); color: white; padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; pointer-events: none; }
  #status_line { font-size: 12px; color: var(--gray); margin-top: 10px; min-height: 16px; }
  #status_line.error { color: #C62828; }
  #status_line.success { color: #2E7D32; }
  #radial_menu { display: none; position: fixed; width: 0; height: 0; z-index: 2000; }
  .radial-btn { position: absolute; width: 84px; height: 30px; margin-left: -42px; margin-top: -15px; border-radius: 15px; border: 1px solid var(--maroon); background: white; color: var(--maroon); font-size: 11px; font-family: 'Noto Sans Devanagari', sans-serif; cursor: pointer; box-shadow: 0 2px 10px rgba(0,0,0,.18); }
  .radial-btn:hover { background: var(--maroon); color: white; transform: scale(1.08); }
  .radial-center { position: absolute; width: 10px; height: 10px; margin-left: -5px; margin-top: -5px; border-radius: 50%; background: var(--maroon); }
</style>
</head>
<body>

<header>
  <div class="title-area">
    <h1>संस्कृत — Shabdabodha Expert Curation Workbench</h1>
    <p>Drag node → node to add a relation, drag an edge's arrow to re-target it, right-click an edge to relabel it instantly.</p>
  </div>
  <div class="actions">
    <button class="btn btn-sec" id="btn_draw" onclick="toggleConnectMode()">Draw Edge Mode</button>
    <button class="btn btn-sec" id="btn_relink" onclick="toggleRelinkMode()">Relink Edge Mode</button>
    <button class="btn btn-green" onclick="syncSbWords()">🔄 Sync sb_words from Graph</button>
    <button class="btn btn-sec" id="btn_verify" onclick="toggleVerified()">Mark Verified ✓</button>
    <button class="btn" onclick="exportDatasetItem()">Export Verified Data</button>
  </div>
</header>

<div class="workspace">
  <div class="panel">
    <h2>Add New Sentence</h2>
    <label>Sentence Label</label>
    <input type="text" id="sentence_input" placeholder="e.g. रामः वनम् गच्छति।"/>
    <button class="btn btn-sec btn-block" onclick="generateSbWords()">
      <span id="gen_spinner" style="display:none;">⏳</span> ✨ Generate sb_words from sentence
    </button>
    <label>sb_words Model Output</label>
    <textarea id="json_input" placeholder="(प्रकृ-...)(प्रनि-...)..."></textarea>
    <button class="btn btn-block" onclick="parseAndSave()">Parse &amp; Save to Database</button>

    <div id="model_output_wrap" style="display:none;">
      <label>Original Model Output <span style="color:var(--gray); font-weight:400;">(immutable reference — never overwritten by edits)</span></label>
      <textarea id="model_output_box" readonly style="background:#F0F0F0; color:var(--gray);"></textarea>
    </div>

    <div class="example-card" onclick="loadExample('rama')">रामः वनम् गच्छति। <span style="color:var(--gray)">(preset)</span></div>
    <div class="example-card" onclick="loadExample('krishna')">कृष्णः गोकुलात् आगच्छति। <span style="color:var(--gray)">(preset)</span></div>
    <div class="example-card" onclick="loadExample('devadatta')">देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते। <span style="color:var(--gray)">(preset)</span></div>

    <h2 class="spaced">Saved Sentences (Database)</h2>
    <div id="sentence_list"></div>
    <div id="status_line"></div>
  </div>

  <div class="canvas-container">
    <div class="mode-badge" id="mode_badge">Mode: View &amp; Move Nodes</div>
    <div class="tier-bg-label" style="top: 12%;">Step 1 — Pada Level (Words)</div>
    <div class="tier-bg-label" style="top: 45%;">Step 2 — Padārtha Level (Denoted Meanings)</div>
    <div class="tier-bg-label" style="top: 80%;">Step 3 — Vākya-ārtha Integration</div>
    <div id="cy"></div>
    <div id="radial_menu"></div>
  </div>

  <div class="panel panel-right">
    <h2>Add New Node</h2>
    <label>Node Text / Label</label>
    <input type="text" id="custom_node_label" placeholder="e.g. राम"/>
    <label>Grammatical Layer Tier</label>
    <select id="custom_node_tier">
      <option value="padartha">Step 2: Padārtha Layer Node</option>
      <option value="vakyartha">Step 3: Vākya-ārtha Layer Node</option>
    </select>
    <label>Grammatical Role</label>
    <select id="custom_node_role">
      <option value="(त्यर्थ)">त्यर्थ (Base Meaning)</option>
      <option value="(कर्तृ)">कर्तृ (Agent)</option>
      <option value="(कर्म)">कर्म (Object)</option>
      <option value="(करण)">करण (Instrument)</option>
      <option value="(सम्प्रदान)">सम्प्रदान (Recipient)</option>
      <option value="(अपादान)">अपादान (Ablative)</option>
      <option value="(अधिकरण)">अधिकरण (Locative)</option>
      <option value="(व्यापार)">व्यापार (Action/Activity)</option>
      <option value="(विशेषण)">विशेषण (Modifier)</option>
      <option value="(प्रथमपुरुष)">प्रथमपुरुष (3rd Person)</option>
      <option value="(वर्तमानकाल)">वर्तमानकाल (Present Tense)</option>
      <option value="(एकवचन)">एकवचन (Singular)</option>
    </select>
    <button class="btn btn-block btn-green" onclick="addCustomNode()">+ Create Node</button>

    <h2 class="spaced">Add New Edge</h2>
    <div class="hint">You can also drag from a node's edge-handle onto another node on the canvas ("Draw Edge Mode"). This form is the precise/no-mouse alternative.</div>
    <label>Source Node</label>
    <select id="new_edge_source"></select>
    <label>Target Node</label>
    <select id="new_edge_target"></select>
    <label>Relation Label</label>
    <select id="new_edge_relation"></select>
    <button class="btn btn-block btn-green" onclick="addCustomEdge()">+ Create Edge</button>

    <h2 class="spaced">Properties Inspector</h2>
    <div id="inspector_empty" style="color:var(--gray); font-size:13px; font-style:italic;">Click any node or edge to view/edit its grammatical metadata.</div>
    <div id="inspector_form" style="display:none;">
      <div class="kv-row"><span>Element Type</span><span id="ins_type">-</span></div>
      <div class="kv-row"><span>System ID</span><span id="ins_id">-</span></div>
      <div id="node_fields" style="display:none;">
        <label>Display Label</label>
        <input type="text" id="ins_label"/>
        <label>Grammatical Role</label>
        <select id="ins_role">
          <option value="(त्यर्थ)">त्यर्थ (Base Meaning)</option>
          <option value="(कर्तृ)">कर्तृ (Agent)</option>
          <option value="(कर्म)">कर्म (Object)</option>
          <option value="(करण)">करण (Instrument)</option>
          <option value="(सम्प्रदान)">सम्प्रदान (Recipient)</option>
          <option value="(अपादान)">अपादान (Ablative)</option>
          <option value="(अधिकरण)">अधिकरण (Locative)</option>
          <option value="(व्यापार)">व्यापार (Action/Activity)</option>
          <option value="(विशेषण)">विशेषण (Modifier)</option>
          <option value="(प्रथमपुरुष)">प्रथमपुरुष (3rd Person)</option>
          <option value="(वर्तमानकाल)">वर्तमानकाल (Present Tense)</option>
          <option value="(एकवचन)">एकवचन (Singular)</option>
        </select>
      </div>
      <div id="edge_fields" style="display:none;">
        <label>Relation Type Link</label>
        <input type="text" id="ins_rel"/>
      </div>
      <button class="btn btn-danger btn-block" style="margin-top:16px;" onclick="deleteSelectedElement()">Delete Element</button>
    </div>
  </div>
</div>

<script>
const EXAMPLES = {
  rama: { sentence: "रामः वनम् गच्छति।", sb_words: "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)" },
  krishna: { sentence: "कृष्णः गोकुलात् आगच्छति।", sb_words: "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)" },
  devadatta: { sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।", sb_words: "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)" }
};

const RELATION_PRESETS = [
  {rel: "प्रकारतानिरूपितविशेष्यता-", type: "maroon"}, {rel: "विशेषण-विशेष्य", type: "maroon"},
  {rel: "मुख्य-विशेष्य", type: "maroon"}, {rel: "कर्तृ", type: "maroon"},
  {rel: "कर्म", type: "maroon"}, {rel: "segment", type: "gray"}
];

let cy = null, eh = null, activeElement = null, drawMode = false, relinkMode = false,
    currentSentenceId = null, sentenceCache = [], relinkPendingEdgeId = null, radialTargetEdgeId = null,
    // Tracks the most recent /api/generate_sb_words result so parseAndSave()
    // can send the ORIGINAL model output to the server separately from
    // whatever's currently in the (possibly hand-edited) textarea. Reset to
    // null by loadExample() and after a successful save, so it never leaks
    // onto an unrelated sentence.
    lastGeneratedSbWords = null, lastGeneratedModelName = null;

document.addEventListener("DOMContentLoaded", () => {
  setupInspectorListeners();
  document.getElementById('new_edge_relation').innerHTML =
    RELATION_PRESETS.map(p => `<option value="${p.rel}">${p.rel}</option>`).join('');
  document.addEventListener('click', (e) => {
    const menu = document.getElementById('radial_menu');
    if (menu.style.display === 'block' && !menu.contains(e.target)) hideRadialMenu();
  });
  refreshSentenceList();
});

function setStatus(msg, cls) {
  const el = document.getElementById('status_line');
  el.className = cls || '';
  el.textContent = msg || '';
}
function loadExample(key) {
  document.getElementById('sentence_input').value = EXAMPLES[key].sentence;
  document.getElementById('json_input').value = EXAMPLES[key].sb_words;
  // Presets are hand-written fixtures, not model output — make sure a
  // stale lastGeneratedSbWords from an earlier Generate click doesn't get
  // attached to this sentence on save.
  lastGeneratedSbWords = null; lastGeneratedModelName = null;
  document.getElementById('model_output_wrap').style.display = 'none';
}

async function generateSbWords() {
  const sentence = document.getElementById('sentence_input').value.trim();
  if (!sentence) { setStatus('Type a Sanskrit sentence first.', 'error'); return; }

  const spinner = document.getElementById('gen_spinner');
  spinner.style.display = 'inline';
  setStatus('Calling the Gemini model…');
  try {
    const res = await fetch('/api/generate_sb_words', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({sentence})
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    document.getElementById('json_input').value = data.sb_words;
    // Captured verbatim, before the expert has a chance to touch the
    // textarea — this is what gets sent to the server as the fixed
    // "before correction" reference point if/when this sentence is saved.
    lastGeneratedSbWords = data.sb_words;
    lastGeneratedModelName = data.model_name || 'gemini';
    setStatus('Generated — review it below, then click "Parse & Save".', 'success');
  } catch (e) {
    setStatus('Error generating: ' + e.message, 'error');
  } finally {
    spinner.style.display = 'none';
  }
}

// ── Add node ─────────────────────────────────────────────────────────────
function addCustomNode() {
  if (!currentSentenceId) { setStatus('Load or save a sentence first.', 'error'); return; }
  const lbl = document.getElementById('custom_node_label').value.trim();
  const tier = document.getElementById('custom_node_tier').value;
  const role = document.getElementById('custom_node_role').value;
  if (!lbl) { setStatus('Enter a label for the new node.', 'error'); return; }

  const nid = "node_custom_" + Date.now();
  const yPos = tier === "padartha" ? 240 : 420;
  const xPos = 150 + Math.random() * 400;
  const newEl = { group: "nodes", data: { id: nid, label: lbl, tier: tier, role: role }, position: { x: xPos, y: yPos } };

  cy.add(newEl);
  persistNewElement(newEl);
  document.getElementById('custom_node_label').value = '';
  refreshEdgeFormSelectors();
  setStatus('Node "' + lbl + '" created.', 'success');
}

// ── Add edge (explicit form, alternative to drag-to-connect) ───────────────
function refreshEdgeFormSelectors() {
  const srcSel = document.getElementById('new_edge_source');
  const tgtSel = document.getElementById('new_edge_target');
  if (!cy) { srcSel.innerHTML = ''; tgtSel.innerHTML = ''; return; }
  const opts = cy.nodes().map(n => `<option value="${n.id()}">${n.data('label')} [${n.data('tier')}]</option>`).join('');
  srcSel.innerHTML = opts;
  tgtSel.innerHTML = opts;
}

function addCustomEdge() {
  if (!currentSentenceId || !cy) { setStatus('Load or save a sentence first.', 'error'); return; }
  const source = document.getElementById('new_edge_source').value;
  const target = document.getElementById('new_edge_target').value;
  const relation = document.getElementById('new_edge_relation').value;
  if (!source || !target) { setStatus('Pick both a source and a target node.', 'error'); return; }
  if (source === target) { setStatus('Source and target must be different nodes.', 'error'); return; }

  const preset = RELATION_PRESETS.find(p => p.rel === relation);
  const eid = "edge_manual_" + Date.now();
  const newEl = { group: "edges", data: { id: eid, source, target, type: (preset ? preset.type : "maroon"), relation } };
  cy.add(newEl);
  persistNewElement(newEl);
  setStatus('Edge created: ' + relation, 'success');
}

async function refreshSentenceList() {
  const res = await fetch('/api/sentences');
  sentenceCache = await res.json();
  const el = document.getElementById('sentence_list');
  if (!sentenceCache.length) { el.innerHTML = '<div style="font-size:12px;color:var(--gray)">Nothing saved yet.</div>'; return; }
  el.innerHTML = '';
  sentenceCache.forEach(s => {
    const div = document.createElement('div');
    div.className = 'sentence-card' + (s.id === currentSentenceId ? ' active' : '');
    div.innerHTML = `<span class="txt" onclick="loadSentence(${s.id})">${s.text}</span><span class="badge ${s.verified ? 'verified' : ''}">${s.verified ? '✓' : ''}</span><span class="del" onclick="deleteSentenceCard(${s.id}, event)">✕</span>`;
    el.appendChild(div);
  });
}

async function deleteSentenceCard(id, ev) {
  ev.stopPropagation();
  if (!confirm('Delete this sentence and all its graph data?')) return;
  await fetch(`/api/sentences/${id}`, { method: 'DELETE' });
  if (currentSentenceId === id) {
    currentSentenceId = null;
    if (cy) { cy.destroy(); cy = null; }
    refreshEdgeFormSelectors();
    document.getElementById('inspector_empty').style.display = 'block';
    document.getElementById('inspector_form').style.display = 'none';
  }
  refreshSentenceList();
}

async function parseAndSave() {
  const sentence = document.getElementById('sentence_input').value.trim();
  const sbWords = document.getElementById('json_input').value.trim();
  if (!sbWords) { setStatus('Paste sb_words model output first.', 'error'); return; }
  try {
    const res = await fetch('/api/sentences', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        sentence, sb_words: sbWords,
        // Whatever was last generated for THIS sentence (null if it was
        // typed/pasted by hand, or loaded from a preset) — captured before
        // any hand-editing, so it survives as a fixed reference point even
        // if sbWords above has already been corrected.
        model_raw_sb_words: lastGeneratedSbWords,
        model_name: lastGeneratedModelName,
      })
    });
    const payload = await res.json();
    if (payload.error) throw new Error(payload.error);
    currentSentenceId = payload.id;
    renderGraph(payload.elements);
    _showModelOutput(lastGeneratedSbWords);
    lastGeneratedSbWords = null; lastGeneratedModelName = null;
    refreshSentenceList();
    setStatus('Sentence parsed and saved.', 'success');
  } catch (e) { setStatus('Error: ' + e.message, 'error'); }
}

async function loadSentence(id) {
  try {
    const res = await fetch(`/api/sentences/${id}/elements`);
    const payload = await res.json();
    if (payload.error) throw new Error(payload.error);
    currentSentenceId = id;
    renderGraph(payload.elements);
    _syncSbWordsBox(payload.raw_sb_words);
    _showModelOutput(payload.model_raw_sb_words);
    refreshSentenceList();
    setStatus('Loaded sentence #' + id + '.', 'success');
  } catch (e) { setStatus('Error: ' + e.message, 'error'); }
}

function _showModelOutput(modelRawSbWords) {
  const wrap = document.getElementById('model_output_wrap');
  const box = document.getElementById('model_output_box');
  if (modelRawSbWords) {
    box.value = modelRawSbWords;
    wrap.style.display = 'block';
  } else {
    wrap.style.display = 'none';
  }
}

async function syncSbWords() {
  // Wires up the header's "Sync sb_words from Graph" button to the existing
  // /sync_sb_words endpoint. In practice every mutating action already
  // resyncs automatically, so this is mainly a manual "force refresh" for
  // whenever you want to be certain the textarea matches the graph exactly
  // (e.g. right before verifying) without changing the verified flag.
  if (!currentSentenceId) { setStatus('Load a sentence first.', 'error'); return; }
  try {
    const res = await fetch(`/api/sentences/${currentSentenceId}/sync_sb_words`, { method: 'POST' });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    _syncSbWordsBox(data.raw_sb_words);
    setStatus('sb_words synced from the current graph.', 'success');
  } catch (e) {
    setStatus('Error: ' + e.message, 'error');
  }
}

async function toggleVerified() {
  if (!currentSentenceId) { setStatus('Load a sentence first.', 'error'); return; }
  const s = sentenceCache.find(x => x.id === currentSentenceId);
  const next = !(s && s.verified);
  try {
    const res = await fetch(`/api/sentences/${currentSentenceId}/verify`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({verified: next}) });
    const data = await res.json();
    if (next && data.raw_sb_words) {
      document.getElementById('json_input').value = data.raw_sb_words;
      setStatus('Marked verified — sb_words regenerated from the current graph and saved to the database.', 'success');
    } else {
      setStatus(next ? 'Marked verified.' : 'Unmarked verified.', 'success');
    }
    refreshSentenceList();
  } catch (e) {
    setStatus('Error: ' + e.message, 'error');
  }
}

function _syncSbWordsBox(raw_sb_words) {
  if (typeof raw_sb_words === 'string') {
    document.getElementById('json_input').value = raw_sb_words;
  }
}

function persistNewElement(el) {
  if (!currentSentenceId) return;
  fetch(`/api/sentences/${currentSentenceId}/elements`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({element: el}) })
    .then(r => r.json()).then(d => _syncSbWordsBox(d.raw_sb_words)).catch(() => {});
}

function persistPatch(elementId, patch) {
  if (!currentSentenceId) return;
  fetch(`/api/sentences/${currentSentenceId}/elements/${elementId}`, { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(patch) })
    .then(r => r.json()).then(d => _syncSbWordsBox(d.raw_sb_words)).catch(() => {});
}

function setupInspectorListeners() {
  document.getElementById('ins_label').addEventListener('input', (e) => { if (activeElement) { activeElement.data('label', e.target.value); persistPatch(activeElement.id(), {data: {label: e.target.value}}); refreshEdgeFormSelectors(); } });
  document.getElementById('ins_role').addEventListener('change', (e) => { if (activeElement) { activeElement.data('role', e.target.value); persistPatch(activeElement.id(), {data: {role: e.target.value}}); } });
  document.getElementById('ins_rel').addEventListener('input', (e) => { if (activeElement) { activeElement.data('relation', e.target.value); persistPatch(activeElement.id(), {data: {relation: e.target.value}}); } });
}

function showInspector(elem) {
  document.getElementById('inspector_empty').style.display = 'none';
  document.getElementById('inspector_form').style.display = 'block';
  const isNode = elem.isNode();
  document.getElementById('ins_type').textContent = isNode ? "Node" : "Edge";
  document.getElementById('ins_id').textContent = elem.id();
  if (isNode) {
    document.getElementById('node_fields').style.display = 'block';
    document.getElementById('edge_fields').style.display = 'none';
    document.getElementById('ins_label').value = elem.data('label') || '';
    document.getElementById('ins_role').value = elem.data('role') || '(त्यर्थ)';
  } else {
    document.getElementById('node_fields').style.display = 'none';
    document.getElementById('edge_fields').style.display = 'block';
    document.getElementById('ins_rel').value = elem.data('relation') || '';
  }
}

async function deleteSelectedElement() {
  if (!activeElement || !currentSentenceId) return;
  const id = activeElement.id();
  try {
    const res = await fetch(`/api/sentences/${currentSentenceId}/elements/${id}`, { method: 'DELETE' });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    // Server tells us every id it actually removed (the node + any edges
    // that pointed to/from it); mirror exactly that on the canvas so the
    // view never drifts out of sync with the database.
    (data.removed || [id]).forEach(rid => { const e = cy.getElementById(rid); if (e && e.length) cy.remove(e); });
    activeElement = null;
    document.getElementById('inspector_empty').style.display = 'block';
    document.getElementById('inspector_form').style.display = 'none';
    refreshEdgeFormSelectors();
    _syncSbWordsBox(data.raw_sb_words);
    setStatus('Deleted.', 'success');
  } catch (e) { setStatus('Error: ' + e.message, 'error'); }
}

function exportDatasetItem() {
  if (!currentSentenceId) { setStatus('Load a sentence first.', 'error'); return; }
  window.location = `/api/sentences/${currentSentenceId}/export`;
}

function renderGraph(elements) {
  if (cy) cy.destroy();

  // Defensive: drop any edge whose source/target node isn't present, so a
  // stray row can never crash the whole canvas.
  const nodeIds = new Set(elements.filter(e => !e.data.source).map(e => e.data.id));
  const safeElements = elements.filter(e => !e.data.source || (nodeIds.has(e.data.source) && nodeIds.has(e.data.target)));

  cy = cytoscape({
    container: document.getElementById('cy'),
    elements: safeElements,
    style: [
      { selector: 'node', style: { 'label': 'data(label)', 'text-valign': 'center', 'text-halign': 'center', 'font-size': '12px', 'background-color': '#D5E8D4', 'border-width': 1.5, 'border-color': '#82B366', 'width': 90, 'height': 40, 'shape': 'round-rectangle', 'font-family': 'Noto Sans Devanagari' }},
      { selector: 'node[tier="pada"]', style: { 'background-color': '#D6E4F0', 'border-color': '#5B9BD5', 'font-weight': 'bold' }},
      { selector: 'node[tier="vakyartha"]', style: { 'background-color': '#FFD7D7', 'border-color': '#C0504D', 'shape': 'ellipse' }},
      { selector: 'edge', style: { 'width': 2, 'line-color': '#7F8C8D', 'target-arrow-color': '#7F8C8D', 'target-arrow-shape': 'triangle', 'curve-style': 'bezier', 'control-point-step-size': 40 }},
      { selector: 'edge[type="maroon"]', style: { 'line-color': '#A0003B', 'target-arrow-color': '#A0003B', 'label': 'data(relation)', 'font-size': '9px', 'text-background-opacity': 1, 'text-background-color': '#ffffff', 'font-family': 'Noto Sans Devanagari' }}
    ],
    layout: { name: 'preset' }
  });

  cy.on('tap', (evt) => {
    if (evt.target === cy) return;
    if (relinkMode && relinkPendingEdgeId && evt.target.isNode()) {
      persistPatch(relinkPendingEdgeId, { data: { target: evt.target.id() } });
      relinkPendingEdgeId = null;
      loadSentence(currentSentenceId);
      return;
    }
    if (relinkMode && evt.target.isEdge()) { relinkPendingEdgeId = evt.target.id(); setStatus("Now click the new target node."); return; }
    activeElement = evt.target;
    showInspector(activeElement);
  });

  cy.on('dragfree', 'node', (evt) => { persistPatch(evt.target.id(), {position: evt.target.position()}); });

  cy.on('cxttap', 'edge', (evt) => {
    radialTargetEdgeId = evt.target.id();
    if (evt.originalEvent) showRadialMenu(evt.originalEvent.clientX, evt.originalEvent.clientY);
  });

  eh = cy.edgehandles({
    canConnect: (src, tgt) => src.id() !== tgt.id() && src.data('tier') !== 'pada' && tgt.data('tier') !== 'pada',
    edgeParams: () => ({ data: { type: 'maroon', relation: 'प्रकारतानिरूपितविशेष्यता-' } })
  });
  eh.disable();

  cy.on('ehcomplete', (event, src, tgt, addedEdge) => {
    persistNewElement({ group: "edges", data: addedEdge.data() });
    refreshEdgeFormSelectors();
  });

  refreshEdgeFormSelectors();
}

function toggleConnectMode() {
  if (!cy || !eh) { setStatus('Load a sentence first.', 'error'); return; }
  drawMode = !drawMode; relinkMode = false; relinkPendingEdgeId = null;
  if (drawMode) eh.enable(); else eh.disable();
  updateBadges();
}
function toggleRelinkMode() {
  if (!cy) { setStatus('Load a sentence first.', 'error'); return; }
  relinkMode = !relinkMode; drawMode = false; relinkPendingEdgeId = null;
  if (eh) eh.disable();
  updateBadges();
}
function updateBadges() {
  const b = document.getElementById('mode_badge');
  b.textContent = drawMode ? "Mode: Draw Edge (drag node → node)" : relinkMode ? "Mode: Relink Edge (click edge, then node)" : "Mode: View & Move Nodes";
  document.getElementById('btn_draw').classList.toggle('active', drawMode);
  document.getElementById('btn_relink').classList.toggle('active', relinkMode);
}

function showRadialMenu(x, y) {
  const menu = document.getElementById('radial_menu');
  menu.innerHTML = '';
  RELATION_PRESETS.forEach((p, i) => {
    const btn = document.createElement('button');
    btn.className = 'radial-btn';
    btn.textContent = p.rel;
    btn.style.left = (80 * Math.cos(2 * Math.PI * i / RELATION_PRESETS.length)) + 'px';
    btn.style.top = (80 * Math.sin(2 * Math.PI * i / RELATION_PRESETS.length)) + 'px';
    btn.onclick = () => {
      persistPatch(radialTargetEdgeId, { data: { relation: p.rel, type: p.type } });
      hideRadialMenu();
      loadSentence(currentSentenceId);
    };
    menu.appendChild(btn);
  });
  menu.style.left = x + 'px'; menu.style.top = y + 'px'; menu.style.display = 'block';
}
function hideRadialMenu() { document.getElementById('radial_menu').style.display = 'none'; }
</script>
</body>
</html>
"""


# A token can carry zero or more "_सम्बन्ध-{relation}-{target_label}" segments
# to record a graph edge (drawn by an expert, e.g. a प्रकृति edge from a verb
# root to its suffix) that build_cytoscape_elements/graph_to_sb_words need to
# round-trip. AUTO_DERIVED_RELATIONS are the vakyartha-layer relation names
# that build_cytoscape_elements already recomputes from a node's own role on
# every parse — those are intentionally never written back via REL_PREFIX,
# to avoid duplicating them on the next save/load cycle.
REL_PREFIX = "सम्बन्ध-"
AUTO_DERIVED_RELATIONS = {"मुख्य-विशेष्य", "प्रकारतानिरूपितविशेष्यता-"}


def build_cytoscape_elements(sb_words_str):
    """Parses raw sb_words text into a flat list of Cytoscape.js elements
    (nodes + edges) across the three tiers: pada (word) -> padartha
    (denoted-meaning role) -> vakyartha (sentence meaning)."""
    sb_str = (sb_words_str or "").replace("\\n", "\n")
    entries = [w.strip() for w in sb_str.split("\n") if w.strip()]
    cy_elements = []
    Y_PADA, Y_PADARTHA, Y_VAKYARTHA = 60, 240, 420
    X_GAP = 160
    node_index = 0
    vyapara_node_id = None
    verb_suffixes, noun_karakas = [], []
    pending_relations = []  # (source_node_id, relation, target_label)

    for w_idx, entry in enumerate(entries):
        tokens = re.findall(r'\(([^)]+)\)', entry)
        if not tokens:
            continue
        word_label = next(
            (t.split("प्रनि-त्यर्थ-")[1].split("_")[0] for t in tokens if "प्रनि-त्यर्थ-" in t),
            f"word_{w_idx}"
        )
        pada_id = f"pada_{w_idx}"
        x_pos = 120 + (w_idx * X_GAP * 2)
        cy_elements.append({"data": {"id": pada_id, "label": word_label, "tier": "pada"},
                             "position": {"x": x_pos, "y": Y_PADA}})

        for s_idx, tok in enumerate(tokens):
            parts = tok.split("_")
            prakriti = next((x[6:] for x in parts if x.startswith("प्रकृ-")), "")
            role = "त्यर्थ" if "प्रनि-त्यर्थ-" in tok else next((x[6:] for x in parts if x.startswith("प्रनि-")), "त्यर्थ")
            rel_specs = [x[len(REL_PREFIX):] for x in parts if x.startswith(REL_PREFIX)]
            node_id = f"node_{node_index}"; node_index += 1
            display_label = tok.split("प्रनि-त्यर्थ-")[1].split("_")[0] if role == "त्यर्थ" else prakriti
            sub_x = x_pos - 80 + (s_idx * (160 / max(1, len(tokens) - 1)))

            node_data = {"id": node_id, "label": display_label, "role": f"({role})", "tier": "padartha"}
            if role == "त्यर्थ" and prakriti and prakriti != display_label:
                # The original token can carry a प्रकृ- root that differs from
                # the प्रनि-त्यर्थ- meaning word (e.g. after sandhi). Keep it
                # so graph_to_sb_words can round-trip it exactly instead of
                # collapsing both back to the display label.
                node_data["prakriti"] = prakriti
            cy_elements.append({"data": node_data,
                                 "position": {"x": sub_x, "y": Y_PADARTHA}})
            cy_elements.append({"data": {"id": f"edge_seg_{node_id}", "source": pada_id, "target": node_id,
                                          "type": "gray", "relation": "segment"}})

            for spec in rel_specs:
                if "-" in spec:
                    relation, target_label = spec.split("-", 1)
                    relation, target_label = relation.strip(), target_label.strip()
                    if relation and target_label:
                        pending_relations.append((node_id, relation, target_label))

            if "व्यापार" in role:
                vyapara_node_id = node_id
            elif role in {"कर्तृ", "कर्म", "अपादान", "अधिकरण", "विशेषण", "करण", "सम्प्रदान"}:
                noun_karakas.append((node_id, role))
            elif role in {"प्रथमपुरुष", "वर्तमानकाल", "एकवचन"}:
                verb_suffixes.append(node_id)

    v_root_id = "vakyartha_root"
    cy_elements.append({"data": {"id": v_root_id, "label": "वाक्यार्थ", "role": "(सम्पूर्ण अर्थ)", "tier": "vakyartha"},
                         "position": {"x": 320, "y": Y_VAKYARTHA}})

    if vyapara_node_id:
        cy_elements.append({"data": {"id": f"rel_v_{vyapara_node_id}", "source": vyapara_node_id, "target": v_root_id,
                                      "type": "maroon", "relation": "मुख्य-विशेष्य"}})
        for kid, _ in noun_karakas:
            cy_elements.append({"data": {"id": f"rel_k_{kid}", "source": kid, "target": vyapara_node_id,
                                          "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}})
        for sid in verb_suffixes:
            cy_elements.append({"data": {"id": f"rel_s_{sid}", "source": sid, "target": vyapara_node_id,
                                          "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}})

    if pending_relations:
        # Resolve each "_सम्बन्ध-{relation}-{target_label}" spec to an actual
        # node by label (first match wins if a label appears more than once
        # in the sentence — acceptable since sb_words labels are usually
        # unique per sentence).
        label_to_node_id = {}
        for el in cy_elements:
            d = el["data"]
            if "source" not in d and d.get("label") not in label_to_node_id:
                label_to_node_id[d.get("label")] = d["id"]
        rel_idx = 0
        for src_id, relation, target_label in pending_relations:
            tgt_id = label_to_node_id.get(target_label)
            if tgt_id and tgt_id != src_id:
                cy_elements.append({"data": {"id": f"rel_custom_{src_id}_{rel_idx}", "source": src_id, "target": tgt_id,
                                              "type": "maroon", "relation": relation}})
                rel_idx += 1

    return cy_elements


def graph_to_sb_words(elements):
    """The reverse of build_cytoscape_elements(): walks the current graph
    (as stored in the elements table, including every expert edit — role/
    label changes, new nodes, relinked or newly drawn edges) and rebuilds
    the raw sb_words text from it.

    A pada (word) node's tokens are whichever padartha nodes are attached to
    it via a "segment" relation edge — regardless of which end is listed as
    source vs. target, so it doesn't matter whether that edge was created by
    the original parser or drawn/relinked by hand afterward. Words are
    ordered left-to-right by their x position on the canvas; tokens within a
    word are ordered the same way.

    A node with no segment edge to any pada (e.g. a floating scratch node)
    is simply not part of any word and is left out — which is correct,
    since sb_words only describes word-level tokens.

    Any other edge drawn between two nodes (e.g. a प्रकृति edge from a verb
    root to its suffix) is encoded on its source token as one or more
    "_सम्बन्ध-{relation}-{target_label}" segments — see REL_PREFIX below —
    so it survives being saved and reloaded. The vakyartha-layer edges that
    build_cytoscape_elements derives automatically from a node's own role
    (मुख्य-विशेष्य, प्रकारतानिरूपितविशेष्यता-) are deliberately excluded here:
    they're recomputed fresh from role on every parse, so encoding them too
    would just duplicate them on the next round trip.
    """
    nodes, positions = {}, {}
    for el in elements:
        d = el["data"]
        if "source" not in d:
            nodes[d["id"]] = d
            if el.get("position"):
                positions[d["id"]] = el["position"]

    pada_to_tokens = {}
    node_relations = {}
    for el in elements:
        d = el["data"]
        if "source" not in d:
            continue
        src, tgt = d.get("source"), d.get("target")
        src_node, tgt_node = nodes.get(src), nodes.get(tgt)
        if not src_node or not tgt_node:
            continue
        relation = d.get("relation")
        if relation == "segment":
            if src_node.get("tier") == "pada" and tgt_node.get("tier") != "pada":
                pada_id, token_id = src, tgt
            elif tgt_node.get("tier") == "pada" and src_node.get("tier") != "pada":
                pada_id, token_id = tgt, src
            else:
                continue
            pada_to_tokens.setdefault(pada_id, []).append(token_id)
        elif relation and relation not in AUTO_DERIVED_RELATIONS:
            target_label = (tgt_node.get("label") or "").strip()
            if target_label:
                node_relations.setdefault(src, []).append((relation.strip(), target_label))

    ordered_pada_ids = sorted(
        pada_to_tokens.keys(),
        key=lambda pid: positions.get(pid, {}).get("x", 0)
    )

    lines = []
    for pada_id in ordered_pada_ids:
        token_ids = sorted(
            pada_to_tokens[pada_id],
            key=lambda tid: positions.get(tid, {}).get("x", 0)
        )
        line_tokens = []
        for tid in token_ids:
            tnode = nodes.get(tid)
            if not tnode:
                continue
            label = (tnode.get("label") or "").strip()
            role_raw = (tnode.get("role") or "").strip("() ")
            if not label or not role_raw:
                continue
            rel_suffix = "".join(f"_{REL_PREFIX}{r}-{t}" for r, t in node_relations.get(tid, []))
            if role_raw == "त्यर्थ":
                # Use the preserved प्रकृ- root if the original token had one
                # that differed from the त्यर्थ- meaning word (e.g. sandhi);
                # otherwise both parts are the same word, as usual.
                prakriti = (tnode.get("prakriti") or label).strip()
                line_tokens.append(f"(प्रकृ-{prakriti}_प्रनि-त्यर्थ-{label}{rel_suffix}_वि)")
            else:
                line_tokens.append(f"(प्रकृ-{label}_प्रनि-{role_raw}{rel_suffix}_वि)")
        if line_tokens:
            lines.append("".join(line_tokens))

    print(lines)
    return "\n".join(lines)


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/generate_sb_words", methods=["POST"])
def api_generate_sb_words():
    """Calls the Vertex AI Gemini model (see gemini_client.py) to turn a raw
    Sanskrit sentence into sb_words JSON. Does NOT save anything — the
    frontend fills the textarea with the result so an expert can review/
    correct it before "Parse & Save"."""
    try:
        body = request.get_json(force=True)
        sentence = body.get("sentence", "")
        result = gemini_client.generate_sb_words(sentence)
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


@app.route("/api/sentences", methods=["GET"])
def api_list_sentences():
    return jsonify(db.list_sentences())


@app.route("/api/sentences", methods=["POST"])
def api_create_sentence():
    try:
        body = request.get_json(force=True)
        sb_words = body.get("sb_words", "")
        elements = build_cytoscape_elements(sb_words)
        if not elements:
            return jsonify({"error": "Could not parse any words out of sb_words — check the format."}), 400
        # model_raw_sb_words is the Gemini output exactly as generated,
        # tracked client-side from the last successful /api/generate_sb_words
        # call and sent along here separately from `sb_words` (which is
        # whatever is currently in the textarea — possibly hand-edited
        # already). It's optional: a sentence typed in by hand rather than
        # generated simply won't have one, and that's a valid, expected state
        # (list_correction_pairs() only includes sentences that DO have it).
        model_raw_sb_words = body.get("model_raw_sb_words") or None
        model_name = body.get("model_name") or None
        sid = db.create_sentence(body.get("sentence", ""), sb_words, model_raw_sb_words, model_name)
        db.bulk_insert_elements(sid, elements)
        return jsonify({"id": sid, "elements": elements})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


@app.route("/api/sentences/<int:sentence_id>", methods=["DELETE"])
def api_delete_sentence(sentence_id):
    db.delete_sentence(sentence_id)
    return jsonify({"ok": True})


@app.route("/api/sentences/<int:sentence_id>/elements", methods=["GET"])
def api_get_elements(sentence_id):
    s = db.get_sentence(sentence_id)
    if s is None:
        return jsonify({"error": "Sentence not found"}), 404
    return jsonify({
        "elements": db.get_elements(sentence_id),
        "raw_sb_words": s["raw_sb_words"],
        "model_raw_sb_words": s["model_raw_sb_words"],
    })


@app.route("/api/sentences/<int:sentence_id>/sync_sb_words", methods=["POST"])
def api_sync_sb_words(sentence_id):
    """Standalone action: regenerate raw_sb_words from the current graph
    without touching the verified flag at all — for when you want to sync
    mid-edit without marking anything as done. (In practice every mutating
    endpoint below already calls this automatically, so you should rarely
    need to hit this directly — it's here for a manual "force sync" if you
    ever suspect drift.)"""
    if db.get_sentence(sentence_id) is None:
        return jsonify({"error": "Sentence not found"}), 404
    return jsonify({"ok": True, "raw_sb_words": _resync_sb_words(sentence_id)})


@app.route("/api/sentences/<int:sentence_id>/verify", methods=["POST"])
def api_verify_sentence(sentence_id):
    body = request.get_json(force=True)
    verified = bool(body.get("verified", True))
    db.set_verified(sentence_id, verified)
    # Sync on every click regardless of direction (True or False) — since
    # every mutating endpoint already keeps raw_sb_words current, this is
    # mostly a safety net, but costs nothing to also do here.
    updated_sb_words = _resync_sb_words(sentence_id)
    return jsonify({"ok": True, "verified": verified, "raw_sb_words": updated_sb_words})


@app.route("/api/sentences/<int:sentence_id>/export", methods=["GET"])
def api_export_sentence(sentence_id):
    s = db.get_sentence(sentence_id)
    if s is None:
        return jsonify({"error": "Sentence not found"}), 404
    return jsonify({
        "sentence": s["text"],
        "verified": bool(s["verified"]),
        "elements": db.get_elements(sentence_id),
        "model_raw_sb_words": s["model_raw_sb_words"],
        "raw_sb_words": s["raw_sb_words"],
        "model_name": s["model_name"],
    })


@app.route("/api/export/corrections", methods=["GET"])
def api_export_corrections():
    """Bulk export of (model_raw_sb_words, raw_sb_words) — i.e. (before, after)
    grammar-correction pairs — for every sentence that has a captured model
    output. Verified-only by default, since verification is the expert's
    signal that raw_sb_words is trustworthy ground truth; pass
    ?include_unverified=1 to include in-progress corrections too."""
    verified_only = request.args.get("include_unverified") != "1"
    return jsonify(db.list_correction_pairs(verified_only=verified_only))


def _resync_sb_words(sentence_id):
    """Recomputes raw_sb_words from the CURRENT graph and persists it.
    Called after every node/edge add, edit, or delete — not just on
    Verify — so the sentences table never lags behind what's on the
    canvas, no matter which UI action changed it."""
    elements = db.get_elements(sentence_id)
    new_sb_words = graph_to_sb_words(elements)
    db.update_raw_sb_words(sentence_id, new_sb_words)
    return new_sb_words


@app.route("/api/sentences/<int:sentence_id>/elements", methods=["POST"])
def api_add_element(sentence_id):
    try:
        body = request.get_json(force=True)
        element = body.get("element")
        if not element or "data" not in element or "id" not in element["data"]:
            return jsonify({"error": "element.data.id is required"}), 400
        if element["data"].get("source") is not None:
            for endpoint in ("source", "target"):
                nid = element["data"][endpoint]
                if not any(el["data"]["id"] == nid for el in db.get_elements(sentence_id) if "source" not in el["data"]):
                    return jsonify({"error": f"{endpoint} node '{nid}' does not exist in this sentence"}), 400
            # A token can only belong to one word. A second `segment` edge
            # into an already-segmented token would silently duplicate that
            # token into two words the next time raw_sb_words is rebuilt,
            # with no error and nothing visibly wrong on the canvas — so
            # this is checked explicitly rather than left to be discovered
            # later in exported data.
            if element["data"].get("relation") == "segment":
                conflict = db.token_segment_conflict(
                    sentence_id, element["data"]["source"], element["data"]["target"]
                )
                if conflict:
                    return jsonify({
                        "error": f"Node '{conflict}' is already linked to a word via a "
                                 f"segment edge — a token can only belong to one word."
                    }), 400
        db.upsert_element(sentence_id, element)
        raw_sb_words = _resync_sb_words(sentence_id)
        return jsonify({"ok": True, "raw_sb_words": raw_sb_words})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


@app.route("/api/sentences/<int:sentence_id>/elements/<element_id>", methods=["PUT"])
def api_patch_element(sentence_id, element_id):
    try:
        body = request.get_json(force=True)
        if "data" in body:
            # Same segment-conflict check as api_add_element above, but here
            # the patch may only be *part* of the edge's data (e.g. just a
            # relabeled `relation`, or just a relinked `target` from the
            # relink-mode/radial-menu UI flows) — so merge onto the existing
            # stored data first to know what the edge would look like after
            # the patch, then check that.
            existing = next(
                (el for el in db.get_elements(sentence_id) if el["data"]["id"] == element_id), None
            )
            if existing is not None and "source" in existing["data"]:
                merged = {**existing["data"], **body["data"]}
                if merged.get("relation") == "segment":
                    conflict = db.token_segment_conflict(
                        sentence_id, merged.get("source"), merged.get("target"),
                        exclude_edge_id=element_id,
                    )
                    if conflict:
                        return jsonify({
                            "error": f"Node '{conflict}' is already linked to a word via a "
                                     f"segment edge — a token can only belong to one word."
                        }), 400
            db.patch_element_data(sentence_id, element_id, body["data"])
        if "position" in body:
            db.patch_element_position(sentence_id, element_id, body["position"])
        raw_sb_words = _resync_sb_words(sentence_id)
        return jsonify({"ok": True, "raw_sb_words": raw_sb_words})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


@app.route("/api/sentences/<int:sentence_id>/elements/<element_id>", methods=["DELETE"])
def api_delete_element(sentence_id, element_id):
    """Deletes the element. If it's a node, also deletes every edge attached
    to it (cascade), so the graph can never be left with a dangling edge
    that references a node which no longer exists."""
    try:
        removed = db.delete_element_cascade(sentence_id, element_id)
        raw_sb_words = _resync_sb_words(sentence_id)
        return jsonify({"ok": True, "removed": removed, "raw_sb_words": raw_sb_words})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=False, port=5000)