from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str


class SourceItem(BaseModel):
    source: str
    page: int | str | None = None
    preview: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


class IngestResponse(BaseModel):
    filename: str
    chunks_indexed: int


class DocumentSummary(BaseModel):
    source: str
    chunks: int


class DocumentListResponse(BaseModel):
    documents: list[DocumentSummary]
