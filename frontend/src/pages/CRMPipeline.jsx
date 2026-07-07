import { useEffect, useState } from "react";
import { getLeads } from "../api/leads";
import { getCampaigns } from "../api/campaigns";
import api from "../api/client";

const STAGES = ["lead_found", "qualified", "contacted", "replied", "meeting_scheduled", "proposal_sent", "won", "lost"];

export default function CRMPipeline() {
  const [campaigns, setCampaigns] = useState([]);
  const [selected, setSelected] = useState("");
  const [leads, setLeads] = useState([]);

  useEffect(() => { getCampaigns().then(r => setCampaigns(r.data)); }, []);
  useEffect(() => {
    if (!selected) return;
    getLeads(selected).then(r => setLeads(r.data));
  }, [selected]);

  const moveStage = async (leadId, stage) => {
    await api.patch(`/crm/lead/${leadId}/stage`, { stage });
    setLeads(l => l.map(lead => lead.id === leadId ? { ...lead, pipeline_stage: stage } : lead));
  };

  const stageColor = { won: "#10b981", lost: "#f87171", meeting_scheduled: "#7c3aed", proposal_sent: "#0ea5e9" };

  return (
    <div>
      <h2 style={{ color: "#fff", marginBottom: 24 }}>CRM Pipeline</h2>
      <select value={selected} onChange={e => setSelected(e.target.value)}
        style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 8, color: "#fff", padding: "8px 12px", fontSize: 14, marginBottom: 24 }}>
        <option value="">Select campaign...</option>
        {campaigns.map(c => <option key={c.id} value={c.id}>{c.niche} — {c.location}</option>)}
      </select>

      <div style={{ display: "flex", gap: 12, overflowX: "auto", paddingBottom: 16 }}>
        {STAGES.map(stage => {
          const stageLeads = leads.filter(l => l.pipeline_stage === stage);
          return (
            <div key={stage} style={{ minWidth: 200, background: "#1a1a1a", border: "1px solid #222", borderRadius: 10, padding: 12 }}>
              <p style={{ color: stageColor[stage] || "#888", fontSize: 12, fontWeight: 600, marginBottom: 12, textTransform: "uppercase", letterSpacing: 0.5 }}>
                {stage.replace(/_/g, " ")} ({stageLeads.length})
              </p>
              {stageLeads.map(lead => (
                <div key={lead.id} style={{ background: "#111", borderRadius: 8, padding: 10, marginBottom: 8 }}>
                  <p style={{ color: "#fff", fontSize: 13, marginBottom: 4 }}>{lead.name}</p>
                  <p style={{ color: "#666", fontSize: 11, marginBottom: 8 }}>{lead.score ? `Score: ${lead.score}` : ""}</p>
                  <select onChange={e => moveStage(lead.id, e.target.value)} value={lead.pipeline_stage}
                    style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 6, color: "#ccc", fontSize: 11, padding: "4px 6px", width: "100%" }}>
                    {STAGES.map(s => <option key={s} value={s}>{s.replace(/_/g, " ")}</option>)}
                  </select>
                </div>
              ))}
            </div>
          );
        })}
      </div>
    </div>
  );
}
