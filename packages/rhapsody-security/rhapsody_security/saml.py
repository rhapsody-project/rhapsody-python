from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol


@dataclass(frozen=True)
class SamlProfile:
    subject: str
    email: str | None = None
    attributes: Mapping[str, Any] = field(default_factory=dict)


class SamlServiceProvider(Protocol):
    def get_login_request(self, relay_state: str | None = None) -> str:
        ...

    def parse_response(self, saml_response: str, relay_state: str | None = None) -> SamlProfile:
        ...
