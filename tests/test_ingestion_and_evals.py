"""Offline unit tests for Phase 7 evaluators and Phase 8 hardening (no API key required)."""

from pathlib import Path
from fastapi.testclient import TestClient
from langchain_core.documents import Document

from backend.api.main import app
from backend.ingestion.pdf_loader import compute_file_hash, build_chunk_ids, ingest_pdf
from backend.rag.nodes import GradeResult, grade_documents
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


def test_ingest_pdf_uses_original_filename_and_deduplicates(tmp_path: Path, monkeypatch):
    fake_pdf = tmp_path / "uuid_temp_name.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4 dummy bytes")

    class FakeLoader:
        def __init__(self, path: str):
            self.path = path

        def load(self):
            return [Document(page_content="Refunds are available within 14 days.", metadata={"page": 0})]

    deleted_filters = []
    added_records = []

    class FakeStore:
        def delete(self, where=None):
            deleted_filters.append(where)

        def add_documents(self, docs, ids=None):
            added_records.append((docs, ids))

    monkeypatch.setattr("backend.ingestion.pdf_loader.PyPDFLoader", FakeLoader)
    monkeypatch.setattr("backend.ingestion.pdf_loader.get_vector_store", lambda: FakeStore())

    count = ingest_pdf(str(fake_pdf), original_filename="refund_policy.pdf")
    assert count == 1
    assert len(deleted_filters) == 1
    assert "file_hash" in deleted_filters[0]

    docs, ids = added_records[0]
    assert docs[0].metadata["source"] == "refund_policy.pdf"
    assert len(ids) == 1
    assert ids[0].endswith("-chunk-0")


def test_grade_documents_uses_parallel_structured_batch(monkeypatch):
    docs = [
        Document(page_content="Cancellation is free within 24 hours."),
        Document(page_content="Unrelated recipe for pancakes."),
    ]

    class FakeGrader:
        def batch(self, inputs, config=None):
            assert len(inputs) == 2
            assert config == {"max_concurrency": 4}
            return [
                GradeResult(relevant=True, reason="Mentions cancellation policy."),
                GradeResult(relevant=False, reason="Unrelated topic."),
            ]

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


def test_documents_list_and_delete_endpoints(monkeypatch):
    monkeypatch.setattr(
        "backend.api.routes.list_indexed_documents",
        lambda: [{"source": "handbook.pdf", "chunks": 12}],
    )
    deleted = []
    monkeypatch.setattr("backend.api.routes.delete_document_by_source", lambda s: deleted.append(s))

    r_list = client.get("/documents")
    assert r_list.status_code == 200
    assert r_list.json() == {"documents": [{"source": "handbook.pdf", "chunks": 12}]}

    r_del = client.delete("/documents/handbook.pdf")
    assert r_del.status_code == 200
    assert deleted == ["handbook.pdf"]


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
