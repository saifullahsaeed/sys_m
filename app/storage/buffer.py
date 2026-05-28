import asyncio
from typing import Any, Protocol


class Sink(Protocol):
    def insert_rows(self, rows: list[list[Any]]) -> None: ...


class SpanBuffer:
    """In-process async batcher. Flushes on max_rows or interval, whichever first.

    Behind the Sink protocol so a Redis Streams queue can replace it later.
    """

    def __init__(self, sink: Sink, max_rows: int, interval_ms: int):
        self._sink = sink
        self._max_rows = max_rows
        self._interval = interval_ms / 1000
        self._rows: list[list[Any]] = []
        self._lock = asyncio.Lock()
        self._task: asyncio.Task | None = None
        self._running = False

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._tick())

    async def add(self, row: list[Any]) -> None:
        async with self._lock:
            self._rows.append(row)
            if len(self._rows) >= self._max_rows:
                await self._flush_locked()

    async def _flush_locked(self) -> None:
        if not self._rows:
            return
        batch, self._rows = self._rows, []
        # offload blocking insert to a thread so the event loop stays free
        await asyncio.to_thread(self._sink.insert_rows, batch)

    async def _tick(self) -> None:
        while self._running:
            await asyncio.sleep(self._interval)
            async with self._lock:
                await self._flush_locked()

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        async with self._lock:
            await self._flush_locked()
