"""Rhapsody Audit Schemas Package.

This package contains the Pydantic schemas for the Rhapsody Audit API.
"""

from .audit_context import (
    AuditContext,
    AbstractAuditContext,
    AuditContextCreate,
    AuditContextResponse,
    AuthenticationAuditContext,
    AuthenticationFailureAuditContext,
    ErrorAuditContext,
)
from .audit_message import AuditMessage, AuditMessageCreate, AuditMessageResponse
from .audit_subject import AuditSubject, AuditSubjectCreate, AuditSubjectResponse
from .audit import Audit, AuditCreate, AuditResponse, AuditListResponse
from .audit_bucket import AuditBucket

# Resolve forward references after all imports are complete
Audit.model_rebuild()
AuditCreate.model_rebuild()
AuditResponse.model_rebuild()
AuditListResponse.model_rebuild()
AuditBucket.model_rebuild()

__all__ = [
    # Core models
    "Audit",
    "AuditContext",
    "AbstractAuditContext",
    "AuthenticationAuditContext",
    "AuthenticationFailureAuditContext",
    "ErrorAuditContext",
    "AuditMessage",
    "AuditSubject",
    "AuditBucket",
    # API schemas
    "AuditCreate",
    "AuditResponse",
    "AuditListResponse",
    "AuditContextCreate",
    "AuditContextResponse",
    "AuditMessageCreate",
    "AuditMessageResponse",
    "AuditSubjectCreate",
    "AuditSubjectResponse",
]
