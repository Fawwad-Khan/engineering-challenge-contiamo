#!/usr/bin/env python3
"""Command script to ingest recipes into PGVectorStore."""

import logging
import sys
from pathlib import Path

from haystack.utils.auth import Secret
from haystack_integrations.document_stores.pgvector import PgvectorDocumentStore

from whats_for_dinner.config import settings
from whats_for_dinner.ingestion import (
    create_documents_from_recipes,
    create_embedder,
    ingest_documents,
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format=settings.log_format,
)

logger = logging.getLogger(__name__)


def main():
    """Main ingestion function."""
    logger.info("Starting recipe ingestion...")
    
    # Get path from command line argument or use default
    if len(sys.argv) > 1:
        recipes_path = Path(sys.argv[1])
        if not recipes_path.exists():
            logger.error(f"Path does not exist: {recipes_path}")
            sys.exit(1)
        if not recipes_path.is_dir():
            logger.error(f"Path is not a directory: {recipes_path}")
            sys.exit(1)
    else:
        # Default to data/recipes relative to project root
        recipes_path = Path(__file__).parent.parent.parent.parent / "data" / "recipes"
        if not recipes_path.exists():
            logger.error(f"Default recipes directory not found: {recipes_path}")
            logger.info("Please provide a path as argument: python -m whats_for_dinner.cmds.ingest /path/to/recipes")
            sys.exit(1)
    
    logger.info(f"Using recipes directory: {recipes_path}")
    
    # Check if we should recreate the table (useful for fresh start)
    recreate_table = settings.recreate_table_on_ingest
    if recreate_table:
        logger.warning("Table will be recreated (all existing data will be lost)")
    
    try:
        # Initialize document store
        logger.info("Connecting to PGVector store...")
        document_store = PgvectorDocumentStore(
            connection_string=Secret.from_token(settings.pg_conn_str),
            embedding_dimension=settings.openai_embedding_dimension,
            vector_function=settings.vector_function,
            recreate_table=recreate_table,
            search_strategy="exact_nearest_neighbor",
        )
        
        # Get current document count
        existing_count = document_store.count_documents()
        logger.info(f"Existing documents in store: {existing_count}")
        
        # Load and create documents
        documents = create_documents_from_recipes(recipes_path)
        if not documents:
            logger.warning("No documents to ingest")
            return
        
        logger.info(f"Loaded {len(documents)} recipes from {recipes_path}")
        
        # Create embedder
        logger.info("Initializing OpenAI embedder...")
        embedder = create_embedder()
        
        # Ingest documents
        logger.info("Starting document ingestion with embeddings...")
        ingested_count = ingest_documents(
            document_store=document_store,
            documents=documents,
            embedder=embedder,
            batch_size=settings.embedding_batch_size
        )
        
        # Verify final count
        final_count = document_store.count_documents()
        logger.info(f"Ingestion complete! Documents in store: {final_count} (ingested: {ingested_count})")
        
        # Test retrieval
        logger.info("Testing retrieval...")
        test_docs = document_store.filter_documents(
            filters={"field": "meta.title", "operator": "!=", "value": ""}
        )
        if test_docs:
            logger.info(f"Sample document: {test_docs[0].meta.get('title', 'Unknown')}")
        
    except Exception as e:
        logger.error(f"Ingestion failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()