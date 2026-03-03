import { Link } from "react-router-dom";

export default function Dashboard() {
  return (
    <div style={{ maxWidth: 700, margin: "40px auto", padding: 24 }}>
      <h2>Dashboard</h2>
      <ul>
        <li><Link to="/upload">Upload File</Link></li>
        <li><Link to="/grant">Grant Permission</Link></li>
        <li><Link to="/patient">Access File</Link></li>
      </ul>
    </div>
  );
}