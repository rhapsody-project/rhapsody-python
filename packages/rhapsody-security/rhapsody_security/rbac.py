from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping

from rhapsody_security.identity import Subject


@dataclass(frozen=True)
class Resource:
    type: str
    id: str | None = None
    attributes: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Permission:
    action: str
    resource: str | None = None

    def key(self) -> str:
        if self.resource:
            return f"{self.resource}:{self.action}"
        return self.action


@dataclass(frozen=True)
class Role:
    name: str
    permissions: tuple[Permission, ...] = ()


@dataclass(frozen=True)
class AccessDecision:
    allowed: bool
    reason: str = ""


class RoleRegistry:
    def __init__(self, roles: Iterable[Role] | None = None) -> None:
        self._roles = {role.name: role for role in (roles or [])}

    def add(self, role: Role) -> None:
        self._roles[role.name] = role

    def get(self, name: str) -> Role | None:
        return self._roles.get(name)


class SimpleRBAC:
    def __init__(self, role_registry: RoleRegistry | None = None) -> None:
        self._role_registry = role_registry or RoleRegistry()

    def is_allowed(
        self,
        subject: Subject,
        permission: Permission,
        resource: Resource | None = None,
    ) -> AccessDecision:
        required_key = permission.key()

        if required_key in subject.permissions:
            return AccessDecision(True)

        for role_name in subject.roles:
            role = self._role_registry.get(role_name)
            if role is None:
                continue
            for role_permission in role.permissions:
                if role_permission.key() == required_key:
                    return AccessDecision(True)

        return AccessDecision(False, "permission_denied")
