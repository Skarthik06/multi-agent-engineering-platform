
import React, { useEffect, useState } from 'react';
import api from '../api';
import { motion } from 'framer-motion';
import { Terminal, CheckCircle, XCircle, Clock } from 'lucide-react';

const AgentExecutions = () => {
    const [executions, setExecutions] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        api.get('/agent-executions').then(res => {
            setExecutions(res.data);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, []);

    if (loading) {
        return <div style={{ textAlign: 'center', padding: '3rem' }}><span className="spinner" /></div>;
    }

    return (
        <div>
            <div className="page-header">
                <h1>Agent Executions</h1>
                <p>History of AI agent tasks and operations.</p>
            </div>

            <motion.div className="glass-panel" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
                {executions.length === 0 ? (
                    <div className="empty-state">No agent executions found.</div>
                ) : (
                    <table className="table" style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr style={{ borderBottom: '1px solid var(--border-color)' }}>
                                <th style={{ padding: '1rem' }}>ID</th>
                                <th style={{ padding: '1rem' }}>Agent</th>
                                <th style={{ padding: '1rem' }}>Status</th>
                                <th style={{ padding: '1rem' }}>Result Preview</th>
                                <th style={{ padding: '1rem' }}>Date</th>
                            </tr>
                        </thead>
                        <tbody>
                            {executions.map((exec) => (
                                <tr key={exec.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                                    <td style={{ padding: '1rem', color: 'var(--text-muted)' }}>#{exec.id}</td>
                                    <td style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <Terminal size={16} color="var(--accent-primary)" />
                                        <span style={{ fontWeight: 600 }}>{exec.agent_name}</span>
                                    </td>
                                    <td style={{ padding: '1rem' }}>
                                        <div style={{
                                            display: 'inline-flex', alignItems: 'center', gap: '4px',
                                            padding: '4px 8px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 600,
                                            backgroundColor: exec.status === 'completed' ? 'rgba(34,197,94,0.1)' : exec.status === 'failed' ? 'rgba(239,68,68,0.1)' : 'rgba(234,179,8,0.1)',
                                            color: exec.status === 'completed' ? 'var(--success)' : exec.status === 'failed' ? 'var(--danger)' : 'var(--warning)'
                                        }}>
                                            {exec.status === 'completed' ? <CheckCircle size={12} /> : exec.status === 'failed' ? <XCircle size={12} /> : <Clock size={12} />}
                                            {exec.status.toUpperCase()}
                                        </div>
                                    </td>
                                    <td style={{ padding: '1rem', maxWidth: '300px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', color: 'var(--text-muted)' }}>
                                        {exec.result
                                            ? (typeof exec.result === 'object' ? JSON.stringify(exec.result) : exec.result)
                                            : "N/A"}
                                    </td>
                                    <td style={{ padding: '1rem', color: 'var(--text-muted)' }}>
                                        {new Date(exec.created_at).toLocaleString()}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </motion.div>
        </div>
    );
};

export default AgentExecutions;
