# rag-assistant

A full-stack **Corrective RAG Document Knowledge-Base Assistant** powered by **Google Gemini (`gemini-3.5-flash-lite` + `gemini-embedding-001`)**, **LangGraph**, **ChromaDB**, **FastAPI (SSE live streaming)**, **React + Vite + Tailwind CSS**, and **LangSmith**.

Upload PDFs, ask questions, receive strictly grounded answers with clickable inline page citations, watch every LangGraph node & fallback animate asynchronously in real time, inspect live traces in LangSmith, and measure quality with offline evaluation datasets.

---

## Architecture & Corrective RAG Flow

```mermaid
flowchart TD
    UI["React + Vite + Tailwind UI<br/>(3D Crystal Orb · Glass Dock · Live Pipeline Graph)"]
    API["FastAPI Backend<br/>/ingest · /chat · /chat/stream (SSE) · /documents"]

    UI -->|Upload PDF| API
    API -->|SHA-256 Dedupe + PyPDF + 1000-char Chunks| Emb["Gemini Embeddings<br/>models/gemini-embedding-001 (3072-dim)"]
    Emb --> Chroma[("ChromaDB Persistent Vectors<br/>./chroma_db")]

    UI -->|SSE Stream| API
    API --> Preflight{"Pre-Flight Guards<br/>Greeting or Empty KB?"}
    Preflight -->|Yes · 0 LLM Tokens| FastReply["Instant Professional Response"]
    Preflight -->|No| Retrieve["Retrieve (ChromaDB Top k=6)"]
    Retrieve --> Grade["Single-Call Batch Grader<br/>(Gemini 3.5 Flash Lite)"]
    Grade --> Router{"Relevant Chunks?"}
    Router -->|Yes| Gen["Stream Grounded Answer (SSE)<br/>+ Verified Citations"]
    Router -->|No & retry < 1| Rewrite["Fallback 1: Rewrite Query"]
    Rewrite --> Retrieve
    Router -->|Still No| Abstain["Fallback 2: Fast-Path Abstention<br/>(0 LLM Tokens)"]

    Retrieve -.-> LS["LangSmith Tracing & Offline Evals"]
    Grade -.-> LS
    Gen -.-> LS
```

---

## Tech Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Chat & Grading LLM** | Google Gemini (`gemini-3.5-flash-lite`) via `langchain-google-genai` | Single-call structured batch grading, query rewriting, and grounded generation |
| **Embeddings** | Google Gemini (`models/gemini-embedding-001`) | 3,072-dimension semantic document & query embeddings |
| **Orchestration** | LangGraph (`StateGraph`) | Explicit state machine with conditional routing and bounded retry loop |
| **Vector Store** | ChromaDB (`./chroma_db`) | Local persistent HNSW vector index + SQLite metadata store (`knowledge_base`) |
| **Backend API** | FastAPI + Uvicorn | REST + Server-Sent Events (SSE) live token & pipeline trace streaming |
| **Frontend UI** | React 19 + Vite + Tailwind CSS v4 + Lucide + `react-markdown` | Editorial Warm Stone & Molten Ember glassmorphism UI |
| **Observability & Evals** | LangSmith | Live request tracing, latency debugging, datasets, and LLM-as-a-judge evals |

---

## Key Engineering & UX Features

### 1. Free-Tier Gemini Quota & Latency Optimizations
- **Single-Call Structured Batch Grading:** Grades all 6 retrieved chunks in **1** Pydantic-constrained Gemini call (`BatchGradeResult`) instead of 6 separate calls — cutting LLM calls per question by ~3×.
- **Zero-Cost Duplicate PDF Skip:** Computes a **SHA-256 file hash** on upload; re-uploading an identical PDF returns immediately with **0 embedding API calls**.
- **Pre-Flight Greeting & Empty-KB Fallbacks:** Handles casual greetings (*"Hey there how you doing?"*) and queries against an empty knowledge base instantaneously with **0 LLM tokens**.
- **Fast-Path Abstention:** When no relevant chunks remain after query rewrite, abstains immediately without invoking generation.
- **Live SSE Streaming (`POST /chat/stream`):** Streams real-time stage telemetry, verified sources, and answer tokens directly to the browser for low Time-to-First-Token (TTFT).

