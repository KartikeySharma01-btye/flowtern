import { useEffect, useState } from "react";
import { getCampaigns } from "../api/campaigns";
import { getStats } from "../api/monitoring";

export default function Dashboard({ onNavigate }) {
  const [campaigns, setCampaigns] = useState([]);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    getCampaigns().then(r => setCampaigns(r.data)).catch(() => {});
    getStats().then(r => setStats(r.data)).catch(() => {});
  }, []);

  const statCards = [
    { label: "Campaigns", value: campaigns.length, color: "#7c3aed" },
    { label: "Agent Runs", value: stats?.total_runs ?? "—", color: "#0ea5e9" },
    { label: "Successful", value: stats?.successful ?? "—", color: "#10b981" },
    { label: "API Cost", value: stats ? `$${stats.total_cost_usd}` : "—", color: "#f59e0b" },
  ];

  return (
    <div>
      <h2 style={{ color: "#fff", marginBottom: 24 }}>Command Center</h2>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16, marginBottom: 32 }}>
        {statCards.map(s => (
          <div key={s.label} style={{ background: "#1a1a1a", border: `1px solid ${s.color}33`, borderRadius: 12, padding: 20 }}>
            <p style={{ color: "#888", fontSize: 13, marginBottom: 8 }}>{s.label}</p>
            <p style={{ color: s.color, fontSize: 28, fontWeight: 700 }}>{s.value}</p>
          </div>
        ))}
      </div>
      <div style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 12, padding: 20 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
          <h3 style={{ color: "#fff" }}>Recent Campaigns</h3>
          <button onClick={() => onNavigate("campaigns")} style={{ background: "#7c3aed", border: "none", borderRadius: 8, color: "#fff", padding: "8px 16px", cursor: "pointer" }}>
            + New Campaign
          </button>
        </div>
        {campaigns.length === 0 ? (
          <p style={{ color: "#666", textAlign: "center", padding: 32 }}>No campaigns yet. Create your first one!</p>
        ) : (
          campaigns.map(c => (
            <div key={c.id} onClick={() => onNavigate("leads", c.id)}
              style={{ display: "flex", justifyContent: "space-between", padding: "12px 0", borderBottom: "1px solid #222", cursor: "pointer" }}>
              <div>
                <p style={{ color: "#fff", fontWeight: 500 }}>{c.niche}</p>
                <p style={{ color: "#888", fontSize: 13 }}>{c.location} · {c.radius_km}km</p>
              </div>
              <span style={{ background: statusColor(c.status) + "22", color: statusColor(c.status), padding: "4px 12px", borderRadius: 20, fontSize: 12, alignSelf: "center" }}>
                {c.status}
              </span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

function statusColor(s) {
  return { draft: "#888", running: "#f59e0b", completed: "#10b981", failed: "#f87171", paused: "#0ea5e9" }[s] || "#888";
}
