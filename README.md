# shabdabodha-annotator

A human-in-the-loop annotation workbench for Sanskrit śabdabodha (word/sentence-meaning) analysis. A fine-tuned Gemini model (on Vertex AI) proposes an initial grammatical/kāraka analysis of a Sanskrit sentence; a linguistics expert corrects it visually on an interactive graph. Every correction produces a `(model_output, expert_corrected_output)` pair, which becomes training data for the model.

## What each file does

- **`app.py`** (uploaded as `app_6.py`) — Flask backend + the entire frontend (HTML/CSS/JS served as one template string). Renders the three-tier graph (pada → padārtha → vākyārtha) with Cytoscape.js, and exposes the REST API: generating `sb_words` from a sentence, converting between raw `sb_words` text and graph elements (`build_cytoscape_elements` / `graph_to_sb_words`), saving/verifying sentences, and bulk-exporting correction pairs.
- **`gemini_client.py`** — Talks to the fine-tuned Vertex AI endpoint. Builds a few-shot prompt (worked examples + instructions) from `RAW_EXCHANGES`, sends the sentence, strips the ` ```json ` fence from the response, and returns the parsed `sb_words` / `sb_sentence` / `traditional_view` JSON.
- **`database.py`** *(not uploaded here — expected to exist in your repo)* — SQLite persistence layer: `init_db`, `create_sentence`, `update_raw_sb_words`, and the getters `app.py` calls.

## Prerequisites

- Python 3.9+
- A Google Cloud project with the **Vertex AI API** enabled, and a deployed fine-tuned endpoint (its ID goes in `GEMINI_ENDPOINT_ID`)
- Application Default Credentials (ADC) set up locally for that project

## Install

```bash
git clone https://github.com/<your-username>/shabdabodha-annotator.git
cd shabdabodha-annotator

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install flask google-cloud-aiplatform
```

## Configure

Authenticate with Google Cloud so `vertexai.init()` can pick up your credentials:

```bash
gcloud auth application-default login
```

Set the environment variables (or edit the defaults in `gemini_client.py`):

```bash
export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
export GOOGLE_CLOUD_LOCATION="us-central1"
export GEMINI_ENDPOINT_ID="your-deployed-endpoint-id"
```

## Run

```bash
python app.py
```

The app starts on **http://localhost:5000**.

## Basic usage flow

1. Type or paste a Sanskrit sentence and click **✨ Generate sb_words from sentence** — this calls the fine-tuned model via `gemini_client.py`.
2. Review the generated graph; drag, edit, or redraw edges to correct it.
3. Click **🔄 Sync sb_words from Graph** to regenerate the raw `sb_words` text from your corrected graph.
4. Mark the sentence **verified** to lock in the correction.
5. Use the bulk export endpoint to pull all `(model_raw_sb_words, raw_sb_words)` pairs for retraining.
