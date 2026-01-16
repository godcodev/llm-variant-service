from fastapi.testclient import TestClient
import pytest

from app.main import app
from app.pipeline import generator


client = TestClient(app)


@pytest.fixture(autouse=True)
def mock_generate_variants(monkeypatch):
    """
    Automatically mock the LangChain-based generator for this test module.
    Returns a fixed set of variants to exercise validation logic.
    """

    async def fake_generate_variants(topic: str, context: str, tone: str, num_variants: int):
        return [
            f"{topic} is your friendly choice",
            "Too short",
            f"This {topic} is a miracle cure",
            "This one is long enough but unrelated",
        ]

    monkeypatch.setattr(generator, "generate_variants", fake_generate_variants)
    yield


def test_generate_endpoint_persists_and_returns_summary():
    payload = {
        "topic": "Sleep Gummies",
        "context": "wellness audience",
        "tone": "calm and trustworthy",
        "num_variants": 4,
    }

    resp = client.post("/api/generate", json=payload)
    assert resp.status_code == 200

    data = resp.json()

    assert "request_id" in data
    request_id = data["request_id"]

    assert data["topic"] == payload["topic"]
    assert data["summary"]["total"] == 4
    assert len(data["variants"]) == 4

    statuses = [v["status"] for v in data["variants"]]
    assert "passed" in statuses
    assert "failed" in statuses

    resp_get = client.get(f"/api/requests/{request_id}")
    assert resp_get.status_code == 200

    data_get = resp_get.json()
    assert data_get["request_id"] == request_id
    assert data_get["topic"] == payload["topic"]

    assert data_get["summary"]["total"] == 4
    assert len(data_get["variants"]) == 4

    for v in data_get["variants"]:
        assert "id" in v
        assert isinstance(v["text"], str) and v["text"]
        assert v["status"] in ("passed", "failed")


def test_get_request_not_found():
    resp = client.get("/api/requests/nonexistent-request-id")
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body
    assert "not found" in body["detail"].lower()

