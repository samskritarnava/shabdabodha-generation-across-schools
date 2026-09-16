import base64
import io
import json
import traceback

from flask import Flask, render_template_string, request, jsonify
from sanskrit_graph import parse_sb_words, generate_plot_buffer

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Sanskrit Padārtha Graph Generator</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
<style>
  :root {
    --bg:      #F7F9FC;
    --surface: #FFFFFF;
    --border:  #DDE3ED;
    --accent:  #3B6FD4;
    --accent2: #8B0000;
    --green:   #2E7D32;
    --text:    #1A1F2E;
    --sub:     #6B7385;
    --radius:  10px;
    --shadow:  0 2px 16px rgba(0,0,0,.08);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
  }
  header {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 18px 32px;
    display: flex;
    align-items: center;
    gap: 14px;
  }
  header .logo {
    font-size: 22px;
    font-weight: 600;
    color: var(--accent);
    font-family: 'Noto Sans Devanagari', sans-serif;
  }
  header .tagline {
    font-size: 13px;
    color: var(--sub);
    margin-top: 2px;
  }
  main {
    max-width: 1200px;
    margin: 32px auto;
    padding: 0 24px;
    display: grid;
    grid-template-columns: 380px 1fr;
    gap: 24px;
    align-items: start;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 24px;
  }
  .card h2 {
    font-size: 14px;
    font-weight: 600;
    color: var(--sub);
    text-transform: uppercase;
    letter-spacing: .06em;
    margin-bottom: 16px;
  }
  label {
    display: block;
    font-size: 13px;
    font-weight: 500;
    margin-bottom: 6px;
    color: var(--text);
  }
  textarea, input[type=text] {
    width: 100%;
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 10px 12px;
    font-size: 14px;
    font-family: 'Noto Sans Devanagari', 'Inter', sans-serif;
    color: var(--text);
    background: var(--bg);
    resize: vertical;
    transition: border .15s;
  }
  textarea:focus, input[type=text]:focus {
    outline: none;
    border-color: var(--accent);
    background: #fff;
  }
  #json_input { height: 260px; }
  .btn {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 10px 20px;
    border-radius: 7px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    border: none;
    transition: opacity .15s, transform .1s;
  }
  .btn:active { transform: scale(.98); }
  .btn-primary {
    background: var(--accent);
    color: white;
    width: 100%;
    justify-content: center;
    margin-top: 14px;
    padding: 12px;
    font-size: 15px;
  }
  .btn-secondary {
    background: var(--bg);
    border: 1px solid var(--border);
    color: var(--text);
  }
  .btn:hover { opacity: .88; }
  .field-row { margin-bottom: 14px; }
  .examples {
    margin-top: 20px;
    border-top: 1px solid var(--border);
    padding-top: 16px;
  }
  .example-btn {
    display: block;
    width: 100%;
    text-align: left;
    background: #F0F4FF;
    border: 1px solid #C5D3F5;
    border-radius: 6px;
    padding: 8px 12px;
    margin-bottom: 8px;
    font-size: 13px;
    cursor: pointer;
    font-family: 'Noto Sans Devanagari', 'Inter', sans-serif;
    color: var(--accent);
    transition: background .15s;
  }
  .example-btn:hover { background: #DDE7FF; }
  .graph-panel {
    min-height: 450px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  #status {
    font-size: 13px;
    color: var(--sub);
    min-height: 20px;
  }
  #status.error   { color: #C62828; }
  #status.success { color: var(--green); }
  .spinner {
    display: none;
    width: 18px; height: 18px;
    border: 2px solid #C5D3F5;
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin .7s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
  .spinner.active { display: inline-block; }
  #graph_container {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    overflow: hidden;
    min-height: 420px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  #graph_container img {
    width: 100%;
    border-radius: var(--radius);
    display: block;
  }
  .placeholder-msg {
    text-align: center;
    padding: 40px;
    color: var(--sub);
  }
  .actions { display: flex; gap: 10px; }
  @media(max-width: 800px) {
    main { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<header>
  <div>
    <div class="logo">संस्कृत — Padārtha Graph Generator</div>
    <div class="tagline">Visualise Step-3 Structure with Vākya-ārtha integration</div>
  </div>
</header>
<main>
  <div class="card">
    <h2>Input</h2>
    <div class="field-row">
      <label>Sanskrit Sentence (Optional Context Label)</label>
      <input type="text" id="sentence_input" placeholder="e.g. रामः वनम् गच्छति।"/>
    </div>
    <div class="field-row">
      <label>Model JSON Output</label>
      <textarea id="json_input" placeholder='Paste the JSON from your model here, e.g.:
{
  "sentence": "रामः वनम् गच्छति।",
  "sb_words": "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)..."
}'></textarea>
    </div>
    <button class="btn btn-primary" onclick="generateGraph()">
      <span class="spinner" id="spin"></span>
      Generate 3-Tier Graph
    </button>
    <div class="examples">
      <label style="margin-bottom:10px">Quick Presets</label>
      <button class="example-btn" onclick="loadExample('rama')">रामः वनम् गच्छति।</button>
      <button class="example-btn" onclick="loadExample('krishna')">कृष्णः गोकुलात् आगच्छति।</button>
      <button class="example-btn" onclick="loadExample('devadatta')">देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।</button>
    </div>
  </div>

  <div class="graph-panel">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <div id="status">Ready. Select or pass dynamic input.</div>
      <button class="btn btn-secondary" id="dl_btn" style="display:none" onclick="downloadGraph()">⬇ Download PNG</button>
    </div>
    <div id="graph_container">
      <div class="placeholder-msg">Your 3-Tier Output structural map visualization will show up here.</div>
    </div>
  </div>
</main>

<script>
const EXAMPLES = {
  rama: {
    sentence: "रामः वनम् गच्छति।",
    json: JSON.stringify({
      sentence: "रामः वनम् गच्छति।",
      sb_words: "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)"
    }, null, 2)
  },
  krishna: {
    sentence: "कृष्णः गोकुलात् आगच्छति।",
    json: JSON.stringify({
      sentence: "कृष्णः गोकुलात् आगच्छति।",
      sb_words: "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)",
      traditional_view: "वर्तमानकालिकः गोकुलापादानकः कृष्णाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः आगमनानुकूलव्यापारः"
    }, null, 2)
  },
  devadatta: {
    sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
    json: JSON.stringify({
      sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
      sb_words: "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
      traditional_view: "वर्तमानकालिकः वैयाकरणाधिकरणकः देवदत्ताभिन्न-प्रथमपुरुषैकवचन-कर्तृकः श्रेष्ठत्वानुकूलव्यापारः"
    }, null, 2)
  }
};

let lastImageB64 = null;

function loadExample(key) {
  document.getElementById('sentence_input').value = EXAMPLES[key].sentence;
  document.getElementById('json_input').value = EXAMPLES[key].json;
}

async function generateGraph() {
  const jsonStr   = document.getElementById('json_input').value.trim();
  const sentence  = document.getElementById('sentence_input').value.trim();
  if (!jsonStr) return;

  const statusEl = document.getElementById('status');
  statusEl.className = '';
  statusEl.textContent = 'Generating…';
  document.getElementById('spin').classList.add('active');
  document.getElementById('dl_btn').style.display = 'none';

  try {
    const res  = await fetch('/generate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({json_str: jsonStr, sentence: sentence})
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);

    lastImageB64 = data.image_b64;
    document.getElementById('graph_container').innerHTML =
      `<img src="data:image/png;base64,${data.image_b64}" />`;
    document.getElementById('dl_btn').style.display = 'block';
    statusEl.className = 'success';
    statusEl.textContent = 'Graph generated successfully.';
  } catch(e) {
    statusEl.className = 'error';
    statusEl.textContent = 'Error: ' + e.message;
  } finally {
    document.getElementById('spin').classList.remove('active');
  }
}

function downloadGraph() {
  if (!lastImageB64) return;
  const a = document.createElement('a');
  a.href = "data:image/png;base64," + lastImageB64;
  a.download = "sanskrit_vakyartha_graph.png";
  a.click();
}
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/generate", methods=["POST"])
def generate():
    try:
        body     = request.get_json(force=True)
        json_str = body.get("json_str", "")
        sentence = body.get("sentence", "")

        try:
            data = json.loads(json_str)
        except (json.JSONDecodeError, TypeError):
            data = {"sb_words": json_str}

        if sentence:
            data.setdefault("sentence", sentence)

        sb_words_str = data.get("sb_words", json_str)
        title        = f"Shabdabodha Graph Structure — {data.get('sentence', '')}"

        padas, padartha_nodes, edges = parse_sb_words(sb_words_str)
        buf = generate_plot_buffer(padas, padartha_nodes, edges, title)

        img_b64 = base64.b64encode(buf.read()).decode()
        return jsonify({"image_b64": img_b64})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    app.run(debug=False, port=5000)