### 2. Flagship React UI (`frontend/web/`)
- **Borderless Floating Glass Dock Sidebar:** Smooth spring-morph transition (`72px` circular glass orbs ↔ `254px` pill capsules), vertically centered circular edge arrow with 180° rotation, multi-chat switching, and single-chat delete.
- **Interactive 3D Crystal-Glass Ember Orb:** Native 60fps HTML5 Canvas sphere with seamless `destination-out` mirror reflection — click to throw glowing light & sparks, hold/drag to squeeze with spring bounce.
- **Unified PDF + Canned Prompt Composer:** Attach PDFs via `+` directly inside the sculpted frosted message box; clicking any suggestion pill submits both the attached PDF and prompt together, or prompts you to upload a PDF first if the knowledge base is empty.
- **Clickable Inline Citation Pills:** Automatically turns `[filename.pdf, page N]` into interactive pills that open the verified Sources drawer.
- **Persistent Document & Query History:** Tracks every query and the exact PDF(s) queried in `localStorage`.
- **Live Asynchronous LangGraph Pipeline Flow Drawer:** Visual node-and-edge graph with animated edges, live `ms` timings, plain-English node inspector, and interactive step-by-step simulation for **Core Flow**, **Fallback: Rewrite**, and **Fallback: Abstain**.

---

## Project Structure

```text
.
├── backend/
│   ├── core/
│   │   └── config.py               # Environment & Gemini/Chroma configuration
│   ├── ingestion/
│   │   ├── vectorstore.py          # Cached persistent ChromaDB + Gemini embeddings
│   │   └── pdf_loader.py           # SHA-256 duplicate-safe PDF loader & chunker
│   ├── rag/
│   │   ├── state.py                # LangGraph RAGState TypedDict
│   │   ├── prompts.py              # Hardened batch grading, rewrite & answer prompts
│   │   ├── nodes.py                # Single-call grader, retriever, rewriter, generator
│   │   └── graph.py                # StateGraph, pre-flight fallbacks, ask(), stream_ask()
│   └── api/
│       ├── schemas.py              # Pydantic request/response schemas
│       ├── routes.py               # /health, /ingest, /chat, /chat/stream, /documents
│       └── main.py                 # FastAPI app with CORS middleware
├── frontend/
│   └── web/                        # React + Vite + Tailwind CSS SPA
│       ├── src/
│       │   ├── components/
│       │   │   ├── CrystalOrb.jsx      # 3D squeezable light-throwing crystal sphere
│       │   │   ├── Sidebar.jsx         # Floating glass dock with spring morph
│       │   │   ├── MessageBubble.jsx   # Markdown, inline citation pills & sources
│       │   │   ├── Composer.jsx        # Sculpted glass input with PDF attach
│       │   │   ├── PipelineDrawer.jsx  # Live LangGraph node-state graph simulator
│       │   │   └── Modals.jsx          # Knowledge Base, History & System Status
│       │   ├── App.jsx                 # Multi-chat state, SSE client & trace wiring
│       │   └── index.css               # Warm Stone & Molten Ember design system
│       └── package.json
├── evals/
│   ├── sample_dataset.json         # Starter evaluation dataset
│   ├── evaluators.py               # Deterministic + Gemini LLM-as-a-judge evaluators
│   └── run_eval.py                 # LangSmith offline evaluation runner
├── tests/
│   ├── check_retrieval.py          # Standalone semantic retrieval inspector
│   ├── test_api_and_graph.py       # Offline FastAPI, SSE, routing & fallback tests
│   └── test_ingestion_and_evals.py # Offline deduplication, batch grader & eval tests
├── data/uploads/                   # Uploaded PDFs (gitignored)
├── chroma_db/                      # Persistent ChromaDB store (gitignored)
├── PROJECT_PLAN.md                 # Phased build & learning guide
├── requirements.txt
├── requirements-lock.txt
└── .env.example
```

---

## Quick Start

