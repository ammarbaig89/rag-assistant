from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from backend.core.config import CHAT_MODEL
from backend.ingestion.vectorstore import get_vector_store
from backend.rag.prompts import GRADE_PROMPT, REWRITE_PROMPT, ANSWER_PROMPT
from backend.rag.state import RAGState

llm = ChatOpenAI(model=CHAT_MODEL, temperature=0)


def retrieve(state: RAGState) -> dict:
    query = state.get("rewritten_question") or state["question"]
    docs = get_vector_store().similarity_search(query, k=4)
    return {"documents": docs}


def grade_documents(state: RAGState) -> dict:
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
