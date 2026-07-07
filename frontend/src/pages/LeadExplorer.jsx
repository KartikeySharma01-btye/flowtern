import { useEffect, useState } from "react";
import { getLeads } from "../api/leads";
import { getCampaigns } from "../api/campaigns";

const CATEGORIES = ["all", "high_priority", "medium_priority", "low_priority", "unscored"];

export default function LeadExplorer({ campaignId: propCampaignId, onNavigate }) {
  const [campaigns, setCampaigns] = useState([]);
  const [selectedCampaign, setSelectedCampaign] = useState(propCampaignId || "");
  const [leads, setLeads] = useState([]);
  const [category, setCategory] = useState("all");
  const [loading, setLoading] = useState(false);

  useEffect(() => { getCampaigns().then(r => setCampaigns(r.data)); }, []);
  useEffect(() => {
    if (!selectedCampaign) return;
    setLoading(true);
    getLeads(selectedCampaign, category === "all" ? null : category)
      .then(r => setLeads(r.data))
      .finally(() => setLoading(false));
  }, [selectedCampaign, category]);

  return (
    <div>
      <h2 style={{ color: "#fff", marginBottom: 24 }}>Lead Explorer</h2>
      <div style={{ display: "flex", gap: 12, marginBottom: 24, flexWrap: "wrap" }}>
        <select value={selectedCampaign} onChange={e => setSelectedCampaign(e.target.value)}
          style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 8, color: "#fff", padding: "8px 12px", fontSize: 14 }}>
          <option value="">Select campaign...</option>
          {campaigns.map(c => <option key={c.id} value={c.id}>{c.niche} — {c.location}</option>)}
        </select>
        {CATEGORIES.map(cat => (
          <button key={cat} onClick={() => setCategory(cat)}
            style={{ background: category === cat ? "#7c3aed" : "#1a1a1a", border: "1px solid #333", borderRadius: 8, color: "#fff", padding: "8px 14px", fontSize: 13, cursor: "pointer" }}>
            {cat.replace("_", " ")}
          </button>
        ))}
      </div>

      {loading ? <p style={{ color: "#888" }}>Loading leads...</p> : (
        <div>
          {leads.length === 0 ? (
            <p style={{ color: "#666", textAlign: "center", padding: 40 }}>No leads found. Select a campaign or launch a new one.</p>
          ) : (
            leads.map(lead => (
              <div key={lead.id} style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 10, padding: 16, marginBottom: 10, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <p style={{ color: "#fff", fontWeight: 500, marginBottom: 4 }}>{lead.name}</p>
                  <p style={{ color: "#888", fontSize: 13 }}>{lead.address}</p>
                  <p style={{ color: "#666", fontSize: 12, marginTop: 4 }}>
                    {lead.phone && <span style={{ marginRight: 12 }}>📞 {lead.phone}</span>}
                    {lead.email && <span style={{ marginRight: 12 }}>✉️ {lead.email}</span>}
                    {lead.rating && <span>⭐ {lead.rating} ({lead.review_count})</span>}
                  </p>
                </div>
                <div style={{ textAlign: "right" }}>
                  <p style={{ fontSize: 24, fontWeight: 700, color: scoreColor(lead.score) }}>{lead.score ?? "—"}</p>
                  <p style={{ fontSize: 11, color: "#888" }}>{lead.category?.replace("_", " ")}</p>
                  <p style={{ fontSize: 11, color: "#666", marginTop: 4 }}>{lead.pipeline_stage?.replace("_", " ")}</p>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}

function scoreColor(s) {
  if (!s) return "#888";
  if (s >= 70) return "#10b981";
  if (s >= 40) return "#f59e0b";
  return "#f87171";
}
