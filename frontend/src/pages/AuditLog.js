import React, { useState, useEffect } from 'react';
import api from '../api';
import { motion } from 'framer-motion';
import { ScrollText, User, Clock } from 'lucide-react';

const AuditLog = () => {
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        api.get('/audit-logs').then(res => {
            setLogs(res.data);
            setLoading(false);
        }).catch(err => {
            setError(err.response?.data?.detail || 'Failed to load audit logs');
            setLoading(false);
        });
    }, []);

    const actionColors = {
        'POST': 'var(--success)',
        'GET': 'var(--accent-primary)',
        'PATCH': 'var(--warning)',
        'DELETE': 'var(--danger)',
    };

    const getMethodColor = (action) => {
        const method = action?.split(' ')[0]?.toUpperCase();
        return actionColors[method] || 'var(--text-secondary)';
    };

    return (
        <div>
            <div className="page-header">
                <h1>Audit Log</h1>
                <p>Complete activity trail of all platform actions</p>
            </div>

            {error && (
                <div className="glass-panel" style={{ padding: '1rem', borderColor: 'var(--danger)', marginBottom: '1.5rem' }}>
                    <p style={{ color: 'var(--danger)', fontSize: '0.85rem' }}>⚠️ {error}</p>
                </div>
            )}

            {loading ? (
                <div style={{ textAlign: 'center', padding: '3rem' }}><span className="spinner" /></div>
            ) : logs.length === 0 ? (
                <motion.div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}
                    initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                    <ScrollText size={48} color="var(--text-muted)" style={{ marginBottom: '1rem' }} />
                    <p style={{ color: 'var(--text-secondary)' }}>No activity recorded yet</p>
                </motion.div>
            ) : (
                <motion.div className="glass-panel" style={{ padding: '0', overflow: 'hidden' }}
                    initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Time</th>
                                <th>User</th>
                                <th>Action</th>
                                <th>Details</th>
                            </tr>
                        </thead>
                        <tbody>
                            {logs.map((log, i) => (
                                <tr key={log.id}>
                                    <td>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                                            <Clock size={12} color="var(--text-muted)" />
                                            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', whiteSpace: 'nowrap' }}>
                                                {log.timestamp ? new Date(log.timestamp).toLocaleString() : '-'}
                                            </span>
                                        </div>
                                    </td>
                                    <td>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                                            <User size={12} color="var(--text-muted)" />
                                            <span style={{ fontSize: '0.85rem', fontWeight: 500 }}>{log.user}</span>
                                        </div>
                                    </td>
                                    <td>
                                        <span style={{ color: getMethodColor(log.action), fontWeight: 600, fontSize: '0.85rem', fontFamily: 'monospace' }}>
                                            {log.action}
                                        </span>
                                    </td>
                                    <td>
                                        <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                                            {log.details ? (typeof log.details === 'string' ? log.details : JSON.stringify(log.details).substring(0, 80)) : '-'}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </motion.div>
            )}
        </div>
    );
};

export default AuditLog;
