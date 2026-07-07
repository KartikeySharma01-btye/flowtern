import { useEffect, useState } from "react";
import { getAgentRuns, getStats } from "../api/monitoring";

export default function AgentMonitoring() {
  const [runs, setRuns] = useState([]);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    getAgentRuns().then(r => setRuns(r.data)).catch(() => {});
    getStats().then(r => setStats(r.data)).catch(() => {});
    const interval = setInterval(() => {
      getAgentRuns().then(r => setRuns(r.data)).catch(() => {});
      getStats().then(r => setStats(r.data)).catch(() => {});
    }, 10000);
    return () => clearInterval(interval);
  }, []);

  const statusColor = { running: "#f59e0b", success: "#10b981", failed: "#f87171" };

  return (
    <div>
      <h2 style={{ color: "#fff", marginBottom: 24 }}>Agent Monitoring</h2>

      {stats && (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16, marginBottom: 32 }}>
          {[
            { label: "Total Runs", value: stats.total_runs, color: "#7c3aed" },
            { label: "Successful", value: stats.successful, color: "#10b981" },
            { label: "Failed", value: stats.failed, color: "#f87171" },
            { label: "Total Cost", value: `$${stats.total_cost_usd}`, color: "#f59e0b" },
          ].map(s => (
            <div key={s.label} style={{ background: "#1a1a1a", border: `1px solid ${s.color}33`, borderRadius: 12, padding: 16 }}>
              <p style={{ color: "#888", fontSize: 12, marginBottom: 6 }}>{s.label}</p>
              <p style={{ color: s.color, fontSize: 24, fontWeight: 700 }}>{s.value}</p>
            </div>
          ))}
        </div>
      )}

      <div style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 12, overflow: "hidden" }}>
        <div style={{ padding: "12px 16px", borderBottom: "1px solid #222", display: "grid", gridTemplateColumns: "1fr 1fr 80px 80px 80px 100px", gap: 8 }}>
          {["Agent", "Input", "Status", "Duration", "Tokens", "Cost"].map(h => (
            <p key={h} style={{ color: "#666", fontSize: 12, fontWeight: 600 }}>{h}</p>
          ))}
        </div>
        {runs.length === 0 ? (
          <p style={{ color: "#666", textAlign: "center", padding: 32 }}>No agent runs yet.</p>
        ) : runs.map(run => (
          <div key={run.id} style={{ padding: "12px 16px", borderBottom: "1px solid #1a1a1a", display: "grid", gridTemplateColumns: "1fr 1fr 80px 80px 80px 100px", gap: 8, alignItems: "center" }}>
            <p style={{ color: "#fff", fontSize: 13 }}>{run.agent_name}</p>
            <p style={{ color: "#888", fontSize: 12, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{run.input_summary}</p>
            <span style={{ background: (statusColor[run.status] || "#888") + "22", color: statusColor[run.status] || "#888", padding: "2px 8px", borderRadius: 12, fontSize: 11, textAlign: "center" }}>{run.status}</span>
            <p style={{ color: "#888", fontSize: 12 }}>{run.duration_ms ? `${run.duration_ms}ms` : "—"}</p>
            <p style={{ color: "#888", fontSize: 12 }}>{run.tokens_used ?? "—"}</p>
            <p style={{ color: "#888", fontSize: 12 }}>{run.cost_usd ? `$${run.cost_usd}` : "—"}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
