"""Audit Manager Service.

This module provides the base audit manager interfaces and implementations.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Callable, Optional, Type, TypeVar

from ..repositories.audit_repository import AuditRepository
from ..schemas import Audit, AuditContext, AuditMessage, AuditSubject

AuditModelT = TypeVar("AuditModelT")


class AuditManagerInterface(ABC):
    """Interface for audit managers."""

    @abstractmethod
    def audit(
        self,
        name: str,
        username: Optional[str],
        callback: Optional[Callable[[Any], None]] = None,
    ) -> Any:
        """Create and persist an audit record."""

    @abstractmethod
    def create(self, name: str = "Unnamed Audit") -> Any:
        """Create a new audit record instance."""

    @abstractmethod
    def find_audit(self, audit_id: Any) -> Any:
        """Return an audit record by ID."""

    @abstractmethod
    def find_audits(self, limit: int = 50, offset: Optional[int] = None) -> list[Any]:
        """Return a list of audits."""

    @abstractmethod
    def find_audits_by_context_group(
        self,
        group: str,
        limit: int = 50,
        offset: Optional[int] = None,
    ) -> list[Any]:
        """Return audits matching a context group."""

    @abstractmethod
    def get_class(self) -> str:
        """Return the audit class name."""

    @abstractmethod
    def update_audit(self, audit: Any, and_flush: bool = True) -> Any:
        """Persist the audit record."""


class RhapsodyAuditManagerBase(AuditManagerInterface):
    """Base audit manager implementation."""

    def __init__(
        self,
        repository: Optional[AuditRepository] = None,
        audit_model: Type[AuditModelT] = Audit,  # type: ignore[assignment]
    ) -> None:
        self.repository = repository
        self.audit_model = audit_model

    def _require_repository(self) -> AuditRepository:
        if self.repository is None:
            raise NotImplementedError(
                "AuditRepository not configured for this manager."
            )
        return self.repository

    def _create_audit_instance(self, name: str) -> Any:
        try:
            return self.audit_model(name=name)  # type: ignore[call-arg]
        except TypeError:
            audit = self.audit_model()
            if hasattr(audit, "name"):
                audit.name = name
            return audit

    def create(self, name: str = "Unnamed Audit") -> Any:
        """Create a new audit record instance."""
        return self._create_audit_instance(name)

    def audit(
        self,
        name: str,
        username: Optional[str],
        callback: Optional[Callable[[Any], None]] = None,
    ) -> Any:
        """Create and persist an audit record."""
        audit = self.create(name)
        if hasattr(audit, "set_username"):
            audit.set_username(username)
        else:
            audit.username = username
        if callback is not None and callable(callback):
            callback(audit)
        return self.update_audit(audit)

    def find_audit(self, audit_id: Any) -> Any:
        """Return an audit record by ID."""
        repository = self._require_repository()
        return repository.find_one_by_id(audit_id)

    def find_audits(self, limit: int = 50, offset: Optional[int] = None) -> list[Any]:
        """Return a list of audits."""
        repository = self._require_repository()
        return repository.find_by(
            filters={},
            order_by="date_desc",
            limit=limit,
            offset=offset,
        )

    def find_audits_by_context_group(
        self,
        group: str,
        limit: int = 50,
        offset: Optional[int] = None,
    ) -> list[Any]:
        """Return audits matching a context group."""
        repository = self._require_repository()
        return repository.find_all_by_context_group(group, limit=limit)

    def get_class(self) -> str:
        """Return the audit class name."""
        return self.audit_model.__name__

    def update_audit(self, audit: Any, and_flush: bool = True) -> Any:
        """Persist the audit record."""
        if self.repository is None:
            return audit
        return self.repository.save(audit)

    def create_audit_with_context(
        self,
        name: str,
        username: Optional[str],
        context_object: Any,
        group: Optional[str] = None,
        message_text: Optional[str] = None,
        subject: Optional[AuditSubject] = None,
        ip: Optional[str] = None,
    ) -> Any:
        """Create an audit record with context and message."""
        audit = self.create(name)
        if hasattr(audit, "set_username"):
            audit.set_username(username)
        else:
            audit.username = username
        if hasattr(audit, "set_ip"):
            audit.set_ip(ip)
        else:
            audit.ip = ip
        if hasattr(audit, "set_date"):
            audit.set_date(datetime.utcnow())
        else:
            audit.date = datetime.utcnow()

        if context_object is not None:
            context = AuditContext.from_object(context_object, group=group)
            if hasattr(audit, "set_context"):
                audit.set_context(context)
            else:
                audit.context = context

        if message_text is not None:
            message = AuditMessage(text=message_text)
            if hasattr(audit, "set_message"):
                audit.set_message(message)
            else:
                audit.message = message

        if subject is not None:
            if hasattr(audit, "set_subject"):
                audit.set_subject(subject)
            else:
                audit.subject = subject

        return self.update_audit(audit)


class AuditManager(RhapsodyAuditManagerBase):
    """Concrete audit manager for general usage."""
