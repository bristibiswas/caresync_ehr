import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

const NAV_LINKS = {
  admin: [
    { to: "/admin", label: "Appointments" },
    { to: "/admin/doctors", label: "Doctors" },
    { to: "/admin/audit", label: "Audit log" },
  ],
  receptionist: [{ to: "/receptionist", label: "Patients" }],
  doctor: [{ to: "/doctor", label: "Today's Appointments" }],
};

export default function Layout() {
  const { user, logout } = useAuth();
  const links = NAV_LINKS[user.role] ?? [];

  return (
    <div className="app-layout">
      <header className="navbar">
        <span>CareSync EHR</span>
        <span>
          {user.email} ({user.role})
        </span>
        <button onClick={logout}>Log out</button>
      </header>

      <div className="app-body">
        <nav className="sidebar">
          {links.map((link) => (
            <NavLink key={link.to} to={link.to} end>
              {link.label}
            </NavLink>
          ))}
        </nav>

        <main className="content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
