import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.ingest.router import router, get_buffer
from app.ingest.auth import require_project


class FakeBuffer:
    def __init__(self):
        self.added = []

    async def add(self, row):
        self.added.append(row)


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)
    fake = FakeBuffer()
    app.dependency_overrides[get_buffer] = lambda: fake
    app.dependency_overrides[require_project] = lambda: "projX"
    c = TestClient(app)
    c.fake = fake
    return c


def test_accepts_valid_spans_and_stamps_project(client):
    body = {"spans": [{
        "trace_id": "t1", "span_id": "s1", "service": "api", "operation": "x",
        "start_time": "2026-05-29T10:00:00Z", "duration_ms": 3, "status": "ok",
    }]}
    r = client.post("/v1/ingest", json=body)
    assert r.status_code == 202
    assert r.json() == {"accepted": 1}
    assert len(client.fake.added) == 1
    assert client.fake.added[0][0] == "projX"   # project_id stamped first column


def test_rejects_invalid_span(client):
    body = {"spans": [{"trace_id": "", "span_id": "s1", "service": "api",
                       "operation": "x", "start_time": "2026-05-29T10:00:00Z",
                       "duration_ms": 1, "status": "ok"}]}
    r = client.post("/v1/ingest", json=body)
    assert r.status_code == 422
