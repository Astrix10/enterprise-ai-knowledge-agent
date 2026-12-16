/** Authenticated enterprise knowledge workspace. */
import { useEffect, useState, type FormEvent } from "react";

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1").replace(/\/$/, "");

interface UserProfile { id: string; tenant_id: string; email: string; full_name: string; role: string; }
interface AuthResponse { access_token: string; expires_in: number; user: UserProfile; }
interface DocumentRecord { id: string; filename: string; status: string; created_at: string; }
interface AnswerSource { document_id: string; filename: string; page_number: number; chunk_index: number; }
interface AskResponse { answer: string; sources: AnswerSource[]; }\ninterface WorkspaceMember { id: string; email: string; full_name: string; role: string; }\ninterface AuditEvent { id: string; action: string; resource_type: string; created_at: string; }

async function apiRequest<T>(path: string, token: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !(init.body instanceof FormData)) headers.set("Content-Type", "application/json");
  const response = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!response.ok) {
    const payload = await response.json().catch(() => null) as { detail?: string } | null;
    throw new Error(payload?.detail ?? `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

/** Render login/registration, document management and source-cited knowledge answers. */
export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("knowledge_agent_token") ?? "");
  const [user, setUser] = useState<UserProfile | null>(null);
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [workspaceName, setWorkspaceName] = useState("");
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<AskResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");\n  const [members, setMembers] = useState<WorkspaceMember[]>([]);\n  const [auditEvents, setAuditEvents] = useState<AuditEvent[]>([]);\n  const [memberName, setMemberName] = useState("");\n  const [memberEmail, setMemberEmail] = useState("");\n  const [memberPassword, setMemberPassword] = useState("");

  function clearSession(): void {
    localStorage.removeItem("knowledge_agent_token");
    setToken(""); setUser(null); setDocuments([]); setAnswer(null);
  }

  useEffect(() => {
    if (!token) return;
    let active = true;
    Promise.all([
      apiRequest<UserProfile>("/auth/me", token),
      apiRequest<DocumentRecord[]>("/documents", token),
    ]).then(([profile, files]) => {
      if (active) { setUser(profile); setDocuments(files); }
    }).catch((reason: unknown) => {
      if (active) {
        setError(reason instanceof Error ? reason.message : "Session could not be restored.");
        clearSession();
      }
    });
    return () => { active = false; };
  }, [token]);

  useEffect(() => {\n    if (!token || user?.role !== "admin") return;\n    let active = true;\n    Promise.all([\n      apiRequest<WorkspaceMember[]>("/auth/users", token),\n      apiRequest<AuditEvent[]>("/audit/events?limit=20", token),\n    ]).then(([workspaceMembers, events]) => {\n      if (active) { setMembers(workspaceMembers); setAuditEvents(events); }\n    }).catch((reason: unknown) => {\n      if (active) setError(reason instanceof Error ? reason.message : "Could not load workspace administration.");\n    });\n    return () => { active = false; };\n  }, [token, user?.role]);\n\n  async function createMember(event: FormEvent<HTMLFormElement>): Promise<void> {\n    event.preventDefault();\n    if (!token) return;\n    setBusy(true); setError(""); setNotice("");\n    try {\n      await apiRequest<WorkspaceMember>("/auth/users", token, {\n        method: "POST", body: JSON.stringify({ full_name: memberName, email: memberEmail, password: memberPassword }),\n      });\n      setMembers(await apiRequest<WorkspaceMember[]>("/auth/users", token));\n      setMemberName(""); setMemberEmail(""); setMemberPassword("");\n      setNotice("Workspace member created.");\n    } catch (reason) {\n      setError(reason instanceof Error ? reason.message : "Could not create workspace member.");\n    } finally { setBusy(false); }\n  }\n\n  async function handleAuth(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault(); setBusy(true); setError("");
    try {
      const path = mode === "register" ? "/auth/register" : "/auth/login";
      const payload = mode === "register"
        ? { email, password, full_name: fullName, workspace_name: workspaceName }
        : { email, password };
      const result = await apiRequest<AuthResponse>(path, "", { method: "POST", body: JSON.stringify(payload) });
      localStorage.setItem("knowledge_agent_token", result.access_token);
      setToken(result.access_token); setUser(result.user); setPassword("");
      setNotice(mode === "register" ? "Your workspace is ready." : "Signed in successfully.");
      setDocuments(await apiRequest<DocumentRecord[]>("/documents", result.access_token));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Authentication failed.");
    } finally { setBusy(false); }
  }

  async function uploadDocument(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    const form = event.currentTarget;
    const input = form.elements.namedItem("document") as HTMLInputElement | null;
    const file = input?.files?.[0];
    if (!file || !token) return;
    setBusy(true); setError(""); setNotice("");
    try {
      const body = new FormData(); body.append("file", file);
      await apiRequest<DocumentRecord>("/documents/upload", token, { method: "POST", body });
      setDocuments(await apiRequest<DocumentRecord[]>("/documents", token));
      form.reset(); setNotice(`Uploaded ${file.name} successfully.`);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Upload failed.");
    } finally { setBusy(false); }
  }

  async function askQuestion(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (!token || !question.trim()) return;
    setBusy(true); setError(""); setNotice(""); setAnswer(null);
    try {
      setAnswer(await apiRequest<AskResponse>("/knowledge/ask", token, {
        method: "POST", body: JSON.stringify({ question, top_k: 5 }),
      }));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not generate an answer.");
    } finally { setBusy(false); }
  }

  async function deleteDocument(documentId: string): Promise<void> {
    if (!token || !window.confirm("Delete this document and its indexed passages?")) return;
    setBusy(true); setError("");
    try {
      await apiRequest<void>(`/documents/${documentId}`, token, { method: "DELETE" });
      setDocuments(await apiRequest<DocumentRecord[]>("/documents", token));
      setNotice("Document deleted.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Delete failed.");
    } finally { setBusy(false); }
  }

  if (!token || !user) {
    return <main className="auth-shell"><section className="auth-card">
      <div className="brand">K</div><p className="overline">PRIVATE KNOWLEDGE WORKSPACE</p>
      <h1>{mode === "login" ? "Welcome back." : "Create your workspace."}</h1>
      <p className="intro">Secure document intelligence with answers grounded in your own sources.</p>
      <form onSubmit={handleAuth} className="auth-form">
        {mode === "register" && <>
          <label>Full name<input required minLength={2} value={fullName} onChange={(event) => setFullName(event.target.value)} /></label>
          <label>Workspace name<input required minLength={2} value={workspaceName} onChange={(event) => setWorkspaceName(event.target.value)} /></label>
        </>}
        <label>Email address<input type="email" required autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} /></label>
        <label>Password<input type="password" required minLength={mode === "register" ? 12 : 1} autoComplete={mode === "register" ? "new-password" : "current-password"} value={password} onChange={(event) => setPassword(event.target.value)} /></label>
        <button className="primary-button" type="submit" disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Sign in ↗" : "Create workspace ↗"}</button>
      </form>
      <button className="text-button" type="button" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
        {mode === "login" ? "New here? Create a workspace" : "Already registered? Sign in"}
      </button>
      {error && <p className="feedback error" role="alert">{error}</p>}
      <p className="fine-print">Passwords are securely hashed. Use a unique password for this prototype.</p>
    </section></main>;
  }

  return <main className="layout">
    <aside className="sidebar">
      <div className="brand">K</div><p className="overline">KNOWLEDGE WORKSPACE</p><h1>Knowledge<br />Agent</h1>
      <div className="nav-group"><span className="muted">WORKSPACE</span>
        <a className="nav-active" href="#ask">⌕ &nbsp; Ask a question</a><a className="nav-link" href="#documents">▤ &nbsp; Documents</a>
      </div>
      <div className="sidebar-status"><span /> Tenant-isolated workspace</div>
    </aside>
    <section className="main-panel">
      <header className="topbar"><span>{user.email}</span><div className="user-actions">
        <span className="badge">{user.role.toUpperCase()}</span><button className="logout-button" type="button" onClick={clearSession}>Sign out</button>
      </div></header>
      <div className="page-content">
        <p className="overline accent">RETRIEVAL-AUGMENTED GENERATION</p><h2>Ask your knowledge base.</h2>
        <p className="intro">Find answers across documents in workspace <strong>{user.tenant_id.slice(0, 8)}</strong>, with source references you can verify.</p>
        {error && <p className="feedback error" role="alert">{error}</p>}
        {notice && <p className="feedback success" role="status">{notice}</p>}
        <section id="ask"><form className="question-box" onSubmit={askQuestion}>
          <label className="visually-hidden" htmlFor="question">Your question</label>
          <textarea id="question" rows={3} value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="For example, what is the process for requesting system access?" />
          <div className="form-bottom"><span>Answers use only your workspace's retrieved evidence.</span>
            <button type="submit" disabled={busy || !question.trim()}>{busy ? "Working…" : "Ask agent ↗"}</button>
          </div>
        </form></section>
        {answer && <section className="answer-panel" aria-live="polite">
          <p className="overline accent">GROUNDED RESPONSE</p><p className="answer-text">{answer.answer}</p>
          <div className="answer-sources"><strong>Sources used</strong>
            {answer.sources.length ? answer.sources.map((source) => <div className="citation" key={`${source.document_id}-${source.chunk_index}`}>
              <span className="file-type">DOC</span><span>{source.filename}<small>Page {source.page_number} · Chunk {source.chunk_index + 1}</small></span>
            </div>) : <small>No matching source passages were found.</small>}
          </div>
        </section>}
        <section className="notice"><div><span className="muted">WORKSPACE</span><strong>{user.full_name} · {user.role}</strong>
          <p>Documents and retrieval are scoped to your tenant.</p></div><span className="pending">{documents.length} indexed documents</span>
        </section>
        {user.role === "admin" && <section className="sources">\n          <div className="sources-heading"><div><p className="overline">WORKSPACE ADMINISTRATION</p><h3>Team members</h3></div><span className="muted">ADMIN ONLY</span></div>\n          <form className="upload-form" onSubmit={createMember}>\n            <label className="file-picker">Full name<input required minLength={2} value={memberName} onChange={(event) => setMemberName(event.target.value)} /></label>\n            <label className="file-picker">Email<input type="email" required value={memberEmail} onChange={(event) => setMemberEmail(event.target.value)} /></label>\n            <label className="file-picker">Temporary password<input type="password" required minLength={12} value={memberPassword} onChange={(event) => setMemberPassword(event.target.value)} /></label>\n            <button className="secondary-button" type="submit" disabled={busy}>Add member ↗</button>\n          </form>\n          <div className="document-list">{members.map((member) => <article className="source-card" key={member.id}><span className="file-type">USER</span><div><strong>{member.full_name}</strong><small>{member.email} · {member.role}</small></div></article>)}</div>\n          <div className="sources-heading" style={{ marginTop: 28 }}><div><p className="overline">SECURITY ACTIVITY</p><h3>Recent audit events</h3></div></div>\n          <div className="document-list">{auditEvents.map((event) => <article className="source-card" key={event.id}><span className="file-type">LOG</span><div><strong>{event.action}</strong><small>{event.resource_type} · {new Date(event.created_at).toLocaleString()}</small></div></article>)}</div>\n        </section>}\n        <section id="documents" className="sources">
          <div className="sources-heading"><div><p className="overline">KNOWLEDGE LIBRARY</p><h3>Your documents</h3></div><span className="muted">PDF · DOCX</span></div>
          <form className="upload-form" onSubmit={uploadDocument}>
            <label className="file-picker">Choose a PDF or DOCX<input name="document" type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" required /></label>
            <button className="secondary-button" type="submit" disabled={busy}>Upload document ↗</button>
          </form>
          <div className="document-list">{documents.length ? documents.map((document) => <article className="source-card" key={document.id}>
            <span className="file-type">{document.filename.toLowerCase().endsWith(".docx") ? "DOC" : "PDF"}</span>
            <div><strong>{document.filename}</strong><small>{document.status} · {new Date(document.created_at).toLocaleDateString()}</small></div>
            <button className="delete-button" type="button" disabled={busy} onClick={() => void deleteDocument(document.id)} aria-label={`Delete ${document.filename}`}>×</button>
          </article>) : <p className="empty-state">No documents yet. Upload a PDF or DOCX to begin.</p>}</div>
        </section>
      </div>
      <footer>Enterprise AI Knowledge Agent · Tenant-aware RAG prototype</footer>
    </section>
  </main>;
}
