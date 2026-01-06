"""Core ingestion logic for recipe data."""

import logging
from pathlib import Path
from typing import Dict, List

from haystack import Document
from haystack.components.embedders import OpenAIDocumentEmbedder
from haystack.document_stores.types import DuplicatePolicy
from haystack.utils.auth import Secret
from haystack_integrations.document_stores.pgvector import PgvectorDocumentStore

from whats_for_dinner.config import settings

logger = logging.getLogger(__name__)


def generate_document_id(title: str) -> str:
    """
    Generate a stable document ID from recipe title.
    
    Args:
        title: Recipe title
        
    Returns:
        Normalized document ID
    """
    # Normalize title for consistent IDs
    normalized = title.strip().lower()
    # Replace spaces and special chars with underscores
    normalized = "".join(c if c.isalnum() else "_" for c in normalized)
    # Remove consecutive underscores
    normalized = "_".join(part for part in normalized.split("_") if part)
    return f"recipe_{normalized}"


def parse_recipe_file(file_path: Path) -> Dict:
    """
    Parse a recipe text file into structured data.
    
    Args:
        file_path: Path to recipe text file
        
    Returns:
        Dictionary with title, ingredients, and instructions
    """
    with open(file_path, 'r') as f:
        content = f.read()
    
    lines = content.strip().split('\n')
    
    # Parse title (first line)
    title = lines[0].strip()
    
    # Find ingredients section
    ingredients_start = -1
    instructions_start = -1
    
    for i, line in enumerate(lines):
        if 'Ingredients:' in line:
            ingredients_start = i + 1
        elif 'Instructions:' in line:
            instructions_start = i + 1
            break
    
    # Extract ingredients
    ingredients = []
    if ingredients_start > 0 and instructions_start > 0:
        for i in range(ingredients_start, instructions_start - 1):
            if i < len(lines) and lines[i].strip():
                ingredients.append(lines[i].strip())
    
    # Extract instructions
    instructions = []
    if instructions_start > 0:
        for i in range(instructions_start, len(lines)):
            if lines[i].strip():
                instructions.append(lines[i].strip())
    
    return {
        'title': title,
        'ingredients': ingredients,
        'instructions': instructions
    }


def create_documents_from_recipes(recipes_dir: Path) -> List[Document]:
    """
    Create Haystack documents from recipe files with stable IDs.
    
    Args:
        recipes_dir: Directory containing recipe text files
        
    Returns:
        List of Document objects with IDs
    """
    documents = []
    
    for recipe_file in sorted(recipes_dir.glob('*.txt')):
        logger.info(f"Processing {recipe_file.name}...")
        
        try:
            recipe_data = parse_recipe_file(recipe_file)
            
            # Create content for embedding (title + ingredients)
            content = f"{recipe_data['title']}\n\nIngredients:\n"
            content += '\n'.join(recipe_data['ingredients'])
            
            # Generate stable document ID
            doc_id = generate_document_id(recipe_data['title'])
            
            # Create document with metadata and ID
            doc = Document(
                id=doc_id,
                content=content,
                meta={
                    'title': recipe_data['title'],
                    'ingredients': '\n'.join(recipe_data['ingredients']),
                    'instructions': '\n'.join(recipe_data['instructions']),
                    'source_file': recipe_file.name
                }
            )
            documents.append(doc)
            logger.debug(f"Created document with ID: {doc_id}")
            
        except Exception as e:
            logger.error(f"Error processing {recipe_file.name}: {e}")
            continue
    
    logger.info(f"Created {len(documents)} documents from recipes")
    return documents


def ingest_documents(
    document_store: PgvectorDocumentStore,
    documents: List[Document],
    embedder: OpenAIDocumentEmbedder,
    batch_size: int = 5
) -> int:
    """
    Ingest documents with embeddings into the document store.
    
    Args:
        document_store: PGVector document store instance
        documents: List of documents to ingest
        embedder: OpenAI document embedder
        batch_size: Number of documents to process per batch
        
    Returns:
        Number of documents successfully ingested
    """
    total_ingested = 0
    
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i+batch_size]
        batch_num = i // batch_size + 1
        total_batches = (len(documents) - 1) // batch_size + 1
        
        logger.info(f"Processing batch {batch_num}/{total_batches}...")
        
        try:
            # Generate embeddings for batch
            result = embedder.run(documents=batch)
            embedded_docs = result['documents']
            
            # Store in database with overwrite policy for idempotency
            result = document_store.write_documents(embedded_docs, policy=DuplicatePolicy.OVERWRITE)
            # Count actual documents written (result might be number written or None)
            if result:
                total_ingested += result if isinstance(result, int) else len(embedded_docs)
            else:
                total_ingested += len(embedded_docs)
            
            logger.debug(f"Successfully ingested {len(embedded_docs)} documents")
            
        except Exception as e:
            logger.error(f"Error processing batch {batch_num}: {e}")
            # Continue with next batch instead of failing completely
            continue
    
    logger.info(f"Ingestion complete! {total_ingested} documents ingested")
    return total_ingested


def create_embedder() -> OpenAIDocumentEmbedder:
    """
    Create and configure the OpenAI document embedder.
    
    Returns:
        Configured OpenAIDocumentEmbedder instance
    """
    return OpenAIDocumentEmbedder(
        model=settings.openai_embedding_model,
        api_key=Secret.from_token(settings.openai_api_key),
    )