from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str
    sources: list[str] | None = None


class SourceItem(BaseModel):
    source: str
    page: int | str | None = None
    preview: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    run_id: str | None = None
    trace_url: str | None = None


class FeedbackRequest(BaseModel):
    run_id: str
    score: float = Field(ge=0.0, le=1.0)
    key: str = "user_feedback"
    comment: str | None = None


class FeedbackResponse(BaseModel):
    status: str
    feedback_id: str
    run_id: str
    score: float


class IngestResponse(BaseModel):
    filename: str
    chunks_indexed: int


class DocumentSummary(BaseModel):
    source: str
    chunks: int
    pages: int = 1
    total_chars: int = 0
    file_hash: str = ""
    vector_dim: int = 3072
    embedding_model: str = ""
    chat_model: str = ""


class DocumentListResponse(BaseModel):
    documents: list[DocumentSummary]
