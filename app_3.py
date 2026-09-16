# # import json
# # import traceback
# # from flask import Flask, render_template_string, request, jsonify

# # app = Flask(__name__)

# # HTML_TEMPLATE = """
# # <!DOCTYPE html>
# # <html lang="en">
# # <head>
# # <meta charset="UTF-8"/>
# # <meta name="viewport" content="width=device-width,initial-scale=1"/>
# # <title>Sanskrit Shabdabodha Expert Curation Workbench</title>
# # <link rel="preconnect" href="https://fonts.googleapis.com"/>
# # <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
# # <script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.26.0/cytoscape.min.js"></script>
# # <script src="https://cdn.jsdelivr.net/npm/cytoscape-edgehandles@4.0.1/cytoscape-edgehandles.min.js"></script>

# # <style>
# #   :root {
# #     --bg:      #F4F6F9;
# #     --surface: #FFFFFF;
# #     --border:  #DCE2EE;
# #     --accent:  #1A56C6;
# #     --maroon:  #A0003B;
# #     --gray:    #7F8C8D;
# #     --text:    #1C2434;
# #     --radius:  12px;
# #   }
# #   * { box-sizing: border-box; margin: 0; padding: 0; }
# #   body {
# #     font-family: 'Inter', sans-serif;
# #     background: var(--bg);
# #     color: var(--text);
# #     height: 100vh;
# #     display: flex;
# #     flex-direction: column;
# #   }
# #   header {
# #     background: var(--surface);
# #     border-bottom: 1px solid var(--border);
# #     padding: 14px 24px;
# #     display: flex;
# #     justify-content: space-between;
# #     align-items: center;
# #   }
# #   header .title-area h1 {
# #     font-size: 18px;
# #     font-weight: 600;
# #     font-family: 'Noto Sans Devanagari', sans-serif;
# #     color: var(--accent);
# #   }
# #   header .title-area p { font-size: 12px; color: var(--gray); }
  
# #   .workspace {
# #     flex: 1;
# #     display: grid;
# #     grid-template-columns: 360px 1fr 320px;
# #     overflow: hidden;
# #   }
# #   .panel {
# #     background: var(--surface);
# #     border-right: 1px solid var(--border);
# #     display: flex;
# #     flex-direction: column;
# #     overflow-y: auto;
# #     padding: 20px;
# #   }
# #   .panel-right {
# #     border-right: none;
# #     border-left: 1px solid var(--border);
# #   }
# #   .canvas-container {
# #     position: relative;
# #     background: #FAFAFA;
# #     height: 100%;
# #     width: 100%;
# #   }
# #   #cy {
# #     width: 100%;
# #     height: 100%;
# #     position: absolute;
# #     top: 0; left: 0; z-index: 1;
# #   }
  
# #   .tier-bg-label {
# #     position: absolute;
# #     left: 15px;
# #     font-size: 11px;
# #     font-weight: 600;
# #     text-transform: uppercase;
# #     letter-spacing: 0.05em;
# #     pointer-events: none;
# #     z-index: 0;
# #     color: rgba(0,0,0,0.35);
# #   }
  
# #   h2 { font-size: 13px; text-transform: uppercase; color: var(--gray); margin-bottom: 12px; letter-spacing: 0.04em;}
# #   label { display: block; font-size: 12px; font-weight: 500; margin-bottom: 6px; }
# #   textarea, input, select {
# #     width: 100%; border: 1px solid var(--border); border-radius: 6px;
# #     padding: 8px 10px; font-size: 13px; margin-bottom: 14px;
# #     font-family: inherit;
# #   }
# #   textarea { height: 120px; resize: vertical; font-family: monospace; font-size: 11px; }
  
# #   .btn {
# #     background: var(--accent); color: white; border: none; padding: 10px;
# #     border-radius: 6px; cursor: pointer; font-weight: 500; font-size: 13px;
# #     transition: background 0.15s; width: 100%; margin-bottom: 10px;
# #   }
# #   .btn:hover { background: #1344A3; }
# #   .btn-danger { background: #C0392B; }
# #   .btn-danger:hover { background: #962D22; }
# #   .btn-sec { background: #E4E9F2; color: var(--text); }
# #   .btn-sec:hover { background: #D3D9E5; }
  
# #   .example-card {
# #     background: #F0F4FC; border: 1px solid #D2E0F9; border-radius: 6px;
# #     padding: 10px; margin-bottom: 8px; cursor: pointer; font-size: 13px;
# #     font-family: 'Noto Sans Devanagari', sans-serif; color: var(--accent);
# #   }
# #   .example-card:hover { background: #E2ECFC; }
  
# #   .kv-row { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 8px; padding-bottom: 4px; border-bottom: 1px dashed var(--border); }
# #   .kv-row span:first-child { color: var(--gray); }
  
# #   .mode-badge {
# #     position: absolute; top: 15px; right: 15px; z-index: 10;
# #     background: rgba(0,0,0,0.8); color: white; padding: 6px 12px;
# #     border-radius: 20px; font-size: 12px; font-weight: 500; pointer-events: none;
# #   }
# # </style>
# # </head>
# # <body>

# # <header>
# #   <div class="title-area">
# #     <h1>संस्कृत — Shabdabodha Expert Curation Workbench</h1>
# #     <p>Direct Manipulation Mode: Drag to reconnect relations, click elements to modify metrics.</p>
# #   </div>
# #   <div style="display:flex; gap:10px;">
# #     <button class="btn btn-sec" style="margin:0; width:auto;" onclick="toggleConnectMode()">Toggle Draw Edge Mode</button>
# #     <button class="btn" style="margin:0; width:auto;" onclick="exportDatasetItem()">Export Verified Data</button>
# #   </div>
# # </header>

# # <div class="workspace">
# #   <div class="panel">
# #     <h2>Select Input Sentence</h2>
# #     <div id="example_list"></div>
    
# #     <h2 style="margin-top:20px;">Raw Data Context</h2>
# #     <label>Sentence Label</label>
# #     <input type="text" id="sentence_input"/>
# #     <label>Current Micro-JSON Representation</label>
# #     <textarea id="json_input" readonly></textarea>
# #   </div>

# #   <div class="canvas-container">
# #     <div class="mode-badge" id="mode_badge">Mode: View & Move Nodes</div>
    
# #     <div class="tier-bg-label" style="top: 12%;">Step 1 — Pada Level (Words)</div>
# #     <div class="tier-bg-label" style="top: 45%;">Step 2 — Padārtha Level (Denoted Meanings)</div>
# #     <div class="tier-bg-label" style="top: 80%;">Step 3 — Vākya-ārtha Integration</div>
    
# #     <div id="cy"></div>
# #   </div>

# #   <div class="panel panel-right">
# #     <h2>Properties Inspector</h2>
# #     <div id="inspector_empty" style="color:var(--gray); font-size:13px; font-style:italic;">
# #       Click on any Node or Edge to view/edit structural grammatical metadata details instantly.
# #     </div>
    
# #     <div id="inspector_form" style="display:none;">
# #       <div class="kv-row"><span>Element Type</span><span id="ins_type">-</span></div>
# #       <div class="kv-row"><span>System ID</span><span id="ins_id">-</span></div>
      
# #       <div id="node_fields" style="display:none;">
# #         <label style="margin-top:10px;">Display Label / Text</label>
# #         <input type="text" id="ins_label"/>
        
# #         <label>Grammatical Role Namespace</label>
# #         <select id="ins_role">
# #           <option value="(त्यर्थ)">त्यर्थ (Base Meaning)</option>
# #           <option value="(कर्तृ)">कर्तृ (Agent)</option>
# #           <option value="(कर्म)">कर्म (Object)</option>
# #           <option value="(अपादान)">अपादान (Ablative)</option>
# #           <option value="(अधिकरण)">अधिकरण (Locative)</option>
# #           <option value="(व्यापार)">व्यापार (Action/Activity)</option>
# #           <option value="(विशेषण)">विशेषण (Modifier)</option>
# #           <option value="(प्रथमपुरुष)">प्रथमपुरुष (3rd Person)</option>
# #           <option value="(वर्तमानकाल)">वर्तमानकाल (Present Tense)</option>
# #           <option value="(एकवचन)">एकवचन (Singular)</option>
# #         </select>
# #       </div>
      
# #       <div id="edge_fields" style="display:none;">
# #         <label style="margin-top:10px;">Relation Type Link</label>
# #         <input type="text" id="ins_rel"/>
# #       </div>
      
# #       <button class="btn btn-danger" style="margin-top:20px;" onclick="deleteSelectedElement()">Delete Element</button>
# #     </div>
# #   </div>
# # </div>

# # <script>
# # const EXAMPLES = {
# #   rama: {
# #     sentence: "रामः वनम् गच्छति।",
# #     sb_words: "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)"
# #   },
# #   krishna: {
# #     sentence: "कृष्णः गोकुलात् आगच्छति।",
# #     sb_words: "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)"
# #   },
# #   devadatta: {
# #     sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
# #     sb_words: "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)"
# #   }
# # };

# # let cy = null;
# # let eh = null;
# # let activeElement = null;
# # let drawMode = false;

# # document.addEventListener("DOMContentLoaded", () => {
# #   initExampleList();
# #   setupInspectorListeners();
# #   loadExample('rama');
# # });

# # function initExampleList() {
# #   const container = document.getElementById('example_list');
# #   Object.keys(EXAMPLES).forEach(key => {
# #     const d = document.createElement('div');
# #     d.className = 'example-card';
# #     d.textContent = EXAMPLES[key].sentence;
# #     d.onclick = () => loadExample(key);
# #     container.appendChild(d);
# #   });
# # }

# # // Robust modern event assignment separating UI layers explicitly
# # function setupInspectorListeners() {
# #   document.getElementById('ins_label').addEventListener('input', (e) => {
# #     if (activeElement && activeElement.isNode()) {
# #       activeElement.data('label', e.target.value);
# #     }
# #   });

# #   document.getElementById('ins_role').addEventListener('change', (e) => {
# #     if (activeElement && activeElement.isNode()) {
# #       activeElement.data('role', e.target.value);
# #     }
# #   });

# #   document.getElementById('ins_rel').addEventListener('input', (e) => {
# #     if (activeElement && activeElement.isEdge()) {
# #       activeElement.data('relation', e.target.value);
# #     }
# #   });
# # }

# # function loadExample(key) {
# #   const ex = EXAMPLES[key];
# #   document.getElementById('sentence_input').value = ex.sentence;
# #   document.getElementById('json_input').value = JSON.stringify(ex, null, 2);
  
# #   // Reset inspector layout states on change
# #   document.getElementById('inspector_empty').style.display = 'block';
# #   document.getElementById('inspector_form').style.display = 'none';
# #   activeElement = null;

# #   fetch('/parse_to_cy', {
# #     method: 'POST',
# #     headers: {'Content-Type': 'application/json'},
# #     body: JSON.stringify({sb_words: ex.sb_words})
# #   })
# #   .then(res => res.json())
# #   .then(elements => {
# #     renderGraph(elements);
# #   });
# # }

