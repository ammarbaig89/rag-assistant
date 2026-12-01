"""Phase 7: Upload dataset to LangSmith and run an offline evaluation experiment.

Usage (after setting OPENAI_API_KEY and LANGSMITH_API_KEY in .env and indexing your PDFs):
    python -m evals.run_eval --dataset rag-assistant-eval --prefix baseline
"""

import argparse
import json
from pathlib import Path
from langsmith import Client, evaluate

from backend.rag.graph import ask
from evals.evaluators import (
    abstention_quality,
    sources_present_when_answered,
    faithfulness_judge,
    correctness_judge,
)

DEFAULT_DATASET_PATH = Path(__file__).parent / "sample_dataset.json"


def ensure_dataset(client: Client, dataset_name: str, json_path: Path) -> str:
    """Create the LangSmith dataset from JSON if it does not already exist."""
    if client.has_dataset(dataset_name=dataset_name):
        return dataset_name

    examples = json.loads(json_path.read_text(encoding="utf-8"))
    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Corrective RAG offline evaluation dataset (direct, paraphrase, abstention, injection).",
    )
    client.create_examples(
        inputs=[ex["inputs"] for ex in examples],
        outputs=[ex["outputs"] for ex in examples],
        dataset_id=dataset.id,
    )
    return dataset_name


def target(inputs: dict) -> dict:
    return ask(inputs["question"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Run LangSmith offline RAG evaluation.")
    parser.add_argument("--dataset", default="rag-assistant-eval", help="LangSmith dataset name.")
    parser.add_argument("--file", default=str(DEFAULT_DATASET_PATH), help="Path to JSON dataset file.")
    parser.add_argument("--prefix", default="rag-baseline", help="Experiment prefix in LangSmith.")
    args = parser.parse_args()

    client = Client()
    dataset_name = ensure_dataset(client, args.dataset, Path(args.file))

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
        max_concurrency=2,
    )
    print(f"Completed evaluation experiment: {results.experiment_name}")


if __name__ == "__main__":
    main()
