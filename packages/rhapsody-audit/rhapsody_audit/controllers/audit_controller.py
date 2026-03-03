"""Audit Controller Interface.

This module contains the abstract FastAPI controller for audit operations.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..schemas import Audit, AuditContext, AuditMessage, AuditSubject
from ..schemas.audit import AuditCreate, AuditListResponse, AuditResponse
from ..services.audit_manager import AuditManager

# Create router for audit endpoints
router = APIRouter(prefix="/audits", tags=["audits"])


def get_audit_manager() -> AuditManager:
    """Get audit manager dependency.

    Returns:
        AuditManager instance
    """
    return AuditManager()


@router.post("/", response_model=AuditResponse, summary="Create audit record")
async def create_audit(
    audit_data: AuditCreate, audit_manager: AuditManager = Depends(get_audit_manager)
) -> AuditResponse:
    """Create a new audit record.

    Args:
        audit_data: Audit data to create
        audit_manager: Audit manager service

    Returns:
        Created audit record
    """
    # Create audit record
    audit = audit_manager.create()
    audit.name = audit_data.name
    audit.username = audit_data.username
    audit.ip = audit_data.ip

    # Set context if provided
    if audit_data.context:
        audit.context = AuditContext(**audit_data.context)

    # Set message if provided
    if audit_data.message:
        audit.message = AuditMessage(**audit_data.message)

    # Set subject if provided
    if audit_data.subject:
        audit.subject = AuditSubject(**audit_data.subject)

    # Note: Concrete implementations should handle saving to database
    # This is just a template that shows the expected structure

    return AuditResponse.model_validate(audit)


@router.get("/{audit_id}", response_model=AuditResponse, summary="Get audit record")
async def get_audit(
    audit_id: int, audit_manager: AuditManager = Depends(get_audit_manager)
) -> AuditResponse:
    """Get an audit record by ID.

    Args:
        audit_id: ID of the audit record
        audit_manager: Audit manager service

    Returns:
        Audit record

    Raises:
        HTTPException: If audit record not found
    """
    # Note: Concrete implementations should implement actual database lookup
    # This is just a template that shows the expected structure
    raise HTTPException(
        status_code=501,
        detail="Not implemented - concrete implementations must override this method",
    )


@router.get("/", response_model=AuditListResponse, summary="List audit records")
async def list_audits(
    limit: int = Query(
        default=50, ge=1, le=100, description="Maximum number of records to return"
    ),
    offset: int = Query(default=0, ge=0, description="Number of records to skip"),
    audit_manager: AuditManager = Depends(get_audit_manager),
) -> AuditListResponse:
    """List audit records with pagination.

    Args:
        limit: Maximum number of records to return
        offset: Number of records to skip
        audit_manager: Audit manager service

    Returns:
        List of audit records with pagination info
    """
    # Note: Concrete implementations should implement actual database lookup
    # This is just a template that shows the expected structure
    raise HTTPException(
        status_code=501,
        detail="Not implemented - concrete implementations must override this method",
    )


@router.get(
    "/group/{group}",
    response_model=AuditListResponse,
    summary="List audits by context group",
)
async def list_audits_by_group(
    group: str,
    limit: int = Query(
        default=50, ge=1, le=100, description="Maximum number of records to return"
    ),
    offset: int = Query(default=0, ge=0, description="Number of records to skip"),
    audit_manager: AuditManager = Depends(get_audit_manager),
) -> AuditListResponse:
    """List audit records by context group.

    Args:
        group: Context group to filter by
        limit: Maximum number of records to return
        offset: Number of records to skip
        audit_manager: Audit manager service

    Returns:
        List of audit records for the specified group
    """
    # Note: Concrete implementations should implement actual database lookup
    # This is just a template that shows the expected structure
    raise HTTPException(
        status_code=501,
        detail="Not implemented - concrete implementations must override this method",
    )


@router.post(
    "/with-context", response_model=AuditResponse, summary="Create audit with context"
)
async def create_audit_with_context(
    name: str,
    username: str,
    context_object_type: str,
    group: Optional[str] = None,
    message_text: Optional[str] = None,
    ip: Optional[str] = None,
    audit_manager: AuditManager = Depends(get_audit_manager),
) -> AuditResponse:
    """Create an audit record with context and message.

    Args:
        name: Name of the audit event
        username: Username of the user performing the action
        context_object_type: Type of the object being audited
        group: Optional group name for the context
        message_text: Optional message text
        ip: Optional IP address
        audit_manager: Audit manager service

    Returns:
        Created audit record
    """
    # Create context object (simplified for API)
    context_object = type(context_object_type, (), {})()

    audit = audit_manager.create_audit_with_context(
        name=name,
        username=username,
        context_object=context_object,
        group=group,
        message_text=message_text,
        ip=ip,
    )

    # Note: Concrete implementations should handle saving to database
    # This is just a template that shows the expected structure

    return AuditResponse.model_validate(audit)