# # function renderGraph(elements) {
# #   cy = cytoscape({
# #     container: document.getElementById('cy'),
# #     elements: elements,
# #     style: [
# #       {
# #         selector: 'node',
# #         style: {
# #           'label': 'data(label)',
# #           'text-valign': 'center',
# #           'text-halign': 'center',
# #           'font-size': '12px',
# #           'background-color': '#D5E8D4',
# #           'border-width': 1.5,
# #           'border-color': '#82B366',
# #           'width': 90,
# #           'height': 40,
# #           'shape': 'round-rectangle',
# #           'padding': '10px'
# #         }
# #       },
# #       {
# #         selector: 'node[tier="pada"]',
# #         style: {
# #           'background-color': '#D6E4F0',
# #           'border-color': '#5B9BD5',
# #           'font-weight': 'bold'
# #         }
# #       },
# #       {
# #         selector: 'node[tier="vakyartha"]',
# #         style: {
# #           'background-color': '#FFD7D7',
# #           'border-color': '#C0504D',
# #           'shape': 'ellipse'
# #         }
# #       },
# #       {
# #         selector: 'edge',
# #         style: {
# #           'width': 2,
# #           'line-color': '#7F8C8D',
# #           'target-arrow-color': '#7F8C8D',
# #           'target-arrow-shape': 'triangle',
# #           'curve-style': 'bezier',
# #           'control-point-step-size': 40
# #         }
# #       },
# #       {
# #         selector: 'edge[type="maroon"]',
# #         style: {
# #           'line-color': '#A0003B',
# #           'target-arrow-color': '#A0003B',
# #           'label': 'data(relation)',
# #           'font-size': '9px',
# #           'text-background-opacity': 1,
# #           'text-background-color': '#ffffff',
# #           'text-background-padding': '3px',
# #           'text-background-shape': 'round-rectangle'
# #         }
# #       },
# #       {
# #         selector: '.eh-handle',
# #         style: {
# #           'background-color': '#A0003B',
# #           'width': 12,
# #           'height': 12,
# #           'shape': 'ellipse'
# #         }
# #       }
# #     ],
# #     layout: {
# #       name: 'preset'
# #     }
# #   });

# #   eh = cy.edgehandles({
# #     snap: true,
# #     canConnect: (sourceNode, targetNode) => {
# #       return sourceNode.data('tier') !== 'pada' && targetNode.data('tier') !== 'pada';
# #     },
# #     edgeParams: (sourceNode, targetNode) => {
# #       return { data: { type: 'maroon', relation: 'प्रकारतानिरूपितविशेष्यता-' } };
# #     }
# #   });
  
# #   eh.disable();

# #   // Unified Event interception logic
# #   cy.on('tap', (evt) => {
# #     const target = evt.target;
    
# #     // Background clicked
# #     if (target === cy) {
# #       activeElement = null;
# #       document.getElementById('inspector_empty').style.display = 'block';
# #       document.getElementById('inspector_form').style.display = 'none';
# #       return;
# #     }
    
# #     // Node or Edge clicked
# #     activeElement = target;
# #     showInspector(activeElement);
# #   });
# # }

# # function toggleConnectMode() {
# #   drawMode = !drawMode;
# #   const badge = document.getElementById('mode_badge');
# #   if(drawMode) {
# #     eh.enable();
# #     badge.textContent = "Mode: Draw Relations (Click-Drag Node)";
# #     badge.style.background = "#A0003B";
# #   } else {
# #     eh.disable();
# #     badge.textContent = "Mode: View & Move Nodes";
# #     badge.style.background = "rgba(0,0,0,0.8)";
# #   }
# # }

# # function showInspector(elem) {
# #   document.getElementById('inspector_empty').style.display = 'none';
# #   document.getElementById('inspector_form').style.display = 'block';
  
# #   const isNode = elem.isNode();
# #   document.getElementById('ins_type').textContent = isNode ? "Node Element" : "Relation Line";
# #   document.getElementById('ins_id').textContent = elem.id();
  
# #   if (isNode) {
# #     document.getElementById('node_fields').style.display = 'block';
# #     document.getElementById('edge_fields').style.display = 'none';
    
# #     document.getElementById('ins_label').value = elem.data('label') || '';
    
# #     let currentRole = elem.data('role') || '';
# #     if (currentRole && !currentRole.startsWith('(')) {
# #         currentRole = `(${currentRole})`;
# #     }
# #     document.getElementById('ins_role').value = currentRole || '(त्यर्थ)';
# #   } else {
# #     document.getElementById('node_fields').style.display = 'none';
# #     document.getElementById('edge_fields').style.display = 'block';
# #     document.getElementById('ins_rel').value = elem.data('relation') || '';
# #   }
# # }

# # function deleteSelectedElement() {
# #   if(!activeElement) return;
# #   cy.remove(activeElement);
# #   activeElement = null;
# #   document.getElementById('inspector_empty').style.display = 'block';
# #   document.getElementById('inspector_form').style.display = 'none';
# # }

# # function exportDatasetItem() {
# #   const currentElements = cy.elements().jsons();
# #   const payload = {
# #     sentence: document.getElementById('sentence_input').value,
# #     verified_graph_elements: currentElements
# #   };
  
# #   const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(payload, null, 2));
# #   const downloadAnchor = document.createElement('a');
# #   downloadAnchor.setAttribute("href",     dataStr);
# #   downloadAnchor.setAttribute("download", "verified_sanskrit_entry.json");
# #   document.body.appendChild(downloadAnchor);
# #   downloadAnchor.click();
# #   downloadAnchor.remove();
# # }
# # </script>
# # </body>
# # </html>
# # """

# # @app.route("/")
# # def index():
# #     return render_template_string(HTML_TEMPLATE)

# # @app.route("/parse_to_cy", methods=["POST"])
# # def parse_to_cy():
# #     body = request.get_json() or {}
# #     sb_str = body.get("sb_words", "").replace("\\n", "\n")
# #     entries = [w.strip() for w in sb_str.split("\n") if w.strip()]
    
# #     cy_elements = []
    
# #     Y_PADA = 60
# #     Y_PADARTHA = 240
# #     Y_VAKYARTHA = 420
# #     X_GAP = 160
    
# #     node_index = 0
# #     vyapara_node_id = None
    
# #     verb_suffixes = []
# #     noun_karakas = []
    
# #     for w_idx, entry in enumerate(entries):
# #         import re
# #         tokens = re.findall(r'\(([^)]+)\)', entry)
        
# #         word_label = "Word"
# #         for t in tokens:
# #             if "प्रनि-त्यर्थ-" in t:
# #                 word_label = t.split("प्रनि-त्यर्थ-")[1].split("_")[0]
# #                 break
# #             elif "प्रनि-व्यापार_" in t:
# #                 word_label = t.split("प्रकृ-")[1].split("_")[0]
        
# #         pada_id = f"pada_{w_idx}"
# #         x_pos = 120 + (w_idx * X_GAP * 2)
        
# #         cy_elements.append({
# #             "data": {"id": pada_id, "label": word_label, "tier": "pada"},
# #             "position": {"x": x_pos, "y": Y_PADA}
# #         })
        
# #         sub_count = len(tokens)
# #         for s_idx, tok in enumerate(tokens):
# #             parts = tok.split("_")
# #             prakriti = next((x[6:] for x in parts if x.startswith("प्रकृ-")), "")
# #             role = next((x[6:] for x in parts if x.startswith("प्रनि-") and not x.startswith("प्रनि-त्यर्थ-")), "त्यर्थ")
# #             if "प्रनि-त्यर्थ-" in tok:
# #                 role = "त्यर्थ"
            
# #             node_id = f"node_{node_index}"
# #             node_index += 1
            
# #             display_role = f"({role})"
# #             display_label = prakriti if role != "त्यर्थ" else tok.split("प्रनि-त्यर्थ-")[1].split("_")[0]
            
# #             sub_x = x_pos - 80 + (s_idx * (160 / max(1, sub_count - 1)))
            
# #             cy_elements.append({
# #                 "data": {
# #                     "id": node_id, 
# #                     "label": display_label, 
# #                     "role": display_role, 
# #                     "tier": "padartha"
# #                 },
# #                 "position": {"x": sub_x, "y": Y_PADARTHA}
# #             })
            
# #             cy_elements.append({
# #                 "data": {"id": f"edge_seg_{node_id}", "source": pada_id, "target": node_id, "type": "gray", "relation": "segment"}
# #             })
            
# #             if "व्यापार" in role:
# #                 vyapara_node_id = node_id
# #             elif role in ["कर्तृ", "कर्म", "अपादान", "अधिकरण", "विशेषण"]:
# #                 noun_karakas.append((node_id, role))
# #             elif role in ["प्रथमपुरुष", "वर्तमानकाल", "एकवचन"]:
# #                 verb_suffixes.append(node_id)

# #     v_root_id = "vakyartha_root"
# #     cy_elements.append({
# #         "data": {"id": v_root_id, "label": "वाक्यार्थ", "role": "(सम्पूर्ण अर्थ)", "tier": "vakyartha"},
# #         "position": {"x": 320, "y": Y_VAKYARTHA}
# #     })
    
# #     if vyapara_node_id:
# #         cy_elements.append({
# #             "data": {"id": f"rel_v_{vyapara_node_id}", "source": vyapara_node_id, "target": v_root_id, "type": "maroon", "relation": "मुख्य-विशेष्य"}
# #         })
# #         for kid, krole in noun_karakas:
# #             cy_elements.append({
# #                 "data": {"id": f"rel_k_{kid}", "source": kid, "target": vyapara_node_id, "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}
# #             })
# #         for sid in verb_suffixes:
# #             cy_elements.append({
# #                 "data": {"id": f"rel_s_{sid}", "source": sid, "target": vyapara_node_id, "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}
# #             })

# #     return jsonify(cy_elements)

# # if __name__ == "__main__":
# #     app.run(debug=True, port=5000)


# import re
# import json
# import traceback

# from flask import Flask, render_template_string, request, jsonify

# import database as db

# app = Flask(__name__)

# db.init_db()

# HTML_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
# <meta charset="UTF-8"/>
# <meta name="viewport" content="width=device-width,initial-scale=1"/>
# <title>Sanskrit Shabdabodha Expert Curation Workbench</title>
# <link rel="preconnect" href="https://fonts.googleapis.com"/>
# <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
# <script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.26.0/cytoscape.min.js"></script>
# <script src="https://cdn.jsdelivr.net/npm/cytoscape-edgehandles@4.0.1/cytoscape-edgehandles.min.js"></script>

# <style>
#   :root {
#     --bg:      #F4F6F9;
#     --surface: #FFFFFF;
#     --border:  #DCE2EE;
#     --accent:  #1A56C6;
#     --maroon:  #A0003B;
#     --gray:    #7F8C8D;
#     --text:    #1C2434;
#     --radius:  12px;
#   }
#   * { box-sizing: border-box; margin: 0; padding: 0; }
#   body {
#     font-family: 'Inter', sans-serif;
#     background: var(--bg);
#     color: var(--text);
#     height: 100vh;
#     display: flex;
#     flex-direction: column;
#   }
#   header {
#     background: var(--surface);
#     border-bottom: 1px solid var(--border);
#     padding: 14px 24px;
#     display: flex;
#     justify-content: space-between;
#     align-items: center;
#     flex-wrap: wrap;
#     gap: 10px;
#   }
#   header .title-area h1 {
#     font-size: 18px; font-weight: 600;
#     font-family: 'Noto Sans Devanagari', sans-serif;
#     color: var(--accent);
#   }
#   header .title-area p { font-size: 12px; color: var(--gray); }
#   header .actions { display: flex; gap: 8px; flex-wrap: wrap; }

#   .workspace { flex: 1; display: grid; grid-template-columns: 340px 1fr 300px; overflow: hidden; }
#   .panel {
#     background: var(--surface); border-right: 1px solid var(--border);
#     display: flex; flex-direction: column; overflow-y: auto; padding: 18px;
#   }
#   .panel-right { border-right: none; border-left: 1px solid var(--border); }
#   .canvas-container { position: relative; background: #FAFAFA; height: 100%; width: 100%; }
#   #cy { width: 100%; height: 100%; position: absolute; top: 0; left: 0; z-index: 1; }

#   .tier-bg-label {
#     position: absolute; left: 15px; font-size: 11px; font-weight: 600;
#     text-transform: uppercase; letter-spacing: 0.05em; pointer-events: none;
#     z-index: 0; color: rgba(0,0,0,0.35);
#   }

#   h2 { font-size: 12px; text-transform: uppercase; color: var(--gray); margin-bottom: 10px; letter-spacing: 0.04em; }
#   label { display: block; font-size: 12px; font-weight: 500; margin-bottom: 6px; }
#   textarea, input, select {
#     width: 100%; border: 1px solid var(--border); border-radius: 6px;
#     padding: 8px 10px; font-size: 13px; margin-bottom: 12px; font-family: inherit;
#   }
#   textarea { height: 110px; resize: vertical; font-family: monospace; font-size: 11px; }

