from dataclasses import dataclass
import logging
import os
from typing import Optional

import httpx
from dotenv import load_dotenv

from app.text_processing import create_local_embedding

logger = logging.getLogger(__name__)
load_dotenv()

DEFAULT_LOCAL_EMBEDDING_MODEL = "local-hash-v1"
DEFAULT_OLLAMA_BASE_URL = "http://127.0.0.1:11434"
DEFAULT_OLLAMA_EMBEDDING_MODEL = "nomic-embed-text"


@dataclass
class EmbeddingResult:
    vector: list[float]
    provider: str
    model: str


def _selected_embedding_provider() -> str:
    return os.getenv("EMBEDDING_PROVIDER", "local").strip().lower()


def _local_embedding(text: str, provider: str = "local") -> EmbeddingResult:
    return EmbeddingResult(
        vector=create_local_embedding(text),
        provider=provider,
        model=DEFAULT_LOCAL_EMBEDDING_MODEL,
    )


def _extract_ollama_vector(payload: dict) -> Optional[list[float]]:
    embeddings = payload.get("embeddings")
    if isinstance(embeddings, list) and embeddings:
        first_embedding = embeddings[0]
        if isinstance(first_embedding, list):
            return [float(value) for value in first_embedding]

    embedding = payload.get("embedding")
    if isinstance(embedding, list):
        return [float(value) for value in embedding]

    return None


def create_ollama_embedding(text: str) -> Optional[EmbeddingResult]:
    base_url = os.getenv("OLLAMA_BASE_URL", DEFAULT_OLLAMA_BASE_URL).rstrip("/")
    model = os.getenv("OLLAMA_EMBEDDING_MODEL", DEFAULT_OLLAMA_EMBEDDING_MODEL)

    try:
        response = httpx.post(
            f"{base_url}/api/embed",
            json={
                "model": model,
                "input": text,
            },
            timeout=30.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        logger.warning("Ollama embedding generation failed: %s", error)
        return None

    try:
        vector = _extract_ollama_vector(response.json())
    except ValueError:
        logger.warning("Ollama embedding response was not valid JSON")
        return None

    if not vector:
        logger.warning("Ollama embedding response did not include a vector")
        return None

    return EmbeddingResult(vector=vector, provider="ollama", model=model)


def create_embedding(text: str) -> EmbeddingResult:
    provider = _selected_embedding_provider()

    if provider == "local":
        return _local_embedding(text)

    if provider == "ollama":
        ollama_embedding = create_ollama_embedding(text)
        if ollama_embedding:
            return ollama_embedding
        return _local_embedding(text, provider="local_fallback")

    logger.warning(
        "Unsupported EMBEDDING_PROVIDER=%s. Expected ollama or local.",
        provider,
    )
    return _local_embedding(text, provider="local_fallback")
