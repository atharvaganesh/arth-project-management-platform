import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
export default function AppLayout() {
  const { user, logout } = useAuth(); const navigate = useNavigate();
  const signOut = async () => { await logout(); navigate('/login'); };
  return <div className="app-shell">
    <aside className="sidebar"><div className="brand"><span className="brand-mark">A</span><span>ARTH<span className="brand-sub">Project Management Platform</span></span></div>
      <div className="nav-label">WORKSPACE</div><nav className="nav-links"><NavLink to="/dashboard">◫ <span>Dashboard</span></NavLink><NavLink to="/projects">▦ <span>Projects</span></NavLink><NavLink to="/my-tasks">☷ <span>My Tasks</span></NavLink></nav>
      <div className="sidebar-bottom"><div className="avatar">{user?.name?.slice(0,1)?.toUpperCase()}</div><div className="user-meta"><strong>{user?.name}</strong><small>{user?.email}</small></div><button className="icon-button" title="Sign out" onClick={signOut}>↗</button></div>
    </aside>
    <main className="main-area"><header className="topbar"><div><span className="eyebrow">WORK MANAGEMENT</span><strong>Workspace</strong></div><div className="topbar-right"><span className="online-dot"/> <span>Signed in as {user?.name}</span></div></header><div className="page-wrap"><Outlet /></div></main>
  </div>;
}
