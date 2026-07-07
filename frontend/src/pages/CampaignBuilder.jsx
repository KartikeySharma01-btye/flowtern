import { useState } from "react";
import { createCampaign } from "../api/campaigns";

export default function CampaignBuilder({ onNavigate }) {
  const [form, setForm] = useState({ niche: "", location: "", radius_km: 20, target_lead_count: 100 });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async () => {
    if (!form.niche || !form.location) return setError("Niche and location are required");
    setLoading(true); setError("");
    try {
      await createCampaign(form);
      setSuccess(true);
      setTimeout(() => onNavigate("dashboard"), 1500);
    } catch (e) {
      setError(e.response?.data?.detail || "Failed to create campaign");
    } finally {
      setLoading(false);
    }
  };

  if (success) return (
    <div style={{ textAlign: "center", padding: 60 }}>
      <p style={{ fontSize: 48, marginBottom: 16 }}>✅</p>
      <h2 style={{ color: "#10b981" }}>Campaign launched!</h2>
      <p style={{ color: "#888" }}>AI agents are discovering leads in the background...</p>
    </div>
  );

  return (
    <div style={{ maxWidth: 560 }}>
      <h2 style={{ color: "#fff", marginBottom: 8 }}>New Campaign</h2>
      <p style={{ color: "#888", marginBottom: 32, fontSize: 14 }}>Configure your lead discovery campaign</p>

      {[
        { label: "Business Niche", key: "niche", placeholder: "e.g. dental clinics, restaurants, gyms" },
        { label: "Location", key: "location", placeholder: "e.g. Noida, India" },
        { label: "Search Radius (km)", key: "radius_km", type: "number" },
        { label: "Target Lead Count", key: "target_lead_count", type: "number" },
      ].map(f => (
        <div key={f.key} style={{ marginBottom: 20 }}>
          <label style={{ color: "#ccc", fontSize: 14, display: "block", marginBottom: 8 }}>{f.label}</label>
          <input
            type={f.type || "text"}
            placeholder={f.placeholder}
            value={form[f.key]}
            onChange={e => setForm({ ...form, [f.key]: f.type === "number" ? +e.target.value : e.target.value })}
            style={{ width: "100%", padding: "10px 12px", background: "#111", border: "1px solid #333", borderRadius: 8, color: "#fff", fontSize: 14, boxSizing: "border-box" }}
          />
        </div>
      ))}

      {error && <p style={{ color: "#f87171", fontSize: 13, marginBottom: 16 }}>{error}</p>}

      <button onClick={handleSubmit} disabled={loading}
        style={{ background: loading ? "#444" : "#7c3aed", border: "none", borderRadius: 8, color: "#fff", padding: "12px 32px", fontSize: 15, cursor: loading ? "default" : "pointer", fontWeight: 500 }}>
        {loading ? "Launching..." : "Launch Campaign"}
      </button>
    </div>
  );
}
