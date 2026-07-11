import sqlite3
from typing import Optional

from app.database import get_connection
from app.schemas import LoreEntry, LoreEntryCreate, World, WorldCreate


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
