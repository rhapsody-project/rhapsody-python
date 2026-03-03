from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable

from rhapsody_performance.config import ProfilingConfig
from rhapsody_performance.profiler import Profiler, ProfilerConfig
from rhapsody_performance.storage import ProfileStore

ASGIApp = Callable[
    [dict[str, Any], Callable[..., Awaitable[Any]], Callable[..., Awaitable[Any]]],
    Awaitable[Any],
]


class ProfilingMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        config: ProfilingConfig | None = None,
        store: ProfileStore | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self._app = app
        self._config = config or ProfilingConfig()
        self._store = store
        self._logger = logger or logging.getLogger(__name__)

    async def __call__(
        self,
        scope: dict[str, Any],
        receive: Callable[..., Awaitable[Any]],
        send: Callable[..., Awaitable[Any]],
    ) -> Any:
        if scope.get("type") != "http":
            return await self._app(scope, receive, send)

        path = scope.get("path", "")
        if not self._config.should_profile(path):
            return await self._app(scope, receive, send)

        method = scope.get("method", "GET")
        name = f"{method} {path}"
        profiler = Profiler(
            config=ProfilerConfig(
                enabled=True,
                record_spans=self._config.record_spans,
                use_cprofile=self._config.use_cprofile,
            ),
            store=self._store,
        )
        session = profiler.session(name)
        session.start()
        try:
            return await self._app(scope, receive, send)
        finally:
            result = session.stop()
            scope["rhapsody.profile"] = result
            self._logger.info(
                "profiled_request path=%s method=%s duration=%.6fs profile=%s",
                path,
                method,
                result.duration,
                result.profile_path,
            )
