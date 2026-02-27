"""Main application entry point for Rhapsody Audit service.

This is a template that concrete implementations can extend with their own
database configuration and additional functionality.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from rhapsody_audit.api.v1.router import api_router
from rhapsody_audit.config import get_settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.
    
    This is a template function that concrete implementations can extend
    with their own database configuration and additional middleware.
    """
    settings = get_settings()
    
    app = FastAPI(
        title="Rhapsody Audit",
        description="A Python implementation of the Rhapsody Audit system",
        version="1.0.0",
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        openapi_url="/openapi.json" if settings.debug else None,
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_hosts,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API router
    app.include_router(api_router, prefix="/api/v1")
    
    # Health check endpoint
    @app.get("/health")
    async def health_check() -> dict[str, str]:
        """Health check endpoint for monitoring."""
        return {"status": "healthy", "service": "rhapsody-audit"}
    
    return app


# Create app instance for uvicorn
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    ) 