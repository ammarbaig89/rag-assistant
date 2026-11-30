# rag-assistant

A learning-first **Corrective RAG Document Knowledge-Base Assistant** built in structured phases using **LangGraph**, **LangChain + OpenAI**, **ChromaDB**, **FastAPI**, **Streamlit**, and **LangSmith**.

## Project Roadmap

Follow the complete phase-by-phase build and learning guide in [PROJECT_PLAN.md](PROJECT_PLAN.md).

## Project Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── config.py        # Phase 0: Environment & model configuration
│   ├── ingestion.py     # Phase 1: PDF loading, chunking & ChromaDB indexing
│   ├── prompts.py       # Phase 3: Grading, rewriting & grounded answer prompts
│   ├── graph.py         # Phase 3: LangGraph Corrective RAG workflow
│   └── api.py           # Phase 5: FastAPI backend (/health, /ingest, /chat)
├── ui/
│   └── streamlit_app.py # Phase 5: Streamlit upload & chat UI
├── data/
│   └── uploads/         # Uploaded PDFs (gitignored)
├── chroma_db/           # Persistent Chroma vector store (gitignored)
├── tests/               # Retrieval, grounding & API tests
├── PROJECT_PLAN.md      # Full phased development & learning guide
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
└── .gitignore
```

## Quick Start (Phase 0)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill in `OPENAI_API_KEY` and `LANGSMITH_API_KEY` inside `.env`, then proceed through [PROJECT_PLAN.md](PROJECT_PLAN.md).
