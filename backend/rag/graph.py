import os
import time
from typing import Iterator
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END

from backend.core.config import CHAT_MODEL, EMBEDDING_MODEL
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

ABSTENTION_ANSWER = "I couldn't find enough information in the uploaded documents to answer that."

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


def ask(question: str) -> dict:
    """Invoke the Corrective RAG graph and return the answer with verified source metadata."""
    result = rag_graph.invoke(
        {
            "question": question,
            "rewritten_question": "",
            "documents": [],
            "answer": "",
            "retry_count": 0,
        }
    )
    return {
        "answer": result["answer"],
        "sources": _format_sources(result["documents"]),
    }


def stream_ask(question: str) -> Iterator[dict]:
    """Stream live status updates, step-by-step pipeline trace telemetry, sources, and answer tokens."""
    state: RAGState = {
        "question": question,
        "rewritten_question": "",
        "documents": [],
        "answer": "",
        "retry_count": 0,
    }
    langsmith_project = os.getenv("LANGSMITH_PROJECT", "langgraph-rag-learning")
    langsmith_enabled = os.getenv("LANGSMITH_TRACING", "false").lower() == "true"

    yield {
        "type": "trace",
        "step": "langsmith",
        "status": "active" if langsmith_enabled else "skipped",
        "detail": f"Project: {langsmith_project}" if langsmith_enabled else "Tracing disabled",
    }

    # 1. Core Step: Vector Retrieval
    yield {"type": "status", "message": "Searching documents…"}
    yield {"type": "trace", "step": "retrieve", "status": "running", "detail": f"Embedding query with {EMBEDDING_MODEL} & searching ChromaDB (k=6)"}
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
