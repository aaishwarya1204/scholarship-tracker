import { useEffect, useState } from "react";
import { apiRequest } from "../api";

const STATUSES = ["Interested", "Not Started", "In Progress", "Submitted", "Approved", "Rejected"];

function ApplicationsView({ onChanged }) {
  const [apps, setApps] = useState([]);
  const [notesDraft, setNotesDraft] = useState({});
  const [loading, setLoading] = useState(true);

  async function loadApps() {
    setLoading(true);
    try {
      const data = await apiRequest("/api/applications");
      setApps(data);
      const drafts = {};
      data.forEach((a) => { drafts[a.id] = a.notes || ""; });
      setNotesDraft(drafts);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadApps();
  }, []);

  async function handleStatusChange(appId, status) {
    await apiRequest(`/api/applications/${appId}`, {
      method: "PUT",
      body: JSON.stringify({ status }),
    });
    await loadApps();
    onChanged();
  }

  async function handleSaveNotes(appId) {
    await apiRequest(`/api/applications/${appId}`, {
      method: "PUT",
      body: JSON.stringify({ notes: notesDraft[appId] || "" }),
    });
    await loadApps();
  }

  async function handleToggleDoc(appId, docId, isPrepared) {
    await apiRequest(`/api/applications/${appId}/documents/${docId}`, {
      method: "PATCH",
      body: JSON.stringify({ is_prepared: isPrepared }),
    });
    await loadApps();
  }

  async function handleDelete(appId) {
    await apiRequest(`/api/applications/${appId}`, { method: "DELETE" });
    await loadApps();
    onChanged();
  }

  if (loading) return <p className="muted">Loading your applications…</p>;
  if (apps.length === 0) {
    return (
      <section className="card">
        <h2>My Applications</h2>
        <p className="muted">You haven't saved any scholarships yet. Go to <strong>Discover</strong> and click <strong>Save & Track</strong>!</p>
      </section>
    );
  }

  return (
    <div className="stack">
      {apps.map((app) => {
        const preparedCount = app.documents.filter((d) => d.is_prepared).length;
        return (
          <article key={app.id} className="card sch-card">
            <div className="sch-header">
              <div>
                <h3>{app.scholarship_name}</h3>
                <p className="muted">
                  {app.provider} · <strong>{app.amount_display}</strong> · Closes {app.close_date} (
                  <strong>{app.days_remaining >= 0 ? `${app.days_remaining}d left` : "Closed"}</strong>)
                </p>
              </div>
              <select
                className="input select-narrow"
                value={app.status}
                onChange={(e) => handleStatusChange(app.id, e.target.value)}
              >
                {STATUSES.map((st) => (
                  <option key={st} value={st}>{st}</option>
                ))}
              </select>
            </div>

            <div className="checklist-box">
              <strong>Document Checklist ({preparedCount}/{app.documents.length} prepared):</strong>
              <div className="checklist-grid">
                {app.documents.map((doc) => (
                  <label key={doc.id} className="check-item">
                    <input
                      type="checkbox"
                      checked={doc.is_prepared}
                      onChange={(e) => handleToggleDoc(app.id, doc.id, e.target.checked)}
                    />
                    <span className={doc.is_prepared ? "doc-done" : ""}>{doc.document_name}</span>
                  </label>
                ))}
              </div>
            </div>

            <div className="notes-row">
              <textarea
                className="input"
                rows={2}
                placeholder="Add personal application notes or reminders…"
                value={notesDraft[app.id] || ""}
                onChange={(e) => setNotesDraft({ ...notesDraft, [app.id]: e.target.value })}
              />
              <div className="btn-row">
                <button className="btn btn--secondary" onClick={() => handleSaveNotes(app.id)}>
                  Save Notes
                </button>
                <a className="btn btn--secondary" href={app.official_url} target="_blank" rel="noreferrer">
                  Apply ↗
                </a>
                <button className="btn btn--danger" onClick={() => handleDelete(app.id)}>
                  Remove
                </button>
              </div>
            </div>
          </article>
        );
      })}
    </div>
  );
}

export default ApplicationsView;