"""Audit Message Schemas.

This module contains the Pydantic schemas for audit message operations.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AuditMessage(BaseModel):
    """Audit message containing text for audit display.

    The text of the audit message. Depending on the needs of the application
    or platform, this may either be clear text or a translatable string.
    This decision is for the application and platform to make.
    """

    text: Optional[str] = Field(
        default=None,
        description="The text content of the audit message"
    )

    def __str__(self) -> str:
        """Return string representation of the audit message."""
        return self.text or ""

    def __repr__(self) -> str:
        """Return detailed string representation."""
        return f"AuditMessage(text='{self.text}')"

    def get_text(self) -> Optional[str]:
        """Return message text."""
        return self.text

    def set_text(self, text: Optional[str]) -> "AuditMessage":
        """Assign message text."""
        self.text = text
        return self


class AuditMessageCreate(BaseModel):
    """Schema for creating an audit message."""

    text: Optional[str] = Field(
        default=None,
        description="The text content of the audit message"
    )


class AuditMessageResponse(BaseModel):
    """Schema for audit message responses."""

    text: Optional[str] = Field(
        default=None,
        description="The text content of the audit message"
    )

    class Config:
        """Pydantic configuration."""
        from_attributes = True
