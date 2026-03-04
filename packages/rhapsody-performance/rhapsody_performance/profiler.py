from __future__ import annotations

import contextlib
import cProfile
import logging
from dataclasses import dataclass
from time import perf_counter
from typing import Iterable, Mapping

from rhapsody_performance.spans import Span, SpanRecorder
from rhapsody_performance.storage import NullProfileStore, ProfileStore


@dataclass
class ProfilerConfig:
    enabled: bool = True
    record_spans: bool = True
    use_cprofile: bool = True


@dataclass
class ProfileResult:
    name: str
    started_at: float
    ended_at: float
    duration: float
    spans: Iterable[Span]
    profile_path: str | None = None

    def as_dict(self) -> dict:
        return {
            "name": self.name,
            "started_at": self.started_at,
            "ended_at": self.ended_at,
            "duration": self.duration,
            "spans": [
                {
                    "id": span.id,
                    "name": span.name,
                    "started_at": span.started_at,
                    "ended_at": span.ended_at,
                    "duration": span.duration,
                    "parent_id": span.parent_id,
                    "tags": dict(span.tags),
                }
                for span in self.spans
            ],
            "profile_path": self.profile_path,
        }


class ProfilerSession:
    def __init__(
        self,
        name: str,
        config: ProfilerConfig | None = None,
        store: ProfileStore | None = None,
    ) -> None:
        self._name = name
        self._config = config or ProfilerConfig()
        self._store = store or NullProfileStore()
        self._recorder = SpanRecorder() if self._config.record_spans else None
        self._profile = cProfile.Profile() if self._config.use_cprofile else None
        self._started_at: float | None = None
        self._ended_at: float | None = None
        self._logger = logging.getLogger(__name__)

    def start(self) -> None:
        if not self._config.enabled:
            return
        self._started_at = perf_counter()
        if self._profile:
            self._profile.enable()

    def stop(self) -> ProfileResult:
        if not self._config.enabled:
            return ProfileResult(
                name=self._name,
                started_at=0.0,
                ended_at=0.0,
                duration=0.0,
                spans=[],
                profile_path=None,
            )
        if self._profile:
            self._profile.disable()
        self._ended_at = perf_counter()
        started_at = self._started_at or self._ended_at
        duration = self._ended_at - started_at
        profile_path = None
        try:
            profile_path = self._store.save(self._profile, self._name)
        except Exception:
            self._logger.exception("Failed to save profiling data.")
        spans = list(self._recorder.spans()) if self._recorder else []
        return ProfileResult(
            name=self._name,
            started_at=started_at,
            ended_at=self._ended_at,
            duration=duration,
            spans=spans,
            profile_path=profile_path,
        )

    def span(
        self, name: str, tags: Mapping[str, object] | None = None
    ) -> contextlib.AbstractContextManager[object]:
        if not self._recorder:
            return contextlib.nullcontext()
        return self._recorder.span(name=name, tags=tags)


class Profiler:
    def __init__(
        self, config: ProfilerConfig | None = None, store: ProfileStore | None = None
    ) -> None:
        self._config = config or ProfilerConfig()
        self._store = store

    def session(self, name: str) -> ProfilerSession:
        return ProfilerSession(name=name, config=self._config, store=self._store)
