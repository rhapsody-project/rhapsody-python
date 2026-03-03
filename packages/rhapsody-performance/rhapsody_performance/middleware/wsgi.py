from __future__ import annotations

import logging
from typing import Callable, Iterable

from rhapsody_performance.config import ProfilingConfig
from rhapsody_performance.profiler import Profiler, ProfilerConfig
from rhapsody_performance.storage import ProfileStore

WSGIApp = Callable[[dict, Callable[..., object]], Iterable[bytes]]


class ProfilingMiddleware:
    def __init__(
        self,
        app: WSGIApp,
        config: ProfilingConfig | None = None,
        store: ProfileStore | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self._app = app
        self._config = config or ProfilingConfig()
        self._store = store
        self._logger = logger or logging.getLogger(__name__)

    def __call__(
        self, environ: dict, start_response: Callable[..., object]
    ) -> Iterable[bytes]:
        path = environ.get("PATH_INFO", "")
        if not self._config.should_profile(path):
            return self._app(environ, start_response)

        method = environ.get("REQUEST_METHOD", "GET")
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
            return self._app(environ, start_response)
        finally:
            result = session.stop()
            environ["rhapsody.profile"] = result
            self._logger.info(
                "profiled_request path=%s method=%s duration=%.6fs profile=%s",
                path,
                method,
                result.duration,
                result.profile_path,
            )
