
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./auth/AuthContext";
import LoginPage from "./pages/LoginPage";
import ProtectedRoute from "./routes/ProtectedRoute";
import Layout from "./components/Layout";
import PatientList from "./pages/receptionist/PatientList";
import ReceptionistDashboard from "./pages/receptionist/ReceptionistDashboard";

// Placeholders — real dashboard content comes in steps 5-7
function AdminHome() {
  return <h2>Admin dashboard</h2>;
}

function ReceptionistHome() {
  return <ReceptionistDashboard />;
}

function DoctorHome() {
  return <h2>Doctor dashboard</h2>;
}

function Unauthorized() {
  return <h2>You don't have access to this page.</h2>;
}

function HomeRedirect() {
  const { user } = useAuth();

  if (user.role === "admin") return <Navigate to="/admin" replace />;
  if (user.role === "receptionist") return <Navigate to="/receptionist" replace />;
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
              <Route path="/admin" element={<AdminHome />} />
            </Route>

            <Route element={<ProtectedRoute allowedRoles={["receptionist"]} />}>
              <Route path="/receptionist" element={<ReceptionistHome />} />
            </Route>

            <Route element={<ProtectedRoute allowedRoles={["doctor"]} />}>
              <Route path="/doctor" element={<DoctorHome />} />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
