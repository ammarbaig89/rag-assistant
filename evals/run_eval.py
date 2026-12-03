"""Phase 7: Upload dataset to LangSmith and run an offline evaluation experiment.

Usage (after setting GOOGLE_API_KEY and LANGSMITH_API_KEY in .env and indexing your PDFs):
    python -m evals.run_eval --dataset rag-assistant-eval --prefix baseline-k6 --k 6
    python -m evals.run_eval --dataset rag-assistant-eval --prefix tuned-k8 --k 8
"""

import argparse
import json
import os
import re
import time
from collections import defaultdict
from pathlib import Path
from langsmith import Client, evaluate

from backend.core.config import CHAT_MODEL, EMBEDDING_MODEL, RETRIEVAL_K
from backend.rag.graph import ask
from evals.evaluators import (
    abstention_quality,
    sources_present_when_answered,
    faithfulness_judge,
    correctness_judge,
)

DEFAULT_DATASET_PATH = Path(__file__).parent / "sample_dataset.json"


def ensure_dataset(
    client: Client, dataset_name: str, json_path: Path, sync: bool = False
) -> str:
    """Create (or refresh when sync=True) the LangSmith dataset from JSON."""
    if client.has_dataset(dataset_name=dataset_name):
        if not sync:
            return dataset_name
        client.delete_dataset(dataset_name=dataset_name)

    examples = json.loads(json_path.read_text(encoding="utf-8"))
    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Corrective RAG offline evaluation dataset (direct, paraphrase, multi-part, abstention, injection).",
    )
    client.create_examples(
        inputs=[ex["inputs"] for ex in examples],
        outputs=[ex["outputs"] for ex in examples],
        dataset_id=dataset.id,
    )
    return dataset_name


_EVAL_DELAY_SECONDS = 0.0


def target(inputs: dict) -> dict:
    """Invoke Corrective RAG with automatic 429 rate-limit backoff for free-tier Gemini."""
    if _EVAL_DELAY_SECONDS > 0:
        time.sleep(_EVAL_DELAY_SECONDS)

    for attempt in range(4):
        try:
            return ask(inputs["question"])
        except Exception as exc:
            msg = str(exc)
            if ("429" in msg or "RESOURCE_EXHAUSTED" in msg) and attempt < 3:
                m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg, re.IGNORECASE)
                delay = float(m.group(1)) + 2.0 if m else 20.0 * (attempt + 1)
                time.sleep(min(delay, 65.0))
                continue
            raise


def main() -> None:
    parser = argparse.ArgumentParser(description="Run LangSmith offline RAG evaluation.")
    parser.add_argument("--dataset", default="rag-assistant-eval", help="LangSmith dataset name.")
    parser.add_argument("--file", default=str(DEFAULT_DATASET_PATH), help="Path to JSON dataset file.")
    parser.add_argument("--prefix", default="rag-baseline", help="Experiment prefix in LangSmith.")
    parser.add_argument("--k", type=int, default=RETRIEVAL_K, help="Top-k retrieval count for A/B experiments.")
    parser.add_argument("--sync-dataset", action="store_true", help="Recreate dataset in LangSmith from JSON.")
    parser.add_argument("--delay", type=float, default=4.0, help="Seconds to pause between examples (free-tier pacing).")
    parser.add_argument("--max-concurrency", type=int, default=1, help="Parallel eval workers (1 conserves free-tier quota).")
    args = parser.parse_args()

    global _EVAL_DELAY_SECONDS
    _EVAL_DELAY_SECONDS = max(0.0, args.delay)
    os.environ["RETRIEVAL_K"] = str(args.k)

    client = Client()
    dataset_name = ensure_dataset(client, args.dataset, Path(args.file), sync=args.sync_dataset)

    results = evaluate(
        target,
        data=dataset_name,
        evaluators=[
            abstention_quality,
            sources_present_when_answered,
            faithfulness_judge,
            correctness_judge,
        ],
        experiment_prefix=args.prefix,
        metadata={
            "retrieval_k": args.k,
            "chat_model": CHAT_MODEL,
            "embedding_model": EMBEDDING_MODEL,
        },
        max_concurrency=args.max_concurrency,
    )

    scores_by_key: dict[str, list[float]] = defaultdict(list)
    for row in results:
        eval_results = row.get("evaluation_results", {}).get("results", [])
        for ev in eval_results:
            if ev.score is not None:
                scores_by_key[ev.key].append(float(ev.score))

    print(f"\nCompleted evaluation experiment: {results.experiment_name} (k={args.k})")
    for key, vals in sorted(scores_by_key.items()):
        avg = sum(vals) / len(vals) if vals else 0.0
        print(f"  - {key}: {avg:.2%} ({sum(vals):.1f}/{len(vals)})")


if __name__ == "__main__":
    main()
