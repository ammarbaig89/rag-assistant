import os
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.core.config import CHAT_MODEL, RETRIEVAL_K
from backend.ingestion.vectorstore import get_vector_store
from backend.rag.prompts import BATCH_GRADE_PROMPT, REWRITE_PROMPT, ANSWER_PROMPT
from backend.rag.state import RAGState

llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, timeout=30, max_retries=3)


class BatchGradeResult(BaseModel):
    """Schema-constrained single-call relevance verdict for all retrieved chunks."""

    relevant_indices: list[int] = Field(
        default_factory=list,
        description="0-based indices of passages that are relevant to answering the question.",
    )


def extract_text(message, strip: bool = True) -> str:
    """Normalize LangChain/Gemini AIMessage content (string or list of content blocks) to plain text."""
    content = getattr(message, "content", message)
    if isinstance(content, str):
        return content.strip() if strip else content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
        joined = "".join(parts)
        return joined.strip() if strip else joined
    text = str(content)
    return text.strip() if strip else text


def get_grader_chain():
    """Return a single-call structured batch grader (saves ~75% LLM quota vs per-chunk calls)."""
    return ChatPromptTemplate.from_template(BATCH_GRADE_PROMPT) | llm.with_structured_output(
        BatchGradeResult
    )


def retrieve(state: RAGState) -> dict:
    query = state.get("rewritten_question") or state["question"]
    sources = state.get("source_filter") or []
    k = int(os.getenv("RETRIEVAL_K", str(RETRIEVAL_K)))
    search_kwargs: dict = {"k": k}
    if len(sources) == 1:
        search_kwargs["filter"] = {"source": sources[0]}
    elif len(sources) > 1:
        search_kwargs["filter"] = {"source": {"$in": sources}}
    docs = get_vector_store().similarity_search(query, **search_kwargs)
    return {"documents": docs}


def grade_documents(state: RAGState) -> dict:
    """Grade all retrieved chunks in ONE structured LLM call to conserve API quota and latency."""
    docs = state.get("documents") or []
    if not docs:
        return {"documents": []}

    question = state.get("rewritten_question") or state["question"]
    numbered_passages = "\n\n".join(
        f"[{idx}]\n{doc.page_content}" for idx, doc in enumerate(docs)
    )
    verdict = get_grader_chain().invoke(
        {"question": question, "passages": numbered_passages}
    )

    valid_indices = {
        i for i in getattr(verdict, "relevant_indices", []) if 0 <= i < len(docs)
    }
    relevant = [doc for idx, doc in enumerate(docs) if idx in valid_indices]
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
        "rewritten_question": extract_text(result),
        "retry_count": state.get("retry_count", 0) + 1,
    }


def generate(state: RAGState) -> dict:
    parts = []
    for doc in state["documents"]:
        source = doc.metadata.get("source", "unknown source")
        raw_page = doc.metadata.get("page")
        page = (raw_page + 1) if isinstance(raw_page, int) else (raw_page or "unknown")
        parts.append(f"[{source}, page {page}]\n{doc.page_content}")
    context = "\n\n".join(parts)

    chain = ChatPromptTemplate.from_template(ANSWER_PROMPT) | llm
    result = chain.invoke(
        {
            "context": context or "No relevant documents retrieved.",
            "question": state["question"],
        }
    )
    return {"answer": extract_text(result)}
