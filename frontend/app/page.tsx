const buildPhases = [
  {
    title: "1. Lore Workspace",
    description: "Create worlds and save characters, locations, factions, rules, events, and scenes.",
  },
  {
    title: "2. Semantic Memory",
    description: "Chunk lore, create embeddings, and retrieve related canon with vector search.",
  },
  {
    title: "3. Canon-Aware AI",
    description: "Use RAG to answer questions, generate scenes, and flag possible contradictions.",
  },
];

const demoLore = [
  "Mira Valen is heir to the Moon Throne.",
  "The Iron Court controls the eastern citadel.",
  "Moonsteel cannot be forged under direct sunlight.",
];

export default function Home() {
  return (
    <main className="app-shell">
      <section className="hero">
        <p className="eyebrow">WorldWeaver</p>
        <h1>Build fictional worlds without losing track of canon.</h1>
        <p className="hero-copy">
          A guided AI project for learning RAG, embeddings, vector search,
          structured extraction, and contradiction checks through a creative
          writing workspace.
        </p>
      </section>

      <section className="workspace-grid" aria-label="WorldWeaver preview">
        <div className="panel">
          <div className="panel-header">
            <span>Current World</span>
            <strong>The Moonsteel Kingdoms</strong>
          </div>
          <div className="lore-list">
            {demoLore.map((item) => (
              <article className="lore-card" key={item}>
                {item}
              </article>
            ))}
          </div>
        </div>

        <div className="panel">
          <div className="panel-header">
            <span>Build Path</span>
            <strong>Learning-first milestones</strong>
          </div>
          <div className="phase-list">
            {buildPhases.map((phase) => (
              <article className="phase-card" key={phase.title}>
                <h2>{phase.title}</h2>
                <p>{phase.description}</p>
              </article>
            ))}
          </div>
        </div>
      </section>
    </main>
  );
}

