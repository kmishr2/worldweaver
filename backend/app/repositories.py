import json
import sqlite3
from typing import Optional

from app.database import get_connection
from app.embeddings import create_embedding
from app.schemas import (
    LoreEntry,
    LoreEntryCreate,
    SearchResult,
    World,
    WorldCreate,
)
from app.text_processing import (
    chunk_text,
    cosine_similarity,
    tokenize,
)


def _split_tags(tags: str) -> list[str]:
    return [tag for tag in tags.split(",") if tag]


def _join_tags(tags: list[str]) -> str:
    return ",".join(tag.strip() for tag in tags if tag.strip())


def _world_from_row(row: sqlite3.Row) -> World:
    return World(
        id=row["id"],
        name=row["name"],
        genre=row["genre"],
        premise=row["premise"],
        tone=row["tone"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _lore_entry_from_row(row: sqlite3.Row) -> LoreEntry:
    return LoreEntry(
        id=row["id"],
        world_id=row["world_id"],
        title=row["title"],
        type=row["type"],
        body=row["body"],
        tags=_split_tags(row["tags"]),
        importance=row["importance"],
        status=row["status"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _store_chunks_for_lore_entry(
    connection: sqlite3.Connection,
    lore_entry_id: int,
    world_id: int,
    title: str,
    entry_type: str,
    body: str,
) -> int:
    chunks = chunk_text(body)

    connection.execute(
        "DELETE FROM lore_chunks WHERE lore_entry_id = ?",
        (lore_entry_id,),
    )

    for chunk_index, chunk in enumerate(chunks):
        embedding_input = f"{title}\n{entry_type}\n{chunk}"
        embedding = create_embedding(embedding_input)
        connection.execute(
            """
            INSERT INTO lore_chunks
                (
                    world_id,
                    lore_entry_id,
                    chunk_index,
                    text,
                    embedding,
                    embedding_provider,
                    embedding_model,
                    token_count
                )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                world_id,
                lore_entry_id,
                chunk_index,
                chunk,
                json.dumps(embedding.vector),
                embedding.provider,
                embedding.model,
                len(tokenize(chunk)),
            ),
        )

    return len(chunks)


def create_world(payload: WorldCreate) -> World:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO worlds (name, genre, premise, tone)
            VALUES (?, ?, ?, ?)
            """,
            (payload.name, payload.genre, payload.premise, payload.tone),
        )
        row = connection.execute(
            "SELECT * FROM worlds WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return _world_from_row(row)


def list_worlds() -> list[World]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM worlds ORDER BY created_at DESC, id DESC"
        ).fetchall()

    return [_world_from_row(row) for row in rows]


def get_world(world_id: int) -> Optional[World]:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM worlds WHERE id = ?",
            (world_id,),
        ).fetchone()

    return _world_from_row(row) if row else None


def create_lore_entry(
    world_id: int,
    payload: LoreEntryCreate,
) -> Optional[LoreEntry]:
    if not get_world(world_id):
        return None

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO lore_entries
                (world_id, title, type, body, tags, importance, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                world_id,
                payload.title,
                payload.type,
                payload.body,
                _join_tags(payload.tags),
                payload.importance,
                payload.status,
            ),
        )
        row = connection.execute(
            "SELECT * FROM lore_entries WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        _store_chunks_for_lore_entry(
            connection=connection,
            lore_entry_id=row["id"],
            world_id=row["world_id"],
            title=row["title"],
            entry_type=row["type"],
            body=row["body"],
        )

    return _lore_entry_from_row(row)


def list_lore_entries(world_id: int) -> Optional[list[LoreEntry]]:
    if not get_world(world_id):
        return None

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM lore_entries
            WHERE world_id = ?
            ORDER BY created_at DESC, id DESC
            """,
            (world_id,),
        ).fetchall()

    return [_lore_entry_from_row(row) for row in rows]


def reindex_world_lore(world_id: int) -> Optional[int]:
    if not get_world(world_id):
        return None

    chunk_count = 0
    with get_connection() as connection:
        entries = connection.execute(
            """
            SELECT * FROM lore_entries
            WHERE world_id = ?
            ORDER BY id ASC
            """,
            (world_id,),
        ).fetchall()

        connection.execute(
            "DELETE FROM lore_chunks WHERE world_id = ?",
            (world_id,),
        )

        for entry in entries:
            chunk_count += _store_chunks_for_lore_entry(
                connection=connection,
                lore_entry_id=entry["id"],
                world_id=entry["world_id"],
                title=entry["title"],
                entry_type=entry["type"],
                body=entry["body"],
            )

    return chunk_count


def search_lore_chunks(
    world_id: int,
    query: str,
    limit: int,
) -> Optional[list[SearchResult]]:
    if not get_world(world_id):
        return None

    query_embedding = create_embedding(query)

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                lore_chunks.id AS chunk_id,
                lore_chunks.lore_entry_id,
                lore_chunks.chunk_index,
                lore_chunks.text,
                lore_chunks.embedding,
                lore_chunks.embedding_provider,
                lore_chunks.embedding_model,
                lore_entries.title AS lore_entry_title,
                lore_entries.type AS lore_entry_type
            FROM lore_chunks
            JOIN lore_entries ON lore_entries.id = lore_chunks.lore_entry_id
            WHERE lore_chunks.world_id = ?
                AND lore_chunks.embedding_provider = ?
                AND lore_chunks.embedding_model = ?
            """,
            (world_id, query_embedding.provider, query_embedding.model),
        ).fetchall()

    results: list[SearchResult] = []
    for row in rows:
        chunk_embedding = json.loads(row["embedding"])
        score = cosine_similarity(query_embedding.vector, chunk_embedding)
        if score <= 0:
            continue

        results.append(
            SearchResult(
                chunk_id=row["chunk_id"],
                lore_entry_id=row["lore_entry_id"],
                lore_entry_title=row["lore_entry_title"],
                lore_entry_type=row["lore_entry_type"],
                chunk_index=row["chunk_index"],
                text=row["text"],
                score=round(score, 6),
            )
        )

    return sorted(results, key=lambda result: result.score, reverse=True)[:limit]
