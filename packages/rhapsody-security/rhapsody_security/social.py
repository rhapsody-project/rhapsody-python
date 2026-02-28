from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol


@dataclass(frozen=True)
class SocialTokens:
    access_token: str
    refresh_token: str | None = None
    id_token: str | None = None
    token_type: str = "bearer"
    expires_in: int | None = None
    raw: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SocialProfile:
    provider: str
    subject: str
    email: str | None = None
    name: str | None = None
    username: str | None = None
    attributes: Mapping[str, Any] = field(default_factory=dict)


class SocialProvider(Protocol):
    name: str

    def exchange_code(self, code: str, redirect_uri: str | None = None) -> SocialTokens:
        ...

    def get_profile(self, tokens: SocialTokens) -> SocialProfile:
        ...
