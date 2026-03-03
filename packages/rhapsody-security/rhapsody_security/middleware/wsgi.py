from __future__ import annotations

from typing import Callable, Iterable

from rhapsody_security.auth import AuthenticationManager, AuthenticationResult
from rhapsody_security.credentials import BearerTokenCredentials

WSGIApp = Callable[[dict, Callable[..., object]], Iterable[bytes]]
CredentialsExtractor = Callable[[dict], object | None]


def _default_credentials_extractor(environ: dict) -> object | None:
    authorization = environ.get("HTTP_AUTHORIZATION")
    if not authorization:
        return None
    try:
        scheme, token = authorization.split(" ", 1)
    except ValueError:
        return None
    if scheme.lower() != "bearer":
        return None
    return BearerTokenCredentials(token=token.strip())


class AuthenticationMiddleware:
    def __init__(
        self,
        app: WSGIApp,
        auth_manager: AuthenticationManager,
        credentials_extractor: CredentialsExtractor | None = None,
    ) -> None:
        self._app = app
        self._auth_manager = auth_manager
        self._extractor = credentials_extractor or _default_credentials_extractor

    def __call__(
        self, environ: dict, start_response: Callable[..., object]
    ) -> Iterable[bytes]:
        credentials = self._extractor(environ)
        if credentials is not None:
            result = self._auth_manager.authenticate(credentials)
            environ["rhapsody.security.auth"] = result
            if isinstance(result, AuthenticationResult) and result.identity:
                environ["rhapsody.security.user"] = result.identity
        return self._app(environ, start_response)
