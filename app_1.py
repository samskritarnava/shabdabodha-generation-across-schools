# import base64
# import io
# import json
# import os
# import traceback

# import matplotlib
# matplotlib.use("Agg")
# import matplotlib.pyplot as plt

# from flask import Flask, render_template_string, request, jsonify, send_file

# from sanskrit_graph import (
#     generate_graph_from_model_output,
#     parse_sb_words,
#     render_graph,
#     compute_layout,
# )

# app = Flask(__name__)

# # ──────────────────────────────────────────────
# # HTML TEMPLATE
# # ──────────────────────────────────────────────

# HTML = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
# <meta charset="UTF-8"/>
# <meta name="viewport" content="width=device-width,initial-scale=1"/>
# <title>Sanskrit Padārtha Graph Generator</title>
# <link rel="preconnect" href="https://fonts.googleapis.com"/>
# <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
# <style>
#   :root {
#     --bg:      #F7F9FC;
#     --surface: #FFFFFF;
#     --border:  #DDE3ED;
#     --accent:  #3B6FD4;
#     --accent2: #8B0000;
#     --green:   #2E7D32;
#     --text:    #1A1F2E;
#     --sub:     #6B7385;
#     --radius:  10px;
#     --shadow:  0 2px 16px rgba(0,0,0,.08);
#   }
#   * { box-sizing: border-box; margin: 0; padding: 0; }
#   body {
#     font-family: 'Inter', sans-serif;
#     background: var(--bg);
#     color: var(--text);
#     min-height: 100vh;
#   }
#   header {
#     background: var(--surface);
#     border-bottom: 1px solid var(--border);
#     padding: 18px 32px;
#     display: flex;
#     align-items: center;
#     gap: 14px;
#   }
#   header .logo {
#     font-size: 22px;
#     font-weight: 600;
#     color: var(--accent);
#     font-family: 'Noto Sans Devanagari', sans-serif;
#   }
#   header .tagline {
#     font-size: 13px;
#     color: var(--sub);
#     margin-top: 2px;
#   }
#   main {
#     max-width: 1100px;
#     margin: 32px auto;
#     padding: 0 24px;
#     display: grid;
#     grid-template-columns: 380px 1fr;
#     gap: 24px;
#     align-items: start;
#   }
#   .card {
#     background: var(--surface);
#     border: 1px solid var(--border);
#     border-radius: var(--radius);
#     box-shadow: var(--shadow);
#     padding: 24px;
#   }
#   .card h2 {
#     font-size: 14px;
#     font-weight: 600;
#     color: var(--sub);
#     text-transform: uppercase;
#     letter-spacing: .06em;
#     margin-bottom: 16px;
#   }
#   label {
#     display: block;
#     font-size: 13px;
#     font-weight: 500;
#     margin-bottom: 6px;
#     color: var(--text);
#   }
#   textarea, input[type=text] {
#     width: 100%;
#     border: 1px solid var(--border);
#     border-radius: 7px;
#     padding: 10px 12px;
#     font-size: 14px;
#     font-family: 'Noto Sans Devanagari', 'Inter', sans-serif;
#     color: var(--text);
#     background: var(--bg);
#     resize: vertical;
#     transition: border .15s;
#   }
#   textarea:focus, input[type=text]:focus {
#     outline: none;
#     border-color: var(--accent);
#     background: #fff;
#   }
#   #json_input { height: 260px; }
#   .btn {
#     display: inline-flex;
#     align-items: center;
#     gap: 7px;
#     padding: 10px 20px;
#     border-radius: 7px;
#     font-size: 14px;
#     font-weight: 500;
#     cursor: pointer;
#     border: none;
#     transition: opacity .15s, transform .1s;
#   }
#   .btn:active { transform: scale(.98); }
#   .btn-primary {
#     background: var(--accent);
#     color: white;
#     width: 100%;
#     justify-content: center;
#     margin-top: 14px;
#     padding: 12px;
#     font-size: 15px;
#   }
#   .btn-secondary {
#     background: var(--bg);
#     border: 1px solid var(--border);
#     color: var(--text);
#   }
#   .btn:hover { opacity: .88; }
#   .field-row { margin-bottom: 14px; }
#   .examples {
#     margin-top: 20px;
#     border-top: 1px solid var(--border);
#     padding-top: 16px;
#   }
#   .example-btn {
#     display: block;
#     width: 100%;
#     text-align: left;
#     background: #F0F4FF;
#     border: 1px solid #C5D3F5;
#     border-radius: 6px;
#     padding: 8px 12px;
#     margin-bottom: 8px;
#     font-size: 13px;
#     cursor: pointer;
#     font-family: 'Noto Sans Devanagari', 'Inter', sans-serif;
#     color: var(--accent);
#     transition: background .15s;
#   }
#   .example-btn:hover { background: #DDE7FF; }
#   /* Right panel */
#   .graph-panel {
#     min-height: 400px;
#     display: flex;
#     flex-direction: column;
#     gap: 16px;
#   }
#   #status {
#     font-size: 13px;
#     color: var(--sub);
#     min-height: 20px;
#   }
#   #status.error { color: #C62828; }
#   #status.success { color: var(--green); }
#   .spinner {
#     display: none;
#     width: 18px; height: 18px;
#     border: 2px solid #C5D3F5;
#     border-top-color: var(--accent);
#     border-radius: 50%;
#     animation: spin .7s linear infinite;
#   }
#   @keyframes spin { to { transform: rotate(360deg); } }
#   .spinner.active { display: inline-block; }
#   #graph_container {
#     background: var(--surface);
#     border: 1px solid var(--border);
#     border-radius: var(--radius);
#     box-shadow: var(--shadow);
#     overflow: hidden;
#     min-height: 380px;
#     display: flex;
#     align-items: center;
#     justify-content: center;
#   }
#   #graph_container img {
#     width: 100%;
#     border-radius: var(--radius);
#     display: block;
#   }
#   .placeholder-msg {
#     color: var(--sub);
#     font-size: 14px;
#     text-align: center;
#     padding: 40px;
#   }
#   .placeholder-msg .icon { font-size: 40px; margin-bottom: 10px; }
#   .actions { display: flex; gap: 10px; flex-wrap: wrap; }
#   @media(max-width: 800px) {
#     main { grid-template-columns: 1fr; }
#   }
# </style>
# </head>
# <body>
# <header>
#   <div>
#     <div class="logo">संस्कृत — Padārtha Graph Generator</div>
#     <div class="tagline">Visualise Step-2 Shabdabodha structure from model output</div>
#   </div>
# </header>

