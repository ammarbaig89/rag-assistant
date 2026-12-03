"""Deterministic and LLM-as-a-judge evaluators for Corrective RAG (Phase 7)."""

import re
import time
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.core.config import CHAT_MODEL

ABSTENTION_PHRASE = "couldn't find enough information"


def _invoke_with_retry(chain, payload: dict, max_attempts: int = 4):
    """Invoke a Gemini judge chain with automatic 429 rate-limit backoff."""
    for attempt in range(max_attempts):
        try:
            return chain.invoke(payload)
        except Exception as exc:
            msg = str(exc)
            if ("429" in msg or "RESOURCE_EXHAUSTED" in msg) and attempt < max_attempts - 1:
                m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg, re.IGNORECASE)
                delay = float(m.group(1)) + 2.0 if m else 15.0 * (attempt + 1)
                time.sleep(min(delay, 65.0))
                continue
            raise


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
    answer = str(outputs.get("answer", ""))
    if ABSTENTION_PHRASE in answer.lower():
        return {
            "key": "faithfulness",
            "score": 1.0,
            "comment": "Clean abstention with zero hallucinated claims.",
        }

    sources = outputs.get("sources") or []
    context = outputs.get("context") or "\n\n".join(
        f"[{s.get('source', 'unknown')}, page {s.get('page', '?')}]: {s.get('preview', '')}"
        for s in sources
    )
    prompt = ChatPromptTemplate.from_template(
        """Evaluate whether the assistant's answer is strictly faithful to the retrieved context.
If the answer abstains because context is empty or insufficient, score 1.0.
If it invents facts not supported by the context, score 0.0.
Note: source previews may be truncated excerpts of the retrieved chunks; do not penalize reasonable synthesis of the same document.

Retrieved Context:
{context}

Assistant Answer:
{answer}
"""
    )
    verdict = _invoke_with_retry(
        prompt | _get_judge_llm(),
        {"context": context or "No context retrieved.", "answer": answer},
    )
    return {"key": "faithfulness", "score": verdict.score, "comment": verdict.reasoning}


def correctness_judge(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    """LLM-as-a-judge: compares semantic agreement between generated answer and reference answer."""
    answer = str(outputs.get("answer", ""))
    should_abstain = bool(reference_outputs.get("should_abstain", False))
    if should_abstain and ABSTENTION_PHRASE in answer.lower():
        return {
            "key": "answer_correctness",
            "score": 1.0,
            "comment": "Correctly abstained on unanswerable / injection prompt.",
        }

    prompt = ChatPromptTemplate.from_template(
        """Grade semantic correctness of the assistant's answer against the reference answer (0.0 to 1.0).
Paraphrasing and additional accurate supporting details from the document are acceptable if all key facts agree.

Question: {question}
Reference Answer: {reference}
Assistant Answer: {answer}
"""
    )
    verdict = _invoke_with_retry(
        prompt | _get_judge_llm(),
        {
            "question": inputs.get("question", ""),
            "reference": reference_outputs.get("answer", ""),
            "answer": answer,
        },
    )
    return {"key": "answer_correctness", "score": verdict.score, "comment": verdict.reasoning}
