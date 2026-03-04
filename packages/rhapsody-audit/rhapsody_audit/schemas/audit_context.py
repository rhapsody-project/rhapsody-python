"""Audit Context Schemas.

This module contains the Pydantic schemas for audit context operations.
"""

import traceback
from typing import Any, ClassVar, Optional

from pydantic import BaseModel, Field


class AuditContext(BaseModel):
    """Audit context for grouping different events together.

    Context is used as a means for grouping different events together under
    the umbrella of a shared domain object.
    """

    ERROR_GROUP: ClassVar[str] = "error"
    SECURITY_GROUP: ClassVar[str] = "security"

    type: str = Field(
        description="The immutable type of the object underlying this context"
    )

    group: Optional[str] = Field(
        default=None, description="The name of a group that this context belongs to"
    )

    data: Optional[dict[str, Any]] = Field(
        default=None,
        description="Optional additional data associated with this audit context",
    )

    def __str__(self) -> str:
        """Return string representation of the audit context."""
        return f"{self.type}:{self.group}" if self.group else self.type

    def __repr__(self) -> str:
        """Return detailed string representation."""
        return (
            f"AuditContext(type='{self.type}', group='{self.group}', data={self.data})"
        )

    def __init__(
        self,
        object_type: Optional[str] = None,
        group: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize audit context with object type and optional group.

        Args:
            object_type: The type/class of the object being audited
            group: Optional group name for organizing contexts
            **kwargs: Additional data for the context
        """
        if object_type is not None:
            kwargs["type"] = object_type
        if group is not None:
            kwargs["group"] = group
        super().__init__(**kwargs)

    @classmethod
    def from_object(
        cls,
        obj: Any,
        group: Optional[str] = None,
        data: Optional[dict[str, Any]] = None,
    ) -> "AuditContext":
        """Create audit context from an object.

        Args:
            obj: The object to create context for
            group: Optional group name
            data: Optional context data payload

        Returns:
            AuditContext instance
        """
        object_type = type(obj).__name__
        return cls(object_type=object_type, group=group, data=data)

    def get_data(self) -> Optional[dict[str, Any]]:
        """Return context data payload."""
        return self.data

    def get_group(self) -> Optional[str]:
        """Return context group."""
        return self.group

    def get_type(self) -> str:
        """Return context type name."""
        return self.type

    def set_data(self, data: dict[str, Any]) -> "AuditContext":
        """Assign context data payload."""
        self.data = data
        return self

    def set_group(self, group: Optional[str]) -> "AuditContext":
        """Assign context group."""
        self.group = group
        return self


class AuthenticationAuditContext(AuditContext):
    """Audit context for authentication events."""

    group: Optional[str] = Field(
        default=AuditContext.SECURITY_GROUP,
        description="The name of a group that this context belongs to",
    )

    @classmethod
    def from_event(
        cls,
        event: Any,
        data: Optional[dict[str, Any]] = None,
    ) -> "AuditContext":
        """Create an authentication audit context from an event."""
        return cls.from_object(event, group=cls.SECURITY_GROUP, data=data)


class AuthenticationFailureAuditContext(AuditContext):
    """Audit context for authentication failures."""

    group: Optional[str] = Field(
        default=AuditContext.SECURITY_GROUP,
        description="The name of a group that this context belongs to",
    )
    exception_type: Optional[str] = Field(
        default=None,
        description="The class-or-type name of the error",
    )
    exception_message: Optional[str] = Field(
        default=None,
        description="The message associated with the error",
    )
    exception_trace: Optional[str] = Field(
        default=None,
        description="The stack trace associated with the error",
    )

    @classmethod
    def from_exception(
        cls,
        exception: Exception,
        event: Optional[Any] = None,
        data: Optional[dict[str, Any]] = None,
    ) -> "AuthenticationFailureAuditContext":
        """Create an authentication failure context from an exception."""
        source = event if event is not None else exception
        trace = "".join(
            traceback.format_exception(
                type(exception),
                exception,
                exception.__traceback__,
            )
        )
        return cls(  # type: ignore[call-arg]
            object_type=type(source).__name__,
            group=cls.SECURITY_GROUP,
            data=data,
            exception_type=type(exception).__name__,
            exception_message=str(exception),
            exception_trace=trace,
        )


class ErrorAuditContext(AuditContext):
    """Audit context for error events."""

    group: Optional[str] = Field(
        default=AuditContext.ERROR_GROUP,
        description="The name of a group that this context belongs to",
    )
    exception_message: Optional[str] = Field(
        default=None,
        description="The message associated with the error",
    )
    exception_trace: Optional[str] = Field(
        default=None,
        description="The stack trace associated with the error",
    )

    @classmethod
    def from_exception(
        cls,
        exception: Exception,
        data: Optional[dict[str, Any]] = None,
    ) -> "ErrorAuditContext":
        """Create an error context from an exception."""
        trace = "".join(
            traceback.format_exception(
                type(exception),
                exception,
                exception.__traceback__,
            )
        )
        return cls(  # type: ignore[call-arg]
            object_type=type(exception).__name__,
            group=cls.ERROR_GROUP,
            data=data,
            exception_message=str(exception),
            exception_trace=trace,
        )


class AuditContextCreate(BaseModel):
    """Schema for creating an audit context."""

    type: str = Field(description="The type of the object underlying this context")

    group: Optional[str] = Field(
        default=None, description="The name of a group that this context belongs to"
    )

    data: Optional[dict[str, Any]] = Field(
        default=None,
        description="Optional additional data associated with this audit context",
    )


class AuditContextResponse(BaseModel):
    """Schema for audit context responses."""

    type: str = Field(description="The type of the object underlying this context")

    group: Optional[str] = Field(
        default=None, description="The name of a group that this context belongs to"
    )

    data: Optional[dict[str, Any]] = Field(
        default=None,
        description="Optional additional data associated with this audit context",
    )

    model_config = {"from_attributes": True}


# Alias for backward compatibility
AbstractAuditContext = AuditContext
