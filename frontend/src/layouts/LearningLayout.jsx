import { useState } from "react";
import { Outlet, NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  BookOpen,
  GraduationCap,
  Trophy,
  Settings,
  Menu,
  X,
  UserCircle,
  LogOut,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function LearningLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { logout } = useAuth();

  const navigation = [
    { name: "Dashboard", path: "/chat", icon: LayoutDashboard },
    { name: "My Learning", path: "/learning", icon: BookOpen },
    { name: "My Progress", path: "/progress", icon: Trophy },
    { name: "Courses", path: "/courses", icon: GraduationCap },
  ];

  const handleLogout = () => {
    setSidebarOpen(false);
    logout();
  };

  return (
    <div className="learning-layout">
      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><GraduationCap /></div>
          <div>
            <h2>Priya Mentor AI</h2>
            <span>Learning Platform</span>
          </div>
          <button className="mobile-close" onClick={() => setSidebarOpen(false)}>
            <X />
          </button>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">MENU</p>
          {navigation.map(({ name, path, icon: Icon }) => (
            <NavLink
              key={name}
              to={path}
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
              onClick={() => setSidebarOpen(false)}
            >
              <Icon size={19} />
              <span>{name}</span>
            </NavLink>
          ))}
        </div>

        <div className="sidebar-bottom">
          <NavLink to="/settings" className="nav-link">
            <Settings size={19} />
            <span>Settings</span>
          </NavLink>

          <div className="profile-card">
            <UserCircle size={35} />
            <div>
              <strong>My Profile</strong>
              <span>Student Account</span>
            </div>
          </div>

          <button
            type="button"
            className="nav-link logout-link"
            onClick={handleLogout}
          >
            <LogOut size={19} />
            <span>Logout</span>
          </button>
        </div>
      </aside>

      {sidebarOpen && (
        <div className="sidebar-overlay" onClick={() => setSidebarOpen(false)} />
      )}

      <main className="learning-main">
        <header className="topbar">
          <button className="mobile-menu" onClick={() => setSidebarOpen(true)}>
            <Menu />
          </button>
          <div>
            <strong>My Learning Space</strong>
            <span>Learn. Practice. Grow.</span>
          </div>
          <div className="topbar-status">
            <span className="online-dot" /> AI Mentor Available
          </div>
        </header>

        <div className="learning-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
