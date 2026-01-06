"""Custom Haystack component for merging ingredients from different sources."""

from typing import Any, Dict, Optional

from haystack import component


@component()
class IngredientsMerger:
    """
    Merges ingredients from text input and image extraction into a single string.

    This component handles optional inputs gracefully and combines them
    for downstream processing in the RAG pipeline.
    """

    @component.output_types(
        merged_ingredients=str, text_ingredients_used=str, image_ingredients_found=str
    )
    def run(
        self,
        text_ingredients: Optional[str] = None,
        image_ingredients: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Merge text and image-extracted ingredients.

        Args:
            text_ingredients: Optional text description of ingredients
            image_ingredients: Optional ingredients extracted from image

        Returns:
            Dictionary with merged ingredients and source ingredients
        """
        # Collect non-empty ingredients
        ingredients_parts = []

        text_used = ""
        image_found = ""

        if text_ingredients and text_ingredients.strip():
            text_used = text_ingredients.strip()
            ingredients_parts.append(text_used)

        if image_ingredients and image_ingredients.strip():
            image_found = image_ingredients.strip()
            ingredients_parts.append(image_found)

        # Join with newline separator if we have multiple parts
        merged = ",".join(ingredients_parts) if ingredients_parts else ""

        # Return all versions for flexibility
        return {
            "merged_ingredients": merged,
            "text_ingredients_used": text_used,
            "image_ingredients_found": image_found,
        }
