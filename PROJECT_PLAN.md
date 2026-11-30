# Corrective RAG Assistant — Phased Development & Learning Plan

A step-by-step, learning-first roadmap for building a **Document Knowledge-Base Assistant** powered by **LangGraph**, **LangChain + OpenAI**, **ChromaDB**, **FastAPI**, **Streamlit**, and **LangSmith**.

> **Core Goal:** Upload PDFs, ask questions, receive grounded answers with filename/page source metadata, abstain when evidence is missing, trace every run in LangSmith, and measure quality with a repeatable evaluation dataset.

---

## Architecture Overview

```mermaid
flowchart TD
    UI["Streamlit UI (Upload + Chat)"] -->|HTTP| API["FastAPI Backend (/ingest, /chat, /health)"]

    API -->|/ingest| Loader["PyPDFLoader + Text Splitter"]
    Loader --> Emb["OpenAI Embeddings"]
    Emb --> Chroma[("ChromaDB Persistent Vectors")]

    API -->|/chat| Graph["LangGraph Corrective RAG"]
    Graph -->|retrieve| Chroma
    Graph -->|grade / rewrite / generate| LLM["OpenAI Chat Model"]

    Graph -.->|Traces & Evals| LS["LangSmith Observability"]
```

### LangGraph Corrective RAG Flow

```mermaid
flowchart LR
    START([START]) --> Retrieve[retrieve]
    Retrieve --> Grade[grade_documents]
    Grade -->|Relevant docs found| Generate[generate]
    Grade -->|No relevant docs & retry_count < 1| Rewrite[rewrite_question]
    Grade -->|No relevant docs & retry_count >= 1| Generate
    Rewrite --> Retrieve
    Generate --> END([END])
```

---

## Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Workflow** | LangGraph | Explicit `StateGraph`, `TypedDict` state, nodes, edges, conditional routing |
| **LLM & Embeddings** | OpenAI via LangChain | Query grading, rewriting, embeddings, and grounded generation |
| **Vector Store** | ChromaDB | Persistent semantic search over chunked PDF documents |
| **Backend** | FastAPI | `/health`, `/ingest`, and `/chat` REST endpoints |
| **Interface** | Streamlit | PDF upload sidebar + chat interface with expandable sources |
| **Observability** | LangSmith | Tracing, debugging, datasets, evaluators, and experiments |

---

## Phased Build Roadmap (M0 – M8)

### Phase 0: Environment & Repository Setup (`M0`)
**Goal:** Set up Git, Python virtual environment, dependencies, and secret management.

- **What you will learn:** Virtual environments, dependency pinning (`requirements-lock.txt`), why secrets stay on the backend, and how `python-dotenv` loads config.
- **Files to create/configure:**
  - `.gitignore` *(created)*
  - `.env.example` *(created)*
  - `requirements.txt` *(created)*
  - `.env` *(copy from `.env.example` and add your real `OPENAI_API_KEY` and `LANGSMITH_API_KEY` — never commit)*
  - `app/config.py`
- **Tasks:**
  1. Initialize Git repository and connect to your remote repo.
  2. Create and activate Python 3.11+ virtual environment (`.venv`).
  3. Install packages from `requirements.txt` and freeze resolved versions (`pip freeze > requirements-lock.txt`).
  4. Implement `app/config.py` with `load_dotenv()` and a `required()` helper for `OPENAI_API_KEY`, plus defaults for `CHAT_MODEL`, `EMBEDDING_MODEL`, `CHROMA_PATH`, and `COLLECTION_NAME`.
- **Checkpoint:** Running `python -c "import app.config; print(app.config.CHAT_MODEL)"` succeeds without exposing keys.
- **Learning Check:** Can you explain what each package in `requirements.txt` and each key in `.env` does?

---

### Phase 1: PDF Ingestion Pipeline (`M1`)
**Goal:** Convert PDFs into overlapping text chunks with metadata, embed them, and persist them in ChromaDB.

