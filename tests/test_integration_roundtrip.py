import os
import time
import pytest
from fastapi.testclient import TestClient

CH = os.getenv("CLICKHOUSE_URL")
pytestmark = pytest.mark.skipif(not CH, reason="set CLICKHOUSE_URL to run")


def test_ingest_then_query_roundtrip():
    os.environ["TRACEMON_CLICKHOUSE_URL"] = CH
    os.environ["TRACEMON_API_KEYS"] = "itk:itproj"
    os.environ["TRACEMON_FLUSH_INTERVAL_MS"] = "50"
    from app.main import app
    from app.storage.clickhouse import ClickHouseStore

    with TestClient(app) as client:
        body = {"spans": [{
            "trace_id": "trace-int-1", "span_id": "s1", "service": "api",
            "operation": "GET /", "start_time": "2026-05-29T10:00:00Z",
            "duration_ms": 7, "status": "ok",
        }]}
        r = client.post("/v1/ingest", json=body, headers={"X-API-Key": "itk"})
        assert r.status_code == 202
        time.sleep(0.3)  # allow flush

    store = ClickHouseStore()
    store.connect()
    res = store.query(
        "SELECT count() FROM spans WHERE trace_id = 'trace-int-1' "
        "AND project_id = 'itproj'"
    )
    store.close()
    assert res.result_rows[0][0] >= 1
