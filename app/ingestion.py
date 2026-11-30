from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from app.config import EMBEDDING_MODEL, CHROMA_PATH, COLLECTION_NAME


def get_vector_store() -> Chroma:
    """Return a persistent ChromaDB vector store backed by OpenAI embeddings."""
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH,
    )


def ingest_pdf(file_path: str) -> int:
    """Load a PDF, split it into overlapping chunks with metadata, and index in ChromaDB."""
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
