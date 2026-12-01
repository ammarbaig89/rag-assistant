from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from backend.core.config import EMBEDDING_MODEL, CHROMA_PATH, COLLECTION_NAME


def get_vector_store() -> Chroma:
    """Return a persistent ChromaDB vector store backed by OpenAI embeddings."""
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH,
    )
