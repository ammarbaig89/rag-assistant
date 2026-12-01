from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.graph import ask
from app.ingestion import ingest_pdf

app = FastAPI(title="LangGraph RAG Assistant")

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


class ChatRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted.")

    content = await file.read()
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(413, "File exceeds 20 MB limit.")

    destination = UPLOAD_DIR / f"{uuid4().hex}.pdf"
    destination.write_bytes(content)

    try:
        count = ingest_pdf(str(destination))
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(400, f"Ingestion failed: {exc}")

    return {"filename": file.filename, "chunks_indexed": count}


@app.post("/chat")
def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(400, "Question cannot be empty.")

    try:
        return ask(question)
    except Exception as exc:
        raise HTTPException(500, f"Chat failed: {exc}")
