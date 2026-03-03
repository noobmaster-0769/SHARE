import { useState } from "react";
import api from "../api/axios";

export default function UploadFile() {
  const [patientId, setPatientId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await api.post(`/files/upload?patient_id=${patientId}`, form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Upload failed");
    }
  };

  return (
    <div style={{ maxWidth: 500, margin: "40px auto", padding: 24 }}>
      <h2>Upload File</h2>
      <form onSubmit={handleUpload}>
        <input placeholder="Patient ID (UUID)" value={patientId}
          onChange={(e) => setPatientId(e.target.value)}
          style={{ display: "block", width: "100%", marginBottom: 8 }} required />
        <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)}
          style={{ display: "block", marginBottom: 8 }} required />
        <button type="submit">Upload</button>
      </form>
      {result && <pre style={{ background: "#f4f4f4", padding: 12 }}>{JSON.stringify(result, null, 2)}</pre>}
      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
}