# <main>
#   <!-- LEFT: Input Panel -->
#   <div class="card">
#     <h2>Input</h2>

#     <div class="field-row">
#       <label>Sanskrit Sentence (optional label)</label>
#       <input type="text" id="sentence_input" placeholder="e.g. रामः वनम् गच्छति।"/>
#     </div>

#     <div class="field-row">
#       <label>Model JSON Output (sb_words required)</label>
#       <textarea id="json_input" placeholder='Paste the JSON from your model here, e.g.:
# {
#   "sentence": "रामः वनम् गच्छति।",
#   "sb_words": "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)...",
#   "sb_sentence": "...",
#   "traditional_view": "..."
# }'></textarea>
#     </div>

#     <button class="btn btn-primary" onclick="generateGraph()">
#       <span class="spinner" id="spin"></span>
#       Generate Graph
#     </button>

#     <div class="examples">
#       <label style="margin-bottom:10px">Quick Examples</label>
#       <button class="example-btn" onclick="loadExample('rama')">
#         रामः वनम् गच्छति। (Rama goes to the forest)
#       </button>
#       <button class="example-btn" onclick="loadExample('krishna')">
#         कृष्णः गोकुलात् आगच्छति। (Krishna comes from Gokula)
#       </button>
#       <button class="example-btn" onclick="loadExample('devadatta')">
#         देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते। (Devadatta is best among grammarians)
#       </button>
#     </div>
#   </div>