#   .btn {
#     background: var(--accent); color: white; border: none; padding: 9px 14px;
#     border-radius: 6px; cursor: pointer; font-weight: 500; font-size: 13px;
#     transition: background 0.15s, opacity .15s;
#   }
#   .btn:hover { background: #1344A3; }
#   .btn-block { width: 100%; margin-bottom: 10px; }
#   .btn-danger { background: #C0392B; }
#   .btn-danger:hover { background: #962D22; }
#   .btn-sec { background: #E4E9F2; color: var(--text); }
#   .btn-sec:hover { background: #D3D9E5; }
#   .btn.active { outline: 2px solid #ffffff88; box-shadow: 0 0 0 2px var(--accent); }
#   .btn:disabled { opacity: .5; cursor: not-allowed; }

#   .example-card {
#     background: #F0F4FC; border: 1px solid #D2E0F9; border-radius: 6px;
#     padding: 9px 10px; margin-bottom: 8px; cursor: pointer; font-size: 13px;
#     font-family: 'Noto Sans Devanagari', sans-serif; color: var(--accent);
#   }
#   .example-card:hover { background: #E2ECFC; }

#   .sentence-card {
#     display: flex; justify-content: space-between; align-items: center; gap: 6px;
#     background: var(--bg); border: 1px solid var(--border); border-radius: 6px;
#     padding: 8px 10px; margin-bottom: 8px; font-size: 13px; cursor: pointer;
#   }
#   .sentence-card:hover { border-color: var(--accent); }
#   .sentence-card.active { border-color: var(--accent); background: #EEF3FF; }
#   .sentence-card .txt {
#     font-family: 'Noto Sans Devanagari', sans-serif; overflow: hidden;
#     text-overflow: ellipsis; white-space: nowrap; flex: 1;
#   }
#   .sentence-card .badge { font-size: 11px; color: var(--gray); flex-shrink: 0; }
#   .sentence-card .badge.verified { color: #2E7D32; }
#   .sentence-card .del { color: #C62828; cursor: pointer; flex-shrink: 0; }

#   .kv-row { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 8px; padding-bottom: 4px; border-bottom: 1px dashed var(--border); }
#   .kv-row span:first-child { color: var(--gray); }

#   .mode-badge {
#     position: absolute; top: 15px; right: 15px; z-index: 10;
#     background: rgba(0,0,0,0.8); color: white; padding: 6px 12px;
#     border-radius: 20px; font-size: 12px; font-weight: 500; pointer-events: none;
#   }
#   .hint-badge {
#     position: absolute; bottom: 15px; left: 15px; z-index: 10;
#     background: rgba(255,255,255,0.92); border: 1px solid var(--border);
#     color: var(--gray); padding: 6px 10px; border-radius: 8px; font-size: 11px;
#     max-width: 320px; pointer-events: none;
#   }
#   #status_line { font-size: 12px; color: var(--gray); margin-top: 10px; min-height: 16px; }

#   /* radial context menu */
#   #radial_menu { display: none; position: fixed; width: 0; height: 0; z-index: 2000; }
#   .radial-btn {
#     position: absolute; width: 84px; height: 30px; margin-left: -42px; margin-top: -15px;
#     border-radius: 15px; border: 1px solid var(--maroon); background: white; color: var(--maroon);
#     font-size: 11px; font-family: 'Noto Sans Devanagari', sans-serif; cursor: pointer;
#     box-shadow: 0 2px 10px rgba(0,0,0,.18); transition: transform .1s, background .1s;
#   }
#   .radial-btn:hover { background: var(--maroon); color: white; transform: scale(1.08); }
#   .radial-center {
#     position: absolute; width: 10px; height: 10px; margin-left: -5px; margin-top: -5px;
#     border-radius: 50%; background: var(--maroon);
#   }
# </style>
# </head>
# <body>

# <header>
#   <div class="title-area">
#     <h1>संस्कृत — Shabdabodha Expert Curation Workbench</h1>
#     <p>Fix relations directly on the graph — drag to connect, drag an arrow to re-target, right-click to relabel.</p>
#   </div>
#   <div class="actions">
#     <button class="btn btn-sec" id="btn_draw" onclick="toggleConnectMode()">Draw Relation (drag node→node)</button>
#     <button class="btn btn-sec" id="btn_relink" onclick="toggleRelinkMode()">Relink Edge (drag arrow→node)</button>
#     <button class="btn btn-sec" id="btn_verify" onclick="toggleVerified()">Mark Verified ✓</button>
#     <button class="btn" onclick="exportDatasetItem()">Export Verified Data</button>
#   </div>
# </header>

# <div class="workspace">
#   <div class="panel">
#     <h2>Add New Sentence</h2>
#     <label>Sentence Label</label>
#     <input type="text" id="sentence_input" placeholder="e.g. रामः वनम् गच्छति।"/>
#     <label>sb_words Model Output</label>
#     <textarea id="json_input" placeholder="(प्रकृ-...)(प्रनि-...)..."></textarea>
#     <button class="btn btn-block" onclick="parseAndSave()">Parse &amp; Save to Database</button>

#     <div class="example-card" onclick="loadExample('rama')">रामः वनम् गच्छति। <span style="color:var(--gray)">(preset)</span></div>
#     <div class="example-card" onclick="loadExample('krishna')">कृष्णः गोकुलात् आगच्छति। <span style="color:var(--gray)">(preset)</span></div>
#     <div class="example-card" onclick="loadExample('devadatta')">देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते। <span style="color:var(--gray)">(preset)</span></div>

#     <h2 style="margin-top:20px;">Saved Sentences (Database)</h2>
#     <div id="sentence_list"><div style="font-size:12px;color:var(--gray)">Nothing saved yet.</div></div>
#     <div id="status_line"></div>
#   </div>

#   <div class="canvas-container">
#     <div class="mode-badge" id="mode_badge">Mode: View &amp; Move Nodes</div>
#     <div class="hint-badge">Left-click a node/edge → edit in the inspector. Right-click a relation → instant relabel from preset list.</div>

#     <div class="tier-bg-label" style="top: 12%;">Step 1 — Pada Level (Words)</div>
#     <div class="tier-bg-label" style="top: 45%;">Step 2 — Padārtha Level (Denoted Meanings)</div>
#     <div class="tier-bg-label" style="top: 80%;">Step 3 — Vākya-ārtha Integration</div>

#     <div id="cy"></div>
#     <div id="radial_menu"></div>
#   </div>

#   <div class="panel panel-right">
#     <h2>Properties Inspector</h2>
#     <div id="inspector_empty" style="color:var(--gray); font-size:13px; font-style:italic;">
#       Click any node or edge to view/edit it. Right-click a relation for the quick picker.
#     </div>

#     <div id="inspector_form" style="display:none;">
#       <div class="kv-row"><span>Element Type</span><span id="ins_type">-</span></div>
#       <div class="kv-row"><span>System ID</span><span id="ins_id">-</span></div>

#       <div id="node_fields" style="display:none;">
#         <label style="margin-top:10px;">Display Label / Text</label>
#         <input type="text" id="ins_label"/>
#         <label>Grammatical Role Namespace</label>
#         <select id="ins_role">
#           <option value="(त्यर्थ)">त्यर्थ (Base Meaning)</option>
#           <option value="(कर्तृ)">कर्तृ (Agent)</option>
#           <option value="(कर्म)">कर्म (Object)</option>
#           <option value="(करण)">करण (Instrument)</option>
#           <option value="(सम्प्रदान)">सम्प्रदान (Recipient)</option>
#           <option value="(अपादान)">अपादान (Ablative)</option>
#           <option value="(अधिकरण)">अधिकरण (Locative)</option>
#           <option value="(व्यापार)">व्यापार (Action/Activity)</option>
#           <option value="(विशेषण)">विशेषण (Modifier)</option>
#           <option value="(प्रथमपुरुष)">प्रथमपुरुष (3rd Person)</option>
#           <option value="(वर्तमानकाल)">वर्तमानकाल (Present Tense)</option>
#           <option value="(एकवचन)">एकवचन (Singular)</option>
#         </select>
#       </div>

#       <div id="edge_fields" style="display:none;">
#         <label style="margin-top:10px;">Relation Type Link</label>
#         <input type="text" id="ins_rel"/>
#         <div class="hint" style="font-size:11px;color:var(--gray);margin-bottom:10px;">Tip: right-click the edge on the graph for a one-click preset picker instead of typing.</div>
#       </div>

#       <button class="btn btn-danger btn-block" style="margin-top:16px;" onclick="deleteSelectedElement()">Delete Element</button>
#     </div>
#   </div>
# </div>

# <script>
# const EXAMPLES = {
#   rama: {
#     sentence: "रामः वनम् गच्छति।",
#     sb_words: "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)"
#   },
#   krishna: {
#     sentence: "कृष्णः गोकुलात् आगच्छति।",
#     sb_words: "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)"
#   },
#   devadatta: {
#     sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
#     sb_words: "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)"
#   }
# };

# const RELATION_PRESETS = [
#   {rel: "प्रकारतानिरूपितविशेष्यता-", type: "maroon"},
#   {rel: "विशेषण-विशेष्य", type: "maroon"},
#   {rel: "मुख्य-विशेष्य", type: "maroon"},
#   {rel: "कर्तृ", type: "maroon"},
#   {rel: "कर्म", type: "maroon"},
#   {rel: "करण", type: "maroon"},
#   {rel: "सम्प्रदान", type: "maroon"},
#   {rel: "अपादान", type: "maroon"},
#   {rel: "अधिकरण", type: "maroon"},
#   {rel: "segment", type: "gray"}
# ];

# let cy = null, eh = null;
# let activeElement = null;
# let drawMode = false, relinkMode = false;
# let currentSentenceId = null;
# let sentenceCache = [];
# let relinkState = null;
# let radialTargetEdgeId = null;

# document.addEventListener("DOMContentLoaded", () => {
#   setupInspectorListeners();
#   document.addEventListener('click', (e) => {
#     const menu = document.getElementById('radial_menu');
#     if (menu.style.display === 'block' && !menu.contains(e.target)) hideRadialMenu();
#   });
#   refreshSentenceList();
# });

# function setStatus(msg) { document.getElementById('status_line').textContent = msg || ''; }

# function loadExample(key) {
#   const ex = EXAMPLES[key];
#   document.getElementById('sentence_input').value = ex.sentence;
#   document.getElementById('json_input').value = ex.sb_words;
# }

# // ── Sentence list (DB-backed) ───────────────────────────────────────────
# async function refreshSentenceList() {
#   const res = await fetch('/api/sentences');
#   sentenceCache = await res.json();
#   const el = document.getElementById('sentence_list');
#   if (!sentenceCache.length) {
#     el.innerHTML = '<div style="font-size:12px;color:var(--gray)">Nothing saved yet.</div>';
#     return;
#   }
#   el.innerHTML = '';
#   sentenceCache.forEach(s => {
#     const div = document.createElement('div');
#     div.className = 'sentence-card' + (s.id === currentSentenceId ? ' active' : '');
#     div.innerHTML = `<span class="txt" onclick="loadSentence(${s.id})">${s.text || ('sentence ' + s.id)}</span>
#                       <span class="badge ${s.verified ? 'verified' : ''}">${s.verified ? '✓' : ''}</span>
#                       <span class="del" onclick="deleteSentenceCard(${s.id}, event)">✕</span>`;
#     el.appendChild(div);
#   });
# }

# async function deleteSentenceCard(id, ev) {
#   ev.stopPropagation();
#   if (!confirm('Delete this sentence and everything an expert has fixed on it?')) return;
#   await fetch(`/api/sentences/${id}`, {method: 'DELETE'});
#   if (currentSentenceId === id) {
#     currentSentenceId = null;
#     document.getElementById('cy').innerHTML = '';
#     if (cy) { cy.destroy(); cy = null; }
#   }
#   refreshSentenceList();
# }

