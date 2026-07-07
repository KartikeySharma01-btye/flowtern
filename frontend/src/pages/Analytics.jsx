import { useEffect, useState } from "react";
import { getCampaigns } from "../api/campaigns";
import { getLeads } from "../api/leads";

export default function Analytics() {
  const [campaigns, setCampaigns] = useState([]);
  const [stats, setStats] = useState([]);

  useEffect(() => {
    getCampaigns().then(async r => {
      setCampaigns(r.data);
      const allStats = await Promise.all(r.data.map(async c => {
        const leads = await getLeads(c.id).then(l => l.data).catch(() => []);
        return {
          campaign: c,
          total: leads.length,
          high: leads.filter(l => l.category === "high_priority").length,
          contacted: leads.filter(l => ["contacted", "replied", "meeting_scheduled", "proposal_sent", "won"].includes(l.pipeline_stage)).length,
          won: leads.filter(l => l.pipeline_stage === "won").length,
        };
      }));
      setStats(allStats);
    });
  }, []);

  return (
    <div>
      <h2 style={{ color: "#fff", marginBottom: 24 }}>Analytics</h2>
      {stats.map(s => (
        <div key={s.campaign.id} style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 12, padding: 20, marginBottom: 16 }}>
          <h3 style={{ color: "#fff", marginBottom: 4 }}>{s.campaign.niche}</h3>
          <p style={{ color: "#888", fontSize: 13, marginBottom: 16 }}>{s.campaign.location}</p>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12 }}>
            {[
              { label: "Total Leads", value: s.total, color: "#7c3aed" },
              { label: "High Priority", value: s.high, color: "#10b981" },
              { label: "Contacted", value: s.contacted, color: "#0ea5e9" },
              { label: "Won", value: s.won, color: "#f59e0b" },
            ].map(stat => (
              <div key={stat.label} style={{ background: "#111", borderRadius: 8, padding: 12, textAlign: "center" }}>
                <p style={{ color: "#666", fontSize: 12, marginBottom: 6 }}>{stat.label}</p>
                <p style={{ color: stat.color, fontSize: 22, fontWeight: 700 }}>{stat.value}</p>
              </div>
            ))}
          </div>
        </div>
      ))}
      {stats.length === 0 && <p style={{ color: "#666", textAlign: "center", padding: 40 }}>No campaign data yet.</p>}
    </div>
  );
}
