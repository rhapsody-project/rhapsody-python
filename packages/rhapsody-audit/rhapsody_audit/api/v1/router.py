"""Main API router for v1 endpoints."""

from fastapi import APIRouter

from rhapsody_audit.api.v1.endpoints import health

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(health.router, tags=["health"])
