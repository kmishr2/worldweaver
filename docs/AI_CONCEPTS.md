# AI Concepts Used In WorldWeaver

This document explains the AI terms we will use while building WorldWeaver. The goal is to keep the project understandable while we add more advanced features.

## LLM

An LLM is a large language model. It predicts and generates text.

In WorldWeaver, the LLM will help with tasks like:

- answering questions about saved lore
- extracting characters and locations from prose
- generating scene ideas
- checking whether new writing might contradict existing canon

The LLM does not automatically know the user's fictional world. We have to give it the right context.

## Token

A token is a small piece of text processed by an AI model. It can be a word, part of a word, punctuation, or spacing.

Example:

```text
The Iron Court rules from the eastern citadel.
```

This sentence may become several tokens internally. The exact split depends on the model.

Tokens matter because LLMs have context limits. We cannot always send an entire fictional universe to the model at once. We need retrieval.

## Context Window

The context window is how much text a model can consider in a single request.

If a world contains hundreds of lore entries, we should not send all of them every time. Instead, we retrieve the most relevant lore and send only that.

## Chunking

Chunking means splitting long text into smaller pieces.

Instead of embedding or retrieving a whole 5,000-word lore entry, we split it into chunks like:

- paragraph 1-3
- paragraph 4-6
- paragraph 7-9

This makes retrieval more precise.

In WorldWeaver, chunking lets the app find the exact part of a lore entry that mentions a character, rule, location, or event.

## Embedding

An embedding is a list of numbers that represents the meaning of text.

For example:

```text
"Mira is heir to the Moon Throne."
```

An embedding model converts that sentence into a vector:

```text
[0.12, -0.08, 0.44, ...]
```

The numbers are not meant to be read by humans. They are useful because similar meanings produce vectors that are close together.

## Vector

A vector is just an ordered list of numbers.

In this project, vectors represent the meaning of lore chunks, user questions, and possibly extracted entities.

## Vector Database

A vector database stores vectors and can quickly find similar vectors.

Example:

User asks:

```text
Who controls the capital's trade routes?
```

The app embeds that question, searches the vector database, and may retrieve a lore chunk about the Merchant Council even if the chunk does not use the exact words "capital's trade routes."

This is different from keyword search. Keyword search matches words. Vector search matches meaning.

In the current WorldWeaver version, SQLite is acting as a temporary local vector store. We store vectors as JSON text in the `lore_chunks` table. This is fine for learning and small demos. A dedicated vector database like Qdrant or Chroma becomes useful when the library grows or when we want more production-like search features.

## Semantic Search

Semantic search means searching by meaning instead of exact text.

In WorldWeaver, semantic search helps retrieve relevant lore even when the user phrases a question differently from the saved entry.

The current local embedding is a stepping stone. It mostly understands word overlap, not deep meaning. The important part is that the code now has the same shape as a real semantic search system.

## RAG

RAG means retrieval-augmented generation.

It has two main steps:

1. Retrieve relevant information.
2. Give that information to the LLM before asking it to answer.

In WorldWeaver:

1. User asks: "What does Mira know about the Iron Court?"
2. App retrieves relevant lore chunks about Mira and the Iron Court.
3. LLM answers using those chunks.
4. App shows citations pointing back to the source lore.

RAG is important because it grounds the LLM in the user's saved world instead of relying only on the model's general knowledge.

WorldWeaver now has a basic RAG endpoint. The `/ask` endpoint retrieves relevant chunks and returns citations. If an LLM provider is configured, the model uses those chunks to produce the answer. If the provider is unavailable, the app uses a local fallback formatter.

## Ollama

Ollama is a local model runner. It lets your computer host an LLM behind a local HTTP API, usually at:

```text
http://127.0.0.1:11434
```

In WorldWeaver, Ollama can be used for answer generation and embeddings. It is
not the source of truth for saved lore. SQLite still stores the world and lore
text.

The answer-generation flow is:

1. WorldWeaver searches saved lore.
2. WorldWeaver builds a prompt from the question and retrieved citations.
3. Ollama generates an answer using that prompt.
4. WorldWeaver returns the answer with citations.

The embedding flow is:

1. WorldWeaver sends lore text or a user question to Ollama's embedding endpoint.
2. Ollama returns a vector.
3. WorldWeaver stores lore chunk vectors in SQLite.
4. WorldWeaver compares the question vector against saved lore chunk vectors.

This is useful for learning because you can practice real LLM integration without paying API costs. The tradeoff is that local models are usually slower and less capable than strong hosted models, depending on your machine.

## Fallback

A fallback is the backup path used when the preferred path is unavailable.

In WorldWeaver, Ollama or OpenAI can generate answers when configured. The local formatter is the fallback. This keeps development cheap and reliable while still allowing real LLM behavior when a provider is available.

## Citation

A citation links an AI answer back to the source lore used to produce it.

Example:

```text
Mira knows the Iron Court betrayed her family during the Red Accord.

Sources:
- Character: Mira Valen
- Event: The Red Accord
```

Citations make the app more trustworthy and easier to debug.

## Structured Extraction

Structured extraction means asking the LLM to convert free-form text into predictable data.

Example input:

```text
Mira Valen, heir to the Moon Throne, fled the city of Orinth after the Iron Court staged a coup.
```

Example extracted output:

```json
{
  "characters": ["Mira Valen"],
  "locations": ["Orinth"],
  "factions": ["Iron Court"],
  "events": ["coup"]
}
```

WorldWeaver will use this to build entity lists and relationships from lore entries.

## Agent

An agent is an AI workflow that can take multiple steps and use tools.

For WorldWeaver, a later agent might:

1. Read a new lore entry.
2. Extract characters, locations, and events.
3. Search existing canon.
4. Check for contradictions.
5. Suggest updates to the world database.

We will not start with agents. We will first build simpler, easier-to-debug pieces.

## Why We Build Non-AI Features First

AI features depend on reliable app data. Before RAG can work, we need:

- worlds
- lore entries
- saved text
- stable IDs
- APIs to read and write data

That is why the first coding milestone is normal CRUD before embeddings or LLM calls.

## CRUD

CRUD means:

- create
- read
- update
- delete

WorldWeaver starts with create/read behavior for worlds and lore entries.

This is not an AI concept, but it is essential for AI apps. RAG can only retrieve useful information if the underlying app stores clean, consistent source data.

## Source Of Truth

A source of truth is the main place where trusted data lives.

In WorldWeaver, SQLite is the source of truth for worlds and lore entries. The future vector database will not replace SQLite. It will store searchable representations of the lore, while SQLite keeps the actual canonical text.

## Reindexing

Reindexing means rebuilding searchable chunks and vectors from saved source data.

If the chunking strategy or embedding model changes, existing lore needs to be reindexed so search uses the new representation. WorldWeaver has a `/reindex` endpoint for this reason.

This matters more now that WorldWeaver supports multiple embedding providers. A
local hash vector and an Ollama vector are not meaningfully comparable. When you
switch `EMBEDDING_PROVIDER` or `OLLAMA_EMBEDDING_MODEL`, reindex the world so
the saved chunks and future questions use the same vector space.
