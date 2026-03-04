import React, { useState, useEffect } from 'react';
import api from '../api';
import { motion } from 'framer-motion';
import { Shield, AlertTriangle, Info, AlertCircle } from 'lucide-react';

const severityConfig = {
    critical: { icon: AlertCircle, color: 'var(--danger)', bg: 'rgba(239,68,68,0.1)' },
    warning: { icon: AlertTriangle, color: 'var(--warning)', bg: 'rgba(245,158,11,0.1)' },
    info: { icon: Info, color: 'var(--accent-primary)', bg: 'rgba(59,130,246,0.1)' },
};

const CodeReviews = () => {
    const [reviews, setReviews] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('all');

    useEffect(() => {
        api.get('/code-reviews').then(res => {
            setReviews(res.data);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, []);

    const filtered = filter === 'all' ? reviews : reviews.filter(r => r.severity === filter);

    const stats = {
        critical: reviews.filter(r => r.severity === 'critical').length,
        warning: reviews.filter(r => r.severity === 'warning').length,
        info: reviews.filter(r => r.severity === 'info').length,
    };

    return (
        <div>
            <div className="page-header">
                <h1>Code Reviews</h1>
                <p>{reviews.length} reviews performed by AI agents</p>
            </div>

            {/* Stats */}
            <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem' }}>
                {Object.entries(severityConfig).map(([key, cfg]) => (
                    <motion.div key={key} className="glass-panel" style={{ padding: '1rem', flex: 1, cursor: 'pointer', borderColor: filter === key ? cfg.color : 'var(--border-color)' }}
                        onClick={() => setFilter(filter === key ? 'all' : key)}
                        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <cfg.icon size={18} color={cfg.color} />
                            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', textTransform: 'capitalize' }}>{key}</span>
                        </div>
                        <h3 style={{ fontSize: '1.75rem', fontWeight: 700, color: cfg.color, marginTop: '0.25rem' }}>{stats[key]}</h3>
                    </motion.div>
                ))}
            </div>

            {/* Review List */}
            {loading ? (
                <div style={{ textAlign: 'center', padding: '3rem' }}><span className="spinner" /></div>
            ) : filtered.length === 0 ? (
                <motion.div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}
                    initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                    <Shield size={48} color="var(--text-muted)" style={{ marginBottom: '1rem' }} />
                    <p style={{ color: 'var(--text-secondary)' }}>No code reviews found</p>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginTop: '0.25rem' }}>Submit code for review in the Agent Console</p>
                </motion.div>
            ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                    {filtered.map((review, i) => {
                        const cfg = severityConfig[review.severity] || severityConfig.info;
                        return (
                            <motion.div key={review.id} className="glass-panel"
                                style={{ padding: '1.25rem' }}
                                initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <div style={{ background: cfg.bg, padding: '6px', borderRadius: '6px' }}>
                                            <cfg.icon size={16} color={cfg.color} />
                                        </div>
                                        <div>
                                            <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>Review #{review.pr_id}</span>
                                            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginLeft: '0.5rem' }}>by {review.author}</span>
                                        </div>
                                    </div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <span className={`status-badge ${review.severity}`}>{review.severity}</span>
                                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                                            {review.created_at ? new Date(review.created_at).toLocaleString() : ''}
                                        </span>
                                    </div>
                                </div>
                                {/* Issues */}
                                {review.issues && review.issues.length > 0 && (
                                    <div style={{ background: 'rgba(0,0,0,0.2)', borderRadius: '8px', padding: '0.75rem' }}>
                                        {review.issues.map((issue, j) => (
                                            <div key={j} style={{ fontSize: '0.8rem', padding: '0.3rem 0', borderBottom: j < review.issues.length - 1 ? '1px solid var(--border-color)' : 'none' }}>
                                                {typeof issue === 'string' ? issue : (issue.summary || issue.message || JSON.stringify(issue))}
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </motion.div>
                        );
                    })}
                </div>
            )}
        </div>
    );
};

export default CodeReviews;
