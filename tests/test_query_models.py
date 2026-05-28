from datetime import datetime
from app.models.query import SpanOut, TraceNode, SearchResponse, SearchFilters


def test_span_out_round_trips_core_fields():
    s = SpanOut(
        trace_id="t1", span_id="s1", parent_span_id=None, service="api",
        operation="GET /", start_time=datetime.fromisoformat("2026-05-29T10:00:00+00:00"),
        duration_ms=5, status="ok", event_type="request", attributes={"k": "v"},
    )
    assert s.span_id == "s1"
    assert s.attributes == {"k": "v"}


def test_trace_node_nests_children():
    leaf = SpanOut(trace_id="t", span_id="c", parent_span_id="r", service="db",
                   operation="q", start_time=datetime.fromisoformat("2026-05-29T10:00:01+00:00"),
                   duration_ms=1, status="ok", event_type="db", attributes={})
    node = TraceNode(span=leaf, children=[])
    root = SpanOut(trace_id="t", span_id="r", parent_span_id=None, service="api",
                   operation="op", start_time=datetime.fromisoformat("2026-05-29T10:00:00+00:00"),
                   duration_ms=9, status="ok", event_type="request", attributes={})
    tree = TraceNode(span=root, children=[node])
    assert tree.children[0].span.span_id == "c"


def test_search_filters_defaults():
    f = SearchFilters()
    assert f.limit == 100
    assert f.offset == 0
    assert f.service is None


def test_search_response_holds_spans_and_count():
    r = SearchResponse(spans=[], count=0)
    assert r.count == 0
