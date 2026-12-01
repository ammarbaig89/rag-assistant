"""Phase 2: Standalone semantic retrieval inspection script.

Run after ingesting at least one PDF (and adding your OPENAI_API_KEY to .env):
    python tests/check_retrieval.py "What is the cancellation policy?"
"""

import sys
from backend.ingestion.vectorstore import get_vector_store


def inspect_retrieval(query: str, k: int = 4) -> None:
    docs = get_vector_store().similarity_search(query, k=k)
    print(f"\nQuery: {query}")
    print(f"Returned {len(docs)} chunk(s):\n" + "-" * 60)
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "unknown")
        preview = doc.page_content[:240].replace("\n", " ")
        print(f"[{i}] {source} (page {page})\n    {preview}...\n")


if __name__ == "__main__":
    user_query = " ".join(sys.argv[1:]) or "What is this document about?"
    inspect_retrieval(user_query)
