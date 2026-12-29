import { useEffect, useState } from "react";
import { apiRequest } from "../api";

function badgeClass(status) {
  if (status === "Eligible") return "badge badge--green";
  if (status === "Not Eligible") return "badge badge--red";
  return "badge badge--amber";
}

function DiscoverView({ onSavedChange }) {
  const [scholarships, setScholarships] = useState([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadScholarships() {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (search.trim()) params.append("search", search.trim());
      if (statusFilter) params.append("eligibility_status", statusFilter);
      const query = params.toString() ? `?${params.toString()}` : "";
      setScholarships(await apiRequest(`/api/scholarships${query}`));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadScholarships();
  }, [statusFilter]);

  async function handleSaveScholarship(id) {
    try {
      await apiRequest("/api/applications", {
        method: "POST",
        body: JSON.stringify({ scholarship_id: id }),
      });
      await loadScholarships();
      onSavedChange();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="stack">
      <section className="card">
        <h2>Discover Scholarships</h2>
        <div className="filter-row">
          <input
            className="input"
            placeholder="Search by scholarship name or provider…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && loadScholarships()}
          />
          <select
            className="input select-narrow"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="">All Eligibility</option>
            <option value="Eligible">Eligible</option>
            <option value="Needs More Information">Needs More Info</option>
            <option value="Not Eligible">Not Eligible</option>
          </select>
          <button className="btn btn--primary" onClick={loadScholarships}>
            Search
          </button>
        </div>
        {error && <div className="alert alert--error">{error}</div>}
      </section>

      {loading ? (
        <p className="muted">Loading scholarships…</p>
      ) : scholarships.length === 0 ? (
        <section className="card">
          <p className="muted">No scholarships match your current search or filter.</p>
        </section>
      ) : (
        scholarships.map((s) => (
          <article key={s.id} className="card sch-card">
            <div className="sch-header">
              <div>
                <h3>{s.name}</h3>
                <p className="muted">{s.provider} · <strong>{s.amount_display}</strong></p>
              </div>
              <div className="badge-group">
                <span className={badgeClass(s.eligibility.status)}>{s.eligibility.status}</span>
                <span className={`badge badge--${s.eligibility.urgency === "urgent" ? "red" : "blue"}`}>
                  {s.eligibility.days_remaining >= 0
                    ? `${s.eligibility.days_remaining} days left`
                    : "Closed"}
                </span>
                {s.is_sample && <span className="badge badge--grey">Sample Data</span>}
              </div>
            </div>

            {s.description && <p className="sch-desc">{s.description}</p>}

            <div className="elig-box">
              {s.eligibility.passed_reasons.map((r, i) => (
                <p key={`p-${i}`} className="elig-pass">✓ {r}</p>
              ))}
              {s.eligibility.failed_reasons.map((r, i) => (
                <p key={`f-${i}`} className="elig-fail">✗ {r}</p>
              ))}
              {s.eligibility.missing_fields.map((m, i) => (
                <p key={`m-${i}`} className="elig-miss">? Missing in profile: {m}</p>
              ))}
            </div>

            <div className="sch-footer">
              <span className="muted small">
                Closes: <strong>{s.close_date}</strong> · Last verified: {s.last_verified_at}
              </span>
              <div className="btn-row">
                <a className="btn btn--secondary" href={s.official_url} target="_blank" rel="noreferrer">
                  Official Portal ↗
                </a>
                <button
                  className="btn btn--primary"
                  disabled={s.is_saved}
                  onClick={() => handleSaveScholarship(s.id)}
                >
                  {s.is_saved ? "Saved ✓" : "Save & Track"}
                </button>
              </div>
            </div>
          </article>
        ))
      )}
    </div>
  );
}

export default DiscoverView;