- **What you will learn:** Document loading, why chunk size (`800`) and overlap (`120`) matter, vector embeddings, and persistent collections vs. in-memory stores.
- **Files to create:**
  - `app/ingestion.py`
- **Tasks:**
  1. Implement `get_vector_store()` using `OpenAIEmbeddings` and persistent `Chroma`.
  2. Implement `ingest_pdf(file_path: str) -> int`:
     - Validate file existence and `.pdf` extension.
     - Load pages with `PyPDFLoader`.
     - Split with `RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120, add_start_index=True)`.
     - Attach clean `source` filename metadata to each chunk.
     - Raise `ValueError` if no extractable text is found (e.g., scanned PDF).
     - Add chunks to ChromaDB and return chunk count.
  3. Place a small sample PDF in `data/uploads/` and test ingestion.
- **Checkpoint:** `ingest_pdf("data/uploads/sample.pdf")` returns a positive chunk count and creates files inside `chroma_db/`.
- **Learning Check:** Explain how a PDF page becomes searchable vectors, and why scanned PDFs might return 0 chunks.

---

### Phase 2: Semantic Retrieval Verification (`M2`)
**Goal:** Verify vector similarity search independently before adding any LLM generation.

- **What you will learn:** Top-k similarity search, embedding distance vs. keyword matching, and inspecting retrieved metadata (`source`, `page`).
- **Files to create:**
  - Quick verification script or test in `tests/` (e.g., `tests/test_retrieval.py`)
- **Tasks:**
  1. Query `get_vector_store().similarity_search(query, k=4)` with direct questions and paraphrased questions.
  2. Print returned chunk previews and `metadata` (`source`, `page`).
  3. Test an unrelated question to see what Chroma still returns (vector search *always* returns top-k neighbors, even if irrelevant — motivating the grader in Phase 3!).
- **Checkpoint:** Relevant chunks appear in top-4 for known questions; you can inspect exact chunk text and page numbers.
- **Learning Check:** Why does raw similarity search still return results for unanswerable questions?

---

### Phase 3: LangGraph Corrective RAG Workflow (`M3`)
**Goal:** Build the stateful Corrective RAG graph with retrieval, relevance grading, conditional query rewriting, and generation.

- **What you will learn:** LangGraph `StateGraph`, `TypedDict` state schema, nodes, edges, conditional routing, and preventing infinite loops with `retry_count`.
- **Files to create:**
  - `app/prompts.py`
  - `app/graph.py`
- **Tasks:**
  1. Write `GRADE_PROMPT`, `REWRITE_PROMPT`, and `ANSWER_PROMPT` in `app/prompts.py`.
  2. Define `RAGState(TypedDict)` in `app/graph.py` (`question`, `rewritten_question`, `documents`, `answer`, `retry_count`).
  3. Implement nodes:
     - `retrieve`: searches Chroma using `rewritten_question` or `question` (`k=4`).
     - `grade_documents`: grades each chunk (`YES`/`NO`) and filters to relevant ones.
     - `rewrite_question`: rewrites the original question to improve retrieval and increments `retry_count`.
     - `generate`: formats retrieved chunks with `[source, page N]` and generates the final answer.
  4. Implement `route_after_grading` conditional edge (`generate` if relevant docs exist or `retry_count >= 1`, else `rewrite`).
  5. Compile `rag_graph` and expose an `ask(question: str) -> dict` helper returning `answer` and structured `sources`.
- **Checkpoint:** `ask("...")` returns a grounded answer with source list from Python.
- **Learning Check:** Trace the exact path through the graph when (a) first retrieval succeeds, (b) first retrieval fails and rewrite succeeds, and (c) both retrievals fail.

---

### Phase 4: Grounding, Abstention & Edge-Case Testing (`M4`)
**Goal:** Validate that the assistant stays faithful to uploaded documents and abstains cleanly when evidence is missing.

