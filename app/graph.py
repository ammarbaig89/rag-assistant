from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import CHAT_MODEL
from app.ingestion import get_vector_store
from app.prompts import GRADE_PROMPT, REWRITE_PROMPT, ANSWER_PROMPT

llm = ChatOpenAI(model=CHAT_MODEL, temperature=0)


class RAGState(TypedDict):
    question: str
    rewritten_question: str
    documents: list[Document]
    answer: str
    retry_count: int


def retrieve(state: RAGState):
    query = state.get("rewritten_question") or state["question"]
    docs = get_vector_store().similarity_search(query, k=4)
    return {"documents": docs}


def grade_documents(state: RAGState):
    question = state.get("rewritten_question") or state["question"]
    grader = ChatPromptTemplate.from_template(GRADE_PROMPT) | llm
    relevant = []
    for doc in state["documents"]:
        verdict = grader.invoke(
            {
                "question": question,
                "document": doc.page_content,
            }
        ).content
        if str(verdict).strip().upper().startswith("YES"):
            relevant.append(doc)
    return {"documents": relevant}


def route_after_grading(state: RAGState):
    if state["documents"]:
        return "generate"
    if state.get("retry_count", 0) < 1:
        return "rewrite"
    return "generate"


def rewrite_question(state: RAGState):
    rewriter = ChatPromptTemplate.from_template(REWRITE_PROMPT) | llm
    result = rewriter.invoke({"question": state["question"]})
    return {
        "rewritten_question": str(result.content).strip(),
        "retry_count": state.get("retry_count", 0) + 1,
    }


def generate(state: RAGState):
    parts = []
    for doc in state["documents"]:
        source = doc.metadata.get("source", "unknown source")
        page = doc.metadata.get("page", "unknown")
        parts.append(f"[{source}, page {page}]\n{doc.page_content}")
    context = "\n\n".join(parts)

    chain = ChatPromptTemplate.from_template(ANSWER_PROMPT) | llm
    result = chain.invoke(
        {
            "context": context or "No relevant documents retrieved.",
            "question": state["question"],
        }
    )
    return {"answer": str(result.content)}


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
                "page": d.metadata.get("page"),
                "preview": d.page_content[:240],
            }
            for d in result["documents"]
        ],
    }
