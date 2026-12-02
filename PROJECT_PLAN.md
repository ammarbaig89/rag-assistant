# Corrective RAG Assistant — Phased Development & Learning Plan

A step-by-step, learning-first roadmap for building a **Document Knowledge-Base Assistant** powered by **LangGraph**, **Google Gemini (`gemini-3.5-flash-lite` + `gemini-embedding-001`)**, **ChromaDB**, **FastAPI (SSE)**, **React + Vite + Tailwind CSS**, and **LangSmith**.

> **Core Goal:** Upload PDFs, ask questions, receive grounded answers with filename/page source metadata, abstain when evidence is missing, trace every run in LangSmith, and measure quality with a repeatable evaluation dataset.

---

## Live Progress Summary

| Phase | Milestone | Status | Notes |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Environment & Repo Setup (`M0`) | ✅ **DONE** | GitHub repo, `.venv`, `requirements.txt`, `.env` (Gemini + LangSmith), `backend/core/config.py` |
| **Phase 1** | PDF Ingestion Pipeline (`M1`) | ✅ **DONE** | `backend/ingestion/pdf_loader.py` & `vectorstore.py` (SHA-256 dedupe, 1000-char chunks, Gemini 3072-dim) |
| **Phase 2** | Semantic Retrieval (`M2`) | ✅ **DONE** | `tests/check_retrieval.py` + verified live top-`k=6` retrieval in ChromaDB |
| **Phase 3** | LangGraph Corrective RAG (`M3`) | ✅ **DONE** | `backend/rag/` (`state`, `prompts`, `nodes`, `graph`) + single-call batch grader + SSE `stream_ask()` |
| **Phase 4** | Grounding, Abstention & Fallbacks (`M4`) | ✅ **DONE** | Grounded citations, greeting & empty-KB fallbacks, fast-path abstention verified live |
| **Phase 5** | FastAPI Backend & React UI (`M5`) | ✅ **DONE** | Layered FastAPI SSE API + flagship React/Vite/Tailwind UI + Live Visual LangGraph Flow Simulator |
| **Phase 6** | LangSmith Tracing & Debugging (`M6`) | 🟡 **Wired — Inspect Live** | API key verified & tracing enabled; open `smith.langchain.com` to inspect live traces |
| **Phase 7** | Evaluation Datasets & Experiments (`M7`) | 🟡 **Code Built — Run Evals** | `evals/` harness built & unit-tested; customize `sample_dataset.json` and run 2 experiments in LangSmith |
| **Phase 8** | Testing & Production Hardening (`M8`) | 🟡 **Core Hardened — Optional Left** | 15/15 tests, dedupe, structured grading, prompt-injection defense done; memory/auth/hybrid/OCR optional |

---

## Phased Build Roadmap (M0 – M8)

### ✅ Phase 0: Environment & Repository Setup (`M0`) — DONE
- [x] Git repo connected to `https://github.com/ammarbaig89/rag-assistant.git`.
- [x] Python 3.14 `.venv` created, dependencies installed & pinned in `requirements-lock.txt`.
- [x] `.env` configured with live `GOOGLE_API_KEY` and `LANGSMITH_API_KEY` (gitignored).
- [x] `backend/core/config.py` implemented and verified.

### ✅ Phase 1: PDF Ingestion Pipeline (`M1`) — DONE
- [x] Persistent ChromaDB store (`./chroma_db`, collection `knowledge_base`) with `@lru_cache` in `backend/ingestion/vectorstore.py`.
- [x] `ingest_pdf()` in `backend/ingestion/pdf_loader.py` with `PyPDFLoader`, `RecursiveCharacterTextSplitter(1000, 150)`, SHA-256 duplicate-skip hashing, deterministic chunk IDs, and original filename metadata.
- [x] Document management helpers (`list_indexed_documents`, `delete_document_by_source`) verified live.

### ✅ Phase 2: Semantic Retrieval Verification (`M2`) — DONE
- [x] Standalone retrieval inspector script in `tests/check_retrieval.py`.
- [x] Verified live semantic search (`k=6`) returning relevant passages with 1-based page numbers and source filenames.

### ✅ Phase 3: LangGraph Corrective RAG Workflow (`M3`) — DONE
- [x] `RAGState(TypedDict)` in `backend/rag/state.py`.
- [x] Hardened prompts in `backend/rag/prompts.py` (batch grading, query rewrite, structured grounded answer with prompt-injection defense).
- [x] Single-call structured Pydantic grader (`BatchGradeResult`) in `backend/rag/nodes.py` (~3× lower quota & latency).
- [x] Compiled `StateGraph` + `ask()` + live SSE `stream_ask()` with real-time `trace` telemetry in `backend/rag/graph.py`.

