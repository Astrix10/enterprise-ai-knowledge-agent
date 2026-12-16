/** Main workspace shell for asking questions against an enterprise knowledge base. */
import { useState, type FormEvent } from "react";

/** Describes a server-provided source citation. */
interface SourceReference {
  /** Name of the source document. */
  filename: string;
  /** One-based source page number. */
  pageNumber: number;
}

/** Render the initial user experience; API submission is intentionally not simulated. */
export default function App() {
  const [question, setQuestion] = useState("");

  /** Reserve the form interaction until the authenticated query API is implemented. */
  function handleSubmit(event: FormEvent<HTMLFormElement>): void {
    event.preventDefault();
  }

  const illustrativeSources: SourceReference[] = [
    { filename: "Information security policy", pageNumber: 12 },
    { filename: "Employee handbook", pageNumber: 4 },
  ];

  return (
    <main className="layout">
      <aside className="sidebar">
        <div className="brand">K</div>
        <p className="overline">KNOWLEDGE WORKSPACE</p>
        <h1>Knowledge<br />Agent</h1>
        <div className="nav-group">
          <span className="muted">WORKSPACE</span>
          <button className="nav-active" type="button">⌕ &nbsp; Ask a question</button>
          <button className="nav-disabled" type="button" disabled>▤ &nbsp; Documents · planned</button>
        </div>
        <div className="sidebar-status"><span /> Prototype foundation</div>
      </aside>

      <section className="main-panel">
        <header className="topbar">
          <span>Enterprise knowledge</span>
          <span className="badge">LOCAL DEVELOPMENT</span>
        </header>

        <div className="page-content">
          <p className="overline accent">RETRIEVAL-AUGMENTED GENERATION</p>
          <h2>Ask your knowledge base.</h2>
          <p className="intro">
            Find answers across trusted documents, with the context and source references
            needed to verify them.
          </p>

          <form className="question-box" onSubmit={handleSubmit}>
            <label className="visually-hidden" htmlFor="question">Your question</label>
            <textarea
              id="question"
              rows={3}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="For example, what is the process for requesting system access?"
            />
            <div className="form-bottom">
              <span>Answers should be grounded in documents you are authorized to access.</span>
              <button type="submit" disabled={!question.trim()}>Ask agent ↗</button>
            </div>
          </form>

          <section className="notice" aria-label="Build status">
            <div><span className="muted">CURRENT BUILD</span><strong>Interface foundation</strong>
              <p>Document upload and answer generation are not connected yet.</p></div>
            <span className="pending">API integration pending</span>
          </section>

          <section className="sources">
            <div className="sources-heading"><div><p className="overline">DESIGNED FOR TRACEABILITY</p>
              <h3>Source references</h3></div><span className="muted">ILLUSTRATIVE DATA</span></div>
            <div className="source-grid">
              {illustrativeSources.map((source) => (
                <article className="source-card" key={source.filename}>
                  <span className="file-type">PDF</span>
                  <div><strong>{source.filename}</strong><small>Page {source.pageNumber} · Sample</small></div>
                  <span className="source-arrow">↗</span>
                </article>
              ))}
            </div>
          </section>
        </div>
        <footer>Enterprise AI Knowledge Agent · Security-first RAG prototype</footer>
      </section>
    </main>
  );
}