### 1. Configure Environment (`.env`)
Copy `.env.example` to `.env` and add your **Google Gemini API key** (from [Google AI Studio](https://aistudio.google.com/apikey)) and **LangSmith Personal Access Token** (from [smith.langchain.com/settings](https://smith.langchain.com/settings)):

```env
GOOGLE_API_KEY=your_gemini_api_key
LANGSMITH_API_KEY=lsv2_pt_your_langsmith_key
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=langgraph-rag-learning
LANGSMITH_ENDPOINT=https://api.smith.langchain.com

CHAT_MODEL=gemini-3.5-flash-lite
EMBEDDING_MODEL=models/gemini-embedding-001
CHROMA_PATH=./chroma_db
COLLECTION_NAME=knowledge_base
```
> **EU LangSmith users:** Set `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com`. Never commit `.env`.

### 2. Start the FastAPI Backend (Terminal 1)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn backend.api.main:app --reload
```
- Backend API: **http://127.0.0.1:8000**
- Interactive Swagger Docs: **http://127.0.0.1:8000/docs**

### 3. Start the React Frontend (Terminal 2)
```powershell
cd frontend/web
npm install
npm run dev
```
- Open **http://127.0.0.1:5173/** in your browser.

---

## API Endpoints

| Method & Path | Description |
| :--- | :--- |
| `GET /health` | Health check (`{"status": "ok"}`) |
| `POST /ingest` | Upload & index a PDF (max 20 MB, SHA-256 duplicate-safe) |
| `POST /chat` | Synchronous Corrective RAG response (`answer`, `sources`, `run_id`, `trace_url`) |
| `POST /chat/stream` | Server-Sent Events (SSE) stream emitting `trace`, `run_info`, `status`, `sources`, `token`, and `done` |
| `POST /feedback` | Log live user 👍/👎 ratings (`score: 0.0–1.0`) directly to LangSmith Monitoring (`create_feedback`) |
| `GET /documents` | List all indexed PDFs with per-PDF chunk, page, character, SHA-256, and model metadata |
| `DELETE /documents/{source}` | Remove all chunks for a specific PDF from ChromaDB |
| `GET /db/inspect` | Live ChromaDB schema stats, chunk previews, and 3,072-dim vector previews |

---

## LangSmith Observability, Feedback & A/B Evaluations

Every chat query (`POST /chat` and `POST /chat/stream`) creates a unified LangSmith trace in project `langgraph-rag-learning` and returns its exact `run_id` and direct `trace_url`:
- **Direct Trace Link (`View Trace`)**: Click **View Trace** in any assistant message footer to jump straight to that exact run's waterfall in LangSmith.
- **Live User Feedback (`👍` / `👎`)**: Click thumbs-up or thumbs-down on any answer to log real `user_feedback` scores (`1.0` / `0.0`) via `POST /feedback` directly into your LangSmith Monitoring dashboard.
- **Offline A/B Experiments (`evals/run_eval.py`)**: Includes deterministic evaluators (`abstention_quality`, `sources_present`) and Gemini LLM-as-a-judge evaluators (`faithfulness`, `answer_correctness`) with automatic free-tier `429` retry backoff and configurable `--k`:

| Experiment | Config | Abstention | Sources | Faithfulness | Correctness |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `baseline-k6` | `k=6` (240-char preview judge) | 100.0% | 100.0% | 75.0% | 96.25% |
| `tuned-k8` | `k=8` + full-context judge | 87.5% *(1 transient lock → fixed)* | 100.0% | **100.0%** | 93.75% |

---

## Testing, ChromaDB Inspection & LangSmith Evals

```powershell
# Run all 20 offline unit tests (no API keys required)
.venv\Scripts\python.exe -m pytest -v

# Inspect your local ChromaDB collections & chunk count
.venv\Scripts\python.exe -c "from backend.ingestion.vectorstore import get_vector_store; d = get_vector_store().get(include=['metadatas']); print('Total chunks:', len(d['ids']), 'Sample:', d['metadatas'][:2])"

# Run LangSmith A/B offline evaluation experiments (requires keys + indexed PDFs)
.venv\Scripts\python.exe -m evals.run_eval --dataset rag-assistant-eval --prefix baseline-k6 --k 6 --sync-dataset --delay 5
.venv\Scripts\python.exe -m evals.run_eval --dataset rag-assistant-eval --prefix tuned-k8 --k 8 --delay 5
```

> **Visual ChromaDB Schema Explorer:** Open `chroma_db/chroma.sqlite3` in **DB Browser for SQLite** or the VS Code **SQLite Viewer** extension to browse `collections`, `embeddings`, and `embedding_metadata`.