#   <!-- RIGHT: Graph Panel -->
#   <div class="graph-panel">
#     <div style="display:flex;justify-content:space-between;align-items:center">
#       <div id="status">Paste model output and click Generate Graph.</div>
#       <div class="actions">
#         <button class="btn btn-secondary" id="dl_btn" style="display:none"
#                 onclick="downloadGraph()">⬇ Download PNG</button>
#       </div>
#     </div>

#     <div id="graph_container">
#       <div class="placeholder-msg">
#         <div class="icon">🕉️</div>
#         <div>Your Padārtha graph will appear here</div>
#       </div>
#     </div>
#   </div>
# </main>

# <script>
# const EXAMPLES = {
#   rama: {
#     sentence: "रामः वनम् गच्छति।",
#     json: JSON.stringify({
#       sentence: "रामः वनम् गच्छति।",
#       sb_words: "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)",
#       sb_sentence: "(वर्तमान_प्रनि-((प्रकृ-वन_प्रनि-कर्म_वि)_प्रनि-(((प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)_प्रनि-(प्रपु-एव_प्रनि-कर्तृ_वि)_वि)_प्रनि-गमन_वि)_वि)_वि)",
#       traditional_view: "वर्तमानकालिकः वनकर्मकः रामाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः गमनानुकूलव्यापारः"
#     }, null, 2)
#   },
#   krishna: {
#     sentence: "कृष्णः गोकुलात् आगच्छति।",
#     json: JSON.stringify({
#       sentence: "कृष्णः गोकुलात् आगच्छति।",
#       sb_words: "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)",
#       traditional_view: "वर्तमानकालिकः गोकुलापादानकः कृष्णाभिन्न-प्रथमपुरुषैकवचन-कर्तृकः आगमनानुकूलव्यापारः"
#     }, null, 2)
#   },
#   devadatta: {
#     sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
#     json: JSON.stringify({
#       sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
#       sb_words: "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)",
#       traditional_view: "वर्तमानकालिकः वैयाकरणाधिकरणकः देवदत्ताभिन्न-प्रथमपुरुषैकवचन-कर्तृकः श्रेष्ठत्वानुकूलव्यापारः"
#     }, null, 2)
#   }
# };

# let lastImageB64 = null;

# function loadExample(key) {
#   const ex = EXAMPLES[key];
#   document.getElementById('sentence_input').value = ex.sentence;
#   document.getElementById('json_input').value = ex.json;
# }

# async function generateGraph() {
#   const jsonStr = document.getElementById('json_input').value.trim();
#   const sentence = document.getElementById('sentence_input').value.trim();
#   if (!jsonStr) {
#     setStatus('Please paste the model JSON output first.', 'error');
#     return;
#   }

#   setStatus('Generating graph…', '');
#   document.getElementById('spin').classList.add('active');
#   document.getElementById('dl_btn').style.display = 'none';

#   try {
#     const res = await fetch('/generate', {
#       method: 'POST',
#       headers: {'Content-Type': 'application/json'},
#       body: JSON.stringify({json_str: jsonStr, sentence: sentence})
#     });
#     const data = await res.json();
#     if (data.error) throw new Error(data.error);

#     lastImageB64 = data.image_b64;
#     const img = document.createElement('img');
#     img.src = 'data:image/png;base64,' + data.image_b64;
#     img.alt = 'Padārtha graph';
#     const container = document.getElementById('graph_container');
#     container.innerHTML = '';
#     container.appendChild(img);
#     setStatus('Graph generated successfully.', 'success');
#     document.getElementById('dl_btn').style.display = 'flex';
#   } catch(e) {
#     setStatus('Error: ' + e.message, 'error');
#     console.error(e);
#   } finally {
#     document.getElementById('spin').classList.remove('active');
#   }
# }

