import { NavLink, Route, Routes } from "react-router-dom";
import "./App.css";
import Alumni from "./pages/Alumni.jsx";
import Companies from "./pages/Companies.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ReferralFinder from "./pages/ReferralFinder.jsx";
import Students from "./pages/Students.jsx";

const NAV = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/students", label: "Students" },
  { to: "/alumni", label: "Alumni" },
  { to: "/companies", label: "Companies" },
  { to: "/referral-finder", label: "Referral Finder" },
];

export default function App() {
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">◆</span>
          <div>
            <div className="brand-name">Pathway</div>
            <div className="brand-sub">Placement graph</div>
          </div>
        </div>
        <nav className="nav">
          {NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => "nav-link" + (isActive ? " nav-link-active" : "")}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="sidebar-footer-title">CognoDB-backed</div>
          <div className="sidebar-footer-hint">
            Data layer: openCypher over Bolt. See README for the model.
          </div>
        </div>
      </aside>
      <main className="content scrollbar-thin">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/students" element={<Students />} />
          <Route path="/alumni" element={<Alumni />} />
          <Route path="/companies" element={<Companies />} />
          <Route path="/referral-finder" element={<ReferralFinder />} />
        </Routes>
      </main>
    </div>
  );
}
