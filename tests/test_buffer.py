import asyncio
import pytest
from app.storage.buffer import SpanBuffer


class FakeSink:
    def __init__(self):
        self.batches = []

    def insert_rows(self, rows):
        self.batches.append(list(rows))


async def test_flushes_when_max_rows_reached():
    sink = FakeSink()
    buf = SpanBuffer(sink, max_rows=2, interval_ms=10_000)
    await buf.start()
    await buf.add([1])
    assert sink.batches == []          # not yet
    await buf.add([2])                 # hits max_rows -> flush
    await asyncio.sleep(0.05)
    assert sink.batches == [[[1], [2]]]
    await buf.stop()


async def test_flushes_on_interval():
    sink = FakeSink()
    buf = SpanBuffer(sink, max_rows=1000, interval_ms=20)
    await buf.start()
    await buf.add([1])
    await asyncio.sleep(0.1)
    assert sink.batches == [[[1]]]
    await buf.stop()


async def test_stop_flushes_remaining():
    sink = FakeSink()
    buf = SpanBuffer(sink, max_rows=1000, interval_ms=10_000)
    await buf.start()
    await buf.add([1])
    await buf.stop()                   # drains on shutdown
    assert sink.batches == [[[1]]]
