"""Health check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

router = APIRouter()


@router.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "service": "{{ project_name_kebab }}",
        "version": "{{ version }}",
        "timestamp": "{{ '{% now \"utc\" %}' }}",
    }
