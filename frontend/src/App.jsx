import { useEffect, useState } from "react";
import "./App.css";
import { apiRequest } from "./api";
import AuthForm from "./components/AuthForm";
import ProfileView from "./components/ProfileView";
import DiscoverView from "./components/DiscoverView";
import ApplicationsView from "./components/ApplicationsView";

function App() {
  const [user, setUser] = useState(null);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [tab, setTab] = useState("dashboard");
  const [dashboard, setDashboard] = useState(null);

  async function loadDashboard() {
    try {
      setDashboard(await apiRequest("/api/dashboard"));
    } catch {
      // Ignore if logged out
    }
  }

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      setCheckingAuth(false);
      return;
    }
    apiRequest("/api/profile")
      .then((profile) => {
        setUser(profile);
        loadDashboard();
      })
      .catch(() => localStorage.removeItem("token"))
      .finally(() => setCheckingAuth(false));
  }, []);

  function handleLogout() {
    localStorage.removeItem("token");
    setUser(null);
    setDashboard(null);
  }

  if (checkingAuth) return <p className="loading-screen">Loading…</p>;
  if (!user) {
    return (
      <AuthForm
        onAuthSuccess={(u) => {
          setUser(u);
          loadDashboard();
        }}
      />
    );
  }

  return (
    <div className="shell">
      <nav className="navbar">
        <div className="nav-brand">🎓 Scholarship Tracker</div>
        <div className="nav-tabs">
          <button className={tab === "dashboard" ? "tab active" : "tab"} onClick={() => { setTab("dashboard"); loadDashboard(); }}>
            Dashboard
          </button>
          <button className={tab === "discover" ? "tab active" : "tab"} onClick={() => setTab("discover")}>
            Discover
          </button>
          <button className={tab === "applications" ? "tab active" : "tab"} onClick={() => setTab("applications")}>
            My Applications
          </button>
          <button className={tab === "profile" ? "tab active" : "tab"} onClick={() => setTab("profile")}>
            Profile
          </button>
        </div>
        <button className="btn btn--secondary" onClick={handleLogout}>Sign Out</button>
      </nav>

      <main className="main-wrap">
        {tab === "dashboard" && dashboard && (
          <div className="stack">
            <div className="stats-grid">
              <div className="card stat-card">
                <span className="stat-num">{dashboard.eligible_count}</span>
                <span className="muted">Matching Scholarships</span>
              </div>
              <div className="card stat-card">
                <span className="stat-num">{dashboard.saved_count}</span>
                <span className="muted">Saved Scholarships</span>
              </div>
              <div className="card stat-card">
                <span className="stat-num">{dashboard.in_progress_count}</span>
                <span className="muted">In Progress</span>
              </div>
              <div className="card stat-card">
                <span className="stat-num">{dashboard.upcoming_deadlines.length}</span>
                <span className="muted">Deadlines (Next 14 Days)</span>
              </div>
            </div>

            <section className="card">
              <h2>⏰ Upcoming Deadlines (Next 14 Days)</h2>
              {dashboard.upcoming_deadlines.length === 0 ? (
                <p className="muted">No urgent deadlines in the next 14 days.</p>
              ) : (
                <div className="stack">
                  {dashboard.upcoming_deadlines.map((s) => (
                    <div key={s.id} className="deadline-row">
                      <div>
                        <strong>{s.name}</strong>
                        <p className="muted small">{s.provider} · {s.amount_display}</p>
                      </div>
                      <span className="badge badge--red">{s.eligibility.days_remaining} days left ({s.close_date})</span>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </div>
        )}

        {tab === "discover" && <DiscoverView onSavedChange={loadDashboard} />}
        {tab === "applications" && <ApplicationsView onChanged={loadDashboard} />}
        {tab === "profile" && (
          <ProfileView
            user={user}
            onProfileUpdated={(updated) => {
              setUser(updated);
              loadDashboard();
            }}
          />
        )}
      </main>
    </div>
  );
}

export default App;