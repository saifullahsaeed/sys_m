from fastapi import APIRouter, Depends

from app.ingest.auth import require_project
from app.models.span import IngestRequest
from app.storage.buffer import SpanBuffer
from app.storage.clickhouse import span_to_row

router = APIRouter()

# Set by main.py at startup; overridable in tests via dependency_overrides.
_buffer: SpanBuffer | None = None


def set_buffer(buf: SpanBuffer) -> None:
    global _buffer
    _buffer = buf


def get_buffer() -> SpanBuffer:
    assert _buffer is not None, "buffer not initialized"
    return _buffer


@router.post("/v1/ingest", status_code=202)
async def ingest(
    body: IngestRequest,
    project_id: str = Depends(require_project),
    buffer: SpanBuffer = Depends(get_buffer),
):
    for span in body.spans:
        await buffer.add(span_to_row(project_id, span))
    return {"accepted": len(body.spans)}