# function downloadGraph() {
#   if (!lastImageB64) return;
#   const a = document.createElement('a');
#   a.href = 'data:image/png;base64,' + lastImageB64;
#   a.download = 'padartha_graph.png';
#   a.click();
# }

# function setStatus(msg, cls) {
#   const el = document.getElementById('status');
#   el.textContent = msg;
#   el.className = cls;
# }
# </script>
# </body>
# </html>
# """

# # ──────────────────────────────────────────────
# # ROUTES
# # ──────────────────────────────────────────────

# @app.route("/")
# def index():
#     return render_template_string(HTML)


# @app.route("/generate", methods=["POST"])
# def generate():
#     try:
#         body = request.get_json(force=True)
#         json_str = body.get("json_str", "")
#         sentence = body.get("sentence", "")

#         # Merge sentence into JSON if provided separately
#         try:
#             data = json.loads(json_str)
#         except (json.JSONDecodeError, TypeError):
#             data = {"sb_words": json_str}
#         if sentence:
#             data.setdefault("sentence", sentence)

#         sb_words_str = data.get("sb_words", json_str)
#         title = f"Padārtha Level Graph — {data.get('sentence', sentence or '')}"

#         # Parse
#         padas, padartha_nodes, edges = parse_sb_words(sb_words_str)

#         # Render directly into a BytesIO buffer (no temp file needed)
#         positions = compute_layout(padas, padartha_nodes)

#         n_total = max(len(padartha_nodes), 1)
#         fig_w = max(14, n_total * 1.9)
#         fig_h = 7

#         fig, ax = plt.subplots(figsize=(fig_w, fig_h))
#         ax.set_aspect("equal")
#         ax.axis("off")

#         all_x = [v[0] for v in positions.values()] or [0]
#         x_min, x_max = min(all_x) - 1.5, max(all_x) + 1.5

#         # Background bands
#         ax.add_patch(plt.Rectangle((x_min, 1.5), x_max - x_min, 1.0,
#                                     color="#EBF5FB", zorder=0))
#         ax.text(x_min + 0.1, 2.45,
#                 "Step 1 — Pada level (words / segmentations)",
#                 fontsize=9, color="#2874A6", va="top")

#         ax.add_patch(plt.Rectangle((x_min, -0.7), x_max - x_min, 1.4,
#                                     color="#EAFAF1", zorder=0))
#         ax.text(x_min + 0.1, 0.65,
#                 "Step 2 — Padārtha level (denoted meanings)",
#                 fontsize=9, color="#1E8449", va="top")

#         # Edges
#         from sanskrit_graph import (
#             _curved_arrow, _box,
#             GRAY_EDGE, MAROON_EDGE,
#             PADA_COLOR, PADA_BORDER,
#             PADARTHA_COLOR, PADARTHA_BORDER,
#             PRAKARA_LABEL, PRAKARA_SHORT, FONT_DEVANAGARI,
#         )
#         import matplotlib.patches as mpatches

#         for edge in edges:
#             x1, y1 = positions.get(edge.source, (0, 0))
#             x2, y2 = positions.get(edge.target, (0, 0))
#             color = GRAY_EDGE if edge.color == "gray" else MAROON_EDGE
#             if edge.color == "gray":
#                 cs = "arc3,rad=0.0"
#                 lbl = edge.label
#             else:
#                 dist = abs(x2 - x1)
#                 rad = 0.25 + dist * 0.04
#                 direction = 1 if x1 < x2 else -1
#                 cs = f"arc3,rad={direction * rad}"
#                 lbl = PRAKARA_SHORT
#             _curved_arrow(ax, x1, y1, x2, y2,
#                           color=color, label=lbl,
#                           connectionstyle=cs, fontsize=6)

