from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from backend.core.config import CHAT_MODEL
from backend.ingestion.vectorstore import get_vector_store
from backend.rag.prompts import GRADE_PROMPT, REWRITE_PROMPT, ANSWER_PROMPT
from backend.rag.state import RAGState

llm = ChatOpenAI(model=CHAT_MODEL, temperature=0, timeout=30, max_retries=2)


class GradeResult(BaseModel):
    """Schema-constrained relevance verdict for a retrieved document chunk."""

    relevant: bool = Field(
        description="True if the passage is relevant to answering the question, False otherwise."
    )
    reason: str = Field(
        default="",
        description="Brief 1-sentence justification for the relevance verdict.",
    )


def get_grader_chain():
    """Return a structured-output grading runnable."""
    return ChatPromptTemplate.from_template(GRADE_PROMPT) | llm.with_structured_output(GradeResult)


def retrieve(state: RAGState) -> dict:
    query = state.get("rewritten_question") or state["question"]
    docs = get_vector_store().similarity_search(query, k=4)
    return {"documents": docs}


def grade_documents(state: RAGState) -> dict:
    """Grade all retrieved chunks concurrently using schema-constrained structured output."""
    docs = state.get("documents") or []
    if not docs:
        return {"documents": []}

    question = state.get("rewritten_question") or state["question"]
    grader = get_grader_chain()
    inputs = [{"question": question, "document": doc.page_content} for doc in docs]

    # Parallel batch grading cuts multi-chunk latency by ~3-4x vs sequential invoke()
    verdicts = grader.batch(inputs, config={"max_concurrency": 4})

    relevant = [
        doc
        for doc, verdict in zip(docs, verdicts)
        if getattr(verdict, "relevant", False)
    ]
    return {"documents": relevant}


def route_after_grading(state: RAGState) -> str:
    if state["documents"]:
        return "generate"
    if state.get("retry_count", 0) < 1:
        return "rewrite"
    return "generate"


def rewrite_question(state: RAGState) -> dict:
    rewriter = ChatPromptTemplate.from_template(REWRITE_PROMPT) | llm
    result = rewriter.invoke({"question": state["question"]})
    return {
        "rewritten_question": str(result.content).strip(),
        "retry_count": state.get("retry_count", 0) + 1,
    }


def generate(state: RAGState) -> dict:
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
