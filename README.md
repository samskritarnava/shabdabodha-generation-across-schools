# Sanskrit Shabdabodha Generation Across Schools

An interactive computational workbench to parse, model, visualize, curate, and serialize Sanskrit semantic representations (*Śābdabodha*) on a 3-tier Cytoscape.js canvas across four classical Indian śāstra traditions.

> **Credits:** Developed by **Tapas Khanra** under the Guidance of **Prof. Malhar Kulkarni** at **IIT Bombay**.

---

## Supported Schools & Opinions

Each tradition has its own dedicated page, rule set, presets, grammatical roles, Gemini prompt pipeline, and context-aware Assistant:

| School / Opinion | Route | Principal Head (*मुख्यविशेष्य*) | Example (*देवदत्तः तण्डुलं पचति।*) |
| --- | --- | --- | --- |
| **Vyākaraṇa** | `/vyakarana` | Verbal root action (`धात्वर्थ-व्यापारः`) | *वर्तमानकालिकः तण्डुलकर्मकः देवदत्ताभिन्न-प्रथमपुरुषैकवचन-कर्तृकः पाकानुकूलव्यापारः* |
| **Nyāya-Vaiśeṣika** | `/nyaya` | Nominative substantive (`प्रथमान्तपदार्थः`) | *तण्डुलनिष्ठकर्मतानिरूपक-पाकानुकूल-वर्तमानकालीन-कृतिमान् देवदत्तः* |
| **Bhāṭṭa Mīmāṃsā** | `/mimamsa` | Verbal suffix effort (`आख्यातार्थ-भावना`) | *देवदत्तसमवेता तण्डुलकर्मक-पाकानुकूला वर्तमानकालिनी भावना* |
| **Vedānta Deśika** | `/desika` | Verbal suffix agent/object (`आख्यातार्थ-कर्तृ / कर्म`) | *देवदत्ताभिन्नः तण्डुलकर्मकपाककर्ता* |

---

## Key Features

- **School-Specific AI Generation**: Generate word-level (`sb_words`), nested sentence-level (`sb_sentence`), and traditional one-line (`traditional_view`) representations using Gemini (`@google/genai`).
- **3-Tier Semantic Graph Canvas**:
  1. **Step 1 — Pada Level**: Surface words (with active *कर्तृवाच्य* / passive *कर्मवाच्य* tags).
  2. **Step 2 — Padārtha Level**: Roots, affixes, kārakas, and the highlighted `मुख्यविशेष्य` head.
  3. **Step 3 — Vākya-ārtha Integration**: Integrated traditional *Śābdabodha* paraphrase.
- **Interactive Graph Curation**: Drag nodes, double-click nodes/arrows to edit, draw or relink edges, right-click edges for school-specific relation presets, and use Undo/Redo (`Ctrl+Z` / `Ctrl+Y`).
- **Bidirectional Sync & Export**: Compile edited graphs back to `(प्रकृ-..._प्रनि-..._वि)` bracket notation, mark entries verified (`✓`), and export JSON, PNG, SVG, or full correction-pair datasets.
- **School-Aware Assistant**: Built-in chat drawer inspecting the active school, sentence, brackets, and selected graph elements.

---

## Quick Start

### Prerequisites
- **Node.js 22+** and **npm**
- A Gemini API key (`GEMINI_API_KEY`) for AI generation and the Assistant

### Run Locally

```bash
npm install
cp .env.example .env
# Add GEMINI_API_KEY=... in .env
npm run dev
```

Open `http://localhost:3000` (redirects/defaults to Vyākaraṇa) or navigate directly to `/vyakarana`, `/nyaya`, `/mimamsa`, or `/desika`.

---

## Project Structure

| File | Purpose |
| --- | --- |
| `server.ts` | Express server (port `3000`), school page routes, and REST APIs |
| `src/db.ts` | School-scoped store persisted to `seed_data.json` and `saved_bracket_data.json` |
| `src/graph.ts` | Bidirectional `(प्रकृ-..._प्रनि-..._वि)` & `sb_sentence` graph builder, synthesizer, and serializer |
| `src/gemini.ts` | School-specific Gemini generation prompts and context-aware Assistant |
| `public/index.html` | Multi-school 3-tier Cytoscape.js curation UI, inspector, exports, and Assistant |
