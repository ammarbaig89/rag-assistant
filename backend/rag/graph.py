import os
import re
import time
from typing import Iterator
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END

from backend.core.config import CHAT_MODEL, EMBEDDING_MODEL
from backend.ingestion.pdf_loader import list_indexed_documents
from backend.rag.prompts import ANSWER_PROMPT
from backend.rag.state import RAGState
from backend.rag.nodes import (
    llm,
    extract_text,
    retrieve,
    grade_documents,
    route_after_grading,
    rewrite_question,
    generate,
)

ABSTENTION_ANSWER = (
    "I couldn't find enough information in the uploaded documents to answer that. "
    "As a document-grounded RAG assistant, I only respond using verified content from your uploaded PDFs — "
    "please upload a relevant document using the **+** button below or try rephrasing your question."
)

EMPTY_KB_ANSWER = (
    "I'm a document-grounded RAG assistant, and your knowledge base is currently empty. "
    "Please upload a PDF using the **+** button in the message box (or via **Knowledge Base** in the sidebar), "
    "and I'll answer your questions directly from your documents with verified page citations."
)

GREETING_PATTERN = re.compile(
    r"^\s*(?:(?:hi+|hello|hey(?:\s+there)?|yo|hola|good\s+(?:morning|afternoon|evening))[\s,!.]*)*"
    r"(?:hi+|hello|hey(?:\s+there)?|yo|hola|good\s+(?:morning|afternoon|evening)|"
    r"how\s+(?:are\s+you(?:\s+doing)?|you\s+doing|is\s+it\s+going)|what'?s\s+up|thanks|thank\s+you|thx)"
    r"[\s!?.,]*$",
    re.IGNORECASE,
)


def _is_greeting(text: str) -> bool:
    return bool(GREETING_PATTERN.match(text.strip()))


def _greeting_reply(doc_count: int) -> str:
    if doc_count > 0:
        noun = "document" if doc_count == 1 else "documents"
        return (
            f"Hello! I'm doing well, thank you for asking. I'm your document-grounded RAG assistant — "
            f"you currently have **{doc_count} {noun}** indexed and ready. "
            f"Ask me anything about your files, or attach another PDF using the **+** button below."
        )
    return (
        "Hello! I'm doing well, thank you for asking. I'm a document-grounded RAG assistant designed to "
        "answer questions strictly from your uploaded PDFs with verified citations. "
        "Please attach a PDF using the **+** button below to get started."
    )


builder = StateGraph(RAGState)
builder.add_node("retrieve", retrieve)
builder.add_node("grade_documents", grade_documents)
builder.add_node("rewrite_question", rewrite_question)
builder.add_node("generate", generate)

builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "grade_documents")
builder.add_conditional_edges(
    "grade_documents",
    route_after_grading,
    {"generate": "generate", "rewrite": "rewrite_question"},
)
builder.add_edge("rewrite_question", "retrieve")
builder.add_edge("generate", END)

rag_graph = builder.compile()


def _format_sources(documents: list) -> list[dict]:
    return [
        {
            "source": d.metadata.get("source", "unknown"),
            "page": (
                d.metadata["page"] + 1
                if isinstance(d.metadata.get("page"), int)
                else d.metadata.get("page")
            ),
            "preview": d.page_content[:240],
        }
        for d in documents
    ]


def _get_indexed_doc_count() -> int:
    try:
        return len(list_indexed_documents())
    except Exception:
        return 0


def ask(question: str, sources: list[str] | None = None) -> dict:
    """Invoke the Corrective RAG graph and return the answer with verified source metadata."""
    doc_count = _get_indexed_doc_count()
    if _is_greeting(question):
        return {"answer": _greeting_reply(doc_count), "sources": []}
    if doc_count == 0:
        return {"answer": EMPTY_KB_ANSWER, "sources": []}

    result = rag_graph.invoke(
        {
            "question": question,
            "rewritten_question": "",
            "documents": [],
            "answer": "",
            "retry_count": 0,
            "source_filter": sources or [],
        }
    )
    return {
        "answer": result["answer"],
        "sources": _format_sources(result["documents"]),
    }


