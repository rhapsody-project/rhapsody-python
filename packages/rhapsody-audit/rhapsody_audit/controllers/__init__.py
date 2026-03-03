"""Rhapsody Audit Controllers Package.

This package contains the FastAPI controller templates for the Rhapsody Audit API.
"""

from .audit_controller import router as audit_router

__all__ = [
    "audit_router",
]
