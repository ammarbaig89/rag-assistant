import hashlib
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.ingestion.vectorstore import get_vector_store


def compute_file_hash(file_path: Path) -> str:
    """Compute a stable SHA-256 hash of a file for duplicate-safe indexing."""
    sha256 = hashlib.sha256()
    with file_path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            sha256.update(block)
    return sha256.hexdigest()


def build_chunk_ids(file_hash: str, count: int) -> list[str]:
    """Generate deterministic chunk IDs so re-uploading the same PDF overwrites cleanly."""
    prefix = file_hash[:16]
    return [f"{prefix}-chunk-{i}" for i in range(count)]


def ingest_pdf(file_path: str, original_filename: str | None = None) -> int:
    """Load a PDF, split into chunks with stable IDs, and upsert into ChromaDB.

    Quota-friendly: if the exact file hash is already indexed, skips re-embedding completely.
    """
    path = Path(file_path)
    if not path.exists() or path.suffix.lower() != ".pdf":
        raise ValueError("Provide an existing PDF file.")

    source_name = original_filename or path.name
    file_hash = compute_file_hash(path)
    store = get_vector_store()

    # Quota saver: skip embedding API calls if this exact PDF is already indexed
    try:
        existing = store.get(where={"file_hash": file_hash}, include=[])
        existing_ids = existing.get("ids") or []
        if existing_ids:
            return len(existing_ids)
    except Exception:
        pass

    pages = PyPDFLoader(str(path)).load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        add_start_index=True,
    )
    chunks = splitter.split_documents(pages)

    if not chunks:
        raise ValueError("No extractable text found in this PDF.")

    for idx, chunk in enumerate(chunks):
        chunk.metadata["source"] = source_name
        chunk.metadata["file_hash"] = file_hash
        chunk.metadata["chunk_index"] = idx

    chunk_ids = build_chunk_ids(file_hash, len(chunks))
    store.add_documents(chunks, ids=chunk_ids)
    return len(chunks)


def list_indexed_documents() -> list[dict]:
    """Return a summary of indexed PDF sources and their chunk counts."""
    store = get_vector_store()
    data = store.get(include=["metadatas"])
    counts: dict[str, int] = {}
    for meta in data.get("metadatas") or []:
        if not meta:
            continue
        src = str(meta.get("source", "unknown"))
        counts[src] = counts.get(src, 0) + 1
    return [{"source": src, "chunks": cnt} for src, cnt in sorted(counts.items())]


def delete_document_by_source(source: str) -> None:
    """Delete all indexed chunks matching a document source name."""
    store = get_vector_store()
    store.delete(where={"source": source})


def inspect_database(limit: int = 12) -> dict:
    """Return live ChromaDB collection stats, stored chunk previews, and sample vector floats."""
    store = get_vector_store()
    data = store.get(include=["metadatas", "documents", "embeddings"])
    ids = data.get("ids") or []
    metadatas = data.get("metadatas") or []
    documents = data.get("documents") or []
    embeddings = data.get("embeddings")
    if embeddings is None:
        embeddings = []

    sources = set()
    chunks = []
    vector_dim = 0

    for idx, chunk_id in enumerate(ids):
        meta = metadatas[idx] if idx < len(metadatas) and metadatas[idx] else {}
        doc_text = documents[idx] if idx < len(documents) and documents[idx] else ""
        src = str(meta.get("source", "unknown"))
        sources.add(src)

        vec_preview = []
        if idx < len(embeddings) and embeddings[idx] is not None:
            vec = list(embeddings[idx])
            if not vector_dim:
                vector_dim = len(vec)
            vec_preview = [round(float(x), 4) for x in vec[:8]]

        if len(chunks) < limit:
            raw_page = meta.get("page")
            page = (raw_page + 1) if isinstance(raw_page, int) else raw_page
            chunks.append(
                {
                    "id": chunk_id,
                    "source": src,
                    "page": page,
                    "chunk_index": meta.get("chunk_index", idx),
                    "file_hash": str(meta.get("file_hash", ""))[:16],
                    "char_count": len(doc_text),
                    "preview": doc_text[:180],
                    "vector_preview": vec_preview,
                }
            )

    return {
        "collection": store._collection.name,
        "total_chunks": len(ids),
        "total_documents": len(sources),
        "vector_dim": vector_dim or 3072,
        "chunks": chunks,
    }
