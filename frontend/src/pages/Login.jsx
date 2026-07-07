import { useState } from "react";
import { login, signup } from "../api/auth";

export default function Login({ onLogin }) {
  const [isSignup, setIsSignup] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setError(""); setLoading(true);
    try {
      if (isSignup) await signup({ email, password, full_name: name });
      const res = await login(email, password);
      localStorage.setItem("token", res.data.access_token);
      onLogin();
    } catch (e) {
      setError(e.response?.data?.detail || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", background: "#0f0f0f" }}>
      <div style={{ background: "#1a1a1a", border: "1px solid #333", borderRadius: 12, padding: 40, width: 380 }}>
        <h1 style={{ color: "#fff", fontSize: 26, marginBottom: 4, fontWeight: 700 }}>Flowtern</h1>
        <p style={{ color: "#888", marginBottom: 32, fontSize: 14 }}>AI Agency OS</p>

        <button onClick={() => window.location.href = "http://localhost:8000/auth/google"}
          style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 12, width: "100%", padding: "12px", background: "#fff", border: "none", borderRadius: 8, color: "#333", fontSize: 15, cursor: "pointer", fontWeight: 500, marginBottom: 20 }}>
          <svg width="20" height="20" viewBox="0 0 48 48">
            <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
            <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
            <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
            <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
          </svg>
          Continue with Google
        </button>

        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 20 }}>
          <div style={{ flex: 1, height: 1, background: "#333" }} />
          <span style={{ color: "#666", fontSize: 13 }}>or</span>
          <div style={{ flex: 1, height: 1, background: "#333" }} />
        </div>

        {isSignup && <input placeholder="Full name" value={name} onChange={e => setName(e.target.value)} style={inputStyle} />}
        <input placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} style={inputStyle} type="email" />
        <input placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} style={inputStyle} type="password"
          onKeyDown={e => e.key === "Enter" && handleSubmit()} />

        {error && <p style={{ color: "#f87171", fontSize: 13, marginBottom: 12 }}>{error}</p>}

        <button onClick={handleSubmit} disabled={loading}
          style={{ display: "block", width: "100%", padding: "12px", background: loading ? "#444" : "#7c3aed", border: "none", borderRadius: 8, color: "#fff", fontSize: 15, cursor: loading ? "default" : "pointer", fontWeight: 500 }}>
          {loading ? "..." : isSignup ? "Create Account" : "Sign In"}
        </button>

        <p style={{ color: "#666", fontSize: 13, textAlign: "center", marginTop: 16, cursor: "pointer" }}
          onClick={() => setIsSignup(!isSignup)}>
          {isSignup ? "Already have an account? Sign in" : "No account? Sign up"}
        </p>
      </div>
    </div>
  );
}

const inputStyle = { display: "block", width: "100%", padding: "10px 12px", marginBottom: 12, background: "#111", border: "1px solid #333", borderRadius: 8, color: "#fff", fontSize: 14, boxSizing: "border-box" };