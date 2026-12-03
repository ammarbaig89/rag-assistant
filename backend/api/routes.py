import json
import logging
from pathlib import Path
from uuid import UUID, uuid4
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from langsmith import Client as LangSmithClient

from backend.api.schemas import (
    ChatRequest,
    ChatResponse,
    FeedbackRequest,
    FeedbackResponse,
    IngestResponse,
    DocumentListResponse,
)
from backend.ingestion.pdf_loader import (
    ingest_pdf,
    list_indexed_documents,
    delete_document_by_source,
    inspect_database,
)
from backend.rag.graph import ask, stream_ask

logger = logging.getLogger(__name__)
router = APIRouter()

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/documents", response_model=DocumentListResponse)
def list_documents():
    try:
        return {"documents": list_indexed_documents()}
    except Exception as exc:
        logger.exception("Failed to list documents")
        raise HTTPException(500, f"Could not list documents: {exc}")


@router.get("/db/inspect")
def db_inspect(limit: int = 12, source: str | None = None):
    """Return live ChromaDB schema stats, stored chunk previews, and sample vector floats."""
    try:
        return inspect_database(limit=min(max(limit, 1), 30), source=source)
    except Exception as exc:
        logger.exception("Failed to inspect ChromaDB")
        raise HTTPException(500, f"Could not inspect database: {exc}")


@router.delete("/documents/{source}")
def delete_document(source: str):
    if not source.strip():
        raise HTTPException(400, "Document source cannot be empty.")
    try:
        delete_document_by_source(source)
        return {"deleted": source}
    except Exception as exc:
        logger.exception("Failed to delete document %s", source)
        raise HTTPException(500, f"Could not delete document: {exc}")


@router.post("/ingest", response_model=IngestResponse)
async def ingest(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted.")

    content = await file.read()
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(413, "File exceeds 20 MB limit.")

    destination = UPLOAD_DIR / f"{uuid4().hex}.pdf"
    destination.write_bytes(content)

    try:
        count = ingest_pdf(str(destination), original_filename=file.filename)
    except Exception as exc:
        destination.unlink(missing_ok=True)
        logger.warning("PDF ingestion failed for %s: %s", file.filename, exc)
        raise HTTPException(400, f"Ingestion failed: {exc}")

    return {"filename": file.filename, "chunks_indexed": count}


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(400, "Question cannot be empty.")

    try:
        return ask(question, sources=request.sources)
    except Exception as exc:
        logger.exception("Chat request failed")
        raise HTTPException(500, f"Chat failed: {exc}")


@router.post("/chat/stream")
def chat_stream(request: ChatRequest):
    """Server-Sent Events (SSE) endpoint streaming status, sources, and answer tokens live."""
    question = request.question.strip()
    if not question:
        raise HTTPException(400, "Question cannot be empty.")

    def event_generator():
        try:
            for event in stream_ask(question, sources=request.sources):
                yield f"data: {json.dumps(event)}\n\n"
        except Exception as exc:
            logger.exception("Streaming chat failed")
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


def _get_langsmith_client() -> LangSmithClient:
    return LangSmithClient()


@router.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(request: FeedbackRequest):
    """Log live user thumbs-up / thumbs-down feedback directly into LangSmith Monitoring."""
    run_id = request.run_id.strip()
    try:
        UUID(run_id)
    except ValueError:
        raise HTTPException(400, "Invalid run_id format (expected UUID).")

    try:
        client = _get_langsmith_client()
        fb = client.create_feedback(
            run_id=run_id,
            key=request.key or "user_feedback",
            score=request.score,
            comment=request.comment,
        )
        return {
            "status": "ok",
            "feedback_id": str(getattr(fb, "id", "")),
            "run_id": run_id,
            "score": request.score,
        }
    except Exception as exc:
        logger.exception("Failed to submit LangSmith feedback for run %s", run_id)
        raise HTTPException(502, f"Could not submit feedback to LangSmith: {exc}")
