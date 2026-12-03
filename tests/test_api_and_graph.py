"""Offline unit tests for FastAPI validation and LangGraph routing (no API key required)."""

from fastapi.testclient import TestClient
from langchain_core.documents import Document

from backend.api.main import app
from backend.rag.nodes import route_after_grading

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_rejects_empty_question():
    response = client.post("/chat", json={"question": "   "})
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_ingest_rejects_non_pdf():
    response = client.post(
        "/ingest",
        files={"file": ("notes.txt", b"hello world", "text/plain")},
    )
    assert response.status_code == 400
    assert "pdf" in response.json()["detail"].lower()


def test_chat_returns_answer_and_sources(monkeypatch):
    def fake_ask(question: str, sources=None) -> dict:
        return {
            "answer": "Cancellations are free within 24 hours. [policy.pdf, page 1]",
            "sources": [{"source": "policy.pdf", "page": 1, "preview": "Cancellations..."}],
        }

    monkeypatch.setattr("backend.api.routes.ask", fake_ask)
    response = client.post("/chat", json={"question": "What is the cancellation policy?"})
    assert response.status_code == 200
    data = response.json()
    assert "24 hours" in data["answer"]
    assert len(data["sources"]) == 1
    assert data["sources"][0]["source"] == "policy.pdf"


def test_route_after_grading_generates_when_docs_present():
    state = {
        "question": "q",
        "rewritten_question": "",
        "documents": [Document(page_content="relevant text")],
        "answer": "",
        "retry_count": 0,
    }
    assert route_after_grading(state) == "generate"


def test_route_after_grading_rewrites_once_when_no_docs():
    state = {
        "question": "q",
        "rewritten_question": "",
        "documents": [],
        "answer": "",
        "retry_count": 0,
    }
    assert route_after_grading(state) == "rewrite"


def test_route_after_grading_stops_after_max_retry():
    state = {
        "question": "q",
        "rewritten_question": "better q",
        "documents": [],
        "answer": "",
        "retry_count": 1,
    }
    assert route_after_grading(state) == "generate"


def test_chat_stream_sse_events(monkeypatch):
    def fake_stream_ask(question: str, sources=None):
        yield {"type": "status", "message": "Searching documents…"}
        yield {"type": "sources", "sources": [{"source": "doc.pdf", "page": 1, "preview": "hello"}]}
        yield {"type": "token", "text": "Hello "}
        yield {"type": "token", "text": "world!"}
        yield {"type": "done"}

    monkeypatch.setattr("backend.api.routes.stream_ask", fake_stream_ask)
    response = client.post("/chat/stream", json={"question": "Say hello"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    body = response.text
    assert '"type": "status"' in body
    assert '"type": "sources"' in body
    assert '"text": "Hello "' in body
    assert '"text": "world!"' in body
    assert '"type": "done"' in body


def test_preflight_greeting_and_empty_kb_fallbacks(monkeypatch):
    from backend.rag.graph import stream_ask

    monkeypatch.setattr("backend.rag.graph._get_indexed_doc_count", lambda: 0)

    greeting_events = list(stream_ask("Hey there how you doing?"))
    greeting_text = "".join(e["text"] for e in greeting_events if e["type"] == "token")
    assert "document-grounded RAG assistant" in greeting_text
    assert "attach a PDF" in greeting_text

    empty_kb_events = list(stream_ask("What is the refund policy?"))
    empty_kb_text = "".join(e["text"] for e in empty_kb_events if e["type"] == "token")
    assert "knowledge base is currently empty" in empty_kb_text
    assert "upload a PDF" in empty_kb_text


def test_retrieve_applies_source_filter(monkeypatch):
    from backend.rag.nodes import retrieve

    captured = {}

    class FakeStore:
        def similarity_search(self, query, **kwargs):
            captured["query"] = query
            captured["kwargs"] = kwargs
            return [Document(page_content="Scoped content", metadata={"source": "resume.pdf", "page": 0})]

    monkeypatch.setattr("backend.rag.nodes.get_vector_store", lambda: FakeStore())

    res = retrieve(
        {
            "question": "What are Ammar's skills?",
            "rewritten_question": "",
            "documents": [],
            "answer": "",
            "retry_count": 0,
            "source_filter": ["resume.pdf"],
        }
    )
    assert captured["kwargs"]["filter"] == {"source": "resume.pdf"}
    assert len(res["documents"]) == 1


def test_feedback_endpoint_logs_to_langsmith(monkeypatch):
    captured = {}

    class FakeFeedback:
        id = "fb-12345"

    class FakeClient:
        def create_feedback(self, **kwargs):
            captured.update(kwargs)
            return FakeFeedback()

    monkeypatch.setattr("backend.api.routes._get_langsmith_client", lambda: FakeClient())
    run_id = "11111111-2222-3333-4444-555555555555"
    response = client.post(
        "/feedback",
        json={"run_id": run_id, "score": 1.0, "key": "user_feedback", "comment": "Great answer"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["feedback_id"] == "fb-12345"
    assert body["run_id"] == run_id
    assert body["score"] == 1.0
    assert captured["run_id"] == run_id
    assert captured["score"] == 1.0


def test_feedback_endpoint_rejects_invalid_run_id_and_score():
    bad_id = client.post("/feedback", json={"run_id": "not-a-uuid", "score": 1.0})
    assert bad_id.status_code == 400

    bad_score = client.post(
        "/feedback",
        json={"run_id": "11111111-2222-3333-4444-555555555555", "score": 1.5},
    )
    assert bad_score.status_code == 422


def test_chat_endpoint_returns_run_id_and_trace_url(monkeypatch):
    run_id = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
    trace_url = f"https://smith.langchain.com/o/org/projects/p/proj/r/{run_id}?poll=true"
    monkeypatch.setattr(
        "backend.api.routes.ask",
        lambda q, sources=None: {
            "answer": "Grounded answer",
            "sources": [{"source": "resume.pdf", "page": 1, "preview": "excerpt"}],
            "run_id": run_id,
            "trace_url": trace_url,
        },
    )
    response = client.post("/chat", json={"question": "Test?"})
    assert response.status_code == 200
    body = response.json()
    assert body["run_id"] == run_id
    assert body["trace_url"] == trace_url
