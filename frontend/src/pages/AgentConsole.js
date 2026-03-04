import React, { useState, useEffect } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { Shield, TestTube, Layers, Plug, Loader2, Copy, Check, Clock, AlertTriangle, CheckCircle, XCircle, ChevronDown, Lock, Zap, Award, Lightbulb, TrendingUp, Cpu, BookOpen, Eye } from 'lucide-react';

const AGENTS = [
    { key: 'code-review', label: 'Code Review', icon: Shield, color: '#ef4444', bg: 'rgba(239,68,68,0.1)', dbName: 'code_review' },
    { key: 'qa', label: 'Test Generator', icon: TestTube, color: '#a855f7', bg: 'rgba(168,85,247,0.1)', dbName: 'qa' },
    { key: 'scrum-planner', label: 'Scrum Planner', icon: Layers, color: '#3b82f6', bg: 'rgba(59,130,246,0.1)', dbName: 'scrum_master' },
    { key: 'api-integration', label: 'API Integration', icon: Plug, color: '#22c55e', bg: 'rgba(34,197,94,0.1)', dbName: 'api_integration' },
];

// CodeEditor must be defined OUTSIDE AgentConsole to prevent React remounting on every keystroke
const CodeEditor = ({ value, onChange, placeholder, language = 'python' }) => {
    const lines = (value || '').split('\n');
    return (
        <div style={{ position: 'relative', borderRadius: '10px', overflow: 'hidden', border: '1px solid var(--border-color)', background: '#0d1117' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.5rem 1rem', background: '#161b22', borderBottom: '1px solid #30363d' }}>
                <div style={{ display: 'flex', gap: '6px' }}>
                    <span style={{ width: 12, height: 12, borderRadius: '50%', background: '#ff5f57' }} />
                    <span style={{ width: 12, height: 12, borderRadius: '50%', background: '#febc2e' }} />
                    <span style={{ width: 12, height: 12, borderRadius: '50%', background: '#28c840' }} />
                </div>
                <span style={{ fontSize: '0.7rem', color: '#8b949e', textTransform: 'uppercase', letterSpacing: '1px' }}>{language}</span>
            </div>
            <div style={{ display: 'flex' }}>
                <div style={{ padding: '0.75rem 0', minWidth: '48px', textAlign: 'right', userSelect: 'none', borderRight: '1px solid #21262d' }}>
                    {(value ? lines : ['']).map((_, i) => (
                        <div key={i} style={{ padding: '0 8px', fontSize: '0.75rem', lineHeight: '1.65', color: '#484f58', fontFamily: "'JetBrains Mono', monospace" }}>{i + 1}</div>
                    ))}
                </div>
                <textarea
                    value={value}
                    onChange={onChange}
                    placeholder={placeholder}
                    spellCheck="false"
                    style={{
                        flex: 1, background: 'transparent', border: 'none', outline: 'none', resize: 'vertical',
                        padding: '0.75rem 1rem', minHeight: '200px', color: '#c9d1d9', fontSize: '0.8rem',
                        lineHeight: '1.65', fontFamily: "'JetBrains Mono', 'Fira Code', monospace", tabSize: 4,
                    }}
                />
            </div>
        </div>
    );
};

const AgentConsole = () => {
    const [activeTab, setActiveTab] = useState('code-review');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);
    const [history, setHistory] = useState([]);
    const [copied, setCopied] = useState(false);
    const [expandedHistory, setExpandedHistory] = useState(null);
    const [activeSection, setActiveSection] = useState('security');

    // Code Review state
    const [reviewCode, setReviewCode] = useState('');
    const [reviewFileName, setReviewFileName] = useState('');

    // QA state
    const [qaCode, setQaCode] = useState('');
    const [qaLang, setQaLang] = useState('python');

    // Scrum state
    const [scrumFeature, setScrumFeature] = useState('');
    const [scrumVelocity, setScrumVelocity] = useState(20);

    // API state
    const [apiSpec, setApiSpec] = useState('');
    const [apiLang, setApiLang] = useState('python');

    const activeAgent = AGENTS.find(a => a.key === activeTab);

    const fetchHistory = async (agentDbName) => {
        try {
            const res = await api.get(`/agents/history?agent_name=${agentDbName}&limit=5`);
            setHistory(res.data);
        } catch (err) { console.error(err); }
    };

    useEffect(() => {
        setResult(null);
        setError(null);
        setExpandedHistory(null);
        setActiveSection('security');
        fetchHistory(activeAgent.dbName);
    }, [activeTab]);

    const copyToClipboard = (text) => {
        navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    const handleSubmit = async () => {
        setLoading(true);
        setResult(null);
        setError(null);
        try {
            let res;
            if (activeTab === 'code-review') {
                res = await api.post('/agents/code-review', { code: reviewCode, file_name: reviewFileName || 'submitted_code.py' });
            } else if (activeTab === 'qa') {
                res = await api.post('/agents/qa', { code: qaCode, language: qaLang });
            } else if (activeTab === 'scrum-planner') {
                res = await api.post('/agents/scrum-planner', { feature_description: scrumFeature, velocity: scrumVelocity });
            } else if (activeTab === 'api-integration') {
                res = await api.post('/agents/api-integration', { spec_content: apiSpec, target_language: apiLang });
            }
            setResult(res.data);
            fetchHistory(activeAgent.dbName);
        } catch (err) {
            setError(err.response?.data?.detail || 'Agent execution failed');
        }
        setLoading(false);
    };

    const isSubmitDisabled = () => {
        if (loading) return true;
        if (activeTab === 'code-review') return !reviewCode.trim();
        if (activeTab === 'qa') return !qaCode.trim();
        if (activeTab === 'scrum-planner') return !scrumFeature.trim();
        if (activeTab === 'api-integration') return !apiSpec.trim();
        return true;
    };

    // ========== RENDER: Input Panel ==========
    const renderInputPanel = () => {
        const labelStyle = { fontSize: '0.7rem', color: '#8b949e', marginBottom: '0.4rem', display: 'block', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.8px' };

        if (activeTab === 'code-review') return (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <div>
                    <label style={labelStyle}>File Name</label>
                    <input className="input-field" placeholder="e.g. main.py, auth_service.go, utils.js" value={reviewFileName} onChange={e => setReviewFileName(e.target.value)} style={{ maxWidth: '350px', fontFamily: "'JetBrains Mono', monospace", fontSize: '0.8rem' }} />
                </div>
                <div>
                    <label style={labelStyle}>Source Code</label>
                    <CodeEditor value={reviewCode} onChange={e => setReviewCode(e.target.value)} placeholder="Paste your code here for comprehensive analysis..." />
                </div>
            </div>
        );

        if (activeTab === 'qa') return (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <div>
                    <label style={labelStyle}>Language</label>
                    <select className="input-field" value={qaLang} onChange={e => setQaLang(e.target.value)} style={{ maxWidth: '200px' }}>
                        <option value="python">Python</option>
                        <option value="javascript">JavaScript</option>
                        <option value="go">Go</option>
                    </select>
                </div>
                <div>
                    <label style={labelStyle}>Source Code</label>
                    <CodeEditor value={qaCode} onChange={e => setQaCode(e.target.value)} placeholder="Paste the code you want to generate tests for..." language={qaLang} />
                </div>
            </div>
        );

        if (activeTab === 'scrum-planner') return (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <div>
                    <label style={labelStyle}>Team Velocity (Story Points per Sprint)</label>
                    <input className="input-field" type="number" min="5" max="100" value={scrumVelocity} onChange={e => setScrumVelocity(Number(e.target.value))} style={{ maxWidth: '160px' }} />
                </div>
                <div>
                    <label style={labelStyle}>Feature Description</label>
                    <textarea className="input-field" style={{ minHeight: '150px', resize: 'vertical', lineHeight: '1.6' }} placeholder="Describe the feature to plan, e.g.&#10;&#10;'Build a user authentication system with SSO login, password reset, and 2FA'" value={scrumFeature} onChange={e => setScrumFeature(e.target.value)} />
                </div>
            </div>
        );

        if (activeTab === 'api-integration') return (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <div>
                    <label style={labelStyle}>Target Language</label>
                    <select className="input-field" value={apiLang} onChange={e => setApiLang(e.target.value)} style={{ maxWidth: '200px' }}>
                        <option value="python">Python</option>
                        <option value="javascript">JavaScript</option>
                        <option value="go">Go</option>
                    </select>
                </div>
                <div>
                    <label style={labelStyle}>OpenAPI / Swagger JSON Spec</label>
                    <CodeEditor value={apiSpec} onChange={e => setApiSpec(e.target.value)} placeholder='{"openapi": "3.0.0", "info": {...}, "paths": {...}}' language="json" />
                </div>
            </div>
        );
    };

    // ========== CODE REVIEW: IDE-STYLE RESULT ==========
    const REVIEW_SECTIONS = [
        { key: 'security', label: 'Security', icon: Lock, color: '#ef4444' },
        { key: 'vulnerabilities', label: 'Vulnerabilities', icon: AlertTriangle, color: '#f97316' },
        { key: 'code_quality', label: 'Code Quality', icon: Award, color: '#a855f7' },
        { key: 'improvements', label: 'Improvements', icon: TrendingUp, color: '#3b82f6' },
        { key: 'suggestions', label: 'Suggestions', icon: Lightbulb, color: '#eab308' },
        { key: 'performance', label: 'Performance', icon: Zap, color: '#22c55e' },
        { key: 'best_practices', label: 'Best Practices', icon: BookOpen, color: '#06b6d4' },
        { key: 'architecture', label: 'Architecture', icon: Cpu, color: '#8b5cf6' },
    ];

    const severityColor = (sev) => {
        const m = { critical: '#dc2626', high: '#ef4444', medium: '#f59e0b', low: '#3b82f6', info: '#6b7280', none: '#22c55e' };
        return m[sev] || '#6b7280';
    };

    const gradeColor = (g) => {
        const m = { A: '#22c55e', B: '#84cc16', C: '#eab308', D: '#f97316', F: '#ef4444' };
        return m[g] || '#6b7280';
    };

    const renderCodeReviewResult = () => {
        const review = result?.review;
        if (!review && result?.raw_review) {
            return <pre style={{ whiteSpace: 'pre-wrap', fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: '1.6' }}>{result.raw_review}</pre>;
        }
        if (!review) return null;

        const secData = review.security || {};
        const vulnData = review.vulnerabilities || {};
        const qualData = review.code_quality || {};
        const improvements = review.improvements || [];
        const suggestions = review.suggestions || [];
        const perfData = review.performance || {};
        const bpData = review.best_practices || {};
        const archData = review.architecture || {};

        const renderSection = () => {
            switch (activeSection) {
                case 'security':
                    return (
                        <div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                                <span style={{ fontSize: '0.75rem', fontWeight: 700, padding: '3px 10px', borderRadius: '6px', background: `${severityColor(secData.risk_level)}22`, color: severityColor(secData.risk_level), border: `1px solid ${severityColor(secData.risk_level)}44`, textTransform: 'uppercase' }}>
                                    {secData.risk_level || 'unknown'} risk
                                </span>
                            </div>
                            {(secData.findings || []).length > 0 ? secData.findings.map((f, i) => (
                                <div key={i} style={{ padding: '0.75rem', marginBottom: '0.5rem', borderRadius: '8px', background: 'var(--bg-primary)', borderLeft: `3px solid ${severityColor(f.severity)}` }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <strong style={{ fontSize: '0.82rem' }}>{f.title}</strong>
                                        <span style={{ fontSize: '0.68rem', padding: '1px 6px', borderRadius: '4px', background: `${severityColor(f.severity)}22`, color: severityColor(f.severity), fontWeight: 600 }}>{f.severity}</span>
                                    </div>
                                    <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '0.35rem', lineHeight: '1.5' }}>{f.description}</p>
                                    {f.line_hint && <span style={{ fontSize: '0.7rem', color: '#8b949e', fontFamily: 'monospace' }}>📍 {f.line_hint}</span>}
                                </div>
                            )) : <p style={{ color: 'var(--success)', fontSize: '0.85rem' }}>✅ No security issues found</p>}
                        </div>
                    );
                case 'vulnerabilities':
                    return (
                        <div>
                            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>{vulnData.count || 0} vulnerabilities detected</p>
                            {(vulnData.items || []).map((v, i) => (
                                <div key={i} style={{ padding: '0.75rem', marginBottom: '0.5rem', borderRadius: '8px', background: 'var(--bg-primary)', borderLeft: `3px solid ${severityColor(v.severity)}` }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <strong style={{ fontSize: '0.82rem' }}>{v.title}</strong>
                                        <div style={{ display: 'flex', gap: '0.4rem' }}>
                                            {v.cwe && <span style={{ fontSize: '0.65rem', padding: '1px 5px', borderRadius: '3px', background: 'rgba(139,92,246,0.15)', color: '#a78bfa', fontWeight: 600 }}>{v.cwe}</span>}
                                            <span style={{ fontSize: '0.68rem', padding: '1px 6px', borderRadius: '4px', background: `${severityColor(v.severity)}22`, color: severityColor(v.severity), fontWeight: 600 }}>{v.severity}</span>
                                        </div>
                                    </div>
                                    <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '0.35rem', lineHeight: '1.5' }}>{v.description}</p>
                                    {v.fix && <div style={{ marginTop: '0.4rem', padding: '0.4rem 0.6rem', borderRadius: '6px', background: 'rgba(34,197,94,0.08)', fontSize: '0.75rem', color: '#4ade80' }}>💡 Fix: {v.fix}</div>}
                                </div>
                            ))}
                            {(vulnData.items || []).length === 0 && <p style={{ color: 'var(--success)', fontSize: '0.85rem' }}>✅ No vulnerabilities detected</p>}
                        </div>
                    );
                case 'code_quality':
                    return (
                        <div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
                                <div style={{ width: 56, height: 56, borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.5rem', fontWeight: 800, background: `${gradeColor(qualData.grade)}22`, color: gradeColor(qualData.grade), border: `2px solid ${gradeColor(qualData.grade)}` }}>
                                    {qualData.grade || '?'}
                                </div>
                                <div><p style={{ fontSize: '0.85rem', fontWeight: 600 }}>Code Quality Grade</p><p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{(qualData.issues || []).length} issues found</p></div>
                            </div>
                            {(qualData.issues || []).map((q, i) => (
                                <div key={i} style={{ padding: '0.6rem 0.75rem', marginBottom: '0.4rem', borderRadius: '8px', background: 'var(--bg-primary)', display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
                                    <span style={{ fontSize: '0.65rem', padding: '2px 6px', borderRadius: '4px', background: 'rgba(168,85,247,0.12)', color: '#c084fc', fontWeight: 600, whiteSpace: 'nowrap', marginTop: '2px' }}>{q.category}</span>
                                    <div><strong style={{ fontSize: '0.8rem' }}>{q.title}</strong><p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>{q.description}</p></div>
                                </div>
                            ))}
                            {(qualData.issues || []).length === 0 && <p style={{ color: 'var(--success)', fontSize: '0.85rem' }}>✅ Code quality is excellent</p>}
                        </div>
                    );
                case 'improvements':
                    return (
                        <div>
                            {improvements.map((imp, i) => (
                                <div key={i} style={{ padding: '0.75rem', marginBottom: '0.5rem', borderRadius: '8px', background: 'var(--bg-primary)', borderLeft: '3px solid #3b82f6' }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <strong style={{ fontSize: '0.82rem' }}>{imp.title}</strong>
                                        <div style={{ display: 'flex', gap: '0.3rem' }}>
                                            <span style={{ fontSize: '0.65rem', padding: '1px 5px', borderRadius: '3px', background: imp.priority === 'high' ? 'rgba(239,68,68,0.12)' : imp.priority === 'medium' ? 'rgba(245,158,11,0.12)' : 'rgba(59,130,246,0.12)', color: imp.priority === 'high' ? '#ef4444' : imp.priority === 'medium' ? '#f59e0b' : '#3b82f6', fontWeight: 600 }}>{imp.priority}</span>
                                            <span style={{ fontSize: '0.65rem', padding: '1px 5px', borderRadius: '3px', background: 'rgba(100,100,100,0.15)', color: '#9ca3af', fontWeight: 500 }}>{imp.effort}</span>
                                        </div>
                                    </div>
                                    <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '0.35rem', lineHeight: '1.5' }}>{imp.description}</p>
                                </div>
                            ))}
                            {improvements.length === 0 && <p style={{ color: 'var(--success)', fontSize: '0.85rem' }}>✅ No improvements needed</p>}
                        </div>
                    );
                case 'suggestions':
                    return (
                        <div>
                            {suggestions.map((s, i) => (
                                <div key={i} style={{ padding: '0.75rem', marginBottom: '0.5rem', borderRadius: '8px', background: 'var(--bg-primary)', borderLeft: '3px solid #eab308' }}>
                                    <strong style={{ fontSize: '0.82rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}><Lightbulb size={14} color="#eab308" /> {s.title}</strong>
                                    <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '0.35rem', lineHeight: '1.5' }}>{s.description}</p>
                                </div>
                            ))}
                            {suggestions.length === 0 && <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No additional suggestions</p>}
                        </div>
                    );
                case 'performance':
                    return (
                        <div>
                            {(perfData.issues || []).map((p, i) => (
                                <div key={i} style={{ padding: '0.75rem', marginBottom: '0.5rem', borderRadius: '8px', background: 'var(--bg-primary)', borderLeft: '3px solid #22c55e' }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <strong style={{ fontSize: '0.82rem' }}>{p.title}</strong>
                                        <span style={{ fontSize: '0.65rem', padding: '1px 5px', borderRadius: '3px', background: p.impact === 'high' ? 'rgba(239,68,68,0.12)' : 'rgba(245,158,11,0.12)', color: p.impact === 'high' ? '#ef4444' : '#f59e0b', fontWeight: 600 }}>{p.impact} impact</span>
                                    </div>
                                    <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '0.35rem', lineHeight: '1.5' }}>{p.description}</p>
                                </div>
                            ))}
                            {(perfData.issues || []).length === 0 && <p style={{ color: 'var(--success)', fontSize: '0.85rem' }}>✅ No performance concerns</p>}
                        </div>
                    );
                case 'best_practices':
                    return (
                        <div>
                            {(bpData.followed || []).length > 0 && (
                                <div style={{ marginBottom: '1rem' }}>
                                    <h4 style={{ fontSize: '0.78rem', color: '#22c55e', marginBottom: '0.5rem', fontWeight: 600 }}>✅ Practices Followed</h4>
                                    {bpData.followed.map((p, i) => (
                                        <div key={i} style={{ padding: '0.4rem 0.6rem', marginBottom: '0.25rem', fontSize: '0.78rem', color: 'var(--text-secondary)', background: 'rgba(34,197,94,0.06)', borderRadius: '6px' }}>{p}</div>
                                    ))}
                                </div>
                            )}
                            {(bpData.violated || []).length > 0 && (
                                <div>
                                    <h4 style={{ fontSize: '0.78rem', color: '#f59e0b', marginBottom: '0.5rem', fontWeight: 600 }}>⚠️ Practices Violated</h4>
                                    {bpData.violated.map((v, i) => (
                                        <div key={i} style={{ padding: '0.5rem 0.6rem', marginBottom: '0.3rem', fontSize: '0.78rem', background: 'rgba(245,158,11,0.06)', borderRadius: '6px' }}>
                                            <strong>{v.practice}</strong> — <span style={{ color: 'var(--text-muted)' }}>{v.description}</span>
                                        </div>
                                    ))}
                                </div>
                            )}
                            {(bpData.followed || []).length === 0 && (bpData.violated || []).length === 0 && <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No best practice analysis available</p>}
                        </div>
                    );
                case 'architecture':
                    return (
                        <div>
                            {(archData.observations || []).length > 0 && (
                                <div style={{ marginBottom: '1rem' }}>
                                    <h4 style={{ fontSize: '0.78rem', color: '#8b5cf6', marginBottom: '0.5rem', fontWeight: 600 }}>📐 Observations</h4>
                                    {archData.observations.map((o, i) => (
                                        <div key={i} style={{ padding: '0.4rem 0.6rem', marginBottom: '0.25rem', fontSize: '0.78rem', color: 'var(--text-secondary)', background: 'rgba(139,92,246,0.06)', borderRadius: '6px' }}>{o}</div>
                                    ))}
                                </div>
                            )}
                            {(archData.concerns || []).length > 0 && (
                                <div>
                                    <h4 style={{ fontSize: '0.78rem', color: '#f97316', marginBottom: '0.5rem', fontWeight: 600 }}>⚠️ Concerns</h4>
                                    {archData.concerns.map((c, i) => (
                                        <div key={i} style={{ padding: '0.4rem 0.6rem', marginBottom: '0.25rem', fontSize: '0.78rem', color: 'var(--text-muted)', background: 'rgba(249,115,22,0.06)', borderRadius: '6px' }}>{c}</div>
                                    ))}
                                </div>
                            )}
                            {(archData.observations || []).length === 0 && (archData.concerns || []).length === 0 && <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No architecture analysis available</p>}
                        </div>
                    );
                default: return null;
            }
        };

        return (
            <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
                {/* Score Header */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', paddingBottom: '1rem', borderBottom: '1px solid var(--border-color)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <div style={{
                            width: 52, height: 52, borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.4rem', fontWeight: 800,
                            background: review.overall_score >= 8 ? 'rgba(34,197,94,0.15)' : review.overall_score >= 5 ? 'rgba(245,158,11,0.15)' : 'rgba(239,68,68,0.15)',
                            color: review.overall_score >= 8 ? '#22c55e' : review.overall_score >= 5 ? '#f59e0b' : '#ef4444',
                            border: `2px solid ${review.overall_score >= 8 ? '#22c55e' : review.overall_score >= 5 ? '#f59e0b' : '#ef4444'}`
                        }}>
                            {review.overall_score}
                        </div>
                        <div>
                            <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>Code Review — {result.file}</h3>
                            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>{review.summary}</p>
                        </div>
                    </div>
                    <span className="status-badge completed">Completed</span>
                </div>

                {/* Section Tabs */}
                <div style={{ display: 'flex', gap: '0.25rem', marginBottom: '1.25rem', overflowX: 'auto', paddingBottom: '0.25rem' }}>
                    {REVIEW_SECTIONS.map(sec => {
                        const Icon = sec.icon;
                        const isActive = activeSection === sec.key;
                        // Count items per section
                        let count = 0;
                        if (sec.key === 'security') count = (secData.findings || []).length;
                        else if (sec.key === 'vulnerabilities') count = vulnData.count || 0;
                        else if (sec.key === 'code_quality') count = (qualData.issues || []).length;
                        else if (sec.key === 'improvements') count = improvements.length;
                        else if (sec.key === 'suggestions') count = suggestions.length;
                        else if (sec.key === 'performance') count = (perfData.issues || []).length;
                        else if (sec.key === 'best_practices') count = (bpData.violated || []).length;
                        else if (sec.key === 'architecture') count = (archData.concerns || []).length;

                        return (
                            <button key={sec.key} onClick={() => setActiveSection(sec.key)}
                                style={{
                                    display: 'flex', alignItems: 'center', gap: '0.35rem', padding: '0.4rem 0.75rem',
                                    borderRadius: '8px', border: `1px solid ${isActive ? sec.color : 'transparent'}`,
                                    background: isActive ? `${sec.color}15` : 'transparent',
                                    color: isActive ? sec.color : 'var(--text-muted)', cursor: 'pointer',
                                    fontSize: '0.72rem', fontWeight: isActive ? 600 : 400, transition: 'all 0.15s', whiteSpace: 'nowrap',
                                }}>
                                <Icon size={13} />
                                {sec.label}
                                {count > 0 && <span style={{ fontSize: '0.6rem', padding: '0px 4px', borderRadius: '4px', background: `${sec.color}22`, color: sec.color, fontWeight: 700 }}>{count}</span>}
                            </button>
                        );
                    })}
                </div>

                {/* Active Section Content */}
                <AnimatePresence mode="wait">
                    <motion.div key={activeSection} initial={{ opacity: 0, y: 5 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }}>
                        {renderSection()}
                    </motion.div>
                </AnimatePresence>
            </motion.div>
        );
    };

    // ========== RENDER: Result Panel ==========
    const renderResult = () => {
        if (!result) return null;

        if (activeTab === 'code-review') {
            if (result.error) return <p style={{ color: 'var(--danger)' }}>❌ {result.error}</p>;
            return renderCodeReviewResult();
        }

        if (activeTab === 'qa') {
            const testCode = result.generated_test_code || 'No test code generated.';
            const execOutput = result.execution_output || {};
            return (
                <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                        <h3 style={{ fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <TestTube size={18} color={activeAgent.color} /> Generated Tests
                        </h3>
                        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                            <span className={`status-badge ${result.status}`}>{result.status}</span>
                            <button className="btn-secondary" onClick={() => copyToClipboard(testCode)} style={{ padding: '4px 10px', fontSize: '0.75rem' }}>
                                {copied ? <><Check size={12} /> Copied</> : <><Copy size={12} /> Copy</>}
                            </button>
                        </div>
                    </div>
                    <div style={{ borderRadius: '10px', overflow: 'hidden', border: '1px solid #30363d' }}>
                        <div style={{ padding: '0.4rem 1rem', background: '#161b22', borderBottom: '1px solid #30363d', display: 'flex', justifyContent: 'space-between' }}>
                            <span style={{ fontSize: '0.7rem', color: '#8b949e' }}>GENERATED TEST CODE</span>
                            <span style={{ fontSize: '0.7rem', color: '#8b949e' }}>PYTHON</span>
                        </div>
                        <pre style={{ background: '#0d1117', padding: '1rem', fontSize: '0.78rem', lineHeight: '1.6', fontFamily: "'JetBrains Mono', monospace", overflowX: 'auto', maxHeight: '400px', color: '#c9d1d9', margin: 0 }}>{testCode}</pre>
                    </div>
                    {execOutput.stdout && (
                        <div style={{ marginTop: '1rem' }}>
                            <h4 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>Execution Output</h4>
                            <pre style={{ background: '#0d1117', color: '#c9d1d9', padding: '0.8rem', borderRadius: '8px', fontSize: '0.75rem', maxHeight: '200px', overflow: 'auto' }}>{execOutput.stdout}</pre>
                        </div>
                    )}
                </motion.div>
            );
        }

        if (activeTab === 'scrum-planner') {
            const stories = result.sprint_plan || [];
            const riskColors = { Low: '#22c55e', Medium: '#f59e0b', High: '#ef4444', Critical: '#dc2626' };
            return (
                <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                        <h3 style={{ fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <Layers size={18} color={activeAgent.color} /> Sprint Plan
                        </h3>
                        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                                {result.total_points || 0} pts · {Math.round((result.utilization || 0) * 100)}% utilization
                            </span>
                            <span style={{
                                padding: '3px 10px', borderRadius: '6px', fontSize: '0.75rem', fontWeight: 700,
                                background: `${riskColors[result.risk_level] || '#888'}22`,
                                color: riskColors[result.risk_level] || '#888',
                                border: `1px solid ${riskColors[result.risk_level] || '#888'}44`
                            }}>
                                {result.risk_level === 'Critical' && <AlertTriangle size={12} style={{ marginRight: 4, verticalAlign: 'middle' }} />}
                                {result.risk_level || 'Unknown'} Risk
                            </span>
                        </div>
                    </div>
                    {stories.length > 0 ? (
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '0.75rem' }}>
                            {stories.map((story, i) => (
                                <div key={i} style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border-color)', borderRadius: '10px', padding: '1rem', borderLeft: `3px solid ${activeAgent.color}` }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
                                        <h4 style={{ fontSize: '0.85rem', fontWeight: 600, flex: 1 }}>{story.title}</h4>
                                        <span style={{ background: activeAgent.bg, color: activeAgent.color, padding: '2px 8px', borderRadius: '6px', fontSize: '0.7rem', fontWeight: 700, whiteSpace: 'nowrap' }}>{story.points} pts</span>
                                    </div>
                                    <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: '1.5' }}>{story.description}</p>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No stories generated.</p>
                    )}
                </motion.div>
            );
        }

        if (activeTab === 'api-integration') {
            const code = result.generated_code || 'No code generated.';
            return (
                <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                        <h3 style={{ fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <Plug size={18} color={activeAgent.color} /> Generated Client: {result.spec_title || 'API'}
                        </h3>
                        <button className="btn-secondary" onClick={() => copyToClipboard(code)} style={{ padding: '4px 10px', fontSize: '0.75rem' }}>
                            {copied ? <><Check size={12} /> Copied</> : <><Copy size={12} /> Copy</>}
                        </button>
                    </div>
                    <div style={{ borderRadius: '10px', overflow: 'hidden', border: '1px solid #30363d' }}>
                        <div style={{ padding: '0.4rem 1rem', background: '#161b22', borderBottom: '1px solid #30363d', display: 'flex', justifyContent: 'space-between' }}>
                            <span style={{ fontSize: '0.7rem', color: '#8b949e' }}>GENERATED CLIENT</span>
                            <span style={{ fontSize: '0.7rem', color: '#8b949e' }}>PYTHON</span>
                        </div>
                        <pre style={{ background: '#0d1117', padding: '1rem', fontSize: '0.78rem', lineHeight: '1.6', fontFamily: "'JetBrains Mono', monospace", overflowX: 'auto', maxHeight: '500px', color: '#c9d1d9', margin: 0 }}>{code}</pre>
                    </div>
                </motion.div>
            );
        }
    };

    return (
        <div>
            <div className="page-header">
                <div>
                    <h1>Agent Console</h1>
                    <p>Production-grade AI agent command center</p>
                </div>
            </div>

            {/* Agent Tabs */}
            <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
                {AGENTS.map(agent => {
                    const Icon = agent.icon;
                    const isActive = activeTab === agent.key;
                    return (
                        <button key={agent.key} onClick={() => setActiveTab(agent.key)}
                            style={{
                                display: 'flex', alignItems: 'center', gap: '0.5rem', padding: '0.65rem 1.25rem',
                                borderRadius: '10px', border: `1.5px solid ${isActive ? agent.color : 'var(--border-color)'}`,
                                background: isActive ? agent.bg : 'transparent',
                                color: isActive ? agent.color : 'var(--text-secondary)',
                                cursor: 'pointer', fontSize: '0.85rem', fontWeight: isActive ? 700 : 500,
                                transition: 'all 0.2s ease',
                            }}>
                            <Icon size={16} /> {agent.label}
                        </button>
                    );
                })}
            </div>

            {/* Input Panel */}
            <motion.div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}
                key={activeTab} initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.2 }}>
                {renderInputPanel()}
                <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1.25rem' }}>
                    <button className="btn-primary" onClick={handleSubmit} disabled={isSubmitDisabled()}
                        style={{ background: activeAgent.color, borderColor: activeAgent.color, padding: '0.6rem 1.5rem' }}>
                        {loading ? <><Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} /> Analyzing...</> : <><activeAgent.icon size={16} /> Run {activeAgent.label}</>}
                    </button>
                </div>
            </motion.div>

            {/* Error */}
            <AnimatePresence>
                {error && (
                    <motion.div className="glass-panel" style={{ padding: '1rem', borderColor: 'var(--danger)', marginBottom: '1.5rem' }}
                        initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                        <p style={{ color: 'var(--danger)', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <XCircle size={16} /> {error}
                        </p>
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Result */}
            {result && (
                <div className="glass-panel result-panel" style={{ borderLeft: `3px solid ${activeAgent.color}` }}>
                    {renderResult()}
                </div>
            )}

            {/* History */}
            {history.length > 0 && (
                <div style={{ marginTop: '2rem' }}>
                    <h3 style={{ fontSize: '0.9rem', marginBottom: '1rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Clock size={16} /> Recent {activeAgent.label} Executions
                    </h3>
                    {history.map((item, i) => (
                        <motion.div key={item.id} className="glass-panel" style={{ padding: '0.75rem 1rem', marginBottom: '0.5rem', cursor: 'pointer' }}
                            initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.04 }}
                            onClick={() => setExpandedHistory(expandedHistory === item.id ? null : item.id)}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <span className={`status-badge ${item.status}`}>{item.status}</span>
                                    <p style={{ fontSize: '0.8rem', fontWeight: 500, color: 'var(--text-secondary)' }}>
                                        {item.result?.task?.substring(0, 60) || 'Agent execution'}
                                    </p>
                                </div>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                                        {item.created_at ? new Date(item.created_at).toLocaleString() : ''}
                                    </span>
                                    <ChevronDown size={14} style={{ transform: expandedHistory === item.id ? 'rotate(180deg)' : 'none', transition: '0.2s' }} />
                                </div>
                            </div>
                            {expandedHistory === item.id && item.result?.response && (
                                <pre style={{ marginTop: '0.75rem', fontSize: '0.72rem', color: 'var(--text-muted)', maxHeight: '200px', overflow: 'auto', background: 'var(--bg-primary)', padding: '0.75rem', borderRadius: '6px' }}>
                                    {typeof item.result.response === 'string' ? item.result.response : JSON.stringify(item.result.response, null, 2)}
                                </pre>
                            )}
                        </motion.div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default AgentConsole;
