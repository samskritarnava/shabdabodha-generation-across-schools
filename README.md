# Sanskrit Shabdabodha Expert Curation Workbench

An interactive computational platform to parse, model, visualize, curate, and serialize Sanskrit semantic representations (*Śābdabodha*) on a 3-tier Cytoscape.js canvas.

> **Credits:** Developed by **Tapas Khanra**, Technical Assistance by **Shruti Patel**, and Guidance by **Malhar Kulkarni** at **IIT Bombay**.

---

## Features

- **AI-Assisted Śābdabodha Generation**: Enter a Sanskrit sentence and generate word-level (`sb_words`), sentence-level bracketing (`sb_sentence`), and traditional paraphrase (`traditional_view`) using Gemini (`@google/genai`).
- **3-Tier Semantic Graph Canvas**:
  - **Step 1 — Pada Level (Top)**: Surface words annotated with active (*कर्तृवाच्य*) or passive (*कर्मवाच्य*) voice.
  - **Step 2 — Padārtha Level (Middle)**: Denoted meanings, roots, affixes, and the finite verb head (*मुख्यविशेष्य*).
  - **Step 3 — Vākya-ārtha Integration (Bottom)**: Integrated traditional *Śābdabodha* paraphrase.
- **Interactive Visual Curation**:
  - **Click / Double-click** any node or arrow to edit labels, *Prakṛti*, grammatical roles, or relations.
  - **Draw Edge Mode**: Drag from node to node to create semantic links.
  - **Relink Edge Mode**: Click an edge and click a new target node to re-target relations.
  - **Right-click Radial Menu**: Apply standard relation presets quickly on any edge.
  - **Undo / Redo** (`Ctrl+Z` / `Ctrl+Y`) and automatic persistence.
- **Bidirectional Sync & Verification**: Sync edited graphs back to `sb_words`, mark sentences as verified (`✓`), and keep immutable original model outputs for comparison.
- **Built-in Śābdabodha Assistant**: Context-aware Pāṇinian chat drawer that inspects the active sentence, `sb_words`, `sb_sentence`, and selected graph elements.
- **Exports**: Download per-sentence Graph JSON, Bracket JSON, PNG, SVG, or full dataset/correction-pair exports.

---

## Quick Start

### Prerequisites
- **Node.js 22+** and **npm**
- A Gemini API key (`GEMINI_API_KEY`) for AI generation and the built-in Assistant

### Installation & Running

```bash
npm install
cp .env.example .env
# Add your GEMINI_API_KEY in .env
npm run dev
```

Open `http://localhost:3000` in your browser.

### Environment Variables (`.env.example`)

| Variable | Description |
| --- | --- |
| `GEMINI_API_KEY` | Required for `Generate sb_words` and the `Assistant` chat drawer. |
| `GEMINI_MODEL_ID` | Optional Gemini model override (defaults to `gemini-4-hydrogen`). |

---

## How to Use (Short Guide)

1. **Input or Load**: Type a Sanskrit sentence in the left panel and click **Generate sb_words from sentence**, or click one of the preset examples / saved sentences.
2. **Render Graph**: Click **Parse & Save to Database** to build and save the 3-tier Cytoscape graph.
3. **Curate Graph**:
   - Drag nodes to reposition them.
   - Click or double-click any node/arrow to edit text, *Prakṛti*, or grammatical role.
   - Use **Draw Edge Mode** (drag node → node), **Relink Edge Mode**, or **right-click** an edge for quick relation presets.
   - Use **Undo / Redo** (`Ctrl+Z` / `Ctrl+Y`) if needed.
4. **Sync & Verify**: Click **Sync sb_words from Graph** to regenerate bracket text from your edits, then **Mark Verified ✓** when finalized.
5. **Export**: Download **Graph JSON**, **Bracket JSON**, **PNG**, or **SVG** from the toolbar/sidebar.

---

## Project Structure

| File | Purpose |
| --- | --- |
| `server.ts` | Express server (port `3000`) and REST API routes |
| `src/gemini.ts` | Server-side Gemini client for `sb_words` generation and context-aware assistant |
| `src/graph.ts` | Bidirectional parser/compiler (`sb_words` / `sb_sentence` ↔ Cytoscape elements) & traditional view synthesizer |
| `src/db.ts` | In-memory store backed by `seed_data.json` and `saved_bracket_data.json` |
| `public/index.html` | Interactive 3-tier Cytoscape.js curation UI, inspector, exports, and assistant drawer |
| `seed_data.json` | Initial persisted sentences and graph elements |

---

## API Overview

- `POST /api/generate_sb_words` — Generate `sb_words`, `sb_sentence`, and `traditional_view` from a Sanskrit sentence.
- `POST /api/chat` — Context-aware Śābdabodha assistant endpoint.
- `GET /api/sentences` / `POST /api/sentences` / `DELETE /api/sentences/:id` — List, create/parse, and delete sentences.
- `GET /api/sentences/:id/elements` / `PUT /api/sentences/:id/elements` — Fetch or replace graph elements.
- `POST /api/sentences/:id/sync_sb_words` — Compile current graph back to `sb_words`.
- `POST /api/sentences/:id/verify` — Toggle verification status.
- `GET /api/sentences/:id/export` | `GET /api/export/all` | `GET /api/export/corrections` — Export dataset JSON and verified correction pairs.
