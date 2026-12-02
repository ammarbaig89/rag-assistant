from langgraph.graph import StateGraph, START, END

from backend.rag.state import RAGState
from backend.rag.nodes import (
    retrieve,
    grade_documents,
    route_after_grading,
    rewrite_question,
    generate,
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
        "sources": [
            {
                "source": d.metadata.get("source", "unknown"),
                "page": (
                    d.metadata["page"] + 1
                    if isinstance(d.metadata.get("page"), int)
                    else d.metadata.get("page")
                ),
                "preview": d.page_content[:240],
            }
            for d in result["documents"]
        ],
    }
