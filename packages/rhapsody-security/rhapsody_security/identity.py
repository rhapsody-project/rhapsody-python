from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol, Sequence


@dataclass(frozen=True)
class Identity:
    id: str
    username: str | None = None
    roles: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()
    attributes: Mapping[str, Any] = field(default_factory=dict)


class Subject(Protocol):
    id: str
    username: str | None
    roles: Sequence[str]
    permissions: Sequence[str]
    attributes: Mapping[str, Any]
