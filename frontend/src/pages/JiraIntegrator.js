import React, { useEffect, useState } from 'react';
import api from '../api';
import { motion } from 'framer-motion';
import { FolderKanban } from 'lucide-react';

const JiraIntegrator = () => {
    const [sprintData, setSprintData] = useState({ jira_sprints: [], local_sprints: [] });
    const [syncingJira, setSyncingJira] = useState(false);
    const [jiraError, setJiraError] = useState(null);
    const [projectKey, setProjectKey] = useState('');
    const [boardId, setBoardId] = useState('');

    const fetchSprints = () => {
        api.get('/analytics/sprints').then(res => setSprintData(res.data)).catch(console.error);
    };

    useEffect(() => {
        fetchSprints();
    }, []);

    const handleJiraSync = async (e) => {
        e.preventDefault();
        if (!projectKey || !boardId) {
            setJiraError('Please provide both Project Key and Board ID.');
            return;
        }
        setSyncingJira(true);
        setJiraError(null);
        try {
            await api.post('/jira/sync', { project_key: projectKey, board_id: parseInt(boardId) });
            fetchSprints();
        } catch (err) {
            setJiraError(err.response?.data?.detail || 'Failed to sync Jira data. Check backend logs and credentials.');
        } finally {
            setSyncingJira(false);
        }
    };

    const formatDate = (dateStr) => {
        if (!dateStr) return 'TBD';
        return new Date(dateStr).toLocaleDateString([], { month: 'short', day: 'numeric' });
    };

    return (
        <div>
            <div className="page-header">
                <h1>Jira Integrator</h1>
                <p>Sync Atlassian Jira sprints to enable agent risk modeling</p>
            </div>

            <motion.div className="glass-panel" style={{ padding: '2rem' }} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
                <h3 style={{ fontSize: '1.1rem', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <FolderKanban size={20} color="var(--accent-secondary)" /> Synced Jira Sprints
                </h3>

                {sprintData.jira_sprints && sprintData.jira_sprints.length > 0 ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '2rem' }}>
                        {sprintData.jira_sprints.map(sprint => (
                            <div key={sprint.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1.25rem', backgroundColor: 'var(--bg-secondary)', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                                <div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
                                        <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#0052CC', backgroundColor: '#DEEBFF', padding: '2px 6px', borderRadius: '4px' }}>
                                            JIRA
                                        </span>
                                        <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>{sprint.jira_id}</span>
                                        <h4 style={{ fontSize: '1rem', margin: 0 }}>{sprint.name}</h4>
                                    </div>
                                    <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                                        {formatDate(sprint.start_date)} - {formatDate(sprint.end_date)}
                                    </div>
                                </div>

                                <div style={{ textAlign: 'right', display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
                                    <div>
                                        <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.25rem' }}>Velocity Target</p>
                                        <p style={{ fontSize: '1.1rem', fontWeight: 600 }}>{sprint.velocity} pts</p>
                                    </div>
                                    <div>
                                        <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.25rem' }}>Completion progress</p>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                            <div style={{ width: '120px', height: '6px', backgroundColor: 'var(--border-color)', borderRadius: '3px', overflow: 'hidden' }}>
                                                <div style={{
                                                    height: '100%',
                                                    backgroundColor: sprint.completed_points >= sprint.committed_points ? 'var(--success)' : 'var(--accent-primary)',
                                                    width: `${sprint.committed_points > 0 ? Math.min(100, (sprint.completed_points / sprint.committed_points) * 100) : 0}%`
                                                }} />
                                            </div>
                                            <span style={{ fontSize: '0.9rem', fontWeight: 500 }}>
                                                {sprint.completed_points} / {sprint.committed_points}
                                            </span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="empty-state" style={{ padding: '3rem', textAlign: 'center', backgroundColor: 'var(--bg-secondary)', borderRadius: '8px', border: '1px dashed var(--border-color)', marginBottom: '2rem' }}>
                        <FolderKanban size={48} color="var(--text-muted)" style={{ marginBottom: '1rem' }} />
                        <p style={{ color: 'var(--text-muted)' }}>
                            No Jira Sprints synced yet.
                        </p>
                    </div>
                )}

                {/* Sync Form */}
                <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '1.5rem' }}>
                    <h4 style={{ fontSize: '0.9rem', marginBottom: '1rem', color: 'var(--text-secondary)' }}>Sync New Project</h4>
                    {jiraError && <p style={{ color: 'var(--danger)', fontSize: '0.85rem', marginBottom: '1rem' }}>{jiraError}</p>}

                    <form onSubmit={handleJiraSync} style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                        <input
                            type="text"
                            placeholder="Project Key (e.g. PROJ)"
                            className="input-field"
                            style={{ width: '250px' }}
                            value={projectKey}
                            onChange={(e) => setProjectKey(e.target.value)}
                            disabled={syncingJira}
                        />
                        <input
                            type="number"
                            placeholder="Board ID (e.g. 1)"
                            className="input-field"
                            style={{ width: '250px' }}
                            value={boardId}
                            onChange={(e) => setBoardId(e.target.value)}
                            disabled={syncingJira}
                        />
                        <button
                            type="submit"
                            className="btn-primary"
                            disabled={syncingJira || !projectKey || !boardId}
                        >
                            {syncingJira ? 'Syncing...' : 'Sync Jira Data'}
                        </button>
                    </form>
                </div>
            </motion.div>
        </div>
    );
};

export default JiraIntegrator;