#         # Pada boxes
#         for pada in padas:
#             px, py = positions[pada.pada_id]
#             seg_display = " + ".join(pada.segments[:4])
#             sub = f"({seg_display})" if seg_display else ""
#             _box(ax, px, py, pada.word, sub_text=sub,
#                  color=PADA_COLOR, border=PADA_BORDER,
#                  width=1.6, height=0.6, fontsize=9.5)

#         # Padārtha boxes
#         for pn in padartha_nodes:
#             px, py = positions[pn.node_id]
#             _box(ax, px, py, pn.label, sub_text=pn.role,
#                  color=PADARTHA_COLOR, border=PADARTHA_BORDER,
#                  width=1.5, height=0.58, fontsize=9)

#         # Legend
#         legend_elements = [
#             mpatches.Patch(facecolor=PADA_COLOR,     edgecolor=PADA_BORDER,     label="Pada (word)"),
#             mpatches.Patch(facecolor=PADARTHA_COLOR, edgecolor=PADARTHA_BORDER, label="Padārtha (meaning)"),
#             mpatches.Patch(color=GRAY_EDGE,   label="seg: (segmentation link)"),
#             mpatches.Patch(color=MAROON_EDGE, label="प्रकारतानिरूपितविशेष्यता"),
#         ]
#         ax.legend(handles=legend_elements, loc="lower right",
#                   fontsize=7.5, framealpha=0.9)

#         ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
#         ax.set_xlim(x_min, x_max)
#         ax.set_ylim(-1.2, 3.0)
#         plt.tight_layout()

#         # Save to buffer
#         buf = io.BytesIO()
#         fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
#                     facecolor="white")
#         plt.close(fig)
#         buf.seek(0)
#         img_b64 = base64.b64encode(buf.read()).decode()

#         return jsonify({"image_b64": img_b64})

#     except Exception as e:
#         traceback.print_exc()
#         return jsonify({"error": str(e)}), 400


# if __name__ == "__main__":
#     print("Starting Sanskrit Padārtha Graph Server…")
#     print("Open http://localhost:5000 in your browser")
#     app.run(debug=True, port=5000)

import json
import base64
import traceback
from flask import Flask, render_template_string, request, jsonify

from sanskrit_graph import (
    parse_sb_words,
    generate_plot_buffer
)

app = Flask(__name__)

# Re-use the existing pure frontend design variables 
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
  #status.error { color: #C62828; }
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
      <textarea id="json_input" placeholder="Paste model output data content structure here..."></textarea>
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
  const jsonStr = document.getElementById('json_input').value.trim();
  const sentence = document.getElementById('sentence_input').value.trim();
  if(!jsonStr) return;
  document.getElementById('spin').classList.add('active');
  try {
    const res = await fetch('/generate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({json_str: jsonStr, sentence: sentence})
    });
    const data = await res.json();
    if(data.error) throw new Error(data.error);
    lastImageB64 = data.image_b64;
    document.getElementById('graph_container').innerHTML = `<img src="data:image/png;base64,${data.image_b64}" />`;
    document.getElementById('dl_btn').style.display = 'block';
  } catch(e) {
    alert(e.message);
  } finally {
    document.getElementById('spin').classList.remove('active');
  }
}
function downloadGraph() {
  if(!lastImageB64) return;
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
        body = request.get_json(force=True)
        json_str = body.get("json_str", "")
        sentence = body.get("sentence", "")

        try:
            data = json.loads(json_str)
        except (json.JSONDecodeError, TypeError):
            data = {"sb_words": json_str}
            
        if sentence:
            data.setdefault("sentence", sentence)

        sb_words_str = data.get("sb_words", json_str)
        title = f"Shabdabodha Graph Structure — {data.get('sentence', '')}"

        # Clean invocation of centralized computation logic
        padas, padartha_nodes, edges = parse_sb_words(sb_words_str)
        buf = generate_plot_buffer(padas, padartha_nodes, edges, title)
        
        img_b64 = base64.b64encode(buf.read()).decode()
        return jsonify({"image_b64": img_b64})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    app.run(debug=True, port=5000)