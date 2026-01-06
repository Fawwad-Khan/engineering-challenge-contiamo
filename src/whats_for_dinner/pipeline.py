"""Haystack RAG pipeline for recipe recommendations."""

from haystack import Pipeline
from haystack.components.builders import PromptBuilder
from haystack.components.embedders import OpenAITextEmbedder
from haystack.components.generators.openai import OpenAIGenerator
from haystack.utils.auth import Secret
from haystack_integrations.components.retrievers.pgvector import (
    PgvectorEmbeddingRetriever,
)
from haystack_integrations.document_stores.pgvector import PgvectorDocumentStore

from whats_for_dinner.config import settings
from whats_for_dinner.custom_components import ExtractFoodItemsFromImage
from whats_for_dinner.merger_component import IngredientsMerger

# Prompt template for recipe generation
RECIPE_PROMPT = """
You are a helpful cooking assistant. Based on the user's available ingredients and the following recipe suggestions from our database, provide a detailed recipe recommendation.

User's ingredients: {{ ingredients }}

Retrieved recipes:
{% for doc in documents %}
Recipe {{ loop.index }}:
Title: {{ doc.meta.title }}
Ingredients: {{ doc.meta.ingredients }}
Instructions: {{ doc.meta.instructions }}

{% endfor %}

Based on the user's ingredients and the recipes above, recommend the best matching recipe or synthesize a new recipe that uses their ingredients.
Format your response in Markdown with:
1. A recipe title
2. Complete list of ingredients with measurements
3. Step-by-step instructions
4. Any helpful tips or variations

Focus on recipes that best match the user's available ingredients.
"""


def create_rag_pipeline(document_store: PgvectorDocumentStore) -> Pipeline:
    """
    Create the RAG pipeline for recipe recommendations with integrated image processing.

    Args:
        document_store: The PGVector document store instance

    Returns:
        Configured Haystack pipeline with image extraction and merging
    """
    # Initialize components
    image_extractor = ExtractFoodItemsFromImage(api_key=settings.openai_api_key)

    ingredients_merger = IngredientsMerger()

    text_embedder = OpenAITextEmbedder(
        model=settings.openai_embedding_model,
        api_key=Secret.from_token(settings.openai_api_key),
    )

    retriever = PgvectorEmbeddingRetriever(
        document_store=document_store, top_k=settings.retriever_top_k
    )

    prompt_builder = PromptBuilder(template=RECIPE_PROMPT)

    generator = OpenAIGenerator(
        model=settings.openai_chat_model,
        api_key=Secret.from_token(settings.openai_api_key),
    )

    # Build pipeline
    pipeline = Pipeline()

    # Add components
    pipeline.add_component("image_extractor", image_extractor)
    pipeline.add_component("merger", ingredients_merger)
    pipeline.add_component("text_embedder", text_embedder)
    pipeline.add_component("retriever", retriever)
    pipeline.add_component("prompt_builder", prompt_builder)
    pipeline.add_component("generator", generator)

    # Connect components - create the flow
    # Image processing branch
    pipeline.connect("image_extractor.ingredients", "merger.image_ingredients")

    # Merger to embedding flow
    pipeline.connect("merger.merged_ingredients", "text_embedder.text")

    # Rest of the RAG pipeline
    pipeline.connect("text_embedder.embedding", "retriever.query_embedding")
    pipeline.connect("retriever.documents", "prompt_builder.documents")
    pipeline.connect("merger.merged_ingredients", "prompt_builder.ingredients")
    pipeline.connect("prompt_builder", "generator")

    return pipeline