### ✅ Phase 4: Grounding, Abstention & Fallbacks (`M4`) — DONE
- [x] Grounded multi-section answers with clickable inline `[source, page N]` citations verified live.
- [x] Pre-flight Greeting Fallback & Empty Knowledge Base Fallback (0 wasted LLM tokens).
- [x] Fast-Path Abstention when 0 relevant chunks remain after retry.
- [ ] *(Optional manual edge tests)* Test a scanned image-only PDF (OCR error path) and two conflicting PDFs side-by-side.

### ✅ Phase 5: FastAPI Backend & React UI (`M5`) — DONE
- [x] Layered FastAPI backend (`backend/api/main.py`, `routes.py`, `schemas.py`) with CORS, `/health`, `/ingest`, `/chat`, `/chat/stream` (SSE), `GET /documents`, and `DELETE /documents/{source}`.
- [x] Replaced starter Streamlit prototype with flagship **React 19 + Vite + Tailwind CSS v4** app (`frontend/web/`):
  - Borderless floating frosted-glass dock sidebar with spring morph & single-chat delete
  - Interactive 3D crystal-glass Ember Orb (click to throw light, hold to squeeze)
  - Unified PDF + canned-prompt composer with upload-first guard
  - Clickable inline citation pills & expandable Sources drawer
  - Persistent Document & Query History modal
  - Live asynchronous **Visual LangGraph Pipeline Flow** node-state graph & simulator

### 🟡 Phase 6: LangSmith Tracing & Debugging (`M6`) — WIRED (PENDING LIVE INSPECTION)
- [x] `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` verified connected, project `langgraph-rag-learning`.
- [ ] Open [smith.langchain.com](https://smith.langchain.com/) → **Tracing Projects → `langgraph-rag-learning`**, inspect a real chat trace (`retrieve`, `grade_documents`, `rewrite_question`, `generate`), and verify node latencies & token counts.

### 🟡 Phase 7: Evaluation Datasets & Experiments (`M7`) — CODE BUILT (PENDING EXPERIMENT RUN)
- [x] Starter dataset (`evals/sample_dataset.json`), deterministic + Gemini LLM-as-a-judge evaluators (`evals/evaluators.py`), and LangSmith experiment runner (`evals/run_eval.py`) implemented and unit-tested.
- [ ] Customize `evals/sample_dataset.json` with 15–30 real questions & reference answers from your uploaded PDFs.
- [ ] Run baseline experiment (`python -m evals.run_eval --dataset rag-assistant-eval --prefix baseline`).
- [ ] Change **one** variable (e.g., `chunk_size`, `k`, or prompt), re-run with `--prefix exp-2`, and compare both runs in LangSmith.

### 🟡 Phase 8: Testing & Production Hardening (`M8`) — CORE HARDENED (OPTIONAL ENTERPRISE ITEMS LEFT)
- [x] **15/15 offline `pytest` unit tests** passing (`tests/test_api_and_graph.py`, `tests/test_ingestion_and_evals.py`).
- [x] SHA-256 duplicate-skip ingestion, deterministic chunk IDs, delete endpoint, structured Pydantic batch grading, prompt-injection guardrails, retries/timeouts, and SSE streaming.
- [ ] **Not yet implemented *(optional production-scale upgrades)*:**
  - Multi-turn conversation memory (LangGraph checkpointer + `thread_id`)
  - Hybrid search (BM25 + vector) and cross-encoder reranking
  - OCR / layout-aware parsing for scanned PDFs
  - Authentication, authorization, rate limiting, and multi-tenant isolation
  - Trace PII redaction & retention policies

---

## Definition of Done

- [x] Explain embeddings, chunking, vector search, and ChromaDB retrieval.
- [x] Explain LangGraph state, nodes, edges, and conditional routing.
- [x] Upload a PDF and inspect indexed chunks.
- [x] Answer a supported question with verified filename and page metadata.
- [x] Abstain cleanly on an unsupported question (plus Greeting & Empty-KB fallbacks).
- [ ] Find and inspect a live request trace in LangSmith (**Phase 6**).
- [x] Diagnose retrieval failure vs. generation failure.
- [ ] Customize the evaluation dataset and compare two LangSmith experiments (**Phase 7**).
- [x] Core production hardening & automated `pytest` suite passing (**Phase 8**).
