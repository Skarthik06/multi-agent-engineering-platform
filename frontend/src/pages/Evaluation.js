import React, { useState } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { Play, FlaskConical, Loader2, CheckCircle, XCircle, Clock, BarChart3, Shield, TestTube, Layers, ChevronDown, TrendingUp, Award, AlertTriangle, Zap } from 'lucide-react';

const CATEGORY_META = {
    security: { label: 'Security', icon: Shield, color: '#ef4444' },
    quality: { label: 'Quality', icon: TestTube, color: '#a855f7' },
    planning: { label: 'Planning', icon: Layers, color: '#3b82f6' },
};

const RadialScore = ({ score, size = 120, strokeWidth = 10 }) => {
    const radius = (size - strokeWidth) / 2;
    const circumference = 2 * Math.PI * radius;
    const offset = circumference - (score / 100) * circumference;
    const color = score >= 70 ? '#22c55e' : score >= 40 ? '#f59e0b' : '#ef4444';

    return (
        <div style={{ position: 'relative', width: size, height: size }}>
            <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
                <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={strokeWidth} />
                <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke={color} strokeWidth={strokeWidth}
                    strokeDasharray={circumference} strokeDashoffset={offset} strokeLinecap="round"
                    style={{ transition: 'stroke-dashoffset 1s ease-out' }} />
            </svg>
            <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                <span style={{ fontSize: size * 0.28, fontWeight: 800, color }}>{score}</span>
                <span style={{ fontSize: size * 0.1, color: 'var(--text-muted)', marginTop: -2 }}>/ 100</span>
            </div>
        </div>
    );
};