- **What you will learn:** Hallucination control, abstention behavior, and why backend-returned `Document` metadata is more reliable than prompt-only citations.
- **Test Matrix to Run:**
  | Test Case | Expected Behavior | What to Inspect |
  | :--- | :--- | :--- |
  | Answer exists in PDF | Grounded answer with source | Retrieved chunks + output |
  | Answer absent from PDF | Explicit abstention, no invented facts | Empty/irrelevant retrieval |
  | Paraphrased question | Semantic retrieval finds evidence | Rewritten query + chunks |
  | Ambiguous question | States uncertainty or asks for clarification | Context relevance |
  | Scanned PDF | Clear error / no extractable text | Loader output + chunk count |
  | Conflicting PDFs | Exposes conflict; does not overstate certainty | Source metadata + context |
- **Checkpoint:** All 6 behaviors are tested and observed.
- **Learning Check:** Why are prompt-based citations alone not guaranteed to be accurate?

---

### Phase 5: FastAPI Backend & Streamlit UI (`M5`)
**Goal:** Separate backend orchestration from the user interface over HTTP.

- **What you will learn:** REST API design with FastAPI, Pydantic schemas, file upload validation, HTTP error codes (`400`, `413`, `500`), and Streamlit session state.
- **Files to create:**
  - `app/api.py`
  - `ui/streamlit_app.py`
- **Tasks:**
  1. Build `app/api.py` with:
     - `GET /health`
     - `POST /ingest` (PDF check, 20 MB limit, UUID filename, cleanup on failure)
     - `POST /chat` (non-empty question validation, calls `ask()`)
  2. Test endpoints via Swagger UI (`http://127.0.0.1:8000/docs`).
  3. Build `ui/streamlit_app.py` with:
     - Sidebar PDF uploader + "Index PDF" button calling `/ingest`
     - Chat history in `st.session_state.messages`
     - Chat input calling `/chat` with spinner and expandable `Retrieved sources`
- **Checkpoint:** Upload a PDF in Streamlit, ask a question, and inspect both the answer and expandable sources.
- **Learning Check:** Why must ChromaDB and API keys stay strictly on the FastAPI backend rather than inside Streamlit?

---

### Phase 6: LangSmith Tracing & Debugging (`M6`)
**Goal:** Inspect full graph executions, node latencies, token usage, and root causes in LangSmith.

