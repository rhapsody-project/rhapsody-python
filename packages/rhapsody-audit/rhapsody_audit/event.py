"""Audit event types for Rhapsody Audit."""

from dataclasses import dataclass
from typing import Any, Protocol


class AuditEventInterface(Protocol):
    """Protocol for audit events."""

    def get_subject(self) -> Any:
        """Return the audited subject."""

    def get_user(self) -> Any:
        """Return the user who triggered the event."""

    def set_subject(self, subject: Any) -> "AuditEvent":
        """Assign the audited subject."""

    def set_user(self, user: Any) -> "AuditEvent":
        """Assign the user who triggered the event."""


@dataclass
class AuditEvent:
    """Event describing an auditable action."""

    subject: Any = None
    user: Any = None

    def get_subject(self) -> Any:
        """Return the audited subject."""
        return self.subject

    def get_user(self) -> Any:
        """Return the user who triggered the event."""
        return self.user

    def set_subject(self, subject: Any) -> "AuditEvent":
        """Assign the audited subject."""
        self.subject = subject
        return self

    def set_user(self, user: Any) -> "AuditEvent":
        """Assign the user who triggered the event."""
        self.user = user
        return self
