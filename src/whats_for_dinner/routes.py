"""API routes for the recipe recommendation service."""

import json
import logging
import re
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, Form
from haystack import Pipeline, Document
from haystack.components.embedders import OpenAIDocumentEmbedder
from haystack.utils.auth import Secret
from starlette.datastructures import UploadFile as StarletteUploadFile
from haystack_integrations.document_stores.pgvector import PgvectorDocumentStore

from whats_for_dinner.config import settings
from whats_for_dinner.dependencies import get_pipeline, get_document_store
from whats_for_dinner.models import (
    HealthCheckResponse,
    RecipeRecommendResponse,
    RecipeCreateResponse,
    RecipeResponse,
    RecipeListResponse,
    RecipeDeleteResponse,
)

# Get logger for this module
logger = logging.getLogger(__name__)

# Create router
recipe_router = APIRouter(prefix="/api/v1", tags=["recipes"])


@recipe_router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint."""
    return HealthCheckResponse(status="healthy")


def generate_document_id(title: str) -> str:
    """
    Generate a stable document ID from recipe title.
    
    Args:
        title: Recipe title
        
    Returns:
        Normalized document ID
    """
    normalized = title.strip().lower()
    normalized = "".join(c if c.isalnum() else "_" for c in normalized)
    normalized = "_".join(part for part in normalized.split("_") if part)
    return f"recipe_{normalized}"


def parse_txt_recipe(content: str) -> Dict[str, Any]:
    """
    Parse a recipe from txt file format.
    
    Expected format:
        Title
        
        Ingredients:
        - ingredient 1
        - ingredient 2
        
        Instructions:
        1. step 1
        2. step 2
    
    Args:
        content: Text content of the recipe file
        
    Returns:
        Dictionary with title, ingredients, and instructions
        
    Raises:
        ValueError: If required fields are missing
    """
    lines = content.strip().split('\n')
    
    if not lines:
        raise ValueError("Empty recipe file")
    
    # Parse title (first non-empty line)
    title = lines[0].strip()
    if not title:
        raise ValueError("Recipe must have a title")
    
    # Find section markers
    ingredients_start = -1
    instructions_start = -1
    
    for i, line in enumerate(lines):
        if 'Ingredients:' in line:
            ingredients_start = i + 1
        elif 'Instructions:' in line:
            instructions_start = i + 1
            break
    
    if ingredients_start == -1:
        raise ValueError("Recipe must have an Ingredients section")
    if instructions_start == -1:
        raise ValueError("Recipe must have an Instructions section")
    
    # Extract ingredients
    ingredients = []
    for i in range(ingredients_start, instructions_start - 1):
        if i < len(lines) and lines[i].strip():
            ingredients.append(lines[i].strip())
    
    if not ingredients:
        raise ValueError("Recipe must have at least one ingredient")
    
    # Extract instructions
    instructions = []
    for i in range(instructions_start, len(lines)):
        if lines[i].strip():
            instructions.append(lines[i].strip())
    
    if not instructions:
        raise ValueError("Recipe must have at least one instruction step")
    
    return {
        'title': title,
        'ingredients': ingredients,
        'instructions': instructions
    }


def parse_json_recipe(data: bytes) -> Dict[str, Any]:
    """
    Parse a recipe from JSON format.
    
    Expected JSON structure:
        {
            "title": "Recipe Name",
            "ingredients": ["ingredient 1", "ingredient 2"],
            "instructions": ["step 1", "step 2"]
        }
    
    Args:
        data: JSON data as bytes
        
    Returns:
        Dictionary with title, ingredients, and instructions
        
    Raises:
        ValueError: If required fields are missing or invalid
    """
    try:
        content = data.decode('utf-8')
        recipe = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}")
    except Exception as e:
        raise ValueError(f"Failed to decode JSON: {e}")
    
    # Validate required fields
    title = recipe.get('title', '').strip()
    if not title:
        raise ValueError("Recipe JSON must have a 'title' field")
    
    ingredients = recipe.get('ingredients', [])
    if not ingredients:
        raise ValueError("Recipe JSON must have an 'ingredients' field")
    
    # Normalize ingredients to list of strings
    if isinstance(ingredients, str):
        ingredients = [line.strip() for line in ingredients.split('\n') if line.strip()]
    elif isinstance(ingredients, list):
        ingredients = [str(ing).strip() for ing in ingredients if str(ing).strip()]
    else:
        raise ValueError("'ingredients' must be a string or list")
    
    if not ingredients:
        raise ValueError("Recipe must have at least one ingredient")
    
    instructions = recipe.get('instructions', [])
    if not instructions:
        raise ValueError("Recipe JSON must have an 'instructions' field")
    
    # Normalize instructions to list of strings
    if isinstance(instructions, str):
        instructions = [line.strip() for line in instructions.split('\n') if line.strip()]
    elif isinstance(instructions, list):
        instructions = [str(inst).strip() for inst in instructions if str(inst).strip()]
    else:
        raise ValueError("'instructions' must be a string or list")
    
    if not instructions:
        raise ValueError("Recipe must have at least one instruction step")
    
    return {
        'title': title,
        'ingredients': ingredients,
        'instructions': instructions
    }


def find_document_store(pipeline: Pipeline):
    """
    Locate the document store from the pipeline.
    
    Args:
        pipeline: Haystack pipeline
        
    Returns:
        Document store instance
        
    Raises:
        ValueError: If document store cannot be found
    """
    # First try to find it directly on the pipeline
    ds = getattr(pipeline, "document_store", None)
    if ds and hasattr(ds, "write_documents"):
        logger.info("Found document store directly on pipeline")
        return ds
    
    # Try to find document store in pipeline components (e.g., retriever)
    components = getattr(pipeline, "graph", {}).get("nodes", {})
    if not components:
        # Fallback to older pipeline structure
        components = getattr(pipeline, "components", {})
    
    if isinstance(components, dict):
        for name, comp_data in components.items():
            # Get the actual component instance
            comp = comp_data.get("instance") if isinstance(comp_data, dict) else comp_data
            if comp is None:
                continue
                
            # Check if component has a document_store attribute
            ds = getattr(comp, "document_store", None)
            if ds and hasattr(ds, "write_documents"):
                logger.info(f"Found document store in component '{name}'")
                return ds
    
    raise ValueError("Could not locate document store in pipeline")


def create_embedder() -> OpenAIDocumentEmbedder:
    """
    Create OpenAI embedder for generating document embeddings.
    
    Returns:
        Configured OpenAIDocumentEmbedder instance
    """
    return OpenAIDocumentEmbedder(
        model=settings.openai_embedding_model,
        api_key=Secret.from_token(settings.openai_api_key),
    )




@recipe_router.post("/admin/recipes", response_model=RecipeCreateResponse)
async def ingest_recipes(
    file: UploadFile = File(...),
    doc_store: PgvectorDocumentStore = Depends(get_document_store),
):
    """
    Ingest a single recipe into the database.
    
    Accepts:
    - .txt files in the format:
        Title
        
        Ingredients:
        - ingredient 1
        - ingredient 2
        
        Instructions:
        1. step 1
        2. step 2
    
    - .json files in the format:
        {
            "title": "Recipe Name",
            "ingredients": ["ingredient 1", "ingredient 2"],
            "instructions": ["step 1", "step 2"]
        }
    
    The recipe will be:
    1. Parsed and validated
    2. Converted to a Haystack Document
    3. Embedded using OpenAI embeddings
    4. Stored in PostgreSQL with pgvector for similarity search
    
    Returns:
        Status and details about the ingestion
    """
    # Validate file upload
    if not file or not file.filename:
        raise HTTPException(
            status_code=400, 
            detail="Please upload a recipe file (.txt or .json)"
        )
    
    filename = file.filename.lower()
    logger.info(f"Received recipe file for ingestion: {file.filename}")
    
    # Read file content
    try:
        content_bytes = await file.read()
        if not content_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")
    except Exception as e:
        logger.error(f"Failed to read uploaded file: {e}")
        raise HTTPException(status_code=400, detail="Could not read uploaded file")
    
    # Parse recipe based on file type
    try:
        if filename.endswith('.txt'):
            content_str = content_bytes.decode('utf-8')
            recipe_data = parse_txt_recipe(content_str)
            logger.info(f"Successfully parsed txt recipe: {recipe_data['title']}")
            
        elif filename.endswith('.json'):
            recipe_data = parse_json_recipe(content_bytes)
            logger.info(f"Successfully parsed json recipe: {recipe_data['title']}")
            
        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file format. Please upload a .txt or .json file"
            )
    except ValueError as e:
        logger.error(f"Failed to parse recipe: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid recipe format: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error parsing recipe: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to parse recipe: {str(e)}")
    
    # Generate stable document ID from title
    doc_id = generate_document_id(recipe_data['title'])
    
    # Create content for embedding (title + ingredients, matching existing schema)
    content_for_embedding = f"{recipe_data['title']}\n\nIngredients:\n"
    content_for_embedding += '\n'.join(recipe_data['ingredients'])
    
    # Create Haystack Document with proper structure
    document = Document(
        id=doc_id,
        content=content_for_embedding,
        meta={
            'title': recipe_data['title'],
            'ingredients': '\n'.join(recipe_data['ingredients']),
            'instructions': '\n'.join(recipe_data['instructions']),
            'source_file': file.filename
        }
    )
    
    logger.debug(f"Created document with ID: {doc_id}")
    
    # Create embedder and generate embeddings
    try:
        embedder = create_embedder()
        logger.info("Generating embeddings for recipe...")
        
        # Generate embedding for the document
        result = embedder.run(documents=[document])
        embedded_docs = result['documents']
        
        logger.info(f"Successfully generated embeddings")
        
    except Exception as e:
        logger.error(f"Failed to generate embeddings: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate embeddings: {str(e)}"
        )
    
    # Write to document store with overwrite policy (for updates)
    try:
        logger.info("Writing recipe to database...")
        doc_store.write_documents(embedded_docs, policy="overwrite")
        
        logger.info(f"Successfully ingested recipe: {recipe_data['title']}")
        
        return RecipeCreateResponse(
            status="success",
            details=(
                f"Recipe '{recipe_data['title']}' successfully ingested. "
                f"Document ID: {doc_id}"
            )
        )
        
    except Exception as e:
        logger.error(f"Failed to write recipe to database: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save recipe to database: {str(e)}"
        )


@recipe_router.get("/admin/recipes", response_model=RecipeListResponse)
async def list_recipes(
    doc_store: PgvectorDocumentStore = Depends(get_document_store),
):
    """
    List all recipes in the database.
    
    Args:
        doc_store: Injected document store
    
    Returns:
        List of all recipes
    """
    try:
        # Get all documents from the store
        all_docs = doc_store.filter_documents(filters={})
        
        total = len(all_docs)
        
        # Convert documents to response format
        recipes = []
        for doc in all_docs:
            # Parse ingredients and instructions from metadata
            ingredients_str = doc.meta.get('ingredients', '')
            instructions_str = doc.meta.get('instructions', '')
            
            ingredients = [line.strip() for line in ingredients_str.split('\n') if line.strip()]
            instructions = [line.strip() for line in instructions_str.split('\n') if line.strip()]
            
            recipe = RecipeResponse(
                id=doc.id,
                title=doc.meta.get('title', 'Untitled Recipe'),
                ingredients=ingredients,
                instructions=instructions,
                source_file=doc.meta.get('source_file')
            )
            recipes.append(recipe)
        
        logger.info(f"Retrieved {len(recipes)} recipes")
        
        return RecipeListResponse(
            recipes=recipes,
            total=total
        )
        
    except Exception as e:
        logger.error(f"Failed to retrieve recipes: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve recipes: {str(e)}"
        )


@recipe_router.get("/admin/recipes/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(
    recipe_id: str,
    doc_store: PgvectorDocumentStore = Depends(get_document_store),
):
    """
    Get a specific recipe by ID.
    
    Args:
        recipe_id: The document ID of the recipe
        doc_store: Injected document store
    
    Returns:
        Recipe details
    """
    try:
        # Filter for the specific document ID
        docs = doc_store.filter_documents(filters={"field": "id", "operator": "==", "value": recipe_id})
        
        if not docs:
            raise HTTPException(
                status_code=404,
                detail=f"Recipe with ID '{recipe_id}' not found"
            )
        
        doc = docs[0]
        
        # Parse ingredients and instructions from metadata
        ingredients_str = doc.meta.get('ingredients', '')
        instructions_str = doc.meta.get('instructions', '')
        
        ingredients = [line.strip() for line in ingredients_str.split('\n') if line.strip()]
        instructions = [line.strip() for line in instructions_str.split('\n') if line.strip()]
        
        logger.info(f"Retrieved recipe: {doc.meta.get('title', recipe_id)}")
        
        return RecipeResponse(
            id=doc.id,
            title=doc.meta.get('title', 'Untitled Recipe'),
            ingredients=ingredients,
            instructions=instructions,
            source_file=doc.meta.get('source_file')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve recipe {recipe_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve recipe: {str(e)}"
        )


@recipe_router.put("/admin/recipes/{recipe_id}", response_model=RecipeResponse)
async def update_recipe(
    recipe_id: str,
    file: UploadFile = File(...),
    doc_store: PgvectorDocumentStore = Depends(get_document_store),
):
    """
    Update an existing recipe by uploading a new file.
    
    Accepts:
    - .txt files in the format:
        Title
        
        Ingredients:
        - ingredient 1
        - ingredient 2
        
        Instructions:
        1. step 1
        2. step 2
    
    - .json files in the format:
        {
            "title": "Recipe Name",
            "ingredients": ["ingredient 1", "ingredient 2"],
            "instructions": ["step 1", "step 2"]
        }
    
    Args:
        recipe_id: The document ID of the recipe to update
        file: Recipe file (.txt or .json)
        doc_store: Injected document store
    
    Returns:
        Updated recipe details
    """
    try:
        # First check if the recipe exists
        docs = doc_store.filter_documents(filters={"field": "id", "operator": "==", "value": recipe_id})
        
        if not docs:
            raise HTTPException(
                status_code=404,
                detail=f"Recipe with ID '{recipe_id}' not found"
            )
        
        # Validate file upload
        if not file or not file.filename:
            raise HTTPException(
                status_code=400, 
                detail="Please upload a recipe file (.txt or .json)"
            )
        
        filename = file.filename.lower()
        logger.info(f"Received recipe file for update: {file.filename}")
        
        # Read file content
        try:
            content_bytes = await file.read()
            if not content_bytes:
                raise HTTPException(status_code=400, detail="Uploaded file is empty")
        except Exception as e:
            logger.error(f"Failed to read uploaded file: {e}")
            raise HTTPException(status_code=400, detail="Could not read uploaded file")
        
        # Parse recipe based on file type
        try:
            if filename.endswith('.txt'):
                content_str = content_bytes.decode('utf-8')
                recipe_data = parse_txt_recipe(content_str)
                logger.info(f"Successfully parsed txt recipe: {recipe_data['title']}")
                
            elif filename.endswith('.json'):
                recipe_data = parse_json_recipe(content_bytes)
                logger.info(f"Successfully parsed json recipe: {recipe_data['title']}")
                
            else:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported file format. Please upload a .txt or .json file"
                )
        except ValueError as e:
            logger.error(f"Failed to parse recipe: {e}")
            raise HTTPException(status_code=400, detail=f"Invalid recipe format: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error parsing recipe: {e}")
            raise HTTPException(status_code=400, detail=f"Failed to parse recipe: {str(e)}")
        
        # Create content for embedding (title + ingredients)
        content_for_embedding = f"{recipe_data['title']}\n\nIngredients:\n"
        content_for_embedding += '\n'.join(recipe_data['ingredients'])
        
        # Create updated Haystack Document
        updated_document = Document(
            id=recipe_id,
            content=content_for_embedding,
            meta={
                'title': recipe_data['title'],
                'ingredients': '\n'.join(recipe_data['ingredients']),
                'instructions': '\n'.join(recipe_data['instructions']),
                'source_file': file.filename
            }
        )
        
        logger.debug(f"Updating document with ID: {recipe_id}")
        
        # Create embedder and generate embeddings
        try:
            embedder = create_embedder()
            logger.info("Generating embeddings for updated recipe...")
            
            # Generate embedding for the document
            result = embedder.run(documents=[updated_document])
            embedded_docs = result['documents']
            
            logger.info(f"Successfully generated embeddings")
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to generate embeddings: {str(e)}"
            )
        
        # Write to document store with overwrite policy
        try:
            logger.info("Writing updated recipe to database...")
            
            # Delete the old document first to avoid duplicate key error
            doc_store.delete_documents(document_ids=[recipe_id])
            logger.debug(f"Deleted old document with ID: {recipe_id}")
            
            # Write the new document
            doc_store.write_documents(embedded_docs, policy="skip")
            
            logger.info(f"Successfully updated recipe: {recipe_data['title']}")
            
            return RecipeResponse(
                id=recipe_id,
                title=recipe_data['title'],
                ingredients=recipe_data['ingredients'],
                instructions=recipe_data['instructions'],
                source_file=file.filename
            )
            
        except Exception as e:
            logger.error(f"Failed to write recipe to database: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save recipe to database: {str(e)}"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update recipe {recipe_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update recipe: {str(e)}"
        )


@recipe_router.delete("/admin/recipes/{recipe_id}", response_model=RecipeDeleteResponse)
async def delete_recipe(
    recipe_id: str,
    doc_store: PgvectorDocumentStore = Depends(get_document_store),
):
    """
    Delete a recipe from the database.
    
    Args:
        recipe_id: The document ID of the recipe to delete
        doc_store: Injected document store
    
    Returns:
        Deletion status
    """
    try:
        # First check if the recipe exists
        docs = doc_store.filter_documents(filters={"field": "id", "operator": "==", "value": recipe_id})
        
        if not docs:
            raise HTTPException(
                status_code=404,
                detail=f"Recipe with ID '{recipe_id}' not found"
            )
        
        recipe_title = docs[0].meta.get('title', recipe_id)
        
        # Delete the document
        doc_store.delete_documents(document_ids=[recipe_id])
        
        logger.info(f"Successfully deleted recipe: {recipe_title} (ID: {recipe_id})")
        
        return RecipeDeleteResponse(
            status="success",
            details=f"Recipe '{recipe_title}' (ID: {recipe_id}) has been deleted"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete recipe {recipe_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete recipe: {str(e)}"
        )


@recipe_router.post("/recommend_recipe", response_model=RecipeRecommendResponse)
async def recommend_recipe(
    ingredients_text: Optional[str] = Form(None),
    image: UploadFile | str | None = File(None),
    pipeline: Pipeline = Depends(get_pipeline),
):
    """
    Recommend a recipe based on provided ingredients.

    Args:
        ingredients_text: Text description of available ingredients
        image: Optional image file containing ingredients
        pipeline: Injected RAG pipeline with integrated image processing

    Returns:
        Recipe recommendation in markdown format
    """
    # Handle string or empty image
    image_file = None
    if isinstance(image, str):
        # If image is a string (empty string from form), treat as None
        logger.warning(f"Received string for image field: '{image}', treating as None")
        image_file = None
    elif isinstance(image, (UploadFile, StarletteUploadFile)):
        # Check if UploadFile is actually empty (0 bytes or no filename)
        if image.size == 0 or not image.filename or image.filename == "":
            logger.warning(
                f"Received empty image file (size={image.size}, filename='{image.filename}'), treating as None"
            )
            image_file = None
        else:
            image_file = image.file
    else:
        logger.warning(f"Received unsupported type for image field: {type(image)}")

    # Additional validation for empty strings
    if ingredients_text is not None and not ingredients_text.strip():
        ingredients_text = None

    # Validate that we have at least one input
    if not ingredients_text and not image:
        raise HTTPException(
            status_code=400,
            detail="Please provide either ingredients text or an image file",
        )

    if image_file is None:
        logger.warning("No valid image file provided, proceeding with text only")

    # Prepare pipeline inputs
    pipeline_inputs = {
        "merger": {"text_ingredients": ingredients_text},
        "image_extractor": {"image_file": image_file},
    }

    # Run the RAG pipeline with integrated processing
    try:
        logger.debug(
            f"Running pipeline with inputs: text={bool(ingredients_text)}, image={bool(image)}"
        )
        result = pipeline.run(
            pipeline_inputs, include_outputs_from={"merger", "generator"}
        )

        # Extract generated recipe
        recipe = (
            result["generator"]["replies"][0]
            if result.get("generator", {}).get("replies")
            else "Could not generate recipe recommendation."
        )

        # Get the merged ingredients from merger output (all ingredients used)
        ingredients_found = ""
        if "merger" in result:
            logger.debug(f"Merger output: {result['merger']}")
            ingredients_found = result["merger"].get("merged_ingredients", "")
            logger.debug(
                f"Merged ingredients used: {ingredients_found[:100] if ingredients_found else 'None'}..."
            )
        else:
            logger.warning("No merger output in pipeline result")

        logger.info("Successfully generated recipe recommendation")
        return RecipeRecommendResponse(
            recipe=recipe, ingredients_found=ingredients_found
        )

    except Exception as e:
        logger.error(f"Error in RAG pipeline: {e}", exc_info=True)
        raise HTTPException(
            status_code=500, detail=f"Error generating recipe recommendation: {str(e)}"
        )
