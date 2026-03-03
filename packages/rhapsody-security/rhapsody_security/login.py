from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Sequence

from rhapsody_security.errors import AuthorizationError


class LoginMethodType(str, Enum):
    password = "password"
    social = "social"
    sso = "sso"


@dataclass(frozen=True)
class LoginMethodInfo:
    method_type: LoginMethodType
    provider: str | None = None
    identifier: str | None = None


class LoginMethodPolicy:
    def __init__(self, require_mfa_for_multiple: bool = True) -> None:
        self._require_mfa_for_multiple = require_mfa_for_multiple

    def can_add_method(
        self, existing_methods: Sequence[LoginMethodInfo], mfa_enabled: bool
    ) -> bool:
        if not self._require_mfa_for_multiple:
            return True
        if len(existing_methods) == 0:
            return True
        return mfa_enabled

    def enforce(
        self, existing_methods: Sequence[LoginMethodInfo], mfa_enabled: bool
    ) -> None:
        if not self.can_add_method(existing_methods, mfa_enabled):
            raise AuthorizationError(
                "MFA is required before adding an additional login method."
            )
