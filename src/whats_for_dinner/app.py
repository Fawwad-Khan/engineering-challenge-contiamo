"""FastAPI application factory."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from whats_for_dinner.config import settings
from whats_for_dinner.document_store import create_document_store
from whats_for_dinner.pipeline import create_rag_pipeline
from whats_for_dinner.routes import recipe_router

# Get logger for this module
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app.
    Handles startup and shutdown events.
    """
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format=settings.log_format,
        force=True,  # Reconfigure even if logging has been configured before
    )

    # Startup
    logger.info("Initializing application...")

    logger.info("Connecting to document store...")
    app.state.document_store = create_document_store()

    logger.info("Creating RAG pipeline...")
    app.state.pipeline = create_rag_pipeline(app.state.document_store)

    logger.info("Application ready!")
    logger.info(f"Log level: {settings.log_level}")
    logger.info(f"Environment: {settings.app_env}")

    yield

    # Shutdown
    logger.info("Shutting down application...")
    # Cleanup resources if needed


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.

    Returns:
        Configured FastAPI app instance
    """
    app = FastAPI(
        title="What's for Dinner API",
        description="Recipe recommendation service based on available ingredients",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(recipe_router)

    # Root endpoint
    @app.get("/")
    async def root():
        return {"message": "What's for Dinner API", "version": "0.1.0", "docs": "/docs"}

    return app
