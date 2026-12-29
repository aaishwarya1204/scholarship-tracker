import { useState } from "react";
import { apiRequest } from "../api";

function ProfileView({ user, onProfileUpdated }) {
  const [form, setForm] = useState({
    full_name: user.full_name || "",
    phone: user.phone || "",
    college: user.college || "",
    degree: user.degree || "",
    year_of_study: user.year_of_study ?? "",
    cgpa: user.cgpa ?? "",
    family_income: user.family_income ?? "",
    category: user.category || "",
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function handleSave(e) {
    e.preventDefault();
    setSaving(true);
    setMessage("");
    setError("");

    try {
      const payload = {
        full_name: form.full_name || null,
        phone: form.phone || null,
        college: form.college || null,
        degree: form.degree || null,
        year_of_study: form.year_of_study === "" ? null : Number(form.year_of_study),
        cgpa: form.cgpa === "" ? null : Number(form.cgpa),
        family_income: form.family_income === "" ? null : Number(form.family_income),
        category: form.category || null,
      };
      const updated = await apiRequest("/api/profile", {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      onProfileUpdated(updated);
      setMessage("Profile saved! Eligibility results have been updated.");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="card">
      <h2>Student Profile</h2>
      <p className="muted">
        Fill in only the details relevant to scholarships you want to check. Missing fields are never treated as ineligible.
      </p>

      <form className="grid-form" onSubmit={handleSave}>
        <label>
          Full Name
          <input className="input" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
        </label>
        <label>
          Phone
          <input className="input" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
        </label>
        <label>
          College / University
          <input className="input" placeholder="e.g., BMSCE" value={form.college} onChange={(e) => setForm({ ...form, college: e.target.value })} />
        </label>
        <label>
          Degree
          <input className="input" placeholder="e.g., B.Tech CSE" value={form.degree} onChange={(e) => setForm({ ...form, degree: e.target.value })} />
        </label>
        <label>
          Current Year of Study (1–6)
          <input className="input" type="number" min="1" max="6" value={form.year_of_study} onChange={(e) => setForm({ ...form, year_of_study: e.target.value })} />
        </label>
        <label>
          CGPA (0–10)
          <input className="input" type="number" step="0.01" min="0" max="10" value={form.cgpa} onChange={(e) => setForm({ ...form, cgpa: e.target.value })} />
        </label>
        <label>
          Annual Family Income (₹)
          <input className="input" type="number" min="0" placeholder="e.g., 500000" value={form.family_income} onChange={(e) => setForm({ ...form, family_income: e.target.value })} />
        </label>
        <label>
          Category (optional)
          <select className="input" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
            <option value="">Prefer not to specify</option>
            <option value="General">General</option>
            <option value="OBC">OBC</option>
            <option value="SC">SC</option>
            <option value="ST">ST</option>
            <option value="EWS">EWS</option>
          </select>
        </label>

        <div className="full-row">
          {message && <div className="alert alert--success">{message}</div>}
          {error && <div className="alert alert--error">{error}</div>}
          <button className="btn btn--primary" type="submit" disabled={saving}>
            {saving ? "Saving…" : "Save Profile"}
          </button>
        </div>
      </form>
    </section>
  );
}

export default ProfileView;