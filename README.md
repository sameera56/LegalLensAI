# LegalLens AI

LegalLens AI is a legal-document research and review tool. It extracts and organizes passages from judgments, finds candidate precedents, checks likely citations, builds a timeline and glossary, retrieves passages to answer questions about an uploaded case, compares documents, and exports a case-review brief as PDF or Word.

The current analysis is primarily rule-based and lexical. Summaries are extractive, case matches are candidates from the available library, and question answers quote retrieved text. Results are review aids, not legal advice; verify important details against the original document and authoritative sources.

## Phase 1 status
This phase establishes the project architecture and runnable baseline.

## Current analysis scope

- Uploads are size-limited, checked against their file extension, stored under a random server-generated name, and can be deleted by their owner.
- DOCX extraction includes paragraphs, tables, headers, and footers. Scanned PDF pages require Pillow, pytesseract, and the Tesseract binary; the upload reports a clear error if OCR is unavailable.
- Research answers quote matching passages from the bundled judgment corpus and, when signed in, the current user's uploaded documents. The app labels passage locations and links bundled records where available. These are retrieved excerpts, not legal conclusions.
- Precedent candidates come from topic phrase overlap. Six bundled judgments include source record links; older demo metadata is explicitly labeled as unverified candidate information.
- Document comparison reports exact normalized passage overlap by extracted category. Paraphrases and legally equivalent reasoning may not be detected.
- Citation, timeline, glossary, and review-checklist results are pattern-based prompts for manual verification. Case-specific questions retrieve passages from the selected uploaded document.
- Case-review briefs can be downloaded as formatted PDF or Word documents. They are research documents, not court filings.
- A synthetic extraction evaluation starter is in `backend/evaluation/`. Its scores are not evidence of legal accuracy; create a lawyer-reviewed benchmark before using them as quality claims.

## Project structure

- `frontend/` – React + Vite dashboard application
- `backend/` – FastAPI application and business services
- `data/` – bundled sample legal documents
- `docs/` – architecture and project documentation

## Quick start

### Demo with the bundled sample

The repository includes `data\sample_documents\demo_case.txt` so you can try the upload flow without preparing a document. The sample is fictional demonstration content, not an authoritative judgment or legal advice.

From the project root, create and activate the Python environment, then install the backend dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Start the backend in one PowerShell terminal:

```powershell
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Start the frontend in a second terminal from the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (usually `http://localhost:5173`), select **Analyze a Case**, create a demo account, choose `data\sample_documents\demo_case.txt`, and select **Upload and analyze**. The result shows a short summary, cases found for the parties named in the document, and similar cases from the built-in precedent library. Party case counts only cover that library and the current user's uploaded documents; they are not a count of all cases filed in court. SQLite is used by default; Docker, PostgreSQL, and an AI API key are not needed for this sample upload flow. The demo summary uses local text processing.

### Public hosting on Render

The repository includes a Render Blueprint in `render.yaml`. To deploy, sign in to Render, create a new **Blueprint** using this GitHub repository, review the web service, static site, PostgreSQL database, and persistent upload disk, then apply the Blueprint. Render will provide public `onrender.com` URLs and deploy future changes from the connected branch.

The Blueprint uses paid persistent resources so uploaded files and account data survive service restarts. Current base pricing is approximately **$13.25 USD/month** ($7 API service + $6 PostgreSQL + about $0.25 for a 1 GB upload disk), before any additional storage or bandwidth charges. Provider pricing can change; check the Render dashboard before applying the Blueprint. The API service is configured with a generated secret and PostgreSQL. For real or confidential legal documents, complete a security and privacy review before inviting users to upload them.

### More demo cases

Full-text judgment copies are bundled as `.txt` files in `data\sample_documents\`. Select any of these from **Analyze a Case → Choose document**:

| Topic | Case | File |
|---|---|---|
| Bail and criminal procedure | Arnesh Kumar v. State of Bihar (2014) | `bail_arnesh_kumar_2014.txt` |
| Privacy and constitutional rights | Justice K.S. Puttaswamy v. Union of India (2017) | `privacy_puttaswamy_2017.txt` |
| Consumer protection | Indian Medical Association v. V.P. Shantha (1995) | `consumer_ima_v_shantha_1995.txt` |
| Contract disputes | Satyabrata Ghose v. Mugneeram Bangur (1953) | `contract_satyabrata_ghose_1953.txt` |
| Family law | Shayara Bano v. Union of India (2017) | `family_shayara_bano_2017.txt` |
| Environmental law | M.C. Mehta v. Union of India (Oleum Gas Leak, 1986) | `environment_mc_mehta_oleum_1986.txt` |

Each file includes its source link. The text copies are from Indian Kanoon; cross-check important details with the official court record. The app's analysis is a demo and is not legal advice.

### Optional: Configure environment variables

The bundled demo needs no `.env` file. For non-default configuration, copy `.env.example` to `.env` and set the values you need.

### Optional database configuration

SQLite is used by default. The backend creates the local database and its tables on startup; no database service is needed.

To use PostgreSQL instead, set `DATABASE_URL` in `.env` (for example, `postgresql+psycopg://postgres:postgres@localhost:5432/legallens`) and start the service:

```powershell
docker compose up -d postgres
```

## Project goals

- Understand lengthy legal documents in plain language
- Extract legal entities, sections, and timeline events
- Search and rank similar precedents semantically
- Ground answers in document sources and citations
- Provide a reusable legal research platform for MVP and future expansion

## Legal disclaimer

This system is an AI-powered legal research and document understanding tool. It does not provide legal advice, predict court outcomes, or replace a qualified lawyer. Users should verify important legal information using authoritative sources.
