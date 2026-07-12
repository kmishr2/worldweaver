from dataclasses import dataclass
import logging
import os
from typing import Any, Optional

import httpx
from dotenv import load_dotenv

from app.schemas import Citation

logger = logging.getLogger(__name__)
load_dotenv()

OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"
DEFAULT_OPENAI_MODEL = "gpt-5.6"


@dataclass
class GeneratedAnswer:
    text: str
    model: str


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


def generate_openai_answer(
    question: str,
    citations: list[Citation],
) -> Optional[GeneratedAnswer]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    model = os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL)
    context = _build_context(citations)
    prompt = (
        "Question:\n"
        f"{question}\n\n"
        "Retrieved lore:\n"
        f"{context}\n\n"
        "Answer using only the retrieved lore. If the retrieved lore is insufficient, "
        "say that the saved lore does not contain enough information. Do not invent "
        "new characters, events, locations, or rules."
    )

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

    return GeneratedAnswer(text=answer, model=model)
