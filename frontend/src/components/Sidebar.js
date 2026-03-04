import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
    LayoutDashboard, Terminal, Layers, FolderKanban, FlaskConical,
    LogOut, Zap, Shield, TestTube, ScrollText, Brain
} from 'lucide-react';

const navSections = [
    {
        label: 'Core',
        items: [
            { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
            { path: '/console', label: 'Agent Console', icon: Terminal },
            { path: '/projects', label: 'Projects', icon: Layers },
            { path: '/jira', label: 'Jira Integrator', icon: FolderKanban },
        ]
    },
    {
        label: 'Results',
        items: [
            { path: '/reviews', label: 'Code Reviews', icon: Shield },
            { path: '/test-runs', label: 'Test Runs', icon: TestTube },
            { path: '/evaluation', label: 'Evaluation', icon: FlaskConical },
        ]
    },
    {
        label: 'System',
        items: [
            { path: '/knowledge', label: 'Knowledge Base', icon: Brain },
            { path: '/audit', label: 'Audit Log', icon: ScrollText },
        ]
    }
];

const Sidebar = () => {
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <aside className="sidebar">
            <div className="sidebar-brand">
                <Zap size={22} color="var(--accent-primary)" />
                <h2>Major SK</h2>
            </div>

            <nav className="sidebar-nav">
                {navSections.map(section => (
                    <div key={section.label} className="sidebar-section">
                        <p className="sidebar-section-label">{section.label}</p>
                        {section.items.map(item => (
                            <NavLink
                                key={item.path}
                                to={item.path}
                                className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
                            >
                                <item.icon size={18} />
                                {item.label}
                            </NavLink>
                        ))}
                    </div>
                ))}
            </nav>

            <div className="sidebar-footer">
                <div className="sidebar-user">
                    <div className="avatar">
                        {user?.username?.charAt(0).toUpperCase()}
                    </div>
                    <div>
                        <div style={{ fontSize: '0.8rem', fontWeight: 500 }}>{user?.username}</div>
                        <span className={`role-badge ${user?.role}`}>{user?.role}</span>
                    </div>
                </div>
                <button onClick={handleLogout} className="btn-danger" title="Logout">
                    <LogOut size={16} />
                </button>
            </div>
        </aside>
    );
};

export default Sidebar;
