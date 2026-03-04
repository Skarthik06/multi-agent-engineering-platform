import React, { useState, useEffect } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { TestTube, CheckCircle, XCircle, Clock, ChevronDown, Copy, Check, TrendingUp, BarChart3, Filter, Loader2, Code, Terminal, RefreshCw } from 'lucide-react';

const RadialMini = ({ value, size = 44, color }) => {
    const r = (size - 5) / 2;
    const c = 2 * Math.PI * r;
    const o = c - (value / 100) * c;
    return (
        <div style={{ position: 'relative', width: size, height: size }}>
            <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
                <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={5} />
                <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={5}
                    strokeDasharray={c} strokeDashoffset={o} strokeLinecap="round" style={{ transition: 'stroke-dashoffset 0.8s ease-out' }} />
            </svg>
            <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: size * 0.26, fontWeight: 800, color }}>{value}%</div>
        </div>
    );
};

const TestRuns = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('all');
    const [expandedId, setExpandedId] = useState(null);
    const [copied, setCopied] = useState(false);
    const [refreshing, setRefreshing] = useState(false);

    const fetchRuns = async (showRefresh = false) => {
        if (showRefresh) setRefreshing(true);
        try {
            const res = await api.get('/test-runs?limit=50');
            setData(res.data);
        } catch (err) { console.error(err); }
        setLoading(false);
        setRefreshing(false);
    };

    useEffect(() => { fetchRuns(); }, []);

    const copyCode = (text) => { navigator.clipboard.writeText(text); setCopied(true); setTimeout(() => setCopied(false), 2000); };

    const summary = data?.summary || {};
    const allRuns = data?.runs || [];
    const runs = filter === 'all' ? allRuns : allRuns.filter(r => r.status === filter);
    const passColor = '#22c55e';
    const failColor = '#ef4444';
    const prColor = summary.overall_pass_rate >= 80 ? passColor : summary.overall_pass_rate >= 50 ? '#f59e0b' : failColor;

    if (loading) return (
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
            <Loader2 size={32} color="var(--accent)" style={{ animation: 'spin 1.5s linear infinite' }} />
        </div>
    );

    return (
        <div>
            <div className="page-header">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
                    <div>
                        <h1>Test Runs</h1>
                        <p>Automated test results from QA Agent — LLM-generated test suites</p>
                    </div>
                    <button className="btn-secondary" onClick={() => fetchRuns(true)} disabled={refreshing} style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                        <RefreshCw size={14} style={{ animation: refreshing ? 'spin 1s linear infinite' : 'none' }} />
                        {refreshing ? 'Refreshing...' : 'Refresh'}
                    </button>
                </div>
            </div>

            {/* ===== Summary Stats ===== */}
            {allRuns.length > 0 && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
                    {/* Pass Rate Radial */}
                    <motion.div className="glass-panel" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}
                        initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}>
                        <RadialMini value={summary.overall_pass_rate || 0} size={64} color={prColor} />
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.4rem' }}>Pass Rate</span>
                    </motion.div>

                    {[
                        { label: 'Total Runs', value: summary.total_runs || 0, icon: TestTube, color: '#a855f7' },
                        { label: 'Passed', value: summary.total_passed || 0, icon: CheckCircle, color: passColor },
                        { label: 'Failed', value: summary.total_failed || 0, icon: XCircle, color: failColor },
                        { label: 'Total Tests', value: (summary.total_passed || 0) + (summary.total_failed || 0), icon: BarChart3, color: '#3b82f6' },
                    ].map((stat, i) => {
                        const Icon = stat.icon;
                        return (
                            <motion.div key={stat.label} className="glass-panel" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}
                                initial={{ y: 15, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: 0.05 * (i + 1) }}>
                                <Icon size={20} color={stat.color} style={{ marginBottom: '0.4rem' }} />
                                <span style={{ fontSize: '1.4rem', fontWeight: 800, color: stat.color }}>{stat.value}</span>
                                <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>{stat.label}</span>
                            </motion.div>
                        );
                    })}
                </div>
            )}

            {/* ===== Pass / Fail Distribution Bar ===== */}
            {allRuns.length > 0 && (
                <motion.div className="glass-panel" style={{ padding: '1rem 1.5rem', marginBottom: '1.5rem' }}
                    initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.2 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                            <TrendingUp size={14} /> Test Distribution
                        </span>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                            {summary.total_passed} passed / {summary.total_failed} failed
                        </span>
                    </div>
                    <div style={{ display: 'flex', height: 10, borderRadius: 5, overflow: 'hidden', background: 'rgba(255,255,255,0.04)' }}>
                        <motion.div style={{ height: '100%', background: passColor }}
                            initial={{ width: 0 }} animate={{ width: `${summary.overall_pass_rate || 0}%` }} transition={{ duration: 0.8 }} />
                        <motion.div style={{ height: '100%', background: failColor }}
                            initial={{ width: 0 }} animate={{ width: `${100 - (summary.overall_pass_rate || 0)}%` }} transition={{ duration: 0.8, delay: 0.2 }} />
                    </div>
                </motion.div>
            )}

            {/* ===== Filter Tabs ===== */}
            {allRuns.length > 0 && (
                <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.25rem', alignItems: 'center' }}>
                    <Filter size={14} color="var(--text-muted)" />
                    {[
                        { key: 'all', label: `All (${allRuns.length})` },
                        { key: 'passed', label: `Passed (${allRuns.filter(r => r.status === 'passed').length})`, color: passColor },
                        { key: 'failed', label: `Failed (${allRuns.filter(r => r.status === 'failed').length})`, color: failColor },
                    ].map(f => (
                        <button key={f.key} onClick={() => setFilter(f.key)}
                            style={{
                                padding: '0.35rem 0.85rem', borderRadius: '8px', fontSize: '0.75rem', fontWeight: filter === f.key ? 700 : 400,
                                border: `1px solid ${filter === f.key ? (f.color || 'var(--accent)') : 'var(--border-color)'}`,
                                background: filter === f.key ? `${f.color || 'var(--accent)'}15` : 'transparent',
                                color: filter === f.key ? (f.color || 'var(--accent)') : 'var(--text-muted)', cursor: 'pointer', transition: '0.15s',
                            }}>
                            {f.label}
                        </button>
                    ))}
                </div>
            )}

            {/* ===== Run Cards ===== */}
            {runs.length === 0 && !loading && (
                <motion.div className="glass-panel" style={{ padding: '4rem', textAlign: 'center' }} initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                    <TestTube size={56} color="var(--text-muted)" style={{ marginBottom: '1.5rem' }} />
                    <h3 style={{ fontSize: '1.1rem', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>
                        {allRuns.length > 0 ? 'No matching test runs' : 'No test runs yet'}
                    </h3>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', maxWidth: '400px', margin: '0 auto' }}>
                        {allRuns.length > 0
                            ? 'Try a different filter to see more results.'
                            : 'Submit code for testing in the Agent Console → Test Generator tab to generate your first test run.'}
                    </p>
                </motion.div>
            )}

            {runs.map((run, i) => {
                const isExpanded = expandedId === run.id;
                const statusColor = run.status === 'passed' ? passColor : failColor;

                return (
                    <motion.div key={run.id} className="glass-panel"
                        style={{ padding: 0, marginBottom: '0.75rem', overflow: 'hidden', borderLeft: `3px solid ${statusColor}` }}
                        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }}>

                        {/* Row Header */}
                        <div onClick={() => setExpandedId(isExpanded ? null : run.id)}
                            style={{ padding: '0.8rem 1.25rem', display: 'flex', alignItems: 'center', gap: '1rem', cursor: 'pointer' }}>

                            {/* Status Icon */}
                            <div style={{ width: 32, height: 32, borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: `${statusColor}15`, flexShrink: 0 }}>
                                {run.status === 'passed' ? <CheckCircle size={16} color={statusColor} /> : <XCircle size={16} color={statusColor} />}
                            </div>

                            {/* Info */}
                            <div style={{ flex: 1, minWidth: 0 }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>Test Run #{run.id}</span>
                                    <span style={{ fontSize: '0.65rem', padding: '1px 6px', borderRadius: '4px', background: `${statusColor}18`, color: statusColor, fontWeight: 600, textTransform: 'uppercase' }}>{run.status}</span>
                                    <span style={{ fontSize: '0.68rem', color: 'var(--text-muted)', fontFamily: 'monospace' }}>{run.repository}</span>
                                </div>
                                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.15rem', display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                                    <span><Clock size={10} style={{ verticalAlign: 'middle', marginRight: 3 }} />{run.created_at ? new Date(run.created_at).toLocaleString() : '-'}</span>
                                    <span style={{ color: 'var(--text-muted)' }}>{run.language}</span>
                                </div>
                            </div>

                            {/* Quick Stats */}
                            <div style={{ display: 'flex', gap: '1.25rem', alignItems: 'center', flexShrink: 0 }}>
                                <div style={{ textAlign: 'center' }}>
                                    <span style={{ fontSize: '1rem', fontWeight: 700, color: passColor }}>{run.passed}</span>
                                    <span style={{ display: 'block', fontSize: '0.6rem', color: 'var(--text-muted)' }}>PASSED</span>
                                </div>
                                <div style={{ textAlign: 'center' }}>
                                    <span style={{ fontSize: '1rem', fontWeight: 700, color: run.failed > 0 ? failColor : 'var(--text-muted)' }}>{run.failed}</span>
                                    <span style={{ display: 'block', fontSize: '0.6rem', color: 'var(--text-muted)' }}>FAILED</span>
                                </div>
                                <div style={{ textAlign: 'center' }}>
                                    <span style={{ fontSize: '1rem', fontWeight: 700, color: run.pass_rate >= 80 ? passColor : run.pass_rate >= 50 ? '#f59e0b' : failColor }}>{run.pass_rate}%</span>
                                    <span style={{ display: 'block', fontSize: '0.6rem', color: 'var(--text-muted)' }}>RATE</span>
                                </div>
                                <div style={{ textAlign: 'center' }}>
                                    <span style={{ fontSize: '1rem', fontWeight: 700, color: '#3b82f6' }}>{run.total}</span>
                                    <span style={{ display: 'block', fontSize: '0.6rem', color: 'var(--text-muted)' }}>TOTAL</span>
                                </div>
                                <ChevronDown size={16} color="var(--text-muted)" style={{ transform: isExpanded ? 'rotate(180deg)' : 'none', transition: '0.2s' }} />
                            </div>
                        </div>

                        {/* Expanded Details */}
                        <AnimatePresence>
                            {isExpanded && (
                                <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
                                    style={{ overflow: 'hidden', borderTop: '1px solid var(--border-color)' }}>
                                    <div style={{ padding: '1rem 1.25rem' }}>
                                        <div style={{ display: 'grid', gridTemplateColumns: run.test_code ? '1fr 1fr' : '1fr', gap: '1rem' }}>
                                            {/* Generated Test Code */}
                                            {run.test_code && (
                                                <div>
                                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                                                        <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                                                            <Code size={13} /> Generated Test Code
                                                        </span>
                                                        <button onClick={(e) => { e.stopPropagation(); copyCode(run.test_code); }}
                                                            style={{ padding: '2px 8px', borderRadius: '4px', fontSize: '0.68rem', border: '1px solid var(--border-color)', background: 'transparent', color: 'var(--text-muted)', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '3px' }}>
                                                            {copied ? <><Check size={10} /> Copied</> : <><Copy size={10} /> Copy</>}
                                                        </button>
                                                    </div>
                                                    <div style={{ borderRadius: '8px', overflow: 'hidden', border: '1px solid #30363d' }}>
                                                        <div style={{ padding: '0.3rem 0.8rem', background: '#161b22', borderBottom: '1px solid #30363d', fontSize: '0.65rem', color: '#8b949e' }}>PYTHON</div>
                                                        <pre style={{ background: '#0d1117', padding: '0.75rem', fontSize: '0.72rem', lineHeight: '1.6', fontFamily: "'JetBrains Mono', monospace", overflowX: 'auto', maxHeight: '300px', color: '#c9d1d9', margin: 0 }}>
                                                            {run.test_code}
                                                        </pre>
                                                    </div>
                                                </div>
                                            )}

                                            {/* Execution Output */}
                                            {run.execution_output && (
                                                <div>
                                                    <span style={{ display: 'flex', alignItems: 'center', gap: '0.3rem', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                                                        <Terminal size={13} /> Execution Output
                                                    </span>
                                                    <div style={{ borderRadius: '8px', overflow: 'hidden', border: '1px solid #30363d' }}>
                                                        <div style={{ padding: '0.3rem 0.8rem', background: '#161b22', borderBottom: '1px solid #30363d', fontSize: '0.65rem', color: '#8b949e', display: 'flex', justifyContent: 'space-between' }}>
                                                            <span>TERMINAL</span>
                                                            <span style={{ color: statusColor }}>{run.status === 'passed' ? '● Exit 0' : '● Exit 1'}</span>
                                                        </div>
                                                        <pre style={{ background: '#0d1117', padding: '0.75rem', fontSize: '0.72rem', lineHeight: '1.6', fontFamily: "'JetBrains Mono', monospace", overflowX: 'auto', maxHeight: '300px', color: run.status === 'passed' ? '#7ee787' : '#ffa198', margin: 0 }}>
                                                            {run.execution_output}
                                                        </pre>
                                                    </div>
                                                </div>
                                            )}

                                            {/* Fallback if no code or output */}
                                            {!run.test_code && !run.execution_output && (
                                                <div style={{ padding: '1.5rem', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem' }}>
                                                    <Code size={24} style={{ marginBottom: '0.5rem', opacity: 0.4 }} />
                                                    <p>No test code or execution details available for this run.</p>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                </motion.div>
                            )}
                        </AnimatePresence>
                    </motion.div>
                );
            })}
        </div>
    );
};

export default TestRuns;
