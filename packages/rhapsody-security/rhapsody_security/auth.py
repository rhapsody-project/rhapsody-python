from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Protocol

from rhapsody_security.credentials import (
    BearerTokenCredentials,
    UsernamePasswordCredentials,
)
from rhapsody_security.errors import AuthenticationError
from rhapsody_security.identity import Identity
from rhapsody_security.passwords import PasswordHasher


class Authenticator(Protocol):
    def authenticate(self, credentials: object) -> "AuthenticationResult": ...

    def supports(self, credentials: object) -> bool: ...


@dataclass(frozen=True)
class AuthenticationResult:
    identity: Identity | None
    is_authenticated: bool
    credentials: object | None
    auth_method: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    @classmethod
    def success(
        cls,
        identity: Identity,
        credentials: object | None = None,
        auth_method: str = "default",
        metadata: Mapping[str, Any] | None = None,
    ) -> "AuthenticationResult":
        return cls(
            identity=identity,
            is_authenticated=True,
            credentials=credentials,
            auth_method=auth_method,
            metadata=metadata or {},
        )

    @classmethod
    def failure(
        cls,
        credentials: object | None = None,
        auth_method: str = "default",
        metadata: Mapping[str, Any] | None = None,
    ) -> "AuthenticationResult":
        return cls(
            identity=None,
            is_authenticated=False,
            credentials=credentials,
            auth_method=auth_method,
            metadata=metadata or {},
        )


class AuthenticationManager:
    def __init__(self, authenticators: Iterable[Authenticator]) -> None:
        self._authenticators = list(authenticators)

    def authenticate(self, credentials: object) -> AuthenticationResult:
        for authenticator in self._authenticators:
            supports = getattr(authenticator, "supports", None)
            if callable(supports) and not supports(credentials):
                continue
            result = authenticator.authenticate(credentials)
            if isinstance(result, AuthenticationResult):
                if result.is_authenticated:
                    return result
                continue
            if isinstance(result, Identity):  # type: ignore[unreachable]
                return AuthenticationResult.success(
                    identity=result,
                    credentials=credentials,
                    auth_method=authenticator.__class__.__name__,
                )
            raise AuthenticationError(
                f"Unsupported authentication result from {authenticator!r}."
            )
        return AuthenticationResult.failure(credentials=credentials, auth_method="none")


@dataclass(frozen=True)
class UserRecord:
    id: str
    username: str
    password_hash: str
    is_active: bool = True
    roles: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()
    attributes: Mapping[str, Any] = field(default_factory=dict)

    def to_identity(self) -> Identity:
        return Identity(
            id=self.id,
            username=self.username,
            roles=self.roles,
            permissions=self.permissions,
            attributes=self.attributes,
        )


class UserStore(Protocol):
    def get_by_username(self, username: str) -> UserRecord | None: ...


class PasswordAuthenticator:
    def __init__(self, user_store: UserStore, hasher: PasswordHasher) -> None:
        self._user_store = user_store
        self._hasher = hasher

    def supports(self, credentials: object) -> bool:
        return isinstance(credentials, UsernamePasswordCredentials)

    def authenticate(self, credentials: object) -> AuthenticationResult:
        if not isinstance(credentials, UsernamePasswordCredentials):
            return AuthenticationResult.failure(
                credentials=credentials, auth_method="password"
            )
        user = self._user_store.get_by_username(credentials.username)
        if user is None or not user.is_active:
            return AuthenticationResult.failure(
                credentials=credentials, auth_method="password"
            )
        if not self._hasher.verify(credentials.password, user.password_hash):
            return AuthenticationResult.failure(
                credentials=credentials, auth_method="password"
            )
        return AuthenticationResult.success(
            identity=user.to_identity(),
            credentials=credentials,
            auth_method="password",
        )


class BearerTokenAuthenticator:
    def __init__(self, token_validator: "TokenValidator") -> None:
        self._token_validator = token_validator

    def supports(self, credentials: object) -> bool:
        return isinstance(credentials, BearerTokenCredentials)

    def authenticate(self, credentials: object) -> AuthenticationResult:
        if not isinstance(credentials, BearerTokenCredentials):
            return AuthenticationResult.failure(
                credentials=credentials, auth_method="bearer"
            )
        identity = self._token_validator.validate(credentials.token)
        if identity is None:
            return AuthenticationResult.failure(
                credentials=credentials, auth_method="bearer"
            )
        return AuthenticationResult.success(
            identity=identity,
            credentials=credentials,
            auth_method="bearer",
        )


class TokenValidator(Protocol):
    def validate(self, token: str) -> Identity | None: ...
