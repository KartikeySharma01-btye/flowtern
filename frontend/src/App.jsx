import { useState } from "react";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import CampaignBuilder from "./pages/CampaignBuilder";
import LeadExplorer from "./pages/LeadExplorer";
import AuditViewer from "./pages/AuditViewer";
import OutreachApproval from "./pages/OutreachApproval";
import CRMPipeline from "./pages/CRMPipeline";
import AgentMonitoring from "./pages/AgentMonitoring";
import Analytics from "./pages/Analytics";

const NAV = [
  { key: "dashboard",   label: "Dashboard",      icon: "⚡" },
  { key: "campaigns",   label: "New Campaign",    icon: "🎯" },
  { key: "leads",       label: "Leads",           icon: "👥" },
  { key: "audit",       label: "Audit Viewer",    icon: "🔍" },
  { key: "outreach",    label: "Outreach",        icon: "✉️"  },
  { key: "crm",         label: "CRM Pipeline",    icon: "📊" },
  { key: "monitoring",  label: "Agent Monitor",   icon: "🤖" },
  { key: "analytics",   label: "Analytics",       icon: "📈" },
];

export default function App() {
  const [authed, setAuthed]       = useState(!!localStorage.getItem("token"));
  const [page, setPage]           = useState("dashboard");
  const [campaignId, setCampaignId] = useState(null);

  const navigate = (p, cid = null) => {
    setPage(p);
    if (cid) setCampaignId(cid);
  };

  const logout = () => {
    localStorage.removeItem("token");
    setAuthed(false);
  };

  if (!authed) return <Login onLogin={() => setAuthed(true)} />;

  const renderPage = () => {
    switch (page) {
      case "dashboard":  return <Dashboard onNavigate={navigate} />;
      case "campaigns":  return <CampaignBuilder onNavigate={navigate} />;
      case "leads":      return <LeadExplorer campaignId={campaignId} onNavigate={navigate} />;
      case "audit":      return <AuditViewer />;
      case "outreach":   return <OutreachApproval />;
      case "crm":        return <CRMPipeline />;
      case "monitoring": return <AgentMonitoring />;
      case "analytics":  return <Analytics />;
      default:           return <Dashboard onNavigate={navigate} />;
    }
  };

  return (
    <div style={{ display: "flex", minHeight: "100vh", background: "#0f0f0f", fontFamily: "system-ui, sans-serif" }}>

      {/* Sidebar */}
      <div style={{ width: 220, background: "#111", borderRight: "1px solid #222", display: "flex", flexDirection: "column", padding: "24px 0", position: "fixed", top: 0, left: 0, height: "100vh" }}>
        <div style={{ padding: "0 20px 24px", borderBottom: "1px solid #222" }}>
          <h1 style={{ color: "#7c3aed", fontSize: 18, fontWeight: 700 }}>Flowtern</h1>
          <p style={{ color: "#666", fontSize: 12, marginTop: 4 }}>AI Agency OS</p>
        </div>

        <nav style={{ flex: 1, padding: "16px 0", overflowY: "auto" }}>
          {NAV.map(n => (
            <button key={n.key} onClick={() => navigate(n.key)}
              style={{
                display: "flex", alignItems: "center", gap: 10,
                width: "100%", padding: "10px 20px",
                background: page === n.key ? "#7c3aed22" : "transparent",
                border: "none",
                borderLeft: page === n.key ? "2px solid #7c3aed" : "2px solid transparent",
                color: page === n.key ? "#a78bfa" : "#888",
                cursor: "pointer", fontSize: 14, textAlign: "left",
              }}>
              <span>{n.icon}</span>
              {n.label}
            </button>
          ))}
        </nav>

        <div style={{ padding: "0 20px" }}>
          <button onClick={logout}
            style={{ width: "100%", background: "transparent", border: "1px solid #333", borderRadius: 8, color: "#666", padding: "8px", cursor: "pointer", fontSize: 13 }}>
            Sign out
          </button>
        </div>
      </div>

      {/* Main content — offset for fixed sidebar */}
      <div style={{ flex: 1, marginLeft: 220, padding: 32, overflowY: "auto", minHeight: "100vh" }}>
        {renderPage()}
      </div>
    </div>
  );
}
