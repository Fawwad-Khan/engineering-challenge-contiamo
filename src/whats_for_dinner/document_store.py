"""Document store initialization and management."""

from haystack.utils.auth import Secret
from haystack_integrations.document_stores.pgvector import PgvectorDocumentStore

from whats_for_dinner.config import settings


def create_document_store() -> PgvectorDocumentStore:
    """Create and initialize PGVector document store."""
    return PgvectorDocumentStore(
        connection_string=Secret.from_token(settings.pg_conn_str),
        embedding_dimension=settings.openai_embedding_dimension,
        vector_function=settings.vector_function,
        recreate_table=False,  # Don't recreate on app startup
        search_strategy="exact_nearest_neighbor",
    )
