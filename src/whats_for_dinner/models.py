"""Request and response models for the API."""

from typing import List
from pydantic import BaseModel, Field


class RecipeRecommendRequest(BaseModel):
    """Request model for recipe recommendations."""

    ingredients_text: str | None = None


class RecipeRecommendResponse(BaseModel):
    """Response model for recipe recommendations."""

    recipe: str  # Markdown formatted recipe
    ingredients_found: str | None = None  # All ingredients used (merged from text and/or image)

class RecipeIngestRequest(BaseModel):
    """Request model for recipe ingestion."""

    source_url: str  # URL to ingest recipes from

class RecipeCreateResponse(BaseModel):
    """Response model for recipe creation."""

    status: str  # e.g., "ingestion started", "ingestion completed"
    details: str | None = None  # Additional details about the ingestion process


class RecipeResponse(BaseModel):
    """Response model for a single recipe."""

    id: str
    title: str
    ingredients: List[str]
    instructions: List[str]
    source_file: str | None = None


class RecipeListResponse(BaseModel):
    """Response model for listing recipes."""

    recipes: List[RecipeResponse]
    total: int


class RecipeUpdateRequest(BaseModel):
    """Request model for updating a recipe."""

    title: str | None = None
    ingredients: List[str] | None = None
    instructions: List[str] | None = None


class RecipeDeleteResponse(BaseModel):
    """Response model for recipe deletion."""

    status: str
    details: str


class HealthCheckResponse(BaseModel):
    """Health check response model."""

    status: str
    version: str = "0.1.0"
