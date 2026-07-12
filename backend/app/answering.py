from typing import Optional

from app.llm import generate_llm_answer
from app.repositories import search_lore_chunks
from app.schemas import AskResponse, Citation


def answer_question(
    world_id: int,
    question: str,
    limit: int,
) -> Optional[AskResponse]:
    search_results = search_lore_chunks(
        world_id=world_id,
        query=question,
        limit=limit,
    )
    if search_results is None:
        return None

    citations = [
        Citation(
            chunk_id=result.chunk_id,
            lore_entry_id=result.lore_entry_id,
            lore_entry_title=result.lore_entry_title,
            lore_entry_type=result.lore_entry_type,
            text=result.text,
            score=result.score,
        )
        for result in search_results
    ]

    if not citations:
        return AskResponse(
            question=question,
            answer="I could not find relevant saved lore for that question.",
            citations=[],
            retrieval_count=0,
            answer_source="local",
        )

    generated_answer = generate_llm_answer(question=question, citations=citations)
    if generated_answer:
        return AskResponse(
            question=question,
            answer=generated_answer.text,
            citations=citations,
            retrieval_count=len(citations),
            answer_source=generated_answer.provider,
            model=generated_answer.model,
        )

    top_citation = citations[0]
    answer = (
        "Based on the strongest matching saved lore, "
        f"{top_citation.text}"
    )

    if len(citations) > 1:
        supporting_titles = ", ".join(
            citation.lore_entry_title for citation in citations[1:]
        )
        answer = f"{answer} Related saved lore also appears in: {supporting_titles}."

    return AskResponse(
        question=question,
        answer=answer,
        citations=citations,
        retrieval_count=len(citations),
        answer_source="local_fallback",
    )
