# Sanskrit Shabdabodha Expert Curation Workbench

An interactive, human-in-the-loop computational platform designed to parse, model, visualize, curate, and serialize Sanskrit semantic representations (*Śābdabodha*)[cite: 1, 2]. The platform interfaces with deployed Google Cloud Vertex AI models to automatically predict syntactic and semantic relations, renders them on a 3-tier Cytoscape.js canvas, and maintains full bidirectional state synchronization via SQLite[cite: 1, 2, 3].

---

## 1. Prerequisites & Required Packages

### Python Environment
* Python 3.9 or higher

### Install Dependencies
Run the following command to install the required external packages:

```bash
pip install flask google-cloud-aiplatform google-genai matplotlib

```

### Package Roles

* **`flask`**: Serves the interactive web interface and provides REST API endpoints.


* **`google-cloud-aiplatform`**: Connects directly to deployed custom Vertex AI model endpoints via Application Default Credentials (ADC).


* **`google-genai`**: Handles Gemini API client requests and configuration.


* **`matplotlib`**: Renders dependency tree images for the static prototype (`app_2.py`).



> Note: Built-in Python modules (`sqlite3`, `json`, `re`, `os`, `traceback`, `base64`, `io`, `time`) do not require separate installation.
> 
> 

---

## 2. Google Cloud Authentication Setup

Because organization policies disallow plain API keys, authentication must use Application Default Credentials (ADC):

1. **Log in with ADC**:
```bash
gcloud auth application-default login

```


2. **Set the active Google Cloud project**:
```bash
gcloud config set project shabdabodha-503806

```



---

## 3. Running the Application

Set the required environment variables and launch the Flask server:

### Windows Command Prompt (`cmd`):

```cmd
set GOOGLE_CLOUD_PROJECT=shabdabodha-503806
set GOOGLE_CLOUD_LOCATION=us-central1
set GEMINI_ENDPOINT_ID=8107363886371438592
python app.py

```

### Windows PowerShell:

```powershell
$env:GOOGLE_CLOUD_PROJECT="shabdabodha-503806"
$env:GOOGLE_CLOUD_LOCATION="us-central1"
$env:GEMINI_ENDPOINT_ID="8107363886371438592"
python app.py

```

### Linux / macOS:

```bash
export GOOGLE_CLOUD_PROJECT="shabdabodha-503806"
export GOOGLE_CLOUD_LOCATION="us-central1"
export GEMINI_ENDPOINT_ID="8107363886371438592"
python app.py

```

Open your browser and navigate to `http://localhost:5000`.

---

## 4. How to Use the Application

1. **Sentence Input & AI Generation**:
* Enter a Sanskrit sentence in the **Sentence Label** field (e.g., `रामः वनम् गच्छति।`).


* Click **✨ Generate sb_words from sentence**.


* The backend queries the Vertex AI endpoint and converts the output into the canonical 3-tier `sb_words` format in the textarea.




2. **Graph Construction**:
* Click **Parse & Save to Database**.


* The Cytoscape canvas renders three distinct tiers:


* **Tier 1 (Top, $Y=60$)**: Pada level (words).


* **Tier 2 (Middle, $Y=240$)**: Padārtha level (denoted meanings, roots, and affixes).


* **Tier 3 (Bottom, $Y=420$)**: Vākyārtha integration root.






3. **Interactive Visual Curation**:
* **View & Move**: Drag nodes freely to position them; coordinates are persisted automatically via SQLite patches.


* **Draw Edge Mode**: Click and drag between node handles to create relations.


* **Relink Edge Mode**: Select an edge and click a new target node to re-target relations without re-entering labels.


* **Radial Menu**: Right-click any edge to pick standard dependency relations (*Viśeṣaṇa-viśeṣya*, *Kartṛ*, *Karma*, etc.).


* **Properties Inspector**: Select any node or edge to edit labels and roles or delete elements with cascading cleanup.




4. **Verification & Dataset Export**:
* Click **Mark Verified ✓** to finalize ground truth.


* Click **Export Verified Data** (or fetch `/api/export/corrections`) to download aligned `(model_raw_sb_words, raw_sb_words)` pairs for downstream model fine-tuning.





---

## 5. Repository File Overview

| File | Description |
| --- | --- |
| **`app.py`** | Main Flask application. Implements the REST API endpoints, composite model normalizer, bidirectional graph-to-text compiler, and Cytoscape.js curation interface.

 |
| **`database.py`** | SQLite relational persistence layer. Manages tables (`sentences`, `elements`), cascading deletions, word-segment token exclusivity checks, and non-destructive schema migrations.

 |
| **`gemini_client.py`** | Vertex AI interface. Uses few-shot Paninian prompting and queries the deployed custom Gemini endpoint to extract structured JSON responses.

 |
| **`sanskrit.db`** | SQLite database file storing sentence records, immutable AI baselines, human-curated ground truth, and element coordinates.

 |
| **`app_2.py`** | Previous static prototype. Parses flat `sb_words` and outputs a non-interactive Base64-encoded Matplotlib plot image.

 |
