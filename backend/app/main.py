from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.answering import answer_question
from app.database import initialize_database
from app.repositories import (
    create_lore_entry,
    create_world,
    get_world,
    list_lore_entries,
    list_worlds,
    reindex_world_lore,
    search_lore_chunks,
)
from app.schemas import (
    AskRequest,
    AskResponse,
    LoreEntry,
    LoreEntryCreate,
    ReindexSummary,
    SearchRequest,
    SearchResult,
    World,
    WorldCreate,
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    yield


app = FastAPI(
    title="WorldWeaver API",
    description="Backend API for the WorldWeaver AI world-building app.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "worldweaver-api"}


@app.post("/worlds", response_model=World, status_code=201)
def create_world_endpoint(payload: WorldCreate) -> World:
    return create_world(payload)


@app.get("/worlds", response_model=list[World])
def list_worlds_endpoint() -> list[World]:
    return list_worlds()


@app.get("/worlds/{world_id}", response_model=World)
def get_world_endpoint(world_id: int) -> World:
    world = get_world(world_id)
    if not world:
        raise HTTPException(status_code=404, detail="World not found")
    return world


@app.post("/worlds/{world_id}/lore-entries", response_model=LoreEntry, status_code=201)
def create_lore_entry_endpoint(
    world_id: int,
    payload: LoreEntryCreate,
) -> LoreEntry:
    lore_entry = create_lore_entry(world_id, payload)
    if not lore_entry:
        raise HTTPException(status_code=404, detail="World not found")
    return lore_entry


@app.get("/worlds/{world_id}/lore-entries", response_model=list[LoreEntry])
def list_lore_entries_endpoint(world_id: int) -> list[LoreEntry]:
    lore_entries = list_lore_entries(world_id)
    if lore_entries is None:
        raise HTTPException(status_code=404, detail="World not found")
    return lore_entries


@app.post("/worlds/{world_id}/reindex", response_model=ReindexSummary)
def reindex_world_endpoint(world_id: int) -> ReindexSummary:
    chunk_count = reindex_world_lore(world_id)
    if chunk_count is None:
        raise HTTPException(status_code=404, detail="World not found")
    return ReindexSummary(world_id=world_id, chunk_count=chunk_count)


@app.post("/worlds/{world_id}/search", response_model=list[SearchResult])
def search_world_endpoint(
    world_id: int,
    payload: SearchRequest,
) -> list[SearchResult]:
    results = search_lore_chunks(
        world_id=world_id,
        query=payload.query,
        limit=payload.limit,
    )
    if results is None:
        raise HTTPException(status_code=404, detail="World not found")
    return results


@app.post("/worlds/{world_id}/ask", response_model=AskResponse)
def ask_world_endpoint(
    world_id: int,
    payload: AskRequest,
) -> AskResponse:
    response = answer_question(
        world_id=world_id,
        question=payload.question,
        limit=payload.limit,
    )
    if response is None:
        raise HTTPException(status_code=404, detail="World not found")
    return response
