from pathlib import Path
import sqlite3

DATABASE_PATH = Path(__file__).resolve().parents[1] / "worldweaver.db"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _column_exists(
    connection: sqlite3.Connection,
    table_name: str,
    column_name: str,
) -> bool:
    columns = connection.execute(f"PRAGMA table_info({table_name})").fetchall()
    return any(column["name"] == column_name for column in columns)


def _ensure_lore_chunk_metadata_columns(connection: sqlite3.Connection) -> None:
    if not _column_exists(connection, "lore_chunks", "embedding_provider"):
        connection.execute(
            """
            ALTER TABLE lore_chunks
            ADD COLUMN embedding_provider TEXT NOT NULL DEFAULT 'local'
            """
        )

    if not _column_exists(connection, "lore_chunks", "embedding_model"):
        connection.execute(
            """
            ALTER TABLE lore_chunks
            ADD COLUMN embedding_model TEXT NOT NULL DEFAULT 'local-hash-v1'
            """
        )


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS worlds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                genre TEXT NOT NULL DEFAULT '',
                premise TEXT NOT NULL DEFAULT '',
                tone TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lore_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                world_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                type TEXT NOT NULL,
                body TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                importance INTEGER NOT NULL DEFAULT 3,
                status TEXT NOT NULL DEFAULT 'canon',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (world_id) REFERENCES worlds (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS lore_chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                world_id INTEGER NOT NULL,
                lore_entry_id INTEGER NOT NULL,
                chunk_index INTEGER NOT NULL,
                text TEXT NOT NULL,
                embedding TEXT NOT NULL,
                embedding_provider TEXT NOT NULL DEFAULT 'local',
                embedding_model TEXT NOT NULL DEFAULT 'local-hash-v1',
                token_count INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (world_id) REFERENCES worlds (id) ON DELETE CASCADE,
                FOREIGN KEY (lore_entry_id) REFERENCES lore_entries (id) ON DELETE CASCADE,
                UNIQUE (lore_entry_id, chunk_index)
            );
            """
        )
        _ensure_lore_chunk_metadata_columns(connection)
