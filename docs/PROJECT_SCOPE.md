# Project Scope

## Product Vision

WorldWeaver is a creative continuity engine. It helps creators build fictional universes and use AI without losing control of canon.

The app should feel like a writing workspace, not a generic chatbot. The core value is that the AI knows the user's saved lore, cites what it used, and flags possible inconsistencies.

## Target Users

- Fiction writers managing long-running worlds.
- Tabletop game masters building campaign settings.
- Game developers designing lore-heavy games.
- Students or hobbyists experimenting with AI-assisted storytelling.

## Primary Use Case

A writer is drafting a fantasy story. They have already defined a city, a royal family, a magic system, and several historical events. They want to write a new scene involving a character, but they are not sure whether the scene conflicts with prior lore.

WorldWeaver lets them:

1. Save the existing lore.
2. Ask questions like "What does Mira know about the Iron Court?"
3. Draft a new scene prompt.
4. Retrieve relevant canon.
5. Generate a scene that respects that canon.
6. Flag contradictions such as impossible timelines, changed names, or broken magic rules.

## MVP Features

### 1. World Management

Users can create and select fictional worlds.

Each world has:

- name
- genre
- short premise
- tone
- created date

### 2. Lore Entries

Users can create, edit, view, and delete lore entries.

Supported entry types for the MVP:

- character
- location
- faction
- event
- rule
- scene
- note

Each lore entry has:

- title
- type
- body text
- tags
- importance level
- source status: canon, draft, deprecated

### 3. Semantic Lore Search

Users can search by meaning.

Example:

- Query: "who controls trade in the capital?"
- Match: a faction entry about the Merchant Council, even if the exact word "trade" is not used.

### 4. RAG Chat

Users can ask questions about a selected world.

The answer should:

- retrieve relevant lore entries or chunks
- answer using only retrieved context where possible
- cite the source entries
- say when the saved lore is insufficient

### 5. Canon-Aware Scene Generation

Users can ask the app to generate:

- scene outlines
- dialogue snippets
- plot hooks
- location descriptions

The generation should use retrieved lore and cite the entries it relied on.

### 6. Contradiction Checker

Users can paste new lore or a scene draft.

The app checks for possible issues:

- timeline conflicts
- character knowledge conflicts
- location conflicts
- rule or magic system violations
- name or relationship inconsistencies

The output should be framed as "possible issues" rather than absolute truth, because LLM-based contradiction detection will not be perfect.

## Non-Goals For V1

- No multi-user collaboration.
- No publishing platform.
- No full novel editor.
- No image generation.
- No 3D map.
- No complex permissions.
- No automatic replacement for human editing.

## Success Criteria

The MVP is successful if a demo user can:

1. Create a world.
2. Add at least 10 lore entries.
3. Ask a question and get a cited answer.
4. Generate a scene that references saved lore.
5. Paste contradictory lore and receive a useful warning.

## Resume-Ready Outcomes

By the end of the MVP, the project should be able to demonstrate:

- a working full-stack app
- persistent structured data
- vector search over user-created content
- RAG with citations
- structured AI extraction
- contradiction checking workflow
- a polished sample world for demos