# async function parseAndSave() {
#   const sentence = document.getElementById('sentence_input').value.trim();
#   const sbWords = document.getElementById('json_input').value.trim();
#   if (!sbWords) { setStatus('Paste sb_words output first.'); return; }
#   setStatus('Parsing & saving…');
#   try {
#     const res = await fetch('/api/sentences', {
#       method: 'POST', headers: {'Content-Type': 'application/json'},
#       body: JSON.stringify({sentence, sb_words: sbWords})
#     });
#     const payload = await res.json();
#     if (payload.error) throw new Error(payload.error);
#     setStatus('Saved to database.');
#     document.getElementById('sentence_input').value = '';
#     document.getElementById('json_input').value = '';
#     currentSentenceId = payload.id;
#     renderGraph(payload.elements);
#     refreshSentenceList();
#   } catch (e) {
#     setStatus('Error: ' + e.message);
#   }
# }

# async function loadSentence(id) {
#   setStatus('Loading…');
#   try {
#     const res = await fetch(`/api/sentences/${id}/elements`);
#     const elements = await res.json();
#     currentSentenceId = id;
#     renderGraph(elements);
#     setStatus('Loaded from database.');
#     refreshSentenceList();
#   } catch (e) {
#     setStatus('Error: ' + e.message);
#   }
# }

# async function toggleVerified() {
#   if (!currentSentenceId) { setStatus('Load a sentence first.'); return; }
#   const s = sentenceCache.find(x => x.id === currentSentenceId);
#   const next = !(s && s.verified);
#   await fetch(`/api/sentences/${currentSentenceId}/verify`, {
#     method: 'POST', headers: {'Content-Type': 'application/json'},
#     body: JSON.stringify({verified: next})
#   });
#   refreshSentenceList();
# }

# // ── Persistence helpers ─────────────────────────────────────────────────
# function persistNewElement(el) {
#   if (!currentSentenceId) return;
#   fetch(`/api/sentences/${currentSentenceId}/elements`, {
#     method: 'POST', headers: {'Content-Type': 'application/json'},
#     body: JSON.stringify({element: el})
#   });
# }

# function persistPatch(elementId, patch) {
#   if (!currentSentenceId) return;
#   fetch(`/api/sentences/${currentSentenceId}/elements/${elementId}`, {
#     method: 'PUT', headers: {'Content-Type': 'application/json'},
#     body: JSON.stringify(patch)
#   });
# }

# function persistDelete(elementId) {
#   if (!currentSentenceId) return;
#   fetch(`/api/sentences/${currentSentenceId}/elements/${elementId}`, {method: 'DELETE'});
# }

# // ── Inspector ────────────────────────────────────────────────────────────
# function setupInspectorListeners() {
#   document.getElementById('ins_label').addEventListener('blur', (e) => {
#     if (activeElement && activeElement.isNode()) {
#       activeElement.data('label', e.target.value);
#       persistPatch(activeElement.id(), {data: {label: e.target.value}});
#     }
#   });
#   document.getElementById('ins_role').addEventListener('change', (e) => {
#     if (activeElement && activeElement.isNode()) {
#       activeElement.data('role', e.target.value);
#       persistPatch(activeElement.id(), {data: {role: e.target.value}});
#     }
#   });
#   document.getElementById('ins_rel').addEventListener('blur', (e) => {
#     if (activeElement && activeElement.isEdge()) {
#       activeElement.data('relation', e.target.value);
#       persistPatch(activeElement.id(), {data: {relation: e.target.value}});
#     }
#   });
# }

# function showInspector(elem) {
#   document.getElementById('inspector_empty').style.display = 'none';
#   document.getElementById('inspector_form').style.display = 'block';

#   const isNode = elem.isNode();
#   document.getElementById('ins_type').textContent = isNode ? "Node Element" : "Relation Line";
#   document.getElementById('ins_id').textContent = elem.id();

#   if (isNode) {
#     document.getElementById('node_fields').style.display = 'block';
#     document.getElementById('edge_fields').style.display = 'none';
#     document.getElementById('ins_label').value = elem.data('label') || '';
#     let currentRole = elem.data('role') || '';
#     if (currentRole && !currentRole.startsWith('(')) currentRole = `(${currentRole})`;
#     document.getElementById('ins_role').value = currentRole || '(त्यर्थ)';
#   } else {
#     document.getElementById('node_fields').style.display = 'none';
#     document.getElementById('edge_fields').style.display = 'block';
#     document.getElementById('ins_rel').value = elem.data('relation') || '';
#   }
# }

# function deleteSelectedElement() {
#   if (!activeElement) return;
#   persistDelete(activeElement.id());
#   cy.remove(activeElement);
#   activeElement = null;
#   document.getElementById('inspector_empty').style.display = 'block';
#   document.getElementById('inspector_form').style.display = 'none';
# }

# function exportDatasetItem() {
#   if (!currentSentenceId) { setStatus('Load a sentence first.'); return; }
#   window.location = `/api/sentences/${currentSentenceId}/export`;
# }

# // ── Graph rendering ──────────────────────────────────────────────────────
# function renderGraph(elements) {
#   if (cy) cy.destroy();
#   activeElement = null;
#   document.getElementById('inspector_empty').style.display = 'block';
#   document.getElementById('inspector_form').style.display = 'none';
#   drawMode = false; relinkMode = false; relinkState = null;
#   updateModeBadge();

#   cy = cytoscape({
#     container: document.getElementById('cy'),
#     elements: elements,
#     style: [
#       { selector: 'node', style: {
#           'label': 'data(label)', 'text-valign': 'center', 'text-halign': 'center',
#           'font-size': '12px', 'background-color': '#D5E8D4', 'border-width': 1.5,
#           'border-color': '#82B366', 'width': 90, 'height': 40,
#           'shape': 'round-rectangle', 'padding': '10px'
#       }},
#       { selector: 'node[tier="pada"]', style: {
#           'background-color': '#D6E4F0', 'border-color': '#5B9BD5', 'font-weight': 'bold'
#       }},
#       { selector: 'node[tier="vakyartha"]', style: {
#           'background-color': '#FFD7D7', 'border-color': '#C0504D', 'shape': 'ellipse'
#       }},
#       { selector: 'node.ghost-node', style: {
#           'background-color': 'transparent', 'border-width': 0, 'width': 1, 'height': 1, 'label': ''
#       }},
#       { selector: 'edge', style: {
#           'width': 2, 'line-color': '#7F8C8D', 'target-arrow-color': '#7F8C8D',
#           'target-arrow-shape': 'triangle', 'curve-style': 'bezier', 'control-point-step-size': 40
#       }},
#       { selector: 'edge[type="maroon"]', style: {
#           'line-color': '#A0003B', 'target-arrow-color': '#A0003B', 'label': 'data(relation)',
#           'font-size': '9px', 'text-background-opacity': 1, 'text-background-color': '#ffffff',
#           'text-background-padding': '3px', 'text-background-shape': 'round-rectangle'
#       }},
#       { selector: '.eh-handle', style: {
#           'background-color': '#A0003B', 'width': 12, 'height': 12, 'shape': 'ellipse'
#       }},
#       { selector: '.eh-preview, .eh-ghost-edge', style: {
#           'line-color': '#A0003B', 'target-arrow-color': '#A0003B', 'target-arrow-shape': 'triangle'
#       }}
#     ],
#     layout: { name: 'preset' }
#   });

#   eh = cy.edgehandles({
#     snap: true,
#     canConnect: (sourceNode, targetNode) =>
#       sourceNode.id() !== targetNode.id() &&
#       sourceNode.data('tier') !== 'pada' && targetNode.data('tier') !== 'pada',
#     edgeParams: () => ({ data: { type: 'maroon', relation: 'प्रकारतानिरूपितविशेष्यता-' } })
#   });
#   eh.disable();

#   cy.on('ehcomplete', (event, sourceNode, targetNode, addedEdge) => {
#     persistNewElement(addedEdge.json());
#     const box = document.getElementById('cy').getBoundingClientRect();
#     const pan = cy.pan(), zoom = cy.zoom();
#     const midX = (sourceNode.position('x') + targetNode.position('x')) / 2;
#     const midY = (sourceNode.position('y') + targetNode.position('y')) / 2;
#     radialTargetEdgeId = addedEdge.id();
#     showRadialMenu(box.left + midX * zoom + pan.x, box.top + midY * zoom + pan.y);
#   });

#   cy.on('tap', (evt) => {
#     if (evt.target === cy) {
#       activeElement = null;
#       document.getElementById('inspector_empty').style.display = 'block';
#       document.getElementById('inspector_form').style.display = 'none';
#       return;
#     }
#     if (evt.target.hasClass && evt.target.hasClass('ghost-node')) return;
#     activeElement = evt.target;
#     showInspector(activeElement);
#   });

#   cy.on('dragfree', 'node', (evt) => {
#     const n = evt.target;
#     if (n.hasClass('ghost-node')) return;
#     persistPatch(n.id(), {position: n.position()});
#   });

#   // Right-click / long-press → radial relation picker
#   cy.on('cxttap', 'edge', (evt) => {
#     if (evt.originalEvent) evt.originalEvent.preventDefault();
#     radialTargetEdgeId = evt.target.id();
#     showRadialMenu(evt.originalEvent.clientX, evt.originalEvent.clientY);
#   });

#   // Relink mode: mousedown on an edge detaches it into a draggable "ghost" line
#   cy.on('mousedown', 'edge', (evt) => {
#     if (!relinkMode) return;
#     const edge = evt.target;
#     const data = Object.assign({}, edge.data());
#     relinkState = { origId: edge.id(), data: data, sourceId: data.source };
#     cy.remove(edge);
#     cy.add({ group: 'nodes', data: { id: '__ghost__' }, position: evt.position, classes: 'ghost-node', grabbable: false });
#     cy.add({ group: 'edges', data: { id: '__ghost_edge__', source: relinkState.sourceId, target: '__ghost__', type: data.type, relation: data.relation } });
#   });

#   cy.on('mousemove', (evt) => {
#     if (!relinkMode || !relinkState) return;
#     const ghost = cy.getElementById('__ghost__');
#     if (ghost.nonempty()) ghost.position(evt.position);
#   });

#   cy.on('mouseup', (evt) => {
#     if (!relinkMode || !relinkState) return;
#     const pointer = evt.position;
#     let targetNode = null;
#     cy.nodes().not('.ghost-node').forEach(n => {
#       const bb = n.boundingBox();
#       if (pointer.x >= bb.x1 && pointer.x <= bb.x2 && pointer.y >= bb.y1 && pointer.y <= bb.y2) targetNode = n;
#     });
#     cy.remove(cy.getElementById('__ghost_edge__'));
#     cy.remove(cy.getElementById('__ghost__'));

#     if (targetNode && targetNode.id() !== relinkState.sourceId && targetNode.data('tier') !== 'pada') {
#       const newData = Object.assign({}, relinkState.data, { target: targetNode.id() });
#       cy.add({ group: 'edges', data: newData });
#       persistPatch(relinkState.origId, { data: { target: targetNode.id() } });
#       setStatus('Relation re-targeted.');
#     } else {
#       cy.add({ group: 'edges', data: relinkState.data });
#       if (targetNode) setStatus('Cannot relink to a Pada-level node.');
#     }
#     relinkState = null;
#   });
# }

# // ── Modes ─────────────────────────────────────────────────────────────
# function toggleConnectMode() {
#   if (!cy) { setStatus('Load a sentence first.'); return; }
#   drawMode = !drawMode;
#   if (drawMode && relinkMode) { relinkMode = false; }
#   if (drawMode) eh.enable(); else eh.disable();
#   updateModeBadge();
# }

# function toggleRelinkMode() {
#   if (!cy) { setStatus('Load a sentence first.'); return; }
#   relinkMode = !relinkMode;
#   if (relinkMode && drawMode) { drawMode = false; eh.disable(); }
#   updateModeBadge();
# }

