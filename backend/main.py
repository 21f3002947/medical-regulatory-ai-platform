"""Medical Regulatory AI Platform - Main Entry Point.

FastAPI application factory and configuration.
Registers routers and configures the application for all domains.
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config import settings
from app.db.database import initialize_database, shutdown_database

from app.api.v1.governance import router as governance_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager (startup/shutdown)."""
    logger.info("Starting Medical Regulatory AI Platform")

    await initialize_database()

    yield

    logger.info("Shutting down Medical Regulatory AI Platform")

    await shutdown_database()


def create_app() -> FastAPI:
    """Create and configure FastAPI application.

    Returns:
        FastAPI: Configured application instance
    """
    app = FastAPI(
        title="Medical Regulatory AI Platform",
        description="Document governance, evidence retrieval, and regulatory compliance platform",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Register routers
    app.include_router(governance_router, prefix="/api/v1")

    # Health check endpoint
    @app.get("/health", tags=["health"])
    async def health_check():
        """Application health check."""
        return JSONResponse({"status": "healthy"})

    return app


# Create app instance
app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
