from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class SpanOut(BaseModel):
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    service: str
    operation: str
    start_time: datetime
    duration_ms: int
    status: str
    event_type: str
    attributes: dict[str, Any] = Field(default_factory=dict)


class TraceNode(BaseModel):
    span: SpanOut
    children: list["TraceNode"] = Field(default_factory=list)


class SearchResponse(BaseModel):
    spans: list[SpanOut]
    count: int


class SearchFilters(BaseModel):
    trace_id: Optional[str] = None
    service: Optional[str] = None
    status: Optional[str] = None
    event_type: Optional[str] = None
    operation_contains: Optional[str] = None
    start_from: Optional[datetime] = None
    start_to: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


TraceNode.model_rebuild()
