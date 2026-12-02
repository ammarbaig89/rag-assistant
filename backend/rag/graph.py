from typing import Iterator
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END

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
    """Stream live status updates, verified sources, and answer tokens for SSE."""
    state: RAGState = {
        "question": question,
        "rewritten_question": "",
        "documents": [],
        "answer": "",
        "retry_count": 0,
    }

    yield {"type": "status", "message": "Searching documents…"}
    state.update(retrieve(state))

    yield {"type": "status", "message": "Grading relevance…"}
    state.update(grade_documents(state))

    if route_after_grading(state) == "rewrite":
        yield {"type": "status", "message": "Refining search query…"}
        state.update(rewrite_question(state))

        yield {"type": "status", "message": "Searching again…"}
        state.update(retrieve(state))

        yield {"type": "status", "message": "Grading refined results…"}
        state.update(grade_documents(state))

    sources = _format_sources(state["documents"])
    yield {"type": "sources", "sources": sources}

    # Fast-path abstention: skip LLM generation call when no relevant chunks remain
    if not state["documents"]:
        yield {"type": "token", "text": ABSTENTION_ANSWER}
        yield {"type": "done"}
        return

    parts = []
    for doc in state["documents"]:
        source = doc.metadata.get("source", "unknown source")
        raw_page = doc.metadata.get("page")
        page = (raw_page + 1) if isinstance(raw_page, int) else (raw_page or "unknown")
        parts.append(f"[{source}, page {page}]\n{doc.page_content}")
    context = "\n\n".join(parts)

    chain = ChatPromptTemplate.from_template(ANSWER_PROMPT) | llm
    for chunk in chain.stream({"context": context, "question": state["question"]}):
        text = extract_text(chunk, strip=False)
        if text:
            yield {"type": "token", "text": text}

    yield {"type": "done"}
