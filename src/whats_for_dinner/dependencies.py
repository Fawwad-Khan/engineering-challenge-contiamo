"""FastAPI dependency injection utilities."""

from fastapi import Request
from haystack import Pipeline
from haystack_integrations.document_stores.pgvector import PgvectorDocumentStore


def get_document_store(request: Request) -> PgvectorDocumentStore:
    """Get document store from app state."""
    return request.app.state.document_store


def get_pipeline(request: Request) -> Pipeline:
    """Get RAG pipeline from app state."""
    return request.app.state.pipeline
