# rag-assistant

A production-structured **Corrective RAG Document Knowledge-Base Assistant** built with **LangGraph**, **LangChain + OpenAI**, **ChromaDB**, **FastAPI**, **Streamlit (Interactive 3D Glassmorphism UI)**, and **LangSmith**.

## Key Features
- **Corrective RAG (LangGraph):** `retrieve → grade_documents → conditional rewrite_question → generate` with explicit `retry_count` guard and abstention when evidence is absent.
- **Performance & Hardening (Phase 8):**
  - Cached persistent ChromaDB client (`@lru_cache`)
  - Duplicate-safe PDF ingestion using SHA-256 file hashing + deterministic chunk IDs + preserved original filenames
  - Parallel batch relevance grading (`max_concurrency=4`) using schema-constrained Pydantic `GradeResult` output
  - Prompt-injection guardrails treating retrieved context strictly as untrusted data
  - Document management endpoints (`GET /documents`, `DELETE /documents/{source}`)
- **LangSmith Evaluation Harness (Phase 7):** Starter dataset + deterministic and LLM-as-a-judge evaluators (`evals/run_eval.py`).
- **Interactive 3D Glassmorphism UI:** Warm Alabaster Stone & Molten Ember theme, expandable glass sidebar, interactive squeezable light-throwing 3D crystal orb, multi-chat history, and PDF upload built directly into the message box.

## Project Structure

```text
.
├── backend/
│   ├── core/
│   │   └── config.py               # Environment & model configuration
│   ├── ingestion/
│   │   ├── vectorstore.py          # Cached persistent ChromaDB + OpenAI embeddings
│   │   └── pdf_loader.py           # Duplicate-safe PDF loading, chunking & indexing
│   ├── rag/
│   │   ├── state.py                # LangGraph RAGState TypedDict
│   │   ├── prompts.py              # Hardened grading, rewriting & grounded prompts
│   │   ├── nodes.py                # Parallel structured grader, retriever, rewriter, generator
│   │   └── graph.py                # Compiled StateGraph & ask() entrypoint
│   └── api/
│       ├── schemas.py              # Pydantic request/response contracts
│       ├── routes.py               # /health, /ingest, /chat, /documents endpoints
│       └── main.py                 # FastAPI application entrypoint
├── frontend/
│   └── streamlit_app.py            # Interactive 3D Glassmorphism chat UI
├── evals/
│   ├── sample_dataset.json         # Starter evaluation dataset
│   ├── evaluators.py               # Deterministic + LLM-as-a-judge evaluators
│   └── run_eval.py                 # LangSmith offline evaluation runner
├── tests/
│   ├── check_retrieval.py          # Standalone semantic retrieval inspector
│   ├── test_api_and_graph.py       # Offline FastAPI & LangGraph routing tests
│   └── test_ingestion_and_evals.py # Offline deduplication, batch grader & eval tests
├── data/uploads/                   # Uploaded PDFs (gitignored)
├── chroma_db/                      # Persistent Chroma vector store (gitignored)
├── PROJECT_PLAN.md                 # Complete phased development & learning guide
├── requirements.txt
├── requirements-lock.txt
└── .env.example
```

## Quick Start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your `OPENAI_API_KEY` and `LANGSMITH_API_KEY` to `.env`, then run:

**Terminal 1 — FastAPI Backend:**
```powershell
.venv\Scripts\Activate.ps1
uvicorn backend.api.main:app --reload
```

**Terminal 2 — Streamlit UI:**
```powershell
.venv\Scripts\Activate.ps1
streamlit run frontend/streamlit_app.py
```

**Run Offline Unit Tests (no API key required):**
```powershell
.venv\Scripts\python.exe -m pytest -v
```

**Run LangSmith Offline Evaluation (requires API keys + indexed PDFs):**
```powershell
.venv\Scripts\python.exe -m evals.run_eval --dataset rag-assistant-eval --prefix baseline
```
