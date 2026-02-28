from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol, Sequence


@dataclass(frozen=True)
class SsoTokens:
    access_token: str
    id_token: str | None = None
    refresh_token: str | None = None
    token_type: str = "bearer"
    expires_in: int | None = None
    raw: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SsoProfile:
    subject: str
    email: str | None = None
    name: str | None = None
    attributes: Mapping[str, Any] = field(default_factory=dict)


class SsoProvider(Protocol):
    name: str

    def get_authorize_url(self, state: str, redirect_uri: str, scopes: Sequence[str]) -> str:
        ...

    def exchange_code(self, code: str, redirect_uri: str) -> SsoTokens:
        ...

    def get_profile(self, tokens: SsoTokens) -> SsoProfile:
        ...
