# rag-assistant

A full-stack **Corrective RAG Document Knowledge-Base Assistant** built with **LangGraph**, **Gemini (`gemini-3.5-flash-lite` + `gemini-embedding-001`)**, **ChromaDB**, **FastAPI (SSE streaming)**, **React + Vite + Tailwind CSS**, and **LangSmith**.

## Key Features
- **Corrective RAG (LangGraph):** `retrieve → grade_documents → conditional rewrite_question → generate` with explicit `retry_count` guard, fast-path abstention, and verifiable source citations.
- **Live SSE Token Streaming (`POST /chat/stream`):** Streams pipeline status (`Searching documents…`, `Grading relevance…`), verified source metadata, and real-time answer tokens directly to the React UI.
- **Performance & Hardening:**
  - Single-call structured batch grading (`BatchGradeResult`) to cut LLM calls & latency by ~3×
  - Cached persistent ChromaDB client (`@lru_cache`)
  - Duplicate-safe PDF ingestion using SHA-256 file hashes + deterministic chunk IDs (skips re-embedding identical PDFs)
  - Prompt-injection guardrails treating retrieved context strictly as untrusted data
  - Document management API (`GET /documents`, `DELETE /documents/{source}`)
- **LangSmith Observability & Evaluation (`evals/`):** Full trace inspection plus offline dataset & deterministic/LLM-as-a-judge evaluators.
- **Editorial Glassmorphism React UI (`frontend/web/`):** Warm Alabaster Stone & Molten Ember palette, 60fps expandable glass sidebar, interactive 3D crystal-glass orb, unified PDF + canned-prompt composer, clickable inline citation pills, and full Markdown rendering.

## Project Structure

```text
.
├── backend/
│   ├── core/
│   │   └── config.py               # Environment & Gemini/Chroma configuration
│   ├── ingestion/
│   │   ├── vectorstore.py          # Cached persistent ChromaDB + Gemini embeddings
│   │   └── pdf_loader.py           # Duplicate-safe PDF loading, chunking & indexing
│   ├── rag/
│   │   ├── state.py                # LangGraph RAGState TypedDict
│   │   ├── prompts.py              # Hardened batch grading, rewriting & answer prompts
│   │   ├── nodes.py                # Single-call structured grader, retriever, rewriter, generator
│   │   └── graph.py                # Compiled StateGraph, ask(), and SSE stream_ask()
│   └── api/
│       ├── schemas.py              # Pydantic request/response contracts
│       ├── routes.py               # /health, /ingest, /chat, /chat/stream, /documents
│       └── main.py                 # FastAPI app with CORS middleware
├── frontend/
│   └── web/                        # React + Vite + Tailwind CSS frontend
│       ├── src/
│       │   ├── components/         # CrystalOrb, Sidebar, MessageBubble, Composer, Modals
│       │   ├── App.jsx             # Multi-chat state, PDF ingest & Fetch SSE client
│       │   └── index.css           # Warm Stone & Molten Ember design system
│       └── package.json
├── evals/
│   ├── sample_dataset.json         # Starter evaluation dataset
│   ├── evaluators.py               # Deterministic + LLM-as-a-judge evaluators
│   └── run_eval.py                 # LangSmith offline evaluation runner
├── tests/
│   ├── check_retrieval.py          # Standalone semantic retrieval inspector
│   ├── test_api_and_graph.py       # Offline FastAPI, SSE & LangGraph routing tests
│   └── test_ingestion_and_evals.py # Offline deduplication, batch grader & eval tests
├── data/uploads/                   # Uploaded PDFs (gitignored)
├── chroma_db/                      # Persistent Chroma vector store (gitignored)
├── PROJECT_PLAN.md                 # Phased development & learning guide
├── requirements.txt
├── requirements-lock.txt
└── .env.example
```

## Quick Start

### 1. Backend Setup (Python 3.11+)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Add your `GOOGLE_API_KEY` and `LANGSMITH_API_KEY` to `.env`, then start FastAPI:
```powershell
uvicorn backend.api.main:app --reload
```

### 2. Frontend Setup (React + Vite)
```powershell
cd frontend/web
npm install
npm run dev
```
Open **http://127.0.0.1:5173/** in your browser!

### 3. Tests & Evaluations
```powershell
# Offline unit tests (no API key required)
.venv\Scripts\python.exe -m pytest -v

# LangSmith offline evaluation experiment (requires API keys + indexed PDFs)
.venv\Scripts\python.exe -m evals.run_eval --dataset rag-assistant-eval --prefix baseline
```