def stream_ask(question: str, sources: list[str] | None = None) -> Iterator[dict]:
    """Stream live status updates, step-by-step pipeline trace telemetry, sources, and answer tokens."""
    langsmith_project = os.getenv("LANGSMITH_PROJECT", "langgraph-rag-learning")
    langsmith_enabled = os.getenv("LANGSMITH_TRACING", "false").lower() == "true"

    yield {
        "type": "trace",
        "step": "langsmith",
        "status": "active" if langsmith_enabled else "skipped",
        "detail": f"Project: {langsmith_project}" if langsmith_enabled else "Tracing disabled",
    }

    doc_count = _get_indexed_doc_count()

    # Pre-flight Fallback 0A: Casual Greeting / Small Talk (0 LLM calls, instant response)
    if _is_greeting(question):
        yield {"type": "trace", "step": "retrieve", "status": "skipped", "detail": "Greeting detected — no vector search needed"}
        yield {"type": "trace", "step": "grade", "status": "skipped", "detail": "Skipped grading"}
        yield {"type": "trace", "step": "router", "status": "fallback", "detail": "Pre-flight Greeting Fallback → instant introduction"}
        yield {"type": "trace", "step": "rewrite", "status": "skipped", "detail": "Skipped"}
        yield {"type": "trace", "step": "abstain", "status": "fallback", "ms": 0, "detail": "Handled via Greeting Guard (0 LLM tokens used)"}
        yield {"type": "trace", "step": "generate", "status": "skipped", "detail": "Skipped LLM generation"}
        yield {"type": "sources", "sources": []}
        yield {"type": "token", "text": _greeting_reply(doc_count)}
        yield {"type": "done"}
        return

    # Pre-flight Fallback 0B: Empty Knowledge Base (0 LLM calls, prompts user to upload PDF)
    if doc_count == 0:
        yield {"type": "trace", "step": "retrieve", "status": "fallback", "ms": 0, "detail": "ChromaDB has 0 indexed documents"}
        yield {"type": "trace", "step": "grade", "status": "skipped", "detail": "Skipped — no documents to grade"}
        yield {"type": "trace", "step": "router", "status": "fallback", "detail": "Empty Knowledge Base → prompting user to upload a PDF"}
        yield {"type": "trace", "step": "rewrite", "status": "skipped", "detail": "Skipped"}
        yield {"type": "trace", "step": "abstain", "status": "fallback", "ms": 0, "detail": "Empty KB Guard triggered (0 LLM tokens used)"}
        yield {"type": "trace", "step": "generate", "status": "skipped", "detail": "Skipped LLM generation"}
        yield {"type": "sources", "sources": []}
        yield {"type": "token", "text": EMPTY_KB_ANSWER}
        yield {"type": "done"}
        return

    source_filter = [s for s in (sources or []) if s]
    state: RAGState = {
        "question": question,
        "rewritten_question": "",
        "documents": [],
        "answer": "",
        "retry_count": 0,
        "source_filter": source_filter,
    }

    # 1. Core Step: Vector Retrieval
    scope_note = f" scoped to {', '.join(source_filter)}" if source_filter else ""
    yield {"type": "status", "message": f"Searching documents{scope_note}…"}
    yield {"type": "trace", "step": "retrieve", "status": "running", "detail": f"Embedding query with {EMBEDDING_MODEL} & searching ChromaDB{scope_note} (k=6)"}
    t0 = time.perf_counter()
    state.update(retrieve(state))
    retrieve_ms = round((time.perf_counter() - t0) * 1000)
    retrieved_count = len(state["documents"])
    yield {
        "type": "trace",
        "step": "retrieve",
        "status": "done",
        "ms": retrieve_ms,
        "detail": f"Retrieved {retrieved_count} candidate chunks from ChromaDB",
    }

    # 2. Secondary/Corrective Step: Single-Call Batch Relevance Grading
    yield {"type": "status", "message": "Grading relevance…"}
    yield {"type": "trace", "step": "grade", "status": "running", "detail": f"1 batch structured LLM call ({CHAT_MODEL})"}
    t0 = time.perf_counter()
    state.update(grade_documents(state))
    grade_ms = round((time.perf_counter() - t0) * 1000)
    kept_count = len(state["documents"])
    yield {
        "type": "trace",
        "step": "grade",
        "status": "done",
        "ms": grade_ms,
        "detail": f"Kept {kept_count}/{retrieved_count} relevant chunks",
    }

    # 3. Conditional Router & Fallback 1: Query Rewrite + Re-retrieve
    route = route_after_grading(state)
    if route == "rewrite":
        yield {
            "type": "trace",
            "step": "router",
            "status": "fallback",
            "detail": "0 relevant chunks → triggering Fallback 1 (Query Rewrite)",
        }
        yield {"type": "status", "message": "Refining search query…"}
        yield {"type": "trace", "step": "rewrite", "status": "running", "detail": f"Rewriting query with {CHAT_MODEL}"}
        t0 = time.perf_counter()
        state.update(rewrite_question(state))
        rewrite_ms = round((time.perf_counter() - t0) * 1000)
        yield {
            "type": "trace",
            "step": "rewrite",
            "status": "done",
            "ms": rewrite_ms,
            "detail": f"Rewritten: \"{state['rewritten_question'][:80]}\"",
        }

        yield {"type": "status", "message": "Searching again…"}
        t0 = time.perf_counter()
        state.update(retrieve(state))
        r2_ms = round((time.perf_counter() - t0) * 1000)
        r2_count = len(state["documents"])

        yield {"type": "status", "message": "Grading refined results…"}
        t0 = time.perf_counter()
        state.update(grade_documents(state))
        g2_ms = round((time.perf_counter() - t0) * 1000)
        k2_count = len(state["documents"])
        yield {
            "type": "trace",
            "step": "retrieve",
            "status": "done",
            "ms": retrieve_ms + r2_ms,
            "detail": f"Retry retrieved {r2_count} chunks → {k2_count} relevant",
        }
        yield {
            "type": "trace",
            "step": "grade",
            "status": "done",
            "ms": grade_ms + g2_ms,
            "detail": f"After retry: {k2_count}/{r2_count} relevant chunks",
        }
    else:
        yield {
            "type": "trace",
            "step": "router",
            "status": "done",
            "detail": f"Relevant evidence found ({kept_count} chunks) → proceed to Generate",
        }
        yield {
            "type": "trace",
            "step": "rewrite",
            "status": "skipped",
            "detail": "Not needed (first retrieval passed relevance gate)",
        }

    sources = _format_sources(state["documents"])
    yield {"type": "sources", "sources": sources}

    # 4. Fallback 2: Fast-Path Abstention when no relevant chunks remain
    if not state["documents"]:
        yield {
            "type": "trace",
            "step": "abstain",
            "status": "fallback",
            "ms": 0,
            "detail": "0 relevant chunks after retry → Fast-Path Abstention (0 LLM tokens used)",
        }
        yield {
            "type": "trace",
            "step": "generate",
            "status": "skipped",
            "detail": "Skipped generation to prevent hallucination",
        }
        yield {"type": "token", "text": ABSTENTION_ANSWER}
        yield {"type": "done"}
        return

    yield {
        "type": "trace",
        "step": "abstain",
        "status": "skipped",
        "detail": "Evidence verified — abstention not triggered",
    }

    # 5. Core Step: Grounded SSE Generation
    yield {"type": "trace", "step": "generate", "status": "running", "detail": f"Streaming grounded answer via {CHAT_MODEL} (SSE)"}
    parts = []
    for doc in state["documents"]:
        source = doc.metadata.get("source", "unknown source")
        raw_page = doc.metadata.get("page")
        page = (raw_page + 1) if isinstance(raw_page, int) else (raw_page or "unknown")
        parts.append(f"[{source}, page {page}]\n{doc.page_content}")
    context = "\n\n".join(parts)

    t0 = time.perf_counter()
    ttft_ms = None
    chain = ChatPromptTemplate.from_template(ANSWER_PROMPT) | llm
    for chunk in chain.stream({"context": context, "question": state["question"]}):
        text = extract_text(chunk, strip=False)
        if text:
            if ttft_ms is None:
                ttft_ms = round((time.perf_counter() - t0) * 1000)
            yield {"type": "token", "text": text}

    gen_ms = round((time.perf_counter() - t0) * 1000)
    yield {
        "type": "trace",
        "step": "generate",
        "status": "done",
        "ms": gen_ms,
        "detail": f"Streamed via SSE · TTFT {ttft_ms or gen_ms}ms · Total {gen_ms}ms",
    }
    if langsmith_enabled:
        yield {
            "type": "trace",
            "step": "langsmith",
            "status": "done",
            "detail": f"Trace logged to LangSmith ({langsmith_project})",
        }

    yield {"type": "done"}
