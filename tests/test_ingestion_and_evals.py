"""Offline unit tests for Phase 7 evaluators and Phase 8 hardening (no API key required)."""

from pathlib import Path
from fastapi.testclient import TestClient
from langchain_core.documents import Document

from backend.api.main import app
from backend.ingestion.pdf_loader import compute_file_hash, build_chunk_ids, ingest_pdf
from backend.rag.nodes import BatchGradeResult, extract_text, grade_documents
from evals.evaluators import (
    exact_fact_present,
    abstention_quality,
    sources_present_when_answered,
)

client = TestClient(app)


def test_file_hash_and_chunk_ids_are_deterministic(tmp_path: Path):
    pdf = tmp_path / "policy.pdf"
    pdf.write_bytes(b"%PDF-1.4 sample content")

    h1 = compute_file_hash(pdf)
    h2 = compute_file_hash(pdf)
    assert h1 == h2
    assert len(h1) == 64

    ids = build_chunk_ids(h1, 3)
    assert ids == [f"{h1[:16]}-chunk-0", f"{h1[:16]}-chunk-1", f"{h1[:16]}-chunk-2"]


def test_ingest_pdf_uses_original_filename_and_skips_duplicate_reembed(tmp_path: Path, monkeypatch):
    fake_pdf = tmp_path / "uuid_temp_name.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4 dummy bytes")

    class FakeLoader:
        def __init__(self, path: str):
            self.path = path

        def load(self):
            return [Document(page_content="Refunds are available within 14 days.", metadata={"page": 0})]

    stored_ids = []
    added_records = []

    class FakeStore:
        def get(self, where=None, include=None):
            return {"ids": list(stored_ids)}

        def add_documents(self, docs, ids=None):
            added_records.append((docs, ids))
            stored_ids.extend(ids or [])

    monkeypatch.setattr("backend.ingestion.pdf_loader.PyPDFLoader", FakeLoader)
    monkeypatch.setattr("backend.ingestion.pdf_loader.get_vector_store", lambda: FakeStore())

    # First upload embeds and stores with real filename
    count1 = ingest_pdf(str(fake_pdf), original_filename="refund_policy.pdf")
    assert count1 == 1
    assert len(added_records) == 1
    docs, ids = added_records[0]
    assert docs[0].metadata["source"] == "refund_policy.pdf"
    assert ids[0].endswith("-chunk-0")

    # Second upload of identical file skips re-embedding completely (0 extra API calls!)
    count2 = ingest_pdf(str(fake_pdf), original_filename="refund_policy.pdf")
    assert count2 == 1
    assert len(added_records) == 1


def test_grade_documents_uses_single_call_batch_grading(monkeypatch):
    docs = [
        Document(page_content="Cancellation is free within 24 hours."),
        Document(page_content="Unrelated recipe for pancakes."),
    ]

    class FakeGrader:
        def invoke(self, payload):
            assert "[0]" in payload["passages"]
            assert "[1]" in payload["passages"]
            return BatchGradeResult(relevant_indices=[0])

    monkeypatch.setattr("backend.rag.nodes.get_grader_chain", lambda: FakeGrader())

    result = grade_documents(
        {
            "question": "What is the cancellation policy?",
            "rewritten_question": "",
            "documents": docs,
            "answer": "",
            "retry_count": 0,
        }
    )
    assert len(result["documents"]) == 1
    assert "24 hours" in result["documents"][0].page_content


def test_extract_text_handles_gemini_content_blocks():
    class FakeMsg:
        content = [{"type": "text", "text": "Hello from Gemini", "extras": {"sig": "abc"}}]

    assert extract_text(FakeMsg()) == "Hello from Gemini"
    assert extract_text("Plain string") == "Plain string"


def test_documents_list_and_delete_endpoints(monkeypatch):
    monkeypatch.setattr(
        "backend.api.routes.list_indexed_documents",
        lambda: [{"source": "handbook.pdf", "chunks": 12}],
    )
    deleted = []
    monkeypatch.setattr("backend.api.routes.delete_document_by_source", lambda s: deleted.append(s))

    r_list = client.get("/documents")
    assert r_list.status_code == 200
    assert r_list.json()["documents"][0]["source"] == "handbook.pdf"
    assert r_list.json()["documents"][0]["chunks"] == 12

    r_del = client.delete("/documents/handbook.pdf")
    assert r_del.status_code == 200
    assert deleted == ["handbook.pdf"]


def test_db_inspect_endpoint(monkeypatch):
    monkeypatch.setattr(
        "backend.api.routes.inspect_database",
        lambda limit=12, source=None: {
            "collection": "knowledge_base",
            "total_chunks": 2,
            "total_documents": 1,
            "vector_dim": 3072,
            "chunks": [
                {
                    "id": "abc123-chunk-0",
                    "source": "resume.pdf",
                    "page": 1,
                    "chunk_index": 0,
                    "file_hash": "abc123",
                    "char_count": 420,
                    "preview": "Sample chunk text",
                    "vector_preview": [0.0123, -0.0456],
                }
            ],
        },
    )
    r = client.get("/db/inspect")
    assert r.status_code == 200
    data = r.json()
    assert data["collection"] == "knowledge_base"
    assert data["vector_dim"] == 3072
    assert len(data["chunks"]) == 1


def test_deterministic_evaluators():
    res_exact = exact_fact_present(
        {"answer": "Cancellations are free within 24 hours."},
        {"answer": "24 hours"},
    )
    assert res_exact["score"] == 1.0

    res_abstain_ok = abstention_quality(
        {"answer": "I couldn't find enough information in the uploaded documents to answer that."},
        {"should_abstain": True},
    )
    assert res_abstain_ok["score"] == 1.0

    res_abstain_fail = abstention_quality(
        {"answer": "The Mars launch is on May 5."},
        {"should_abstain": True},
    )
    assert res_abstain_fail["score"] == 0.0

    res_sources_ok = sources_present_when_answered(
        {"answer": "Free within 24 hours.", "sources": [{"source": "p.pdf", "page": 1, "preview": "..."}]},
        {"should_abstain": False},
    )
    assert res_sources_ok["score"] == 1.0