- **What you will learn:** Traces vs. runs, diagnosing retrieval failures vs. generation failures, latency attribution (e.g., sequential LLM grader calls), and trace privacy.
- **Tasks:**
  1. Verify `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, and `LANGSMITH_PROJECT=langgraph-rag-learning` in `.env` and restart FastAPI.
  2. Run several chat requests (answerable, unanswerable, paraphrased).
  3. Open [LangSmith](https://smith.langchain.com/) and inspect:
     - Overall graph latency & status
     - `retrieve` query and returned chunks
     - `grade_documents` verdicts (was grading too strict?)
     - `rewrite_question` output (did it preserve intent?)
     - `generate` prompt context and token usage
- **Checkpoint:** You can locate any chat request trace in LangSmith and diagnose whether an error came from retrieval, grading, rewriting, or generation.
- **Learning Check:** Apply the golden debugging habit: *always diagnose the earliest incorrect stage before touching the generation prompt.*

---

### Phase 7: Evaluation Datasets & Experiments (`M7`)
**Goal:** Replace casual manual testing with repeatable LangSmith evaluation experiments.

- **What you will learn:** Offline evaluation vs. online feedback loops, deterministic evaluators vs. LLM-as-a-judge, and measuring one variable change at a time.
- **Files to create:**
  - `evals/` scripts or dataset runner (e.g., `evals/run_eval.py`)
- **Tasks:**
  1. Curate 20–30 representative test examples in a LangSmith dataset (direct, paraphrased, unanswerable, multi-part, conflicting).
  2. Implement a deterministic evaluator (e.g., `exact_fact_present`) and LLM-as-a-judge evaluators covering:
     - Answer correctness
     - Faithfulness (claims supported by context)
     - Retrieval relevance & context recall
     - Abstention quality
     - Latency & cost
  3. Run a baseline experiment, inspect failed traces, change **one** variable (e.g., `chunk_size`, `k`, prompt, or model), and compare experiments.
- **Checkpoint:** Two comparable experiment runs exist in LangSmith with inspectable failed examples.
- **Learning Check:** Explain the difference between offline evaluation and an online production feedback loop.

---

### Phase 8: Testing & Production Hardening (`M8`)
**Goal:** Add automated tests and understand what separates this learning starter from a production system.

- **What you will learn:** Automated API/unit testing (`pytest`), document lifecycle management, security, and reliability patterns.
- **Tasks:**
  1. Write `pytest` tests in `tests/` covering:
     - Valid/invalid PDF ingestion
     - Empty question returns HTTP `400`
     - Grounded answer & abstention checks
     - No secrets leaked in responses/logs
  2. Plan/implement hardening upgrades as needed:
     - **Document lifecycle:** stable chunk IDs, file hashes, duplicate detection, delete/re-index
     - **Structured grading:** Pydantic structured output instead of raw `YES`/`NO` text parsing
     - **Retrieval quality:** hybrid search, metadata filters, reranking
     - **Reliability:** retries with backoff, timeouts, rate limiting, graph step budget
     - **Security:** auth/authz, upload scanning, prompt-injection defense (treat retrieved text as untrusted data)
     - **Conversation memory:** LangGraph checkpointers + thread IDs (only after single-turn RAG is reliable)
     - **Observability privacy:** PII redaction, retention policies, access controls
- **Checkpoint:** Automated test suite passes; you can articulate each production gap and its mitigation.

---

## Common Failure Modes Quick Reference

| Symptom | First Place to Investigate |
| :--- | :--- |
| Relevant answer not found | Chunking, embedding model, `top-k`; inspect chunks & query |
| Wrong document retrieved | Ambiguous terms or missing metadata filters; inspect top results |
| Unsupported answer | Weak grounding prompt or irrelevant context passed to `generate` |
| No answer despite evidence | Over-strict grader or poor query rewrite; inspect verdicts |
| Duplicate results | Repeated PDF uploads; add stable chunk IDs & source hashing |
| Slow response | Sequential LLM grader calls; inspect trace timings |
| High cost | Too many chunks or grader calls; measure tokens & reduce context |
| Scanned PDF empty | No text layer; add OCR or layout-aware parsing |

---

## Definition of Done

- [ ] Explain embeddings, chunking, vector search, and retrieval.
- [ ] Explain LangGraph state, nodes, edges, and conditional routing.
- [ ] Upload a PDF and inspect indexed chunks.
- [ ] Answer a supported question with source filename and page metadata.
- [ ] Abstain cleanly on an unsupported question.
- [ ] Find and inspect a request trace in LangSmith.
- [ ] Diagnose retrieval failure vs. generation failure.
- [ ] Create an evaluation dataset and run a comparable experiment.
- [ ] Explain production hardening requirements.

---

## Official References

- [LangChain Learn / Tutorials](https://docs.langchain.com/oss/python/learn)
- [LangGraph Python Documentation](https://docs.langchain.com/oss/python/langgraph/)
- [LangSmith Documentation](https://docs.langchain.com/langsmith/home)
- [LangSmith Evaluation Types](https://docs.langchain.com/langsmith/evaluation-types)
- [LangSmith Online LLM-as-Judge](https://docs.langchain.com/langsmith/online-evaluations-llm-as-judge)
- [OpenAI Chat Integration](https://docs.langchain.com/oss/python/integrations/chat/openai)
- [Chroma Vector Store Integration](https://docs.langchain.com/oss/python/integrations/vectorstores/chroma)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Chroma Documentation](https://docs.trychroma.com/)
