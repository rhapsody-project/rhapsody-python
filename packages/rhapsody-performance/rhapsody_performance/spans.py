from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from time import perf_counter
from typing import Any, Iterable, Mapping


@dataclass
class Span:
    id: str
    name: str
    started_at: float
    ended_at: float | None = None
    duration: float | None = None
    parent_id: str | None = None
    tags: Mapping[str, Any] = field(default_factory=dict)

    def finish(self, ended_at: float | None = None) -> None:
        if self.ended_at is not None:
            return
        self.ended_at = ended_at or perf_counter()
        self.duration = self.ended_at - self.started_at


class SpanRecorder:
    def __init__(self) -> None:
        self._spans: list[Span] = []
        self._stack: list[Span] = []

    def start(self, name: str, tags: Mapping[str, Any] | None = None) -> Span:
        parent = self._stack[-1] if self._stack else None
        span = Span(
            id=uuid.uuid4().hex,
            name=name,
            started_at=perf_counter(),
            parent_id=parent.id if parent else None,
            tags=tags or {},
        )
        self._spans.append(span)
        self._stack.append(span)
        return span

    def stop(self, span: Span) -> None:
        span.finish()
        if self._stack and self._stack[-1] is span:
            self._stack.pop()
        elif span in self._stack:
            self._stack.remove(span)

    def span(self, name: str, tags: Mapping[str, Any] | None = None) -> "SpanContext":
        return SpanContext(self, name=name, tags=tags)

    def current(self) -> Span | None:
        return self._stack[-1] if self._stack else None

    def spans(self) -> Iterable[Span]:
        return list(self._spans)


class SpanContext:
    def __init__(
        self, recorder: SpanRecorder, name: str, tags: Mapping[str, Any] | None = None
    ) -> None:
        self._recorder = recorder
        self._name = name
        self._tags = tags or {}
        self._span: Span | None = None

    def __enter__(self) -> Span:
        self._span = self._recorder.start(self._name, self._tags)
        return self._span

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        if self._span:
            self._recorder.stop(self._span)
