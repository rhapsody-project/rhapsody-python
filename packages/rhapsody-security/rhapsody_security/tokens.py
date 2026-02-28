from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Protocol


@dataclass(frozen=True)
class Token:
    value: str
    token_type: str = "bearer"
    expires_at: datetime | None = None
    issued_at: datetime | None = None
    scopes: tuple[str, ...] = ()
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def is_expired(self, now: datetime | None = None) -> bool:
        if self.expires_at is None:
            return False
        if now is None:
            now = datetime.now(timezone.utc)
        return now >= self.expires_at


@dataclass(frozen=True)
class RefreshToken:
    value: str
    identity_id: str
    expires_at: datetime | None = None
    issued_at: datetime | None = None

    def is_expired(self, now: datetime | None = None) -> bool:
        if self.expires_at is None:
            return False
        if now is None:
            now = datetime.now(timezone.utc)
        return now >= self.expires_at


class RefreshTokenStore(Protocol):
    def save(self, token: RefreshToken) -> None:
        ...

    def get(self, value: str) -> RefreshToken | None:
        ...

    def revoke(self, value: str) -> None:
        ...

    def revoke_all_invalid(self, now: datetime | None = None) -> Iterable[RefreshToken]:
        ...


class InMemoryRefreshTokenStore:
    def __init__(self) -> None:
        self._tokens: dict[str, RefreshToken] = {}

    def save(self, token: RefreshToken) -> None:
        self._tokens[token.value] = token

    def get(self, value: str) -> RefreshToken | None:
        token = self._tokens.get(value)
        if token is None:
            return None
        if token.is_expired():
            return None
        return token

    def revoke(self, value: str) -> None:
        self._tokens.pop(value, None)

    def revoke_all_invalid(self, now: datetime | None = None) -> Iterable[RefreshToken]:
        if now is None:
            now = datetime.now(timezone.utc)
        revoked: list[RefreshToken] = []
        for value, token in list(self._tokens.items()):
            if token.expires_at and now >= token.expires_at:
                revoked.append(token)
                self._tokens.pop(value, None)
        return revoked


def bearer_token_from_headers(headers: Mapping[str, str]) -> str | None:
    authorization = headers.get("authorization") or headers.get("Authorization")
    if not authorization:
        return None
    try:
        scheme, token = authorization.split(" ", 1)
    except ValueError:
        return None
    if scheme.lower() != "bearer":
        return None
    return token.strip()
