from typing import Literal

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

