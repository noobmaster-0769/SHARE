import { useState } from "react";
import api from "../api/axios";

export default function PatientDetail() {
  const [fileVersionId, setFileVersionId] = useState("");
  const [permissionId, setPermissionId] = useState("");
  const [url, setUrl] = useState("");
  const [error, setError] = useState("");

  const handleAccess = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await api.get(`/files/${fileVersionId}/access?permission_id=${permissionId}`);
      setUrl(res.data.data.url);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Access denied");
    }
  };

  return (
    <div style={{ maxWidth: 500, margin: "40px auto", padding: 24 }}>
      <h2>Access File</h2>
      <form onSubmit={handleAccess}>
        <input placeholder="File Version ID" value={fileVersionId}
          onChange={(e) => setFileVersionId(e.target.value)}
          style={{ display: "block", width: "100%", marginBottom: 8 }} required />
        <input placeholder="Permission ID" value={permissionId}
          onChange={(e) => setPermissionId(e.target.value)}
          style={{ display: "block", width: "100%", marginBottom: 8 }} required />
        <button type="submit">Access</button>
      </form>
      {url && <div><p>File ready:</p><a href={url} target="_blank" rel="noreferrer">Open File</a></div>}
      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
}