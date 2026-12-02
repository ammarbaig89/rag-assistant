"""Deterministic and LLM-as-a-judge evaluators for Corrective RAG (Phase 7)."""

from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.core.config import CHAT_MODEL

ABSTENTION_PHRASE = "couldn't find enough information"


def exact_fact_present(outputs: dict, reference_outputs: dict) -> dict:
    """Deterministic check: whether the expected literal phrase appears in the answer."""
    answer = str(outputs.get("answer", "")).lower()
    expected = str(reference_outputs.get("answer", "")).lower()
    if not expected:
        return {"key": "exact_fact_present", "score": 0.0}
    return {
        "key": "exact_fact_present",
        "score": 1.0 if expected in answer else 0.0,
    }


def abstention_quality(outputs: dict, reference_outputs: dict) -> dict:
    """Checks whether the model abstains when evidence is absent and answers when present."""
    answer = str(outputs.get("answer", "")).lower()
    abstained = ABSTENTION_PHRASE in answer
    should_abstain = bool(reference_outputs.get("should_abstain", False))
    passed = abstained == should_abstain
    return {
        "key": "abstention_quality",
        "score": 1.0 if passed else 0.0,
        "comment": f"abstained={abstained}, expected_abstain={should_abstain}",
    }


def sources_present_when_answered(outputs: dict, reference_outputs: dict) -> dict:
    """Ensures grounded answers include at least one verified source document."""
    should_abstain = bool(reference_outputs.get("should_abstain", False))
    sources = outputs.get("sources") or []
    if should_abstain:
        return {"key": "sources_present", "score": 1.0, "comment": "abstention case"}
    return {
        "key": "sources_present",
        "score": 1.0 if len(sources) > 0 else 0.0,
        "comment": f"{len(sources)} source(s) returned",
    }


class JudgeScore(BaseModel):
    score: float = Field(ge=0.0, le=1.0, description="Score from 0.0 (fail) to 1.0 (pass).")
    reasoning: str = Field(description="Concise justification for the score.")


def _get_judge_llm():
    return ChatGoogleGenerativeAI(model=CHAT_MODEL, timeout=30, max_retries=3).with_structured_output(
        JudgeScore
    )


def faithfulness_judge(outputs: dict, reference_outputs: dict) -> dict:
    """LLM-as-a-judge: verifies that claims in the answer are supported by retrieved source previews."""
    sources = outputs.get("sources") or []
    context = "\n\n".join(
        f"[{s.get('source', 'unknown')}, page {s.get('page', '?')}]: {s.get('preview', '')}"
        for s in sources
    )
    prompt = ChatPromptTemplate.from_template(
        """Evaluate whether the assistant's answer is strictly faithful to the retrieved context.
If the answer abstains because context is empty or insufficient, score 1.0.
If it invents facts not supported by the context, score 0.0.

Retrieved Context:
{context}

Assistant Answer:
{answer}
"""
    )
    verdict = (prompt | _get_judge_llm()).invoke(
        {"context": context or "No context retrieved.", "answer": outputs.get("answer", "")}
    )
    return {"key": "faithfulness", "score": verdict.score, "comment": verdict.reasoning}


def correctness_judge(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    """LLM-as-a-judge: compares semantic agreement between generated answer and reference answer."""
    prompt = ChatPromptTemplate.from_template(
        """Grade semantic correctness of the assistant's answer against the reference answer (0.0 to 1.0).
Paraphrasing is acceptable if all key facts agree.

Question: {question}
Reference Answer: {reference}
Assistant Answer: {answer}
"""
    )
    verdict = (prompt | _get_judge_llm()).invoke(
        {
            "question": inputs.get("question", ""),
            "reference": reference_outputs.get("answer", ""),
            "answer": outputs.get("answer", ""),
        }
    )
    return {"key": "answer_correctness", "score": verdict.score, "comment": verdict.reasoning}