const MetricBadge = ({ label, value, type = 'default' }) => {
    const isBoolean = typeof value === 'boolean';
    return (
        <div style={{ padding: '0.5rem 0.75rem', borderRadius: '8px', background: 'var(--bg-primary)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'capitalize' }}>{label.replace(/_/g, ' ')}</span>
            <span style={{
                fontSize: '0.78rem', fontWeight: 600,
                color: isBoolean ? (value ? '#22c55e' : '#ef4444') : type === 'score' ? '#a855f7' : 'var(--text-primary)',
            }}>
                {isBoolean ? (value ? '✅ Yes' : '❌ No') : String(value)}
            </span>
        </div>
    );
};

const ExperimentCard = ({ experiment, delay }) => {
    const [expanded, setExpanded] = useState(false);
    const score = experiment.metrics?.score ?? 0;
    const color = score >= 70 ? '#22c55e' : score >= 40 ? '#f59e0b' : '#ef4444';
    const catMeta = CATEGORY_META[experiment.category] || { label: experiment.category, icon: FlaskConical, color: '#6b7280' };
    const CatIcon = catMeta.icon;

    const metricEntries = Object.entries(experiment.metrics || {}).filter(([k]) => k !== 'score');

    return (
        <motion.div className="glass-panel" style={{ padding: 0, overflow: 'hidden' }}
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay }}>

            {/* Card Header */}
            <div style={{ padding: '1.25rem 1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-color)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <div style={{ width: 36, height: 36, borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: `${catMeta.color}15` }}>
                        <CatIcon size={18} color={catMeta.color} />
                    </div>
                    <div>
                        <h4 style={{ fontSize: '0.9rem', fontWeight: 600, marginBottom: '0.15rem' }}>{experiment.experiment}</h4>
                        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                            <span style={{ fontSize: '0.65rem', padding: '1px 6px', borderRadius: '4px', background: `${catMeta.color}18`, color: catMeta.color, fontWeight: 600, textTransform: 'uppercase' }}>{catMeta.label}</span>
                            {experiment.duration && <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '2px' }}><Clock size={10} /> {experiment.duration}s</span>}
                        </div>
                    </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <span className={`status-badge ${experiment.status === 'success' ? 'completed' : 'failed'}`}>{experiment.status}</span>
                    <div style={{ fontSize: '1.8rem', fontWeight: 800, color, lineHeight: 1 }}>{score}</div>
                </div>
            </div>

            {/* Score Bar */}
            <div style={{ height: 4, background: 'rgba(255,255,255,0.04)' }}>
                <motion.div style={{ height: '100%', background: color, borderRadius: '0 2px 2px 0' }}
                    initial={{ width: 0 }} animate={{ width: `${score}%` }} transition={{ delay: delay + 0.2, duration: 0.8 }} />
            </div>

            {/* Metric Preview (always visible) */}
            <div style={{ padding: '0.75rem 1.5rem', display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem' }}>
                {metricEntries.slice(0, 3).map(([key, val]) => (
                    <MetricBadge key={key} label={key} value={val} />
                ))}
            </div>

            {/* Expand Toggle */}
            {metricEntries.length > 3 && (
                <>
                    <button onClick={() => setExpanded(!expanded)}
                        style={{ width: '100%', padding: '0.5rem', fontSize: '0.72rem', color: 'var(--text-muted)', background: 'rgba(255,255,255,0.02)', border: 'none', borderTop: '1px solid var(--border-color)', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.3rem' }}>
                        <ChevronDown size={12} style={{ transform: expanded ? 'rotate(180deg)' : 'none', transition: '0.2s' }} />
                        {expanded ? 'Show Less' : `Show All ${metricEntries.length} Metrics`}
                    </button>
                    <AnimatePresence>
                        {expanded && (
                            <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
                                style={{ overflow: 'hidden', padding: '0 1.5rem' }}>
                                <div style={{ paddingBottom: '1rem', display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.4rem' }}>
                                    {metricEntries.slice(3).map(([key, val]) => (
                                        <MetricBadge key={key} label={key} value={val} />
                                    ))}
                                </div>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </>
            )}
        </motion.div>
    );
};

const Evaluation = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [elapsed, setElapsed] = useState(0);

    const runEvaluation = async () => {
        setLoading(true);
        setError(null);
        setData(null);
        setElapsed(0);

        const timer = setInterval(() => setElapsed(prev => prev + 1), 1000);

        try {
            const res = await api.post('/evaluate');
            setData(res.data);
        } catch (err) {
            setError(err.response?.data?.detail || 'Evaluation failed');
        }
        clearInterval(timer);
        setLoading(false);
    };

    const summary = data?.summary || {};
    const experiments = data?.experiments || [];

    return (
        <div>
            <div className="page-header">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
                    <div>
                        <h1>Evaluation Suite</h1>
                        <p>Automated benchmarking of AI agent capabilities</p>
                    </div>
                    <button className="btn-primary" onClick={runEvaluation} disabled={loading} style={{ padding: '0.7rem 1.5rem' }}>
                        {loading ? <><Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} /> Running...</> : <><Play size={16} /> Run Full Suite</>}
                    </button>
                </div>
            </div>

            {/* Error */}
            {error && (
                <div className="glass-panel" style={{ padding: '1rem', borderColor: 'var(--danger)', marginBottom: '1.5rem' }}>
                    <p style={{ color: 'var(--danger)', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}><XCircle size={16} /> {error}</p>
                </div>
            )}

            {/* Loading State with live timer */}
            {loading && (
                <motion.div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }} initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                    <div style={{ marginBottom: '1.5rem' }}>
                        <Loader2 size={40} color="var(--accent)" style={{ animation: 'spin 1.5s linear infinite', margin: '0 auto' }} />
                    </div>
                    <h3 style={{ fontSize: '1.1rem', marginBottom: '0.5rem' }}>Running Evaluation Suite</h3>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1rem' }}>Testing agents with real LLM calls — each experiment triggers a full analysis cycle</p>

                    {/* Live Timer */}
                    <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', padding: '0.5rem 1.25rem', borderRadius: '8px', background: 'rgba(168,85,247,0.1)', border: '1px solid rgba(168,85,247,0.2)' }}>
                        <Clock size={14} color="#a855f7" />
                        <span style={{ fontSize: '1.1rem', fontWeight: 700, fontFamily: "'JetBrains Mono', monospace", color: '#a855f7' }}>{elapsed}s</span>
                    </div>

                    {/* Progress Stages */}
                    <div style={{ display: 'flex', justifyContent: 'center', gap: '2rem', marginTop: '1.5rem' }}>
                        {[
                            { label: 'Security Scan', icon: Shield, color: '#ef4444', active: elapsed >= 0 },
                            { label: 'Test Generation', icon: TestTube, color: '#a855f7', active: elapsed >= 8 },
                            { label: 'Sprint Planning', icon: Layers, color: '#3b82f6', active: elapsed >= 16 },
                        ].map(stage => {
                            const Icon = stage.icon;
                            return (
                                <div key={stage.label} style={{ textAlign: 'center', opacity: stage.active ? 1 : 0.3, transition: '0.5s' }}>
                                    <div style={{ width: 40, height: 40, borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 0.5rem', background: `${stage.color}15`, border: stage.active ? `2px solid ${stage.color}` : '2px solid transparent' }}>
                                        <Icon size={18} color={stage.color} />
                                    </div>
                                    <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{stage.label}</span>
                                </div>
                            );
                        })}
                    </div>
                </motion.div>
            )}

            {/* Results Dashboard */}
            {data && (
                <>
                    {/* Summary Row */}
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr 1fr', gap: '1rem', marginBottom: '1.5rem' }}>
                        {/* Overall Score */}
                        <motion.div className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gridColumn: 'span 1' }}
                            initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}>
                            <RadialScore score={summary.avg_score || 0} size={100} />
                            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>Average Score</p>
                        </motion.div>

                        {/* Stats Cards */}
                        {[
                            { label: 'Experiments', value: summary.total_experiments || 0, icon: FlaskConical, color: '#a855f7' },
                            { label: 'Passed', value: summary.passed || 0, icon: CheckCircle, color: '#22c55e' },
                            { label: 'Failed', value: summary.failed || 0, icon: XCircle, color: '#ef4444' },
                            { label: 'Duration', value: `${summary.suite_duration || 0}s`, icon: Zap, color: '#f59e0b' },
                        ].map((stat, i) => {
                            const Icon = stat.icon;
                            return (
                                <motion.div key={stat.label} className="glass-panel" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}
                                    initial={{ y: 15, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: 0.1 * (i + 1) }}>
                                    <Icon size={22} color={stat.color} style={{ marginBottom: '0.5rem' }} />
                                    <span style={{ fontSize: '1.5rem', fontWeight: 800, color: stat.color }}>{stat.value}</span>
                                    <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>{stat.label}</span>
                                </motion.div>
                            );
                        })}
                    </div>

                    {/* Category Breakdown Bar */}
                    <motion.div className="glass-panel" style={{ padding: '1.25rem 1.5rem', marginBottom: '1.5rem' }}
                        initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }}>
                        <h3 style={{ fontSize: '0.85rem', marginBottom: '1rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <BarChart3 size={16} /> Score by Category
                        </h3>
                        <div style={{ display: 'flex', gap: '1.5rem' }}>
                            {experiments.map((exp, i) => {
                                const catMeta = CATEGORY_META[exp.category] || { label: exp.category, color: '#6b7280' };
                                const s = exp.metrics?.score ?? 0;
                                return (
                                    <div key={i} style={{ flex: 1 }}>
                                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.4rem' }}>
                                            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{catMeta.label}</span>
                                            <span style={{ fontSize: '0.75rem', fontWeight: 700, color: catMeta.color }}>{s}%</span>
                                        </div>
                                        <div style={{ height: 8, borderRadius: 4, background: 'rgba(255,255,255,0.04)' }}>
                                            <motion.div style={{ height: '100%', borderRadius: 4, background: catMeta.color }}
                                                initial={{ width: 0 }} animate={{ width: `${s}%` }} transition={{ delay: 0.4 + i * 0.15, duration: 0.6 }} />
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    </motion.div>

                    {/* Experiment Cards */}
                    <h3 style={{ fontSize: '0.9rem', marginBottom: '1rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Award size={16} /> Detailed Results
                    </h3>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(380px, 1fr))', gap: '1rem' }}>
                        {experiments.map((exp, i) => (
                            <ExperimentCard key={exp.experiment} experiment={exp} delay={0.5 + i * 0.1} />
                        ))}
                    </div>
                </>
            )}

            {/* Empty State */}
            {!data && !loading && (
                <motion.div className="glass-panel" style={{ padding: '4rem', textAlign: 'center' }} initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                    <FlaskConical size={56} color="var(--text-muted)" style={{ marginBottom: '1.5rem' }} />
                    <h3 style={{ fontSize: '1.1rem', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>AI Agent Evaluation Suite</h3>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem', maxWidth: '500px', margin: '0 auto 1.5rem' }}>
                        Run automated benchmarks that test each agent with real inputs and grade their output quality using structured evaluation criteria.
                    </p>
                    <div style={{ display: 'flex', justifyContent: 'center', gap: '2rem' }}>
                        {Object.entries(CATEGORY_META).map(([key, meta]) => {
                            const Icon = meta.icon;
                            return (
                                <div key={key} style={{ textAlign: 'center' }}>
                                    <div style={{ width: 48, height: 48, borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 0.5rem', background: `${meta.color}12`, border: `1px solid ${meta.color}30` }}>
                                        <Icon size={22} color={meta.color} />
                                    </div>
                                    <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{meta.label}</span>
                                </div>
                            );
                        })}
                    </div>
                </motion.div>
            )}
        </div>
    );
};

export default Evaluation;
