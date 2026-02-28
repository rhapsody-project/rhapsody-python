from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class UsernamePasswordCredentials:
    username: str
    password: str
    scheme: str = "password"


@dataclass(frozen=True)
class BearerTokenCredentials:
    token: str
    scheme: str = "bearer"


@dataclass(frozen=True)
class ApiKeyCredentials:
    api_key: str
    scheme: str = "api_key"


@dataclass(frozen=True)
class SsoCredentials:
    provider: str
    code: str
    state: str | None = None
    scheme: str = "sso"


@dataclass(frozen=True)
class SamlCredentials:
    saml_response: str
    relay_state: str | None = None
    attributes: Mapping[str, str] | None = None
    scheme: str = "saml"