# function updateModeBadge() {
#   const badge = document.getElementById('mode_badge');
#   const drawBtn = document.getElementById('btn_draw');
#   const relinkBtn = document.getElementById('btn_relink');
#   drawBtn.classList.toggle('active', drawMode);
#   relinkBtn.classList.toggle('active', relinkMode);
#   if (drawMode) {
#     badge.textContent = "Mode: Draw Relation — drag from one node to another";
#     badge.style.background = "#A0003B";
#   } else if (relinkMode) {
#     badge.textContent = "Mode: Relink Edge — grab an arrow and drop it on a new node";
#     badge.style.background = "#1A56C6";
#   } else {
#     badge.textContent = "Mode: View & Move Nodes";
#     badge.style.background = "rgba(0,0,0,0.8)";
#   }
# }

# // ── Radial context menu ───────────────────────────────────────────────
# function showRadialMenu(x, y) {
#   const menu = document.getElementById('radial_menu');
#   menu.innerHTML = '<div class="radial-center"></div>';
#   const n = RELATION_PRESETS.length;
#   const radius = 105;
#   RELATION_PRESETS.forEach((p, i) => {
#     const angle = (2 * Math.PI * i / n) - Math.PI / 2;
#     const bx = radius * Math.cos(angle);
#     const by = radius * Math.sin(angle);
#     const btn = document.createElement('button');
#     btn.className = 'radial-btn';
#     btn.textContent = p.rel;
#     btn.style.left = bx + 'px';
#     btn.style.top = by + 'px';
#     btn.onclick = (ev) => { ev.stopPropagation(); applyRadialChoice(p); };
#     menu.appendChild(btn);
#   });
#   menu.style.left = x + 'px';
#   menu.style.top = y + 'px';
#   menu.style.display = 'block';
# }

# function hideRadialMenu() {
#   document.getElementById('radial_menu').style.display = 'none';
#   radialTargetEdgeId = null;
# }

# function applyRadialChoice(p) {
#   const edge = cy.getElementById(radialTargetEdgeId);
#   if (edge && edge.nonempty()) {
#     edge.data('relation', p.rel);
#     edge.data('type', p.type);
#     persistPatch(radialTargetEdgeId, { data: { relation: p.rel, type: p.type } });
#     if (activeElement && activeElement.id() === radialTargetEdgeId) showInspector(activeElement);
#     setStatus('Relation set to ' + p.rel + '.');
#   }
#   hideRadialMenu();
# }

# document.addEventListener('contextmenu', (e) => {
#   if (e.target.closest && e.target.closest('#cy')) e.preventDefault();
# });
# </script>
# </body>
# </html>
# """


# def build_cytoscape_elements(sb_words_str):
#     """Parse raw sb_words model output into a Cytoscape.js elements list
#     (Step 1 Pada / Step 2 Padartha / Step 3 Vakyartha, with gray segmentation
#     edges and maroon semantic edges)."""
#     sb_str = (sb_words_str or "").replace("\\n", "\n")
#     entries = [w.strip() for w in sb_str.split("\n") if w.strip()]
#     if not entries:
#         raise ValueError("No valid sb_words entries found in the input.")

#     cy_elements = []
#     Y_PADA, Y_PADARTHA, Y_VAKYARTHA = 60, 240, 420
#     X_GAP = 160

#     node_index = 0
#     vyapara_node_id = None
#     verb_suffixes = []
#     noun_karakas = []

#     KARAKA_ROLES = {"कर्तृ", "कर्म", "अपादान", "अधिकरण", "विशेषण", "करण", "सम्प्रदान"}
#     SUFFIX_ROLES = {"प्रथमपुरुष", "मध्यमपुरुष", "उत्तमपुरुष",
#                      "वर्तमानकाल", "भूतकाल", "भविष्यकाल",
#                      "एकवचन", "द्विवचन", "बहुवचन"}

#     for w_idx, entry in enumerate(entries):
#         tokens = re.findall(r'\(([^)]+)\)', entry)
#         if not tokens:
#             continue

#         word_label = f"word_{w_idx}"
#         for t in tokens:
#             if "प्रनि-त्यर्थ-" in t:
#                 try:
#                     word_label = t.split("प्रनि-त्यर्थ-")[1].split("_")[0]
#                 except IndexError:
#                     pass
#                 break
#             if "प्रनि-व्यापार" in t:
#                 try:
#                     word_label = t.split("प्रकृ-")[1].split("_")[0]
#                 except IndexError:
#                     pass

#         pada_id = f"pada_{w_idx}"
#         x_pos = 120 + (w_idx * X_GAP * 2)
#         cy_elements.append({
#             "data": {"id": pada_id, "label": word_label, "tier": "pada"},
#             "position": {"x": x_pos, "y": Y_PADA}
#         })

#         sub_count = len(tokens)
#         for s_idx, tok in enumerate(tokens):
#             parts = tok.split("_")
#             prakriti = next((x[6:] for x in parts if x.startswith("प्रकृ-")), "")
#             role = next((x[6:] for x in parts
#                          if x.startswith("प्रनि-") and not x.startswith("प्रनि-त्यर्थ-")), "त्यर्थ")
#             if "प्रनि-त्यर्थ-" in tok:
#                 role = "त्यर्थ"

#             node_id = f"node_{node_index}"
#             node_index += 1
#             display_role = f"({role})"
#             if role != "त्यर्थ":
#                 display_label = prakriti
#             else:
#                 try:
#                     display_label = tok.split("प्रनि-त्यर्थ-")[1].split("_")[0]
#                 except IndexError:
#                     display_label = prakriti

#             denom = max(1, sub_count - 1)
#             sub_x = x_pos - 80 + (s_idx * (160 / denom))

#             cy_elements.append({
#                 "data": {"id": node_id, "label": display_label, "role": display_role, "tier": "padartha"},
#                 "position": {"x": sub_x, "y": Y_PADARTHA}
#             })
#             cy_elements.append({
#                 "data": {"id": f"edge_seg_{node_id}", "source": pada_id, "target": node_id,
#                          "type": "gray", "relation": "segment"}
#             })

#             if "व्यापार" in role:
#                 vyapara_node_id = node_id
#             elif role in KARAKA_ROLES:
#                 noun_karakas.append((node_id, role))
#             elif role in SUFFIX_ROLES:
#                 verb_suffixes.append(node_id)

#     padartha_xs = [el["position"]["x"] for el in cy_elements if el["data"].get("tier") == "padartha"]
#     center_x = (min(padartha_xs) + max(padartha_xs)) / 2 if padartha_xs else 320

#     v_root_id = "vakyartha_root"
#     cy_elements.append({
#         "data": {"id": v_root_id, "label": "वाक्यार्थ", "role": "(सम्पूर्ण अर्थ)", "tier": "vakyartha"},
#         "position": {"x": center_x, "y": Y_VAKYARTHA}
#     })

#     if vyapara_node_id:
#         cy_elements.append({
#             "data": {"id": f"rel_v_{vyapara_node_id}", "source": vyapara_node_id, "target": v_root_id,
#                      "type": "maroon", "relation": "मुख्य-विशेष्य"}
#         })
#         for kid, krole in noun_karakas:
#             cy_elements.append({
#                 "data": {"id": f"rel_k_{kid}", "source": kid, "target": vyapara_node_id,
#                          "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}
#             })
#         for sid in verb_suffixes:
#             cy_elements.append({
#                 "data": {"id": f"rel_s_{sid}", "source": sid, "target": vyapara_node_id,
#                          "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}
#             })

#     return cy_elements


# @app.route("/")
# def index():
#     return render_template_string(HTML_TEMPLATE)


# # ── Sentences ────────────────────────────────────────────────────────────
# @app.route("/api/sentences", methods=["GET"])
# def api_list_sentences():
#     return jsonify(db.list_sentences())


# @app.route("/api/sentences", methods=["POST"])
# def api_create_sentence():
#     try:
#         body = request.get_json(force=True)
#         sentence_text = body.get("sentence", "")
#         sb_words = body.get("sb_words", "")
#         elements = build_cytoscape_elements(sb_words)
#         sentence_id = db.create_sentence(sentence_text, sb_words)
#         db.bulk_insert_elements(sentence_id, elements)
#         return jsonify({"id": sentence_id, "elements": elements})
#     except Exception as e:
#         traceback.print_exc()
#         return jsonify({"error": str(e)}), 400


# @app.route("/api/sentences/<int:sentence_id>", methods=["DELETE"])
# def api_delete_sentence(sentence_id):
#     db.delete_sentence(sentence_id)
#     return jsonify({"ok": True})


# @app.route("/api/sentences/<int:sentence_id>/elements", methods=["GET"])
# def api_get_elements(sentence_id):
#     return jsonify(db.get_elements(sentence_id))


# @app.route("/api/sentences/<int:sentence_id>/verify", methods=["POST"])
# def api_verify_sentence(sentence_id):
#     body = request.get_json(force=True)
#     db.set_verified(sentence_id, bool(body.get("verified", True)))
#     return jsonify({"ok": True})


# @app.route("/api/sentences/<int:sentence_id>/export", methods=["GET"])
# def api_export_sentence(sentence_id):
#     s = db.get_sentence(sentence_id)
#     if s is None:
#         return jsonify({"error": "sentence not found"}), 404
#     elements = db.get_elements(sentence_id)
#     payload = {
#         "sentence": s["text"],
#         "verified": bool(s["verified"]),
#         "raw_sb_words": s["raw_sb_words"],
#         "elements": elements,
#     }
#     return jsonify(payload)


# # ── Elements (nodes & edges) — the graph-direct editing surface ─────────
# @app.route("/api/sentences/<int:sentence_id>/elements", methods=["POST"])
# def api_add_element(sentence_id):
#     try:
#         body = request.get_json(force=True)
#         el = body.get("element")
#         if not el or "data" not in el or "id" not in el["data"]:
#             return jsonify({"error": "element.data.id is required"}), 400
#         db.upsert_element(sentence_id, el)
#         return jsonify({"ok": True})
#     except Exception as e:
#         traceback.print_exc()
#         return jsonify({"error": str(e)}), 400


# @app.route("/api/sentences/<int:sentence_id>/elements/<element_id>", methods=["PUT"])
# def api_patch_element(sentence_id, element_id):
#     try:
#         body = request.get_json(force=True)
#         if "data" in body and body["data"] is not None:
#             db.patch_element_data(sentence_id, element_id, body["data"])
#         if "position" in body and body["position"] is not None:
#             db.patch_element_position(sentence_id, element_id, body["position"])
#         return jsonify({"ok": True})
#     except Exception as e:
#         traceback.print_exc()
#         return jsonify({"error": str(e)}), 400


# @app.route("/api/sentences/<int:sentence_id>/elements/<element_id>", methods=["DELETE"])
# def api_delete_element(sentence_id, element_id):
#     db.delete_element(sentence_id, element_id)
#     return jsonify({"ok": True})


# if __name__ == "__main__":
#     app.run(debug=False, port=5000)


import re
import json
import traceback

from flask import Flask, render_template_string, request, jsonify

import database_2 as db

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
<script src="https://cdn.jsdelivr.net/npm/cytoscape-edgehandles@4.0.1/cytoscape-edgehandles.min.js"></script>

