from typing import Literal, Optional

from pydantic import BaseModel, Field

LoreEntryType = Literal[
    "character",
    "location",
    "faction",
    "event",
    "rule",
    "scene",
    "note",
]

LoreEntryStatus = Literal["canon", "draft", "deprecated"]


class WorldCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    genre: str = Field(default="", max_length=80)
    premise: str = Field(default="", max_length=800)
    tone: str = Field(default="", max_length=120)


class World(WorldCreate):
    id: int
    created_at: str
    updated_at: str


class LoreEntryCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    type: LoreEntryType
    body: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)
    importance: int = Field(default=3, ge=1, le=5)
    status: LoreEntryStatus = "canon"


class LoreEntry(LoreEntryCreate):
    id: int
    world_id: int
    created_at: str
    updated_at: str


class LoreChunk(BaseModel):
    id: int
    world_id: int
    lore_entry_id: int
    chunk_index: int
    text: str
    token_count: int
    created_at: str


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=5, ge=1, le=20)


class SearchResult(BaseModel):
    chunk_id: int
    lore_entry_id: int
    lore_entry_title: str
    lore_entry_type: LoreEntryType
    chunk_index: int
    text: str
    score: float


class ReindexSummary(BaseModel):
    world_id: int
    chunk_count: int


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=5, ge=1, le=10)


class Citation(BaseModel):
    chunk_id: int
    lore_entry_id: int
    lore_entry_title: str
    lore_entry_type: LoreEntryType
    text: str
    score: float


class AskResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
    retrieval_count: int
    answer_source: Literal["local", "openai", "ollama", "local_fallback"]
    model: Optional[str] = None
