import { useEffect, useState } from "react";
import { getOutreach, updateOutreachStatus } from "../api/outreach";
import { getCampaigns } from "../api/campaigns";

export default function OutreachApproval() {
  const [campaigns, setCampaigns] = useState([]);
  const [selected, setSelected] = useState("");
  const [messages, setMessages] = useState([]);

  useEffect(() => { getCampaigns().then(r => setCampaigns(r.data)); }, []);
  useEffect(() => {
    if (!selected) return;
    getOutreach(selected).then(r => setMessages(r.data));
  }, [selected]);

  const updateStatus = async (id, status) => {
    await updateOutreachStatus(id, status);
    setMessages(m => m.map(msg => msg.id === id ? { ...msg, status } : msg));
  };

  const statusBadge = (s) => {
    const colors = { draft: "#888", approved: "#10b981", sent: "#0ea5e9", rejected: "#f87171" };
    return <span style={{ background: (colors[s] || "#888") + "22", color: colors[s] || "#888", padding: "3px 10px", borderRadius: 20, fontSize: 11 }}>{s}</span>;
  };

  return (
    <div>
      <h2 style={{ color: "#fff", marginBottom: 24 }}>Outreach Approval</h2>
      <select value={selected} onChange={e => setSelected(e.target.value)}
        style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 8, color: "#fff", padding: "8px 12px", fontSize: 14, marginBottom: 24 }}>
        <option value="">Select campaign...</option>
        {campaigns.map(c => <option key={c.id} value={c.id}>{c.niche} — {c.location}</option>)}
      </select>

      {messages.length === 0 ? (
        <p style={{ color: "#666", textAlign: "center", padding: 40 }}>No outreach drafts yet.</p>
      ) : messages.map(msg => (
        <div key={msg.id} style={{ background: "#1a1a1a", border: "1px solid #222", borderRadius: 10, padding: 20, marginBottom: 16 }}>
          <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 12 }}>
            <div>
              <p style={{ color: "#fff", fontWeight: 500 }}>{msg.subject}</p>
              <p style={{ color: "#888", fontSize: 12, marginTop: 4 }}>{msg.channel} · {new Date(msg.created_at).toLocaleDateString()}</p>
            </div>
            {statusBadge(msg.status)}
          </div>
          <pre style={{ color: "#ccc", fontSize: 13, whiteSpace: "pre-wrap", background: "#111", padding: 16, borderRadius: 8, marginBottom: 16 }}>{msg.draft_text}</pre>
          {msg.status === "draft" && (
            <div style={{ display: "flex", gap: 8 }}>
              <button onClick={() => updateStatus(msg.id, "approved")} style={{ background: "#10b981", border: "none", borderRadius: 8, color: "#fff", padding: "8px 20px", cursor: "pointer" }}>Approve</button>
              <button onClick={() => updateStatus(msg.id, "rejected")} style={{ background: "#1a1a1a", border: "1px solid #f87171", borderRadius: 8, color: "#f87171", padding: "8px 20px", cursor: "pointer" }}>Reject</button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
