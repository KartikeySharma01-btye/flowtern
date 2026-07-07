import { useEffect, useState } from "react";
import { getLeads } from "../api/leads";
import { getCampaigns } from "../api/campaigns";
import api from "../api/client";

export default function AuditViewer() {
  const [campaigns, setCampaigns] = useState([]);
  const [selected, setSelected] = useState("");
  const [leads, setLeads] = useState([]);
  const [selectedLead, setSelectedLead] = useState(null);
  const [audit, setAudit] = useState(null);
  const [loading, setLoading] = useState(false);
  const [auditing, setAuditing] = useState(false);

  useEffect(() => {
    getCampaigns().then(r => setCampaigns(r.data)).catch(() => {});
  }, []);

  useEffect(() => {
    if (!selected) return;
    getLeads(selected).then(r => setLeads(r.data.filter(l => l.has_website)));
  }, [selected]);

  const loadAudit = async (lead) => {
    setSelectedLead(lead);
    setAudit(null);
    setLoading(true);
    try {
      const res = await api.get(`/audit/lead/${lead.id}`);
      setAudit(res.data);
    } catch {
      setAudit(null);
    } finally {
      setLoading(false);
    }
  };

  const triggerAudit = async (lead) => {
    setAuditing(true);
    try {
      await api.post(`/audit/lead/${lead.id}`);
      setTimeout(() => {
        loadAudit(lead);
        setAuditing(false);
      }, 5000);
    } catch {
      setAuditing(false);
    }
  };

  const Check = ({ value, label }) => {
    const color = value === true ? "#10b981" : value === false ? "#f87171" : "#888";
    const icon = value === true ? "✓" : value === false ? "✗" : "?";
    return (
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "10px 0", borderBottom: "1px solid #1a1a1a" }}>
        <span style={{ color: "#ccc", fontSize: 14 }}>{label}</span>
        <span style={{ color, fontWeight: 600, fontSize: 15 }}>{icon}</span>
      </div>
    );
  };

  const SpeedGauge = ({ score }) => {
    if (!score) return <p style={{ color: "#888", fontSize: 13 }}>Not available</p>;
    const color = score >= 70 ? "#10b981" : score >= 50 ? "#f59e0b" : "#f87171";
    const label = score >= 70 ? "Good" : score >= 50 ? "Needs improvement" : "Poor";
    return (
      <div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 8, marginBottom: 8 }}>
          <span style={{ fontSize: 40, fontWeight: 700, color }}>{score}</span>
          <span style={{ color: "#888", fontSize: 13 }}>/100 · {label}</span>
        </div>
        <div style={{ height: 8, background: "#111", borderRadius: 4, overflow: "hidden" }}>
          <div style={{ width: `${score}%`, height: "100%", background: color, borderRadius: 4, transition: "width 0.8s ease" }} />
        </div>
      </div>
    );
  };

  return (
    <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 24, height: "100%" }}>
      {/* Left panel — lead list */}
      <div>
        <h2 style={{ color: "#fff", marginBottom: 16, fontSize: 18 }}>Audit Viewer</h2>
        <select value={selected} onChange={e => { setSelected(e.target.value); setSelectedLead(null); setAudit(null); }}
          style={{ width: "100%", background: "#1a1a1a", border: "1px solid #333", borderRadius: 8, color: "#fff", padding: "8px 12px", fontSize: 13, marginBottom: 16 }}>
          <option value="">Select campaign...</option>
          {campaigns.map(c => <option key={c.id} value={c.id}>{c.niche} — {c.location}</option>)}
        </select>

        <div style={{ overflowY: "auto", maxHeight: "calc(100vh - 200px)" }}>
          {leads.length === 0 && selected && (
            <p style={{ color: "#666", fontSize: 13, textAlign: "center", padding: 20 }}>No leads with websites found.</p>
          )}
          {leads.map(lead => (
            <div key={lead.id} onClick={() => loadAudit(lead)}
              style={{
                padding: "12px", marginBottom: 8, borderRadius: 8, cursor: "pointer",
                background: selectedLead?.id === lead.id ? "#7c3aed22" : "#1a1a1a",
                border: `1px solid ${selectedLead?.id === lead.id ? "#7c3aed" : "#222"}`,
              }}>
              <p style={{ color: "#fff", fontSize: 13, fontWeight: 500, marginBottom: 4 }}>{lead.name}</p>
              <p style={{ color: "#666", fontSize: 11, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{lead.website}</p>
              {lead.score !== null && (
                <p style={{ color: scoreColor(lead.score), fontSize: 11, marginTop: 4 }}>Score: {lead.score}</p>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Right panel — audit detail */}
      <div>
        {!selectedLead ? (
          <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: 400, color: "#444", fontSize: 15 }}>
            ← Select a lead to view its audit
          </div>
        ) : (
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 24 }}>
              <div>
                <h3 style={{ color: "#fff", fontSize: 20, marginBottom: 4 }}>{selectedLead.name}</h3>
                <a href={selectedLead.website} target="_blank" rel="noreferrer"
                  style={{ color: "#7c3aed", fontSize: 13 }}>{selectedLead.website}</a>
              </div>
              <button onClick={() => triggerAudit(selectedLead)} disabled={auditing}
                style={{ background: auditing ? "#333" : "#7c3aed", border: "none", borderRadius: 8, color: "#fff", padding: "8px 20px", cursor: auditing ? "default" : "pointer", fontSize: 13 }}>
                {auditing ? "Auditing..." : "Run Audit"}
              </button>
            </div>

            {loading ? (
              <p style={{ color: "#888" }}>Loading audit...</p>
            ) : !audit ? (
              <div style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 12, padding: 32, textAlign: "center" }}>
                <p style={{ color: "#888", marginBottom: 16 }}>No audit found for this lead.</p>
                <button onClick={() => triggerAudit(selectedLead)}
                  style={{ background: "#7c3aed", border: "none", borderRadius: 8, color: "#fff", padding: "10px 24px", cursor: "pointer", fontSize: 14 }}>
                  Run First Audit
                </button>
              </div>
            ) : (
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
                {/* Speed */}
                <div style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 12, padding: 20 }}>
                  <p style={{ color: "#888", fontSize: 12, marginBottom: 12, textTransform: "uppercase", letterSpacing: 0.5 }}>Page Speed</p>
                  <SpeedGauge score={audit.speed_score} />
                </div>

                {/* Lead score */}
                <div style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 12, padding: 20 }}>
                  <p style={{ color: "#888", fontSize: 12, marginBottom: 12, textTransform: "uppercase", letterSpacing: 0.5 }}>Lead Score</p>
                  <div style={{ display: "flex", alignItems: "baseline", gap: 8 }}>
                    <span style={{ fontSize: 40, fontWeight: 700, color: scoreColor(selectedLead.score) }}>{selectedLead.score ?? "—"}</span>
                    <span style={{ color: "#888", fontSize: 13 }}>/100</span>
                  </div>
                  <p style={{ color: "#666", fontSize: 13, marginTop: 8 }}>{selectedLead.category?.replace("_", " ")}</p>
                </div>

                {/* Technical checks */}
                <div style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 12, padding: 20 }}>
                  <p style={{ color: "#888", fontSize: 12, marginBottom: 12, textTransform: "uppercase", letterSpacing: 0.5 }}>Technical</p>
                  <Check value={audit.has_ssl} label="SSL / HTTPS" />
                  <Check value={audit.mobile_friendly} label="Mobile Friendly" />
                  <Check value={audit.broken_links_count === 0} label="No Broken Links" />
                </div>

                {/* Business features */}
                <div style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 12, padding: 20 }}>
                  <p style={{ color: "#888", fontSize: 12, marginBottom: 12, textTransform: "uppercase", letterSpacing: 0.5 }}>Business Features</p>
                  <Check value={audit.has_contact_form} label="Contact Form" />
                  <Check value={audit.has_booking_system} label="Booking System" />
                  <Check value={audit.has_whatsapp_button} label="WhatsApp Button" />
                </div>

                {/* Summary */}
                {audit.summary && (
                  <div style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 12, padding: 20, gridColumn: "1 / -1" }}>
                    <p style={{ color: "#888", fontSize: 12, marginBottom: 12, textTransform: "uppercase", letterSpacing: 0.5 }}>AI Summary</p>
                    <p style={{ color: "#ccc", fontSize: 14, lineHeight: 1.6 }}>{audit.summary}</p>
                  </div>
                )}

                {/* Audit date */}
                <div style={{ gridColumn: "1 / -1" }}>
                  <p style={{ color: "#444", fontSize: 12 }}>
                    Audited: {new Date(audit.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function scoreColor(s) {
  if (!s) return "#888";
  if (s >= 70) return "#10b981";
  if (s >= 40) return "#f59e0b";
  return "#f87171";
}
