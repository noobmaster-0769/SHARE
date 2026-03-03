import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import UploadFile from "./pages/UploadFile";
import GrantPermissionModal from "./pages/GrantPermissionModal";
import PatientDetail from "./pages/PatientDetail";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/login" />} />
        <Route path="/login" element={<Login />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/upload" element={<UploadFile />} />
        <Route path="/grant" element={<GrantPermissionModal />} />
        <Route path="/patient" element={<PatientDetail />} />
      </Routes>
    </BrowserRouter>
  );
}