<style>
  :root {
    --bg:      #F4F6F9;
    --surface: #FFFFFF;
    --border:  #DCE2EE;
    --accent:  #1A56C6;
    --maroon:  #A0003B;
    --gray:    #7F8C8D;
    --text:    #1C2434;
    --radius:  12px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', sans-serif;
    background: var(--bg);
    color: var(--text);
    height: 100vh;
    display: flex;
    flex-direction: column;
  }
  header {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 14px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
  }
  header .title-area h1 {
    font-size: 18px; font-weight: 600;
    font-family: 'Noto Sans Devanagari', sans-serif;
    color: var(--accent);
  }
  header .title-area p { font-size: 12px; color: var(--gray); }
  header .actions { display: flex; gap: 8px; flex-wrap: wrap; }

  .workspace { flex: 1; display: grid; grid-template-columns: 340px 1fr 300px; overflow: hidden; }
  .panel {
    background: var(--surface); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; overflow-y: auto; padding: 18px;
  }
  .panel-right { border-right: none; border-left: 1px solid var(--border); }
  .canvas-container { position: relative; background: #FAFAFA; height: 100%; width: 100%; }
  #cy { width: 100%; height: 100%; position: absolute; top: 0; left: 0; z-index: 1; }

  .tier-bg-label {
    position: absolute; left: 15px; font-size: 11px; font-weight: 600;
    text-transform: uppercase; letter-spacing: 0.05em; pointer-events: none;
    z-index: 0; color: rgba(0,0,0,0.35);
  }

  h2 { font-size: 12px; text-transform: uppercase; color: var(--gray); margin-bottom: 10px; letter-spacing: 0.04em; }
  label { display: block; font-size: 12px; font-weight: 500; margin-bottom: 6px; }
  textarea, input, select {
    width: 100%; border: 1px solid var(--border); border-radius: 6px;
    padding: 8px 10px; font-size: 13px; margin-bottom: 12px; font-family: inherit;
  }
  textarea { height: 110px; resize: vertical; font-family: monospace; font-size: 11px; }

  .btn {
    background: var(--accent); color: white; border: none; padding: 9px 14px;
    border-radius: 6px; cursor: pointer; font-weight: 500; font-size: 13px;
    transition: background 0.15s, opacity .15s;
  }
  .btn:hover { background: #1344A3; }
  .btn-block { width: 100%; margin-bottom: 10px; }
  .btn-danger { background: #C0392B; }
  .btn-danger:hover { background: #962D22; }
  .btn-sec { background: #E4E9F2; color: var(--text); }
  .btn-sec:hover { background: #D3D9E5; }
  .btn.active { outline: 2px solid #ffffff88; box-shadow: 0 0 0 2px var(--accent); }
  .btn:disabled { opacity: .5; cursor: not-allowed; }

  .example-card {
    background: #F0F4FC; border: 1px solid #D2E0F9; border-radius: 6px;
    padding: 9px 10px; margin-bottom: 8px; cursor: pointer; font-size: 13px;
    font-family: 'Noto Sans Devanagari', sans-serif; color: var(--accent);
  }
  .example-card:hover { background: #E2ECFC; }

  .sentence-card {
    display: flex; justify-content: space-between; align-items: center; gap: 6px;
    background: var(--bg); border: 1px solid var(--border); border-radius: 6px;
    padding: 8px 10px; margin-bottom: 8px; font-size: 13px; cursor: pointer;
  }
  .sentence-card:hover { border-color: var(--accent); }
  .sentence-card.active { border-color: var(--accent); background: #EEF3FF; }
  .sentence-card .txt {
    font-family: 'Noto Sans Devanagari', sans-serif; overflow: hidden;
    text-overflow: ellipsis; white-space: nowrap; flex: 1;
  }
  .sentence-card .badge { font-size: 11px; color: var(--gray); flex-shrink: 0; }
  .sentence-card .badge.verified { color: #2E7D32; }
  .sentence-card .del { color: #C62828; cursor: pointer; flex-shrink: 0; }

  .kv-row { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 8px; padding-bottom: 4px; border-bottom: 1px dashed var(--border); }
  .kv-row span:first-child { color: var(--gray); }

  .mode-badge {
    position: absolute; top: 15px; right: 15px; z-index: 10;
    background: rgba(0,0,0,0.8); color: white; padding: 6px 12px;
    border-radius: 20px; font-size: 12px; font-weight: 500; pointer-events: none;
  }
  .hint-badge {
    position: absolute; bottom: 15px; left: 15px; z-index: 10;
    background: rgba(255,255,255,0.92); border: 1px solid var(--border);
    color: var(--gray); padding: 6px 10px; border-radius: 8px; font-size: 11px;
    max-width: 320px; pointer-events: none;
  }
  #status_line { font-size: 12px; color: var(--gray); margin-top: 10px; min-height: 16px; }

  /* radial context menu */
  #radial_menu { display: none; position: fixed; width: 0; height: 0; z-index: 2000; }
  .radial-btn {
    position: absolute; width: 84px; height: 30px; margin-left: -42px; margin-top: -15px;
    border-radius: 15px; border: 1px solid var(--maroon); background: white; color: var(--maroon);
    font-size: 11px; font-family: 'Noto Sans Devanagari', sans-serif; cursor: pointer;
    box-shadow: 0 2px 10px rgba(0,0,0,.18); transition: transform .1s, background .1s;
  }
  .radial-btn:hover { background: var(--maroon); color: white; transform: scale(1.08); }
  .radial-center {
    position: absolute; width: 10px; height: 10px; margin-left: -5px; margin-top: -5px;
    border-radius: 50%; background: var(--maroon);
  }
</style>
</head>
<body>

<header>
  <div class="title-area">
    <h1>संस्कृत — Shabdabodha Expert Curation Workbench</h1>
    <p>Fix relations directly on the graph — drag to connect, drag an arrow to re-target, right-click to relabel.</p>
  </div>
  <div class="actions">
    <button class="btn btn-sec" id="btn_draw" onclick="toggleConnectMode()">Draw Relation (drag node→node)</button>
    <button class="btn btn-sec" id="btn_relink" onclick="toggleRelinkMode()">Relink Edge (drag arrow→node)</button>
    <button class="btn btn-sec" id="btn_verify" onclick="toggleVerified()">Mark Verified ✓</button>
    <button class="btn" onclick="exportDatasetItem()">Export Verified Data</button>
  </div>
</header>

<div class="workspace">
  <div class="panel">
    <h2>Add New Sentence</h2>
    <label>Sentence Label</label>
    <input type="text" id="sentence_input" placeholder="e.g. रामः वनम् गच्छति।"/>
    <label>sb_words Model Output</label>
    <textarea id="json_input" placeholder="(प्रकृ-...)(प्रनि-...)..."></textarea>
    <button class="btn btn-block" onclick="parseAndSave()">Parse &amp; Save to Database</button>

    <div class="example-card" onclick="loadExample('rama')">रामः वनम् गच्छति। <span style="color:var(--gray)">(preset)</span></div>
    <div class="example-card" onclick="loadExample('krishna')">कृष्णः गोकुलात् आगच्छति। <span style="color:var(--gray)">(preset)</span></div>
    <div class="example-card" onclick="loadExample('devadatta')">देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते। <span style="color:var(--gray)">(preset)</span></div>

    <h2 style="margin-top:20px;">Saved Sentences (Database)</h2>
    <div id="sentence_list"><div style="font-size:12px;color:var(--gray)">Nothing saved yet.</div></div>
    <div id="status_line"></div>
  </div>

  <div class="canvas-container">
    <div class="mode-badge" id="mode_badge">Mode: View &amp; Move Nodes</div>
    <div class="hint-badge">Left-click a node/edge → edit in the inspector. Right-click a relation → instant relabel from preset list.</div>

    <div class="tier-bg-label" style="top: 12%;">Step 1 — Pada Level (Words)</div>
    <div class="tier-bg-label" style="top: 45%;">Step 2 — Padārtha Level (Denoted Meanings)</div>
    <div class="tier-bg-label" style="top: 80%;">Step 3 — Vākya-ārtha Integration</div>

    <div id="cy"></div>
    <div id="radial_menu"></div>
  </div>

  <div class="panel panel-right">
    <h2>Properties Inspector</h2>
    <div id="inspector_empty" style="color:var(--gray); font-size:13px; font-style:italic;">
      Click any node or edge to view/edit it. Right-click a relation for the quick picker.
    </div>

    <div id="inspector_form" style="display:none;">
      <div class="kv-row"><span>Element Type</span><span id="ins_type">-</span></div>
      <div class="kv-row"><span>System ID</span><span id="ins_id">-</span></div>

      <div id="node_fields" style="display:none;">
        <label style="margin-top:10px;">Display Label / Text</label>
        <input type="text" id="ins_label"/>
        <label>Grammatical Role Namespace</label>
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
        <label style="margin-top:10px;">Relation Type Link</label>
        <input type="text" id="ins_rel"/>
        <div class="hint" style="font-size:11px;color:var(--gray);margin-bottom:10px;">Tip: right-click the edge on the graph for a one-click preset picker instead of typing.</div>
      </div>

      <button class="btn btn-danger btn-block" style="margin-top:16px;" onclick="deleteSelectedElement()">Delete Element</button>
    </div>
  </div>
</div>

<script>
const EXAMPLES = {
  rama: {
    sentence: "रामः वनम् गच्छति।",
    sb_words: "(प्रकृ-राम_प्रनि-त्यर्थ-राम_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वन_प्रनि-त्यर्थ-वन_वि)(प्रकृ-अम्_प्रनि-कर्म_वि)\\n(प्रकृ-गम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)"
  },
  krishna: {
    sentence: "कृष्णः गोकुलात् आगच्छति।",
    sb_words: "(प्रकृ-कृष्ण_प्रनि-त्यर्थ-कृष्ण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-गोकुल_प्रनि-त्यर्थ-गोकुल_वि)(प्रकृ-ङसि_प्रनि-अपादान_वि)\\n(प्रकृ-आगम्_प्रनि-व्यापार_वि)(प्रकृ-ति_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ति_प्रनि-वर्तमानकाल_वि)(प्रकृ-ति_प्रनि-एकवचन_वि)"
  },
  devadatta: {
    sentence: "देवदत्तः वैयाकरणेषु श्रेष्ठः वर्तते।",
    sb_words: "(प्रकृ-देवदत्त_प्रनि-त्यर्थ-देवदत्त_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वैयाकरण_प्रनि-त्यर्थ-वैयाकरण_वि)(प्रकृ-सुप्_प्रनि-अधिकरण_वि)\\n(प्रकृ-श्रेष्ठ_प्रनि-विशेषण_वि)(प्रकृ-सु_प्रनि-कर्तृ_वि)\\n(प्रकृ-वृत्_प्रनि-व्यापार_वि)(प्रकृ-ते_प्रनि-प्रथमपुरुष_वि)(प्रकृ-ते_प्रनि-वर्तमानकाल_वि)(प्रकृ-ते_प्रनि-एकवचन_वि)"
  }
};

const RELATION_PRESETS = [
  {rel: "प्रकारतानिरूपितविशेष्यता-", type: "maroon"},
  {rel: "विशेषण-विशेष्य", type: "maroon"},
  {rel: "मुख्य-विशेष्य", type: "maroon"},
  {rel: "कर्तृ", type: "maroon"},
  {rel: "कर्म", type: "maroon"},
  {rel: "करण", type: "maroon"},
  {rel: "सम्प्रदान", type: "maroon"},
  {rel: "अपादान", type: "maroon"},
  {rel: "अधिकरण", type: "maroon"},
  {rel: "segment", type: "gray"}
];

let cy = null, eh = null, ehAvailable = false;
let activeElement = null;
let drawMode = false, relinkMode = false;
let currentSentenceId = null;
let sentenceCache = [];
let relinkState = null;
let radialTargetEdgeId = null;

window.addEventListener('error', (e) => {
  setStatus('Script error: ' + e.message + ' — please refresh and try again.');
});

document.addEventListener("DOMContentLoaded", () => {
  setupInspectorListeners();
  document.addEventListener('click', (e) => {
    const menu = document.getElementById('radial_menu');
    if (menu.style.display === 'block' && !menu.contains(e.target)) hideRadialMenu();
  });
  refreshSentenceList();
});

function setStatus(msg) { document.getElementById('status_line').textContent = msg || ''; }

function loadExample(key) {
  const ex = EXAMPLES[key];
  document.getElementById('sentence_input').value = ex.sentence;
  document.getElementById('json_input').value = ex.sb_words;
}

// ── Sentence list (DB-backed) ───────────────────────────────────────────
async function refreshSentenceList() {
  const res = await fetch('/api/sentences');
  sentenceCache = await res.json();
  const el = document.getElementById('sentence_list');
  if (!sentenceCache.length) {
    el.innerHTML = '<div style="font-size:12px;color:var(--gray)">Nothing saved yet.</div>';
    return;
  }
  el.innerHTML = '';
  sentenceCache.forEach(s => {
    const div = document.createElement('div');
    div.className = 'sentence-card' + (s.id === currentSentenceId ? ' active' : '');
    div.innerHTML = `<span class="txt" onclick="loadSentence(${s.id})">${s.text || ('sentence ' + s.id)}</span>
                      <span class="badge ${s.verified ? 'verified' : ''}">${s.verified ? '✓' : ''}</span>
                      <span class="del" onclick="deleteSentenceCard(${s.id}, event)">✕</span>`;
    el.appendChild(div);
  });
}

async function deleteSentenceCard(id, ev) {
  ev.stopPropagation();
  if (!confirm('Delete this sentence and everything an expert has fixed on it?')) return;
  await fetch(`/api/sentences/${id}`, {method: 'DELETE'});
  if (currentSentenceId === id) {
    currentSentenceId = null;
    document.getElementById('cy').innerHTML = '';
    if (cy) { cy.destroy(); cy = null; }
  }
  refreshSentenceList();
}

async function parseAndSave() {
  const sentence = document.getElementById('sentence_input').value.trim();
  const sbWords = document.getElementById('json_input').value.trim();
  if (!sbWords) { setStatus('Paste sb_words output first.'); return; }
  setStatus('Parsing & saving…');
  try {
    const res = await fetch('/api/sentences', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({sentence, sb_words: sbWords})
    });
    const payload = await res.json();
    if (payload.error) throw new Error(payload.error);
    setStatus('Saved to database.');
    document.getElementById('sentence_input').value = '';
    document.getElementById('json_input').value = '';
    currentSentenceId = payload.id;
    renderGraph(payload.elements);
    refreshSentenceList();
  } catch (e) {
    setStatus('Error: ' + e.message);
  }
}

async function loadSentence(id) {
  setStatus('Loading…');
  try {
    const res = await fetch(`/api/sentences/${id}/elements`);
    const elements = await res.json();
    currentSentenceId = id;
    renderGraph(elements);
    setStatus('Loaded from database.');
    refreshSentenceList();
  } catch (e) {
    setStatus('Error: ' + e.message);
  }
}

async function toggleVerified() {
  if (!currentSentenceId) { setStatus('Load a sentence first.'); return; }
  const s = sentenceCache.find(x => x.id === currentSentenceId);
  const next = !(s && s.verified);
  await fetch(`/api/sentences/${currentSentenceId}/verify`, {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({verified: next})
  });
  refreshSentenceList();
}

// ── Persistence helpers ─────────────────────────────────────────────────
function persistNewElement(el) {
  if (!currentSentenceId) return;
  fetch(`/api/sentences/${currentSentenceId}/elements`, {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({element: el})
  });
}

function persistPatch(elementId, patch) {
  if (!currentSentenceId) { setStatus('Nothing loaded — this change was not saved.'); return; }
  fetch(`/api/sentences/${currentSentenceId}/elements/${elementId}`, {
    method: 'PUT', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(patch)
  }).then(res => {
    if (!res.ok) { setStatus('Save failed (server error) — change may be lost.'); return; }
    setStatus('Saved ✓');
  }).catch(() => setStatus('Save failed (network) — change may be lost.'));
}

let _debounceTimers = {};
function persistPatchDebounced(elementId, patch, delayMs) {
  clearTimeout(_debounceTimers[elementId]);
  _debounceTimers[elementId] = setTimeout(() => persistPatch(elementId, patch), delayMs || 500);
}

function persistDelete(elementId) {
  if (!currentSentenceId) return;
  fetch(`/api/sentences/${currentSentenceId}/elements/${elementId}`, {method: 'DELETE'});
}

// ── Inspector ────────────────────────────────────────────────────────────
function setupInspectorListeners() {
  document.getElementById('ins_label').addEventListener('input', (e) => {
    if (activeElement && activeElement.isNode()) {
      activeElement.data('label', e.target.value);
      persistPatchDebounced(activeElement.id(), {data: {label: e.target.value}});
    }
  });
  document.getElementById('ins_role').addEventListener('change', (e) => {
    if (activeElement && activeElement.isNode()) {
      activeElement.data('role', e.target.value);
      persistPatch(activeElement.id(), {data: {role: e.target.value}});
    }
  });
  document.getElementById('ins_rel').addEventListener('input', (e) => {
    if (activeElement && activeElement.isEdge()) {
      activeElement.data('relation', e.target.value);
      persistPatchDebounced(activeElement.id(), {data: {relation: e.target.value}});
    }
  });
}

function showInspector(elem) {
  document.getElementById('inspector_empty').style.display = 'none';
  document.getElementById('inspector_form').style.display = 'block';

  const isNode = elem.isNode();
  document.getElementById('ins_type').textContent = isNode ? "Node Element" : "Relation Line";
  document.getElementById('ins_id').textContent = elem.id();

  if (isNode) {
    document.getElementById('node_fields').style.display = 'block';
    document.getElementById('edge_fields').style.display = 'none';
    document.getElementById('ins_label').value = elem.data('label') || '';
    let currentRole = elem.data('role') || '';
    if (currentRole && !currentRole.startsWith('(')) currentRole = `(${currentRole})`;
    document.getElementById('ins_role').value = currentRole || '(त्यर्थ)';
  } else {
    document.getElementById('node_fields').style.display = 'none';
    document.getElementById('edge_fields').style.display = 'block';
    document.getElementById('ins_rel').value = elem.data('relation') || '';
  }
}

function deleteSelectedElement() {
  if (!activeElement) return;
  persistDelete(activeElement.id());
  cy.remove(activeElement);
  activeElement = null;
  document.getElementById('inspector_empty').style.display = 'block';
  document.getElementById('inspector_form').style.display = 'none';
}

function exportDatasetItem() {
  if (!currentSentenceId) { setStatus('Load a sentence first.'); return; }
  window.location = `/api/sentences/${currentSentenceId}/export`;
}

// ── Graph rendering ──────────────────────────────────────────────────────
function renderGraph(elements) {
  if (cy) cy.destroy();
  activeElement = null;
  document.getElementById('inspector_empty').style.display = 'block';
  document.getElementById('inspector_form').style.display = 'none';
  drawMode = false; relinkMode = false; relinkState = null;
  updateModeBadge();

  cy = cytoscape({
    container: document.getElementById('cy'),
    elements: elements,
    style: [
      { selector: 'node', style: {
          'label': 'data(label)', 'text-valign': 'center', 'text-halign': 'center',
          'font-size': '12px', 'background-color': '#D5E8D4', 'border-width': 1.5,
          'border-color': '#82B366', 'width': 90, 'height': 40,
          'shape': 'round-rectangle', 'padding': '10px'
      }},
      { selector: 'node[tier="pada"]', style: {
          'background-color': '#D6E4F0', 'border-color': '#5B9BD5', 'font-weight': 'bold'
      }},
      { selector: 'node[tier="vakyartha"]', style: {
          'background-color': '#FFD7D7', 'border-color': '#C0504D', 'shape': 'ellipse'
      }},
      { selector: 'node.ghost-node', style: {
          'background-color': 'transparent', 'border-width': 0, 'width': 1, 'height': 1, 'label': ''
      }},
      { selector: 'edge', style: {
          'width': 2, 'line-color': '#7F8C8D', 'target-arrow-color': '#7F8C8D',
          'target-arrow-shape': 'triangle', 'curve-style': 'bezier', 'control-point-step-size': 40
      }},
      { selector: 'edge[type="maroon"]', style: {
          'line-color': '#A0003B', 'target-arrow-color': '#A0003B', 'label': 'data(relation)',
          'font-size': '9px', 'text-background-opacity': 1, 'text-background-color': '#ffffff',
          'text-background-padding': '3px', 'text-background-shape': 'round-rectangle'
      }},
      { selector: '.eh-handle', style: {
          'background-color': '#A0003B', 'width': 12, 'height': 12, 'shape': 'ellipse'
      }},
      { selector: '.eh-preview, .eh-ghost-edge', style: {
          'line-color': '#A0003B', 'target-arrow-color': '#A0003B', 'target-arrow-shape': 'triangle'
      }}
    ],
    layout: { name: 'preset' }
  });

  // Bind every core interaction FIRST. This must never be skipped, so it happens
  // before the optional edgehandles extension below — a failure in that extension
  // must not be able to take click/drag/right-click/relink down with it.
  cy.on('tap', (evt) => {
    if (evt.target === cy) {
      activeElement = null;
      document.getElementById('inspector_empty').style.display = 'block';
      document.getElementById('inspector_form').style.display = 'none';
      return;
    }
    if (evt.target.hasClass && evt.target.hasClass('ghost-node')) return;
    activeElement = evt.target;
    showInspector(activeElement);
  });

  cy.on('dragfree', 'node', (evt) => {
    const n = evt.target;
    if (n.hasClass('ghost-node')) return;
    persistPatch(n.id(), {position: n.position()});
  });

  // Right-click / long-press → radial relation picker
  cy.on('cxttap', 'edge', (evt) => {
    radialTargetEdgeId = evt.target.id();
    if (evt.originalEvent && typeof evt.originalEvent.clientX === 'number') {
      evt.originalEvent.preventDefault();
      showRadialMenu(evt.originalEvent.clientX, evt.originalEvent.clientY);
    } else {
      const box = document.getElementById('cy').getBoundingClientRect();
      const pan = cy.pan(), zoom = cy.zoom();
      const p = evt.target.midpoint ? evt.target.midpoint() : evt.position;
      showRadialMenu(box.left + p.x * zoom + pan.x, box.top + p.y * zoom + pan.y);
    }
  });

  // Relink mode: mousedown on an edge detaches it into a draggable "ghost" line
  cy.on('mousedown', 'edge', (evt) => {
    if (!relinkMode) return;
    const edge = evt.target;
    const data = Object.assign({}, edge.data());
    relinkState = { origId: edge.id(), data: data, sourceId: data.source };
    cy.remove(edge);
    cy.add({ group: 'nodes', data: { id: '__ghost__' }, position: evt.position, classes: 'ghost-node', grabbable: false });
    cy.add({ group: 'edges', data: { id: '__ghost_edge__', source: relinkState.sourceId, target: '__ghost__', type: data.type, relation: data.relation } });
  });

  cy.on('mousemove', (evt) => {
    if (!relinkMode || !relinkState) return;
    const ghost = cy.getElementById('__ghost__');
    if (ghost.nonempty()) ghost.position(evt.position);
  });

  cy.on('mouseup', (evt) => {
    if (!relinkMode || !relinkState) return;
    const pointer = evt.position;
    let targetNode = null;
    cy.nodes().not('.ghost-node').forEach(n => {
      const bb = n.boundingBox();
      if (pointer.x >= bb.x1 && pointer.x <= bb.x2 && pointer.y >= bb.y1 && pointer.y <= bb.y2) targetNode = n;
    });
    cy.remove(cy.getElementById('__ghost_edge__'));
    cy.remove(cy.getElementById('__ghost__'));

    if (targetNode && targetNode.id() !== relinkState.sourceId && targetNode.data('tier') !== 'pada') {
      const newData = Object.assign({}, relinkState.data, { target: targetNode.id() });
      cy.add({ group: 'edges', data: newData });
      persistPatch(relinkState.origId, { data: { target: targetNode.id() } });
      setStatus('Relation re-targeted.');
    } else {
      cy.add({ group: 'edges', data: relinkState.data });
      if (targetNode) setStatus('Cannot relink to a Pada-level node.');
    }
    relinkState = null;
  });

  // Optional extension: drag-to-connect. Wrapped so that if it fails to load
  // (blocked CDN, ad-blocker, etc.) it only disables that one button instead
  // of breaking click/drag/right-click/relink above.
  eh = null;
  ehAvailable = false;
  try {
    if (typeof cy.edgehandles !== 'function') throw new Error('edgehandles extension not registered');
    eh = cy.edgehandles({
      snap: true,
      canConnect: (sourceNode, targetNode) =>
        sourceNode.id() !== targetNode.id() &&
        sourceNode.data('tier') !== 'pada' && targetNode.data('tier') !== 'pada',
      edgeParams: () => ({ data: { type: 'maroon', relation: 'प्रकारतानिरूपितविशेष्यता-' } })
    });
    eh.disable();
    ehAvailable = true;
    cy.on('ehcomplete', (event, sourceNode, targetNode, addedEdge) => {
      persistNewElement(addedEdge.json());
      const box = document.getElementById('cy').getBoundingClientRect();
      const pan = cy.pan(), zoom = cy.zoom();
      const midX = (sourceNode.position('x') + targetNode.position('x')) / 2;
      const midY = (sourceNode.position('y') + targetNode.position('y')) / 2;
      radialTargetEdgeId = addedEdge.id();
      showRadialMenu(box.left + midX * zoom + pan.x, box.top + midY * zoom + pan.y);
    });
  } catch (e) {
    console.error('Drag-to-connect unavailable:', e);
  }
  document.getElementById('btn_draw').disabled = !ehAvailable;
  document.getElementById('btn_draw').title = ehAvailable ? '' :
    'Drag-to-connect failed to load (check network/ad-blocker) — right-click an existing edge or use Relink instead.';
}

// ── Modes ─────────────────────────────────────────────────────────────
function toggleConnectMode() {
  if (!cy) { setStatus('Load a sentence first.'); return; }
  if (!ehAvailable) { setStatus('Drag-to-connect is unavailable in this browser session — try Relink Edge instead, or reload the page.'); return; }
  drawMode = !drawMode;
  if (drawMode && relinkMode) { relinkMode = false; }
  if (drawMode) eh.enable(); else eh.disable();
  updateModeBadge();
}

function toggleRelinkMode() {
  if (!cy) { setStatus('Load a sentence first.'); return; }
  relinkMode = !relinkMode;
  if (relinkMode && drawMode) { drawMode = false; eh.disable(); }
  updateModeBadge();
}

function updateModeBadge() {
  const badge = document.getElementById('mode_badge');
  const drawBtn = document.getElementById('btn_draw');
  const relinkBtn = document.getElementById('btn_relink');
  drawBtn.classList.toggle('active', drawMode);
  relinkBtn.classList.toggle('active', relinkMode);
  if (drawMode) {
    badge.textContent = "Mode: Draw Relation — drag from one node to another";
    badge.style.background = "#A0003B";
  } else if (relinkMode) {
    badge.textContent = "Mode: Relink Edge — grab an arrow and drop it on a new node";
    badge.style.background = "#1A56C6";
  } else {
    badge.textContent = "Mode: View & Move Nodes";
    badge.style.background = "rgba(0,0,0,0.8)";
  }
}

// ── Radial context menu ───────────────────────────────────────────────
function showRadialMenu(x, y) {
  const menu = document.getElementById('radial_menu');
  menu.innerHTML = '<div class="radial-center"></div>';
  const n = RELATION_PRESETS.length;
  const radius = 105;
  RELATION_PRESETS.forEach((p, i) => {
    const angle = (2 * Math.PI * i / n) - Math.PI / 2;
    const bx = radius * Math.cos(angle);
    const by = radius * Math.sin(angle);
    const btn = document.createElement('button');
    btn.className = 'radial-btn';
    btn.textContent = p.rel;
    btn.style.left = bx + 'px';
    btn.style.top = by + 'px';
    btn.onclick = (ev) => { ev.stopPropagation(); applyRadialChoice(p); };
    menu.appendChild(btn);
  });
  menu.style.left = x + 'px';
  menu.style.top = y + 'px';
  menu.style.display = 'block';
}

function hideRadialMenu() {
  document.getElementById('radial_menu').style.display = 'none';
  radialTargetEdgeId = null;
}

function applyRadialChoice(p) {
  const edge = cy.getElementById(radialTargetEdgeId);
  if (edge && edge.nonempty()) {
    edge.data('relation', p.rel);
    edge.data('type', p.type);
    persistPatch(radialTargetEdgeId, { data: { relation: p.rel, type: p.type } });
    if (activeElement && activeElement.id() === radialTargetEdgeId) showInspector(activeElement);
    setStatus('Relation set to ' + p.rel + '.');
  }
  hideRadialMenu();
}

document.addEventListener('contextmenu', (e) => {
  if (e.target.closest && e.target.closest('#cy')) e.preventDefault();
});
</script>
</body>
</html>
"""


def build_cytoscape_elements(sb_words_str):
    """Parse raw sb_words model output into a Cytoscape.js elements list
    (Step 1 Pada / Step 2 Padartha / Step 3 Vakyartha, with gray segmentation
    edges and maroon semantic edges)."""
    sb_str = (sb_words_str or "").replace("\\n", "\n")
    entries = [w.strip() for w in sb_str.split("\n") if w.strip()]
    if not entries:
        raise ValueError("No valid sb_words entries found in the input.")

    cy_elements = []
    Y_PADA, Y_PADARTHA, Y_VAKYARTHA = 60, 240, 420
    X_GAP = 160

    node_index = 0
    vyapara_node_id = None
    verb_suffixes = []
    noun_karakas = []

    KARAKA_ROLES = {"कर्तृ", "कर्म", "अपादान", "अधिकरण", "विशेषण", "करण", "सम्प्रदान"}
    SUFFIX_ROLES = {"प्रथमपुरुष", "मध्यमपुरुष", "उत्तमपुरुष",
                     "वर्तमानकाल", "भूतकाल", "भविष्यकाल",
                     "एकवचन", "द्विवचन", "बहुवचन"}

    for w_idx, entry in enumerate(entries):
        tokens = re.findall(r'\(([^)]+)\)', entry)
        if not tokens:
            continue

        word_label = f"word_{w_idx}"
        for t in tokens:
            if "प्रनि-त्यर्थ-" in t:
                try:
                    word_label = t.split("प्रनि-त्यर्थ-")[1].split("_")[0]
                except IndexError:
                    pass
                break
            if "प्रनि-व्यापार" in t:
                try:
                    word_label = t.split("प्रकृ-")[1].split("_")[0]
                except IndexError:
                    pass

        pada_id = f"pada_{w_idx}"
        x_pos = 120 + (w_idx * X_GAP * 2)
        cy_elements.append({
            "data": {"id": pada_id, "label": word_label, "tier": "pada"},
            "position": {"x": x_pos, "y": Y_PADA}
        })

        sub_count = len(tokens)
        for s_idx, tok in enumerate(tokens):
            parts = tok.split("_")
            prakriti = next((x[6:] for x in parts if x.startswith("प्रकृ-")), "")
            role = next((x[6:] for x in parts
                         if x.startswith("प्रनि-") and not x.startswith("प्रनि-त्यर्थ-")), "त्यर्थ")
            if "प्रनि-त्यर्थ-" in tok:
                role = "त्यर्थ"

            node_id = f"node_{node_index}"
            node_index += 1
            display_role = f"({role})"
            if role != "त्यर्थ":
                display_label = prakriti
            else:
                try:
                    display_label = tok.split("प्रनि-त्यर्थ-")[1].split("_")[0]
                except IndexError:
                    display_label = prakriti

            denom = max(1, sub_count - 1)
            sub_x = x_pos - 80 + (s_idx * (160 / denom))

            cy_elements.append({
                "data": {"id": node_id, "label": display_label, "role": display_role, "tier": "padartha"},
                "position": {"x": sub_x, "y": Y_PADARTHA}
            })
            cy_elements.append({
                "data": {"id": f"edge_seg_{node_id}", "source": pada_id, "target": node_id,
                         "type": "gray", "relation": "segment"}
            })

            if "व्यापार" in role:
                vyapara_node_id = node_id
            elif role in KARAKA_ROLES:
                noun_karakas.append((node_id, role))
            elif role in SUFFIX_ROLES:
                verb_suffixes.append(node_id)

    padartha_xs = [el["position"]["x"] for el in cy_elements if el["data"].get("tier") == "padartha"]
    center_x = (min(padartha_xs) + max(padartha_xs)) / 2 if padartha_xs else 320

    v_root_id = "vakyartha_root"
    cy_elements.append({
        "data": {"id": v_root_id, "label": "वाक्यार्थ", "role": "(सम्पूर्ण अर्थ)", "tier": "vakyartha"},
        "position": {"x": center_x, "y": Y_VAKYARTHA}
    })

    if vyapara_node_id:
        cy_elements.append({
            "data": {"id": f"rel_v_{vyapara_node_id}", "source": vyapara_node_id, "target": v_root_id,
                     "type": "maroon", "relation": "मुख्य-विशेष्य"}
        })
        for kid, krole in noun_karakas:
            cy_elements.append({
                "data": {"id": f"rel_k_{kid}", "source": kid, "target": vyapara_node_id,
                         "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}
            })
        for sid in verb_suffixes:
            cy_elements.append({
                "data": {"id": f"rel_s_{sid}", "source": sid, "target": vyapara_node_id,
                         "type": "maroon", "relation": "प्रकारतानिरूपितविशेष्यता-"}
            })

    return cy_elements


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


# ── Sentences ────────────────────────────────────────────────────────────
@app.route("/api/sentences", methods=["GET"])
def api_list_sentences():
    return jsonify(db.list_sentences())


@app.route("/api/sentences", methods=["POST"])
def api_create_sentence():
    try:
        body = request.get_json(force=True)
        sentence_text = body.get("sentence", "")
        sb_words = body.get("sb_words", "")
        elements = build_cytoscape_elements(sb_words)
        sentence_id = db.create_sentence(sentence_text, sb_words)
        db.bulk_insert_elements(sentence_id, elements)
        return jsonify({"id": sentence_id, "elements": elements})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


@app.route("/api/sentences/<int:sentence_id>", methods=["DELETE"])
def api_delete_sentence(sentence_id):
    db.delete_sentence(sentence_id)
    return jsonify({"ok": True})


@app.route("/api/sentences/<int:sentence_id>/elements", methods=["GET"])
def api_get_elements(sentence_id):
    return jsonify(db.get_elements(sentence_id))


@app.route("/api/sentences/<int:sentence_id>/verify", methods=["POST"])
def api_verify_sentence(sentence_id):
    body = request.get_json(force=True)
    db.set_verified(sentence_id, bool(body.get("verified", True)))
    return jsonify({"ok": True})


@app.route("/api/sentences/<int:sentence_id>/export", methods=["GET"])
def api_export_sentence(sentence_id):
    s = db.get_sentence(sentence_id)
    if s is None:
        return jsonify({"error": "sentence not found"}), 404
    elements = db.get_elements(sentence_id)
    payload = {
        "sentence": s["text"],
        "verified": bool(s["verified"]),
        "raw_sb_words": s["raw_sb_words"],
        "elements": elements,
    }
    return jsonify(payload)


# ── Elements (nodes & edges) — the graph-direct editing surface ─────────
@app.route("/api/sentences/<int:sentence_id>/elements", methods=["POST"])
def api_add_element(sentence_id):
    try:
        body = request.get_json(force=True)
        el = body.get("element")
        if not el or "data" not in el or "id" not in el["data"]:
            return jsonify({"error": "element.data.id is required"}), 400
        db.upsert_element(sentence_id, el)
        return jsonify({"ok": True})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


@app.route("/api/sentences/<int:sentence_id>/elements/<element_id>", methods=["PUT"])
def api_patch_element(sentence_id, element_id):
    try:
        body = request.get_json(force=True)
        if "data" in body and body["data"] is not None:
            db.patch_element_data(sentence_id, element_id, body["data"])
        if "position" in body and body["position"] is not None:
            db.patch_element_position(sentence_id, element_id, body["position"])
        return jsonify({"ok": True})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 400


@app.route("/api/sentences/<int:sentence_id>/elements/<element_id>", methods=["DELETE"])
def api_delete_element(sentence_id, element_id):
    db.delete_element(sentence_id, element_id)
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(debug=False, port=5000)