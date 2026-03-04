from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class MfaEnrollment:
    secret: str
    provisioning_uri: str
    method: str = "totp"


class MfaProvider(Protocol):
    def enroll(self, account_name: str) -> MfaEnrollment: ...

    def verify(self, secret: str, code: str) -> bool: ...


class TotpProvider:
    def __init__(
        self,
        issuer: str,
        digits: int = 6,
        interval: int = 30,
        digest: str = "sha1",
    ) -> None:
        try:
            import pyotp  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ImportError(
                "pyotp is required for TotpProvider. "
                "Install rhapsody-security with the 'mfa' extra."
            ) from exc
        self._pyotp = pyotp
        self._issuer = issuer
        self._digits = digits
        self._interval = interval
        self._digest = self._resolve_digest(digest)

    def enroll(self, account_name: str) -> MfaEnrollment:
        secret = self._pyotp.random_base32()
        totp = self._pyotp.TOTP(
            secret,
            digits=self._digits,
            interval=self._interval,
            digest=self._digest,
        )
        provisioning_uri = totp.provisioning_uri(account_name, issuer_name=self._issuer)
        return MfaEnrollment(secret=secret, provisioning_uri=provisioning_uri)

    def verify(self, secret: str, code: str) -> bool:
        cleaned = code.replace(" ", "")
        totp = self._pyotp.TOTP(
            secret,
            digits=self._digits,
            interval=self._interval,
            digest=self._digest,
        )
        return bool(totp.verify(cleaned))

    def _resolve_digest(self, name: str) -> object:
        try:
            return getattr(hashlib, name)
        except AttributeError as exc:
            raise ValueError(f"Unsupported digest '{name}' for TOTP.") from exc
