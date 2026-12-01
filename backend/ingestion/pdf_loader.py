from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.ingestion.vectorstore import get_vector_store


def ingest_pdf(file_path: str) -> int:
    """Load a PDF, split into overlapping chunks with metadata, and index in ChromaDB."""
    path = Path(file_path)
    if not path.exists() or path.suffix.lower() != ".pdf":
        raise ValueError("Provide an existing PDF file.")

    pages = PyPDFLoader(str(path)).load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=120,
        add_start_index=True,
    )
    chunks = splitter.split_documents(pages)

    for chunk in chunks:
        chunk.metadata["source"] = path.name

    if not chunks:
        raise ValueError("No extractable text found in this PDF.")

    get_vector_store().add_documents(chunks)
    return len(chunks)
