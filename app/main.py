from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.ingest import router as ingest_router
from app.storage.buffer import SpanBuffer
from app.storage.clickhouse import ClickHouseStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    store = ClickHouseStore()
    store.connect()
    buffer = SpanBuffer(
        store,
        max_rows=settings.flush_max_rows,
        interval_ms=settings.flush_interval_ms,
    )
    await buffer.start()
    ingest_router.set_buffer(buffer)
    app.state.store = store
    app.state.buffer = buffer
    try:
        yield
    finally:
        await buffer.stop()
        store.close()


app = FastAPI(title="TraceMon Ingest", lifespan=lifespan)
app.include_router(ingest_router.router)


@app.get("/healthz")
def healthz():
    return {"ok": True}
