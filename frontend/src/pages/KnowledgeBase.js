import React, { useState, useEffect } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { Brain, Database, FileCode, FileText, Search, Upload, Loader2, ChevronDown, Clock, Hash, FolderOpen, Sparkles, RefreshCw, XCircle, Copy, Check, Filter } from 'lucide-react';

const SOURCE_META = {
    code: { icon: FileCode, color: '#a855f7', label: 'Code' },
    doc: { icon: FileText, color: '#3b82f6', label: 'Documentation' },
    sprint: { icon: Database, color: '#22c55e', label: 'Sprint Data' },
};

const RadialMini = ({ value, max, size = 56, color }) => {
    const pct = max > 0 ? (value / max) * 100 : 0;
    const r = (size - 6) / 2;
    const c = 2 * Math.PI * r;
    const o = c - (pct / 100) * c;
    return (
        <div style={{ position: 'relative', width: size, height: size }}>
            <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
                <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={6} />
                <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={6}
                    strokeDasharray={c} strokeDashoffset={o} strokeLinecap="round" style={{ transition: 'stroke-dashoffset 0.8s ease-out' }} />
            </svg>
            <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: size * 0.28, fontWeight: 800, color }}>{value}</div>
        </div>
    );
};

const KnowledgeBase = () => {
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [ingestPath, setIngestPath] = useState('');
    const [ingesting, setIngesting] = useState(false);
    const [ingestSuccess, setIngestSuccess] = useState(false);

    // Semantic Search
    const [searchQuery, setSearchQuery] = useState('');
    const [searchResults, setSearchResults] = useState(null);
    const [searching, setSearching] = useState(false);
    const [searchType, setSearchType] = useState('');

    // Active tab
    const [activeTab, setActiveTab] = useState('overview');

    // Expansion
    const [expandedFile, setExpandedFile] = useState(null);
    const [copiedId, setCopiedId] = useState(null);

    const fetchStats = () => {
        setLoading(true);
        api.get('/knowledge/stats').then(res => {
            setStats(res.data);
            setLoading(false);
        }).catch(() => {
            setError('Failed to load knowledge base stats');
            setLoading(false);
        });
    };

    useEffect(() => { fetchStats(); }, []);

    const handleIngest = async (e) => {
        e.preventDefault();
        if (!ingestPath.trim()) return;
        setIngesting(true);
        setError(null);
        setIngestSuccess(false);
        try {
            await api.post(`/ingest?file_path=${encodeURIComponent(ingestPath.trim())}`);
            setIngestPath('');
            setIngestSuccess(true);
            setTimeout(() => { setIngestSuccess(false); fetchStats(); }, 2000);
        } catch (err) {
            setError(err.response?.data?.detail || 'Ingestion failed');
        }
        setIngesting(false);
    };

    const handleSearch = async (e) => {
        e.preventDefault();
        if (!searchQuery.trim()) return;
        setSearching(true);
        setSearchResults(null);
        try {
            const params = new URLSearchParams({ q: searchQuery.trim(), k: 8 });
            if (searchType) params.append('source_type', searchType);
            const res = await api.get(`/knowledge/search?${params}`);
            setSearchResults(res.data);
        } catch (err) {
            setError(err.response?.data?.detail || 'Search failed');
        }
        setSearching(false);
    };

    const copyText = (text, id) => { navigator.clipboard.writeText(text); setCopiedId(id); setTimeout(() => setCopiedId(null), 2000); };

    const totalChunks = stats?.total_chunks || 0;
    const uniqueFiles = stats?.unique_files || 0;
    const sourceBreakdown = stats?.sources_breakdown || {};
    const sourceFiles = stats?.source_files || [];
    const recentIngestions = stats?.recent_ingestions || [];

    const tabStyle = (tab) => ({
        padding: '0.5rem 1.25rem', borderRadius: '8px', fontSize: '0.8rem', fontWeight: activeTab === tab ? 700 : 400, cursor: 'pointer',
        border: `1px solid ${activeTab === tab ? 'var(--accent)' : 'var(--border-color)'}`,
        background: activeTab === tab ? 'rgba(99,102,241,0.12)' : 'transparent',
        color: activeTab === tab ? 'var(--accent)' : 'var(--text-muted)', transition: '0.15s',
    });

    return (
        <div>
            <div className="page-header">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
                    <div>
                        <h1>Knowledge Base</h1>
                        <p>RAG-powered semantic memory — code embeddings & contextual search for AI agents</p>
                    </div>
                    <button className="btn-secondary" onClick={fetchStats} style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                        <RefreshCw size={14} /> Refresh
                    </button>
                </div>
            </div>

            {error && (
                <div className="glass-panel" style={{ padding: '0.75rem 1rem', marginBottom: '1rem', borderColor: 'var(--danger)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <XCircle size={14} color="var(--danger)" />
                    <span style={{ color: 'var(--danger)', fontSize: '0.8rem', flex: 1 }}>{error}</span>
                    <button onClick={() => setError(null)} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', fontSize: '0.75rem' }}>Dismiss</button>
                </div>
            )}

            {loading ? (
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
                    <Loader2 size={32} color="var(--accent)" style={{ animation: 'spin 1.5s linear infinite' }} />
                </div>
            ) : (
                <>
                    {/* ===== Stats Row ===== */}
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
                        {[
                            { label: 'Total Chunks', value: totalChunks, icon: Brain, color: '#a855f7' },
                            { label: 'Indexed Files', value: uniqueFiles, icon: FileCode, color: '#3b82f6' },
                            { label: 'Source Types', value: Object.keys(sourceBreakdown).length, icon: Database, color: '#22c55e' },
                            { label: 'Avg Chunks/File', value: uniqueFiles > 0 ? Math.round(totalChunks / uniqueFiles) : 0, icon: Hash, color: '#f59e0b' },
                        ].map((stat, i) => {
                            const Icon = stat.icon;
                            return (
                                <motion.div key={stat.label} className="glass-panel" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}
                                    initial={{ y: 15, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: 0.05 * i }}>
                                    <Icon size={20} color={stat.color} style={{ marginBottom: '0.4rem' }} />
                                    <span style={{ fontSize: '1.4rem', fontWeight: 800, color: stat.color }}>{stat.value}</span>
                                    <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>{stat.label}</span>
                                </motion.div>
                            );
                        })}
                    </div>

                    {/* ===== Source Type Breakdown ===== */}
                    {Object.keys(sourceBreakdown).length > 0 && (
                        <motion.div className="glass-panel" style={{ padding: '1rem 1.5rem', marginBottom: '1.5rem' }}
                            initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.2 }}>
                            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 600, marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                                <Database size={14} /> Embedding Distribution
                            </span>
                            <div style={{ display: 'flex', gap: '1.5rem', marginTop: '0.75rem' }}>
                                {Object.entries(sourceBreakdown).map(([type, count], i) => {
                                    const meta = SOURCE_META[type] || { icon: FileText, color: '#6b7280', label: type };
                                    const Icon = meta.icon;
                                    const pct = totalChunks > 0 ? Math.round((count / totalChunks) * 100) : 0;
                                    return (
                                        <div key={type} style={{ flex: 1 }}>
                                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
                                                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                                                    <Icon size={12} color={meta.color} /> {meta.label}
                                                </span>
                                                <span style={{ fontSize: '0.75rem', fontWeight: 700, color: meta.color }}>{count} ({pct}%)</span>
                                            </div>
                                            <div style={{ height: 8, borderRadius: 4, background: 'rgba(255,255,255,0.04)' }}>
                                                <motion.div style={{ height: '100%', borderRadius: 4, background: meta.color }}
                                                    initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ delay: 0.3 + i * 0.1, duration: 0.6 }} />
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        </motion.div>
                    )}

                    {/* ===== Tab Navigation ===== */}
                    <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.25rem' }}>
                        <button onClick={() => setActiveTab('overview')} style={tabStyle('overview')}>📂 Source Files</button>
                        <button onClick={() => setActiveTab('search')} style={tabStyle('search')}>🔍 Semantic Search</button>
                        <button onClick={() => setActiveTab('ingest')} style={tabStyle('ingest')}>📥 Ingest Code</button>
                        <button onClick={() => setActiveTab('recent')} style={tabStyle('recent')}>🕐 Recent Activity</button>
                    </div>

                    {/* ===== TAB: Source Files ===== */}
                    {activeTab === 'overview' && (
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                            {sourceFiles.length === 0 ? (
                                <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                                    <FolderOpen size={40} color="var(--text-muted)" style={{ marginBottom: '0.75rem' }} />
                                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No files indexed yet. Use the Ingest tab to add code.</p>
                                </div>
                            ) : (
                                sourceFiles.map((file, i) => {
                                    const meta = SOURCE_META[file.source_type] || { icon: FileText, color: '#6b7280', label: file.source_type };
                                    const Icon = meta.icon;
                                    const fileName = file.source_id.split('/').pop() || file.source_id;
                                    return (
                                        <motion.div key={file.source_id} className="glass-panel" style={{ padding: 0, marginBottom: '0.5rem', overflow: 'hidden', borderLeft: `3px solid ${meta.color}` }}
                                            initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }}>
                                            <div style={{ padding: '0.7rem 1.25rem', display: 'flex', alignItems: 'center', gap: '0.75rem', cursor: 'pointer' }}
                                                onClick={() => setExpandedFile(expandedFile === file.source_id ? null : file.source_id)}>
                                                <div style={{ width: 30, height: 30, borderRadius: '6px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: `${meta.color}15`, flexShrink: 0 }}>
                                                    <Icon size={14} color={meta.color} />
                                                </div>
                                                <div style={{ flex: 1, minWidth: 0 }}>
                                                    <div style={{ fontSize: '0.82rem', fontWeight: 600, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{fileName}</div>
                                                    <div style={{ fontSize: '0.68rem', color: 'var(--text-muted)', fontFamily: 'monospace', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{file.source_id}</div>
                                                </div>
                                                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexShrink: 0 }}>
                                                    <div style={{ textAlign: 'center' }}>
                                                        <span style={{ fontSize: '0.9rem', fontWeight: 700, color: meta.color }}>{file.chunk_count}</span>
                                                        <span style={{ display: 'block', fontSize: '0.6rem', color: 'var(--text-muted)' }}>CHUNKS</span>
                                                    </div>
                                                    <span style={{ fontSize: '0.62rem', padding: '2px 6px', borderRadius: '4px', background: `${meta.color}15`, color: meta.color, fontWeight: 600, textTransform: 'uppercase' }}>{file.source_type}</span>
                                                    <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>{file.last_updated ? new Date(file.last_updated).toLocaleDateString() : ''}</span>
                                                    <ChevronDown size={14} color="var(--text-muted)" style={{ transform: expandedFile === file.source_id ? 'rotate(180deg)' : 'none', transition: '0.2s' }} />
                                                </div>
                                            </div>
                                        </motion.div>
                                    );
                                })
                            )}
                        </motion.div>
                    )}

                    {/* ===== TAB: Semantic Search ===== */}
                    {activeTab === 'search' && (
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                            <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1rem' }}>
                                <h3 style={{ fontSize: '0.9rem', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                                    <Sparkles size={16} color="var(--accent)" /> Semantic Code Search
                                </h3>
                                <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
                                    Search the knowledge base using natural language. The system uses vector embeddings to find semantically similar code, functions, and documentation.
                                </p>
                                <form onSubmit={handleSearch} style={{ display: 'flex', gap: '0.5rem' }}>
                                    <input className="input-field" placeholder='e.g. "authentication middleware" or "database connection"' value={searchQuery} onChange={e => setSearchQuery(e.target.value)} style={{ flex: 1 }} />
                                    <select value={searchType} onChange={e => setSearchType(e.target.value)}
                                        style={{ padding: '0.5rem', borderRadius: '8px', border: '1px solid var(--border-color)', background: 'var(--bg-primary)', color: 'var(--text-primary)', fontSize: '0.78rem' }}>
                                        <option value="">All Types</option>
                                        <option value="code">Code</option>
                                        <option value="doc">Documentation</option>
                                        <option value="sprint">Sprint Data</option>
                                    </select>
                                    <button type="submit" className="btn-primary" disabled={searching || !searchQuery.trim()}>
                                        {searching ? <><Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> Searching</> : <><Search size={14} /> Search</>}
                                    </button>
                                </form>
                            </div>

                            {/* Search Results */}
                            {searchResults && (
                                <div>
                                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                                        <Search size={12} /> Found <strong style={{ color: 'var(--text-primary)' }}>{searchResults.count}</strong> results for "<em>{searchResults.query}</em>"
                                    </div>
                                    {searchResults.results.map((result, i) => {
                                        const fileName = (result.source || '').split('/').pop() || result.source;
                                        return (
                                            <motion.div key={result.id} className="glass-panel" style={{ padding: '1rem 1.25rem', marginBottom: '0.5rem', borderLeft: '3px solid var(--accent)' }}
                                                initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.05 }}>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                                        <FileCode size={14} color="var(--accent)" />
                                                        <span style={{ fontSize: '0.8rem', fontWeight: 600 }}>{fileName}</span>
                                                        {result.metadata?.type && <span style={{ fontSize: '0.62rem', padding: '1px 5px', borderRadius: '3px', background: 'rgba(168,85,247,0.12)', color: '#a855f7' }}>{result.metadata.type}</span>}
                                                        {result.metadata?.name && <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'monospace' }}>{result.metadata.name}</span>}
                                                    </div>
                                                    <button onClick={() => copyText(result.text, result.id)}
                                                        style={{ padding: '2px 7px', borderRadius: '4px', fontSize: '0.65rem', border: '1px solid var(--border-color)', background: 'transparent', color: 'var(--text-muted)', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '3px' }}>
                                                        {copiedId === result.id ? <><Check size={10} /> Copied</> : <><Copy size={10} /> Copy</>}
                                                    </button>
                                                </div>
                                                <pre style={{ background: '#0d1117', borderRadius: '6px', padding: '0.65rem', fontSize: '0.72rem', lineHeight: '1.55', fontFamily: "'JetBrains Mono', monospace", overflowX: 'auto', maxHeight: '200px', color: '#c9d1d9', margin: 0, border: '1px solid #21262d' }}>
                                                    {result.text}
                                                </pre>
                                                <div style={{ marginTop: '0.4rem', fontSize: '0.65rem', color: 'var(--text-muted)', fontFamily: 'monospace' }}>{result.source}</div>
                                            </motion.div>
                                        );
                                    })}
                                </div>
                            )}

                            {!searchResults && !searching && (
                                <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                                    <Search size={40} color="var(--text-muted)" style={{ marginBottom: '0.75rem' }} />
                                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Enter a natural language query to search your codebase semantically</p>
                                </div>
                            )}
                        </motion.div>
                    )}

                    {/* ===== TAB: Ingest ===== */}
                    {activeTab === 'ingest' && (
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                            <div className="glass-panel" style={{ padding: '1.5rem' }}>
                                <h3 style={{ fontSize: '0.9rem', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                                    <Upload size={16} color="#22c55e" /> Ingest Code into Knowledge Base
                                </h3>
                                <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
                                    Provide a file or directory path to parse, embed, and store in the vector database. Supported: <code>.py</code> <code>.js</code> <code>.ts</code> <code>.go</code> <code>.md</code>
                                </p>
                                <form onSubmit={handleIngest} style={{ display: 'flex', gap: '0.75rem' }}>
                                    <input className="input-field" placeholder="/path/to/code/directory or /path/to/file.py" value={ingestPath} onChange={e => setIngestPath(e.target.value)} style={{ flex: 1 }} />
                                    <button type="submit" className="btn-primary" disabled={ingesting || !ingestPath.trim()} style={{ minWidth: '120px' }}>
                                        {ingesting ? <><Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> Ingesting...</> : <><Upload size={14} /> Ingest</>}
                                    </button>
                                </form>
                                {ingestSuccess && (
                                    <motion.p initial={{ opacity: 0, y: -5 }} animate={{ opacity: 1, y: 0 }} style={{ color: '#22c55e', fontSize: '0.8rem', marginTop: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                                        <Check size={14} /> Ingestion queued successfully! Stats will refresh shortly.
                                    </motion.p>
                                )}

                                {/* How it works */}
                                <div style={{ marginTop: '1.5rem', padding: '1rem', borderRadius: '8px', background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-color)' }}>
                                    <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.75rem', display: 'block' }}>How RAG Ingestion Works</span>
                                    <div style={{ display: 'flex', gap: '1.5rem' }}>
                                        {[
                                            { step: '1', title: 'Parse', desc: 'Code parsed into functions, classes & blocks', color: '#a855f7' },
                                            { step: '2', title: 'Embed', desc: 'Chunks converted to 768-dim vectors via Gemini', color: '#3b82f6' },
                                            { step: '3', title: 'Store', desc: 'Vectors stored in pgvector for cosine search', color: '#22c55e' },
                                            { step: '4', title: 'Retrieve', desc: 'Agents query semantically during code reviews', color: '#f59e0b' },
                                        ].map(s => (
                                            <div key={s.step} style={{ flex: 1, textAlign: 'center' }}>
                                                <div style={{ width: 28, height: 28, borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 0.4rem', background: `${s.color}18`, border: `2px solid ${s.color}`, fontSize: '0.7rem', fontWeight: 800, color: s.color }}>{s.step}</div>
                                                <span style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.2rem' }}>{s.title}</span>
                                                <span style={{ fontSize: '0.68rem', color: 'var(--text-muted)' }}>{s.desc}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </motion.div>
                    )}

                    {/* ===== TAB: Recent Activity ===== */}
                    {activeTab === 'recent' && (
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                            {recentIngestions.length === 0 ? (
                                <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}>
                                    <Clock size={40} color="var(--text-muted)" style={{ marginBottom: '0.75rem' }} />
                                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No recent activity</p>
                                </div>
                            ) : (
                                recentIngestions.map((item, i) => {
                                    const meta = SOURCE_META[item.source_type] || { icon: FileText, color: '#6b7280' };
                                    const Icon = meta.icon;
                                    const fileName = (item.source_id || '').split('/').pop();
                                    return (
                                        <motion.div key={item.id} className="glass-panel" style={{ padding: '0.75rem 1.25rem', marginBottom: '0.5rem', display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}
                                            initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }}>
                                            <div style={{ width: 28, height: 28, borderRadius: '6px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: `${meta.color}15`, flexShrink: 0, marginTop: '0.1rem' }}>
                                                <Icon size={13} color={meta.color} />
                                            </div>
                                            <div style={{ flex: 1, minWidth: 0 }}>
                                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.25rem' }}>
                                                    <span style={{ fontSize: '0.78rem', fontWeight: 600 }}>{fileName}</span>
                                                    <span style={{ fontSize: '0.62rem', padding: '1px 5px', borderRadius: '3px', background: `${meta.color}15`, color: meta.color, textTransform: 'uppercase', fontWeight: 600 }}>{item.source_type}</span>
                                                </div>
                                                <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'monospace', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', margin: 0 }}>{item.chunk_preview}</p>
                                            </div>
                                            <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)', flexShrink: 0, whiteSpace: 'nowrap' }}>
                                                {item.timestamp ? new Date(item.timestamp).toLocaleString() : '-'}
                                            </span>
                                        </motion.div>
                                    );
                                })
                            )}
                        </motion.div>
                    )}
                </>
            )}
        </div>
    );
};

export default KnowledgeBase;
