import { useEffect } from "react";

export default function AuthCallback({ onLogin }) {
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const token = params.get("token");
    if (token) {
      localStorage.setItem("token", token);
      onLogin();
      window.history.replaceState({}, "", "/");
    }
  }, []);

  return (
    <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", background: "#0f0f0f" }}>
      <p style={{ color: "#888" }}>Signing you in...</p>
    </div>
  );
}