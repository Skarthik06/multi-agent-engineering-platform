import React, { useEffect, useState } from 'react';
import api from '../api';
import { useNavigate } from 'react-router-dom';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { motion } from 'framer-motion';
import { Activity, Shield, Users, Layers, Terminal, ArrowRight, TestTube, Brain, FolderKanban } from 'lucide-react';

const StatCard = ({ title, value, icon: Icon, color, delay }) => (
    <motion.div
        className="glass-panel stat-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay }}
    >
        <div className="stat-info">
            <p>{title}</p>
            <h3>{value}</h3>
        </div>
        <div className="stat-icon" style={{ background: color }}>
            <Icon size={22} color="white" />
        </div>
    </motion.div>
);

const Dashboard = () => {
    const navigate = useNavigate();
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);

    const [coverageData, setCoverageData] = useState([]);
    const [riskData, setRiskData] = useState([]);
    const [tokenData, setTokenData] = useState([]);

    useEffect(() => {
        api.get('/dashboard/stats').then(res => {
            setStats(res.data);
            setLoading(false);
        }).catch(() => setLoading(false));

        api.get('/analytics/coverage-trend').then(res => setCoverageData(res.data)).catch(console.error);
        api.get('/analytics/risk-trend').then(res => setRiskData(res.data)).catch(console.error);
        api.get('/analytics/tokens/timeline').then(res => setTokenData(res.data)).catch(console.error);
    }, []);

    if (loading) {
        return <div style={{ textAlign: 'center', padding: '3rem' }}><span className="spinner" /></div>;
    }

    const s = stats || {};

    return (
        <div>
            <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                    <h1>Dashboard</h1>
                    <p>Engineering Intelligence Overview</p>
                </div>
                <button className="btn-primary" onClick={() => navigate('/console')}>
                    <Terminal size={16} /> Open Console
                </button>
            </div>

            {/* Stats Grid */}
            <div className="grid-dashboard" style={{ marginBottom: '2rem' }}>
                <StatCard title="Projects" value={s.total_projects || 0} icon={Layers} color="var(--accent-primary)" delay={0} />
                <StatCard title="Open Stories" value={s.open_stories || 0} icon={Activity} color="var(--accent-secondary)" delay={0.05} />
                <StatCard title="Agent Runs" value={s.total_executions || 0} icon={Users} color="var(--warning)" delay={0.1} />
                <StatCard title="Code Reviews" value={s.total_reviews || 0} icon={Shield} color="var(--success)" delay={0.15} />
                <StatCard title="Test Runs" value={s.total_test_runs || 0} icon={TestTube} color="var(--danger)" delay={0.2} />
                <StatCard title="Avg Coverage" value={`${s.avg_coverage || 0}%`} icon={Brain} color="#8b5cf6" delay={0.25} />
            </div>

            {/* Charts Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem', marginBottom: '2rem' }}>

                {/* Coverage Trend */}
                <motion.div className="glass-panel" style={{ padding: '1.5rem' }} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}>
                    <h3 style={{ fontSize: '1rem', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <TestTube size={18} color="var(--accent-primary)" /> Code Coverage Trend (%)
                    </h3>
                    <div style={{ height: '250px' }}>
                        {coverageData.length > 0 ? (
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={coverageData}>
                                    <XAxis dataKey="date" stroke="var(--text-muted)" fontSize={12} tickFormatter={(tick) => tick.substring(5)} />
                                    <YAxis stroke="var(--text-muted)" fontSize={12} domain={[0, 100]} />
                                    <Tooltip contentStyle={{ backgroundColor: 'var(--bg-secondary)', border: '1px solid var(--border-color)', borderRadius: '8px' }} />
                                    <Bar dataKey="coverage" fill="var(--accent-primary)" radius={[4, 4, 0, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                        ) : (
                            <div className="empty-state">No coverage data yet</div>
                        )}
                    </div>
                </motion.div>

                {/* Risk Trend */}
                <motion.div className="glass-panel" style={{ padding: '1.5rem' }} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35 }}>
                    <h3 style={{ fontSize: '1rem', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Shield size={18} color="var(--danger)" /> Code Review Issues
                    </h3>
                    <div style={{ height: '250px' }}>
                        {riskData.length > 0 ? (
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={riskData}>
                                    <XAxis dataKey="date" stroke="var(--text-muted)" fontSize={12} tickFormatter={(tick) => tick.substring(5)} />
                                    <YAxis stroke="var(--text-muted)" fontSize={12} />
                                    <Tooltip contentStyle={{ backgroundColor: 'var(--bg-secondary)', border: '1px solid var(--border-color)', borderRadius: '8px' }} />
                                    <Bar dataKey="total_issues" fill="var(--danger)" radius={[4, 4, 0, 0]} name="Total Issues" />
                                    <Bar dataKey="critical" fill="#ef4444" radius={[4, 4, 0, 0]} name="Critical" />
                                </BarChart>
                            </ResponsiveContainer>
                        ) : (
                            <div className="empty-state">No review data yet</div>
                        )}
                    </div>
                </motion.div>

                {/* Token Cost Trend */}
                <motion.div className="glass-panel" style={{ padding: '1.5rem' }} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }}>
                    <h3 style={{ fontSize: '1rem', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Brain size={18} color="var(--success)" /> Daily LLM Cost (USD)
                    </h3>
                    <div style={{ height: '250px' }}>
                        {tokenData.length > 0 ? (
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={tokenData}>
                                    <XAxis dataKey="date" stroke="var(--text-muted)" fontSize={12} tickFormatter={(tick) => tick.substring(5)} />
                                    <YAxis stroke="var(--text-muted)" fontSize={12} />
                                    <Tooltip contentStyle={{ backgroundColor: 'var(--bg-secondary)', border: '1px solid var(--border-color)', borderRadius: '8px' }} formatter={(value) => `$${value.toFixed(4)}`} />
                                    <Bar dataKey="cost" fill="var(--success)" radius={[4, 4, 0, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                        ) : (
                            <div className="empty-state">No token usage data yet</div>
                        )}
                    </div>
                </motion.div>

                {/* Legacy Velocity Chart & Quick Actions (Combined) */}
                <motion.div className="glass-panel" style={{ padding: '1.5rem' }} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.45 }}>
                    <h3 style={{ fontSize: '1rem', marginBottom: '1rem' }}>Quick Actions</h3>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                        {[
                            { label: 'Plan Sprint', icon: Layers, path: '/console' },
                            { label: 'Review Code', icon: Shield, path: '/reviews' },
                            { label: 'Test Runs', icon: TestTube, path: '/test-runs' },
                            { label: 'Agent Executions', icon: Terminal, path: '/executions' },
                            { label: 'Knowledge Base', icon: Brain, path: '/knowledge' },
                        ].map(item => (
                            <button key={item.label} className="btn-secondary" onClick={() => navigate(item.path)}
                                style={{ justifyContent: 'space-between', width: '100%' }}>
                                <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <item.icon size={14} /> {item.label}
                                </span>
                                <ArrowRight size={14} />
                            </button>
                        ))}
                    </div>
                </motion.div>
            </div>
        </div>
    );
};

export default Dashboard;
