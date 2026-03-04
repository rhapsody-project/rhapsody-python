from __future__ import annotations

import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable, Mapping, Protocol

from rhapsody_security.errors import ConfigurationError, TokenError
from rhapsody_security.identity import Identity, Subject
from rhapsody_security.tokens import RefreshToken, RefreshTokenStore


@dataclass(frozen=True)
class JwtClaim:
    name: str
    identity_property: str | None = None
    required: bool = False


@dataclass(frozen=True)
class JwtSettings:
    secret: str
    issuer: str | None = None
    audience: str | None = None
    algorithm: str = "HS256"
    expires_in: int = 3600
    refresh_expires_in: int = 1209600


class JwtManager(Protocol):
    def create_token(
        self, identity: Subject, extra_claims: Mapping[str, Any] | None = None
    ) -> str: ...

    def decode(self, token: str) -> Mapping[str, Any]: ...

    def create_refresh_token(self, identity_id: str) -> RefreshToken: ...

    def get_identity_from_payload(self, payload: Mapping[str, Any]) -> Identity: ...

    def get_claim(self, name: str) -> JwtClaim | None: ...

    def get_claims(self) -> Iterable[JwtClaim]: ...


class JoseJwtManager:
    def __init__(
        self,
        settings: JwtSettings,
        claims: Iterable[JwtClaim] | None = None,
        identity_claim: str = "sub",
        refresh_token_store: RefreshTokenStore | None = None,
        now_provider: Callable[[], datetime] | None = None,
    ) -> None:
        self._settings = settings
        self._claims = {claim.name: claim for claim in (claims or [])}
        self._identity_claim = identity_claim
        self._refresh_token_store = refresh_token_store
        self._now_provider = now_provider or (lambda: datetime.now(timezone.utc))
        try:
            from jose import jwt  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "python-jose is required for JoseJwtManager. "
                "Install rhapsody-security with the 'jwt' extra."
            ) from exc
        self._jwt = jwt

    def create_token(
        self, identity: Subject, extra_claims: Mapping[str, Any] | None = None
    ) -> str:
        now = self._now_provider()
        payload: dict[str, Any] = {
            "jti": uuid.uuid4().hex,
            "iat": int(now.timestamp()),
            "exp": int(
                (now + timedelta(seconds=self._settings.expires_in)).timestamp()
            ),
            self._identity_claim: identity.id,
        }
        if self._settings.issuer:
            payload["iss"] = self._settings.issuer
        if self._settings.audience:
            payload["aud"] = self._settings.audience
        payload.update(extra_claims or {})

        for claim in self._claims.values():
            if claim.name in payload:
                continue
            if claim.identity_property:
                value = getattr(identity, claim.identity_property, None)
                if value is None and hasattr(identity, "attributes"):
                    value = identity.attributes.get(claim.identity_property)
                if value is not None:
                    payload[claim.name] = value
            if claim.required and claim.name not in payload:
                raise ConfigurationError(
                    f"Missing required claim '{claim.name}' for JWT creation."
                )

        return self._jwt.encode(  # type: ignore[no-any-return]
            payload, self._settings.secret, algorithm=self._settings.algorithm
        )

    def decode(self, token: str) -> Mapping[str, Any]:
        try:
            return self._jwt.decode(  # type: ignore[no-any-return]
                token,
                self._settings.secret,
                algorithms=[self._settings.algorithm],
                issuer=self._settings.issuer,
                audience=self._settings.audience,
            )
        except Exception as exc:
            raise TokenError("Failed to decode JWT.") from exc

    def create_refresh_token(self, identity_id: str) -> RefreshToken:
        now = self._now_provider()
        expires_at = now + timedelta(seconds=self._settings.refresh_expires_in)
        token = RefreshToken(
            value=secrets.token_urlsafe(32),
            identity_id=identity_id,
            issued_at=now,
            expires_at=expires_at,
        )
        if self._refresh_token_store:
            self._refresh_token_store.save(token)
        return token

    def get_identity_from_payload(self, payload: Mapping[str, Any]) -> Identity:
        identity_id = payload.get(self._identity_claim)
        if identity_id is None:
            raise TokenError("Missing identity claim in JWT payload.")
        roles = payload.get("roles", ())
        permissions = payload.get("permissions", ())
        if isinstance(roles, str):
            roles = (roles,)
        if isinstance(permissions, str):
            permissions = (permissions,)
        username = payload.get("username")
        return Identity(
            id=str(identity_id),
            username=username,
            roles=tuple(roles),
            permissions=tuple(permissions),
            attributes=dict(payload),
        )

    def get_claim(self, name: str) -> JwtClaim | None:
        return self._claims.get(name)

    def get_claims(self) -> Iterable[JwtClaim]:
        return list(self._claims.values())
