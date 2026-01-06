"""Configuration management for the application."""

from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # Database
    pg_conn_str: str = "postgresql://pipeline:pipeline-pass@localhost:5432/challenge"

    # OpenAI
    openai_api_key: str
    openai_embedding_model: str = "text-embedding-3-small"
    openai_embedding_dimension: int = 1536
    openai_chat_model: str = "gpt-5"

    # Application
    app_env: str = "development"
    debug: bool = False

    # Logging
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Haystack settings
    vector_function: Literal["cosine_similarity", "inner_product", "l2_distance"] = (
        "cosine_similarity"
    )
    retriever_top_k: int = 5

    # Ingestion settings
    embedding_batch_size: int = 5
    recreate_table_on_ingest: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()  # type: ignore
