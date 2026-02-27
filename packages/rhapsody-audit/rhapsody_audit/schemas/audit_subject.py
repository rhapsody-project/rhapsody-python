"""Audit Subject Schemas.

This module contains the Pydantic schemas for audit subject operations.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field


class AuditSubject(BaseModel):
    """Audit subject representing the entity being audited.
    
    The audit subject contains references to all pertinent subjects in the system
    that are relevant to the audit event.
    """
    
    id: Optional[str] = Field(
        default=None,
        description="Unique identifier for the audit subject"
    )
    
    type: Optional[str] = Field(
        default=None,
        description="Type/class of the audit subject"
    )
    
    data: Optional[dict[str, Any]] = Field(
        default=None,
        description="Additional data associated with the audit subject"
    )
    
    def __str__(self) -> str:
        """Return string representation of the audit subject."""
        return f"{self.type}:{self.id}" if self.id else self.type or "Unknown"
    
    def __repr__(self) -> str:
        """Return detailed string representation."""
        return f"AuditSubject(id='{self.id}', type='{self.type}', data={self.data})"


class AuditSubjectCreate(BaseModel):
    """Schema for creating an audit subject."""
    
    id: Optional[str] = Field(
        default=None,
        description="Unique identifier for the audit subject"
    )
    
    type: Optional[str] = Field(
        default=None,
        description="Type/class of the audit subject"
    )
    
    data: Optional[dict[str, Any]] = Field(
        default=None,
        description="Additional data associated with the audit subject"
    )


class AuditSubjectResponse(BaseModel):
    """Schema for audit subject responses."""
    
    id: Optional[str] = Field(
        default=None,
        description="Unique identifier for the audit subject"
    )
    
    type: Optional[str] = Field(
        default=None,
        description="Type/class of the audit subject"
    )
    
    data: Optional[dict[str, Any]] = Field(
        default=None,
        description="Additional data associated with the audit subject"
    )
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True
