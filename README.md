# rag-assistant

A production-structured **Corrective RAG Document Knowledge-Base Assistant** built with **LangGraph**, **LangChain + OpenAI**, **ChromaDB**, **FastAPI**, **Streamlit (3D Glassmorphism UI)**, and **LangSmith**.

## Project Roadmap

Follow the complete phase-by-phase build and learning guide in [PROJECT_PLAN.md](PROJECT_PLAN.md).

## Standard Layered Project Structure

```text
.
├── backend/
│   ├── core/
│   │   └── config.py           # Environment & model configuration
│   ├── ingestion/
│   │   ├── vectorstore.py      # Persistent ChromaDB + OpenAI embeddings
│   │   └── pdf_loader.py       # PDF loading, chunking & indexing
│   ├── rag/
│   │   ├── state.py            # LangGraph RAGState TypedDict
│   │   ├── prompts.py          # Grading, rewriting & grounded answer prompts
│   │   ├── nodes.py            # retrieve, grade, rewrite, generate & router
│   │   └── graph.py            # Compiled StateGraph & ask() entrypoint
│   └── api/
│       ├── schemas.py          # Pydantic request/response contracts
│       ├── routes.py           # /health, /ingest, /chat endpoints
│       └── main.py             # FastAPI application entrypoint
├── frontend/
│   └── streamlit_app.py        # 3D Glassmorphism upload & chat UI
├── evals/                      # Phase 7: LangSmith datasets & evaluators
├── tests/
│   ├── check_retrieval.py      # Standalone semantic retrieval inspector
│   └── test_api_and_graph.py   # Offline API & graph routing tests
├── data/
│   └── uploads/                # Uploaded PDFs (gitignored)
├── chroma_db/                  # Persistent Chroma vector store (gitignored)
├── PROJECT_PLAN.md             # Full phased development & learning guide
├── requirements.txt            # Python dependencies
├── requirements-lock.txt       # Exact resolved dependency versions
├── .env.example                # Environment variable template
└── .gitignore
```

## Quick Start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill in `OPENAI_API_KEY` and `LANGSMITH_API_KEY` inside `.env`, then run the backend and frontend in two terminals:

**Terminal 1 — FastAPI Backend:**
```powershell
.venv\Scripts\Activate.ps1
uvicorn backend.api.main:app --reload
```

**Terminal 2 — Streamlit 3D UI:**
```powershell
.venv\Scripts\Activate.ps1
streamlit run frontend/streamlit_app.py
```

**Run Tests:**
```powershell
.venv\Scripts\python.exe -m pytest -v
```
