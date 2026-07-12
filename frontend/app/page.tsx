"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

type World = {
  id: number;
  name: string;
  genre: string;
  premise: string;
  tone: string;
  created_at: string;
  updated_at: string;
};

type LoreEntry = {
  id: number;
  world_id: number;
  title: string;
  type: LoreEntryType;
  body: string;
  tags: string[];
  importance: number;
  status: "canon" | "draft" | "deprecated";
  created_at: string;
  updated_at: string;
};

type LoreEntryType =
  | "character"
  | "location"
  | "faction"
  | "event"
  | "rule"
  | "scene"
  | "note";

const loreTypes: LoreEntryType[] = [
  "character",
  "location",
  "faction",
  "event",
  "rule",
  "scene",
  "note",
];

const emptyWorldForm = {
  name: "",
  genre: "",
  premise: "",
  tone: "",
};

const emptyLoreForm = {
  title: "",
  type: "character" as LoreEntryType,
  body: "",
  tags: "",
  importance: 3,
  status: "canon" as LoreEntry["status"],
};

export default function Home() {
  const [worlds, setWorlds] = useState<World[]>([]);
  const [selectedWorldId, setSelectedWorldId] = useState<number | null>(null);
  const [loreEntries, setLoreEntries] = useState<LoreEntry[]>([]);
  const [worldForm, setWorldForm] = useState(emptyWorldForm);
  const [loreForm, setLoreForm] = useState(emptyLoreForm);
  const [statusMessage, setStatusMessage] = useState("Ready");
  const [isLoading, setIsLoading] = useState(true);

  const selectedWorld = useMemo(
    () => worlds.find((world) => world.id === selectedWorldId) ?? null,
    [selectedWorldId, worlds],
  );

  async function fetchWorlds() {
    const response = await fetch(`${API_BASE_URL}/worlds`);
    if (!response.ok) {
      throw new Error("Unable to load worlds");
    }

    const nextWorlds = (await response.json()) as World[];
    setWorlds(nextWorlds);
    setSelectedWorldId((currentId) => currentId ?? nextWorlds[0]?.id ?? null);
    if (nextWorlds.length === 0) {
      setLoreEntries([]);
    }
  }

  async function fetchLoreEntries(worldId: number) {
    const response = await fetch(`${API_BASE_URL}/worlds/${worldId}/lore-entries`);
    if (!response.ok) {
      throw new Error("Unable to load lore entries");
    }

    setLoreEntries((await response.json()) as LoreEntry[]);
  }

  useEffect(() => {
    async function loadInitialData() {
      try {
        await fetchWorlds();
      } catch (error) {
        setStatusMessage(error instanceof Error ? error.message : "API unavailable");
      } finally {
        setIsLoading(false);
      }
    }

    loadInitialData();
  }, []);

  useEffect(() => {
    if (!selectedWorldId) {
      return;
    }

    fetchLoreEntries(selectedWorldId).catch((error) => {
      setStatusMessage(
        error instanceof Error ? error.message : "Unable to load lore entries",
      );
    });
  }, [selectedWorldId]);

  async function handleCreateWorld(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatusMessage("Creating world...");

    const response = await fetch(`${API_BASE_URL}/worlds`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(worldForm),
    });

    if (!response.ok) {
      setStatusMessage("World could not be created");
      return;
    }

    const createdWorld = (await response.json()) as World;
    setWorlds((currentWorlds) => [createdWorld, ...currentWorlds]);
    setSelectedWorldId(createdWorld.id);
    setWorldForm(emptyWorldForm);
    setStatusMessage("World created");
  }

  async function handleCreateLoreEntry(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedWorldId) {
      setStatusMessage("Select a world first");
      return;
    }

    setStatusMessage("Saving lore...");

    const response = await fetch(
      `${API_BASE_URL}/worlds/${selectedWorldId}/lore-entries`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...loreForm,
          tags: loreForm.tags
            .split(",")
            .map((tag) => tag.trim())
            .filter(Boolean),
          importance: Number(loreForm.importance),
        }),
      },
    );

    if (!response.ok) {
      setStatusMessage("Lore entry could not be saved");
      return;
    }

    const createdLoreEntry = (await response.json()) as LoreEntry;
    setLoreEntries((currentEntries) => [createdLoreEntry, ...currentEntries]);
    setLoreForm(emptyLoreForm);
    setStatusMessage("Lore saved");
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">WorldWeaver</p>
          <h1>Canon Workspace</h1>
        </div>
        <div className="status-pill">{isLoading ? "Loading" : statusMessage}</div>
      </header>

      <section className="workspace-grid" aria-label="WorldWeaver workspace">
        <aside className="sidebar" aria-label="Worlds">
          <div className="section-header">
            <span>Worlds</span>
            <strong>{worlds.length}</strong>
          </div>

          <div className="world-list">
            {worlds.map((world) => (
              <button
                className={
                  world.id === selectedWorldId ? "world-item active" : "world-item"
                }
                key={world.id}
                onClick={() => {
                  setSelectedWorldId(world.id);
                  setLoreEntries([]);
                }}
                type="button"
              >
                <span>{world.name}</span>
                <small>{world.genre || "Unclassified"}</small>
              </button>
            ))}
            {worlds.length === 0 ? (
              <p className="empty-state">No worlds saved yet.</p>
            ) : null}
          </div>

          <form className="stacked-form" onSubmit={handleCreateWorld}>
            <label>
              Name
              <input
                onChange={(event) =>
                  setWorldForm({ ...worldForm, name: event.target.value })
                }
                required
                value={worldForm.name}
              />
            </label>
            <label>
              Genre
              <input
                onChange={(event) =>
                  setWorldForm({ ...worldForm, genre: event.target.value })
                }
                value={worldForm.genre}
              />
            </label>
            <label>
              Premise
              <textarea
                onChange={(event) =>
                  setWorldForm({ ...worldForm, premise: event.target.value })
                }
                rows={4}
                value={worldForm.premise}
              />
            </label>
            <label>
              Tone
              <input
                onChange={(event) =>
                  setWorldForm({ ...worldForm, tone: event.target.value })
                }
                value={worldForm.tone}
              />
            </label>
            <button className="primary-button" type="submit">
              Create World
            </button>
          </form>
        </aside>

        <section className="main-panel" aria-label="Lore entries">
          <div className="world-summary">
            <div>
              <p className="eyebrow">Selected Canon</p>
              <h2>{selectedWorld?.name ?? "No world selected"}</h2>
              <p>{selectedWorld?.premise || "Create or select a world."}</p>
            </div>
            <dl>
              <div>
                <dt>Genre</dt>
                <dd>{selectedWorld?.genre || "-"}</dd>
              </div>
              <div>
                <dt>Tone</dt>
                <dd>{selectedWorld?.tone || "-"}</dd>
              </div>
              <div>
                <dt>Lore</dt>
                <dd>{loreEntries.length}</dd>
              </div>
            </dl>
          </div>

          <div className="content-grid">
            <form className="lore-form" onSubmit={handleCreateLoreEntry}>
              <div className="section-header">
                <span>New Lore</span>
                <strong>{selectedWorld ? selectedWorld.name : "No world"}</strong>
              </div>

              <label>
                Title
                <input
                  disabled={!selectedWorld}
                  onChange={(event) =>
                    setLoreForm({ ...loreForm, title: event.target.value })
                  }
                  required
                  value={loreForm.title}
                />
              </label>

              <div className="form-row">
                <label>
                  Type
                  <select
                    disabled={!selectedWorld}
                    onChange={(event) =>
                      setLoreForm({
                        ...loreForm,
                        type: event.target.value as LoreEntryType,
                      })
                    }
                    value={loreForm.type}
                  >
                    {loreTypes.map((type) => (
                      <option key={type} value={type}>
                        {type}
                      </option>
                    ))}
                  </select>
                </label>

                <label>
                  Importance
                  <input
                    disabled={!selectedWorld}
                    max={5}
                    min={1}
                    onChange={(event) =>
                      setLoreForm({
                        ...loreForm,
                        importance: Number(event.target.value),
                      })
                    }
                    type="number"
                    value={loreForm.importance}
                  />
                </label>
              </div>

              <label>
                Body
                <textarea
                  disabled={!selectedWorld}
                  onChange={(event) =>
                    setLoreForm({ ...loreForm, body: event.target.value })
                  }
                  required
                  rows={7}
                  value={loreForm.body}
                />
              </label>

              <label>
                Tags
                <input
                  disabled={!selectedWorld}
                  onChange={(event) =>
                    setLoreForm({ ...loreForm, tags: event.target.value })
                  }
                  placeholder="royalty, moon-throne"
                  value={loreForm.tags}
                />
              </label>

              <button
                className="primary-button"
                disabled={!selectedWorld}
                type="submit"
              >
                Save Lore
              </button>
            </form>

            <div className="lore-column">
              <div className="section-header">
                <span>Lore Entries</span>
                <strong>{loreEntries.length}</strong>
              </div>
              <div className="lore-list">
                {loreEntries.map((entry) => (
                  <article className="lore-card" key={entry.id}>
                    <div className="lore-card-header">
                      <div>
                        <span>{entry.type}</span>
                        <h3>{entry.title}</h3>
                      </div>
                      <strong>{entry.status}</strong>
                    </div>
                    <p>{entry.body}</p>
                    <div className="tag-row">
                      {entry.tags.map((tag) => (
                        <small key={tag}>{tag}</small>
                      ))}
                    </div>
                  </article>
                ))}
                {selectedWorld && loreEntries.length === 0 ? (
                  <p className="empty-state">No lore entries saved for this world.</p>
                ) : null}
              </div>
            </div>
          </div>
        </section>
      </section>
    </main>
  );
}
