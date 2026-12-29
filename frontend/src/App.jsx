import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./auth/AuthContext";
import LoginPage from "./pages/LoginPage";
import ProtectedRoute from "./routes/ProtectedRoute";
import Layout from "./components/Layout";
import ReceptionistDashboard from "./pages/receptionist/ReceptionistDashboard";
import DoctorDashboard from "./pages/doctor/DoctorDashboard";
import StartEncounterPage from "./pages/doctor/StartEncounterPage";
import EncounterPage from "./pages/doctor/EncounterPage";
import AppointmentsOverview from "./pages/admin/AppointmentsOverview";
import DoctorsPage from "./pages/admin/DoctorsPage";
import AuditLogPage from "./pages/admin/AuditLogPage";

function Unauthorized() {
  return <h2>You don't have access to this page.</h2>;
}

function HomeRedirect() {
  const { user } = useAuth();

  if (user.role === "admin") return <Navigate to="/admin" replace />;
  if (user.role === "receptionist")
    return <Navigate to="/receptionist" replace />;
  if (user.role === "doctor") return <Navigate to="/doctor" replace />;

  return <Navigate to="/unauthorized" replace />;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/unauthorized" element={<Unauthorized />} />

        <Route element={<ProtectedRoute />}>
          <Route element={<Layout />}>
            <Route path="/" element={<HomeRedirect />} />

            <Route element={<ProtectedRoute allowedRoles={["admin"]} />}>
              <Route path="/admin" element={<AppointmentsOverview />} />
              <Route path="/admin/doctors" element={<DoctorsPage />} />
              <Route path="/admin/audit" element={<AuditLogPage />} />
            </Route>

            <Route element={<ProtectedRoute allowedRoles={["receptionist"]} />}>
              <Route path="/receptionist" element={<ReceptionistDashboard />} />
            </Route>

            <Route element={<ProtectedRoute allowedRoles={["doctor"]} />}>
              <Route path="/doctor" element={<DoctorDashboard />} />
              <Route
                path="/doctor/start/:appointmentId"
                element={<StartEncounterPage />}
              />
              <Route
                path="/doctor/encounters/:encounterId"
                element={<EncounterPage />}
              />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
