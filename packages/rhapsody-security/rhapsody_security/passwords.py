from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import secrets
from dataclasses import dataclass
from typing import Protocol


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password: str, password_hash: str) -> bool: ...


@dataclass
class Pbkdf2PasswordHasher:
    iterations: int = 600_000
    salt_bytes: int = 16
    algorithm: str = "sha256"

    def hash(self, password: str) -> str:
        salt = secrets.token_bytes(self.salt_bytes)
        digest = hashlib.pbkdf2_hmac(
            self.algorithm,
            password.encode("utf-8"),
            salt,
            self.iterations,
        )
        salt_b64 = base64.urlsafe_b64encode(salt).decode("ascii")
        digest_b64 = base64.urlsafe_b64encode(digest).decode("ascii")
        return f"pbkdf2_{self.algorithm}${self.iterations}${salt_b64}${digest_b64}"

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            scheme, iterations, salt_b64, digest_b64 = password_hash.split("$", 3)
        except ValueError:
            return False
        if not scheme.startswith("pbkdf2_"):
            return False
        algorithm = scheme.replace("pbkdf2_", "", 1)
        try:
            iterations_int = int(iterations)
            salt = base64.urlsafe_b64decode(salt_b64.encode("ascii"))
            expected = base64.urlsafe_b64decode(digest_b64.encode("ascii"))
        except (ValueError, binascii.Error):
            return False
        actual = hashlib.pbkdf2_hmac(
            algorithm,
            password.encode("utf-8"),
            salt,
            iterations_int,
        )
        return hmac.compare_digest(actual, expected)


class PasslibPasswordHasher:
    def __init__(
        self, schemes: tuple[str, ...] = ("bcrypt",), deprecated: str = "auto"
    ):
        try:
            from passlib.context import CryptContext  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "Passlib is required for PasslibPasswordHasher. "
                "Install rhapsody-security with the 'password' extra."
            ) from exc
        self._context = CryptContext(schemes=schemes, deprecated=deprecated)

    def hash(self, password: str) -> str:
        return self._context.hash(password)  # type: ignore[no-any-return]

    def verify(self, password: str, password_hash: str) -> bool:
        return self._context.verify(password, password_hash)  # type: ignore[no-any-return]
