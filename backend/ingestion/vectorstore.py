from functools import lru_cache
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from backend.core.config import EMBEDDING_MODEL, CHROMA_PATH, COLLECTION_NAME


@lru_cache(maxsize=1)
def get_vector_store() -> Chroma:
    """Return a cached persistent ChromaDB vector store backed by Gemini embeddings."""
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH,
    )
