import { useState } from "react";
import api from "../api/axios";

export default function GrantPermissionModal() {
  const [fileVersionId, setFileVersionId] = useState("");
  const [grantedTo, setGrantedTo] = useState("");
  const [expiresAt, setExpiresAt] = useState("");
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");

  const handleGrant = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await api.post("/permissions", {
        file_version_id: fileVersionId,
        granted_to: grantedTo,
        expires_at: new Date(expiresAt).toISOString(),
      });
      setResult(res.data.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Grant failed");
    }
  };

  return (
    <div style={{ maxWidth: 500, margin: "40px auto", padding: 24 }}>
      <h2>Grant Permission</h2>
      <form onSubmit={handleGrant}>
        <input placeholder="File Version ID" value={fileVersionId}
          onChange={(e) => setFileVersionId(e.target.value)}
          style={{ display: "block", width: "100%", marginBottom: 8 }} required />
        <input placeholder="Doctor ID (granted to)" value={grantedTo}
          onChange={(e) => setGrantedTo(e.target.value)}
          style={{ display: "block", width: "100%", marginBottom: 8 }} required />
        <input type="datetime-local" value={expiresAt}
          onChange={(e) => setExpiresAt(e.target.value)}
          style={{ display: "block", width: "100%", marginBottom: 8 }} required />
        <button type="submit">Grant</button>
      </form>
      {result && <pre style={{ background: "#f4f4f4", padding: 12 }}>{JSON.stringify(result, null, 2)}</pre>}
      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
}