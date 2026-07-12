from dataclasses import dataclass
import logging
import os
from typing import Any, Literal, Optional

import httpx
from dotenv import load_dotenv

from app.schemas import Citation

logger = logging.getLogger(__name__)
load_dotenv()

OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"
DEFAULT_OPENAI_MODEL = "gpt-5.6"
DEFAULT_OLLAMA_BASE_URL = "http://127.0.0.1:11434"
DEFAULT_OLLAMA_MODEL = "llama3.1"

LLMProvider = Literal["openai", "ollama"]


@dataclass
class GeneratedAnswer:
    text: str
    model: str
    provider: LLMProvider


def _build_context(citations: list[Citation]) -> str:
    context_blocks = []
    for index, citation in enumerate(citations, start=1):
        context_blocks.append(
            "\n".join(
                [
                    f"[{index}] {citation.lore_entry_title} ({citation.lore_entry_type})",
                    citation.text,
                ]
            )
        )

    return "\n\n".join(context_blocks)


def _extract_output_text(response_payload: dict[str, Any]) -> str:
    if isinstance(response_payload.get("output_text"), str):
        return response_payload["output_text"].strip()

    text_parts: list[str] = []
    for item in response_payload.get("output", []):
        for content in item.get("content", []):
            if content.get("type") == "output_text" and content.get("text"):
                text_parts.append(content["text"])

    return "\n".join(text_parts).strip()


def _build_grounded_prompt(question: str, citations: list[Citation]) -> str:
    context = _build_context(citations)
    return (
        "Question:\n"
        f"{question}\n\n"
        "Retrieved lore:\n"
        f"{context}\n\n"
        "Answer using only the retrieved lore. If the retrieved lore is insufficient, "
        "say that the saved lore does not contain enough information. Do not invent "
        "new characters, events, locations, or rules."
    )


def _selected_provider() -> str:
    return os.getenv("LLM_PROVIDER", "ollama").strip().lower()


def generate_openai_answer(
    question: str,
    citations: list[Citation],
) -> Optional[GeneratedAnswer]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    model = os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL)
    prompt = _build_grounded_prompt(question, citations)

    try:
        response = httpx.post(
            OPENAI_RESPONSES_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "instructions": (
                    "You are WorldWeaver's canon assistant. You answer questions "
                    "about a fictional world using only retrieved saved lore."
                ),
                "input": prompt,
                "store": False,
            },
            timeout=30.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        logger.warning("OpenAI answer generation failed: %s", error)
        return None

    answer = _extract_output_text(response.json())
    if not answer:
        logger.warning("OpenAI response did not include output text")
        return None

    return GeneratedAnswer(text=answer, model=model, provider="openai")


def generate_ollama_answer(
    question: str,
    citations: list[Citation],
) -> Optional[GeneratedAnswer]:
    base_url = os.getenv("OLLAMA_BASE_URL", DEFAULT_OLLAMA_BASE_URL).rstrip("/")
    model = os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)
    prompt = _build_grounded_prompt(question, citations)

    try:
        response = httpx.post(
            f"{base_url}/api/generate",
            json={
                "model": model,
                "system": (
                    "You are WorldWeaver's canon assistant. You answer questions "
                    "about a fictional world using only retrieved saved lore."
                ),
                "prompt": prompt,
                "stream": False,
            },
            timeout=60.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        logger.warning("Ollama answer generation failed: %s", error)
        return None

    try:
        answer = response.json().get("response", "").strip()
    except ValueError:
        logger.warning("Ollama response was not valid JSON")
        return None

    if not answer:
        logger.warning("Ollama response did not include answer text")
        return None

    return GeneratedAnswer(text=answer, model=model, provider="ollama")


def generate_llm_answer(
    question: str,
    citations: list[Citation],
) -> Optional[GeneratedAnswer]:
    provider = _selected_provider()

    if provider == "local":
        return None

    if provider == "openai":
        return generate_openai_answer(question=question, citations=citations)

    if provider == "ollama":
        return generate_ollama_answer(question=question, citations=citations)

    logger.warning(
        "Unsupported LLM_PROVIDER=%s. Expected ollama, openai, or local.",
        provider,
    )
    return None
