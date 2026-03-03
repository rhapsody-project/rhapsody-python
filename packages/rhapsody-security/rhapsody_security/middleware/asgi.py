from __future__ import annotations

from typing import Any, Awaitable, Callable

from rhapsody_security.auth import AuthenticationManager, AuthenticationResult
from rhapsody_security.credentials import BearerTokenCredentials
from rhapsody_security.tokens import bearer_token_from_headers

ASGIApp = Callable[
    [dict[str, Any], Callable[..., Awaitable[Any]], Callable[..., Awaitable[Any]]],
    Awaitable[Any],
]
CredentialsExtractor = Callable[[dict[str, Any]], object | None]


def _headers_from_scope(scope: dict[str, Any]) -> dict[str, str]:
    headers: dict[str, str] = {}
    for key, value in scope.get("headers", []):
        try:
            headers[key.decode("latin-1")] = value.decode("latin-1")
        except Exception:
            continue
    return headers


def _default_credentials_extractor(scope: dict[str, Any]) -> object | None:
    headers = _headers_from_scope(scope)
    token = bearer_token_from_headers(headers)
    if token:
        return BearerTokenCredentials(token=token)
    return None


class AuthenticationMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        auth_manager: AuthenticationManager,
        credentials_extractor: CredentialsExtractor | None = None,
    ) -> None:
        self._app = app
        self._auth_manager = auth_manager
        self._extractor = credentials_extractor or _default_credentials_extractor

    async def __call__(
        self,
        scope: dict[str, Any],
        receive: Callable[..., Awaitable[Any]],
        send: Callable[..., Awaitable[Any]],
    ) -> Any:
        if scope.get("type") != "http":
            return await self._app(scope, receive, send)

        credentials = self._extractor(scope)
        if credentials is not None:
            result = self._auth_manager.authenticate(credentials)
            scope["auth"] = result
            if isinstance(result, AuthenticationResult) and result.identity:
                scope["user"] = result.identity

        return await self._app(scope, receive, send)
