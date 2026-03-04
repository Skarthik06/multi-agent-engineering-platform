import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../api';
import { motion } from 'framer-motion';
import { ArrowLeft, Plus, RefreshCw } from 'lucide-react';

const columns = [
    { key: 'backlog', label: 'Backlog', color: 'var(--text-muted)' },
    { key: 'todo', label: 'To Do', color: 'var(--accent-primary)' },
    { key: 'in_progress', label: 'In Progress', color: 'var(--warning)' },
    { key: 'done', label: 'Done', color: 'var(--success)' },
];

const SprintBoard = () => {
    const { sprintId } = useParams();
    const navigate = useNavigate();
    const [stories, setStories] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showAdd, setShowAdd] = useState(false);
    const [newTitle, setNewTitle] = useState('');
    const [newPoints, setNewPoints] = useState(1);
    const [syncing, setSyncing] = useState(false);
    const [syncResult, setSyncResult] = useState(null);

    const fetchStories = async () => {
        try {
            const res = await api.get(`/sprints/${sprintId}/stories`);
            setStories(res.data);
        } catch (err) {
            console.error(err);
        }
        setLoading(false);
    };

    const syncFromJira = async () => {
        setSyncing(true);
        setSyncResult(null);
        try {
            const res = await api.post(`/sprints/${sprintId}/jira-sync`);
            setSyncResult(res.data);
            if (res.data.synced > 0) {
                // Re-fetch stories to get updated statuses
                await fetchStories();
            }
        } catch (err) {
            console.error(err);
            setSyncResult({ error: err.response?.data?.detail || 'Sync failed' });
        }
        setSyncing(false);
        // Auto-clear sync result after 5 seconds
        setTimeout(() => setSyncResult(null), 5000);
    };

    useEffect(() => {
        fetchStories().then(() => {
            // Auto-sync from Jira on page load
            syncFromJira();
        });
    }, [sprintId]);

    const moveStory = async (storyId, newStatus) => {
        try {
            await api.patch(`/stories/${storyId}`, { status: newStatus });
            setStories(prev => prev.map(s => s.id === storyId ? { ...s, status: newStatus } : s));
        } catch (err) {
            console.error(err);
            alert(err.response?.data?.detail || 'Failed to update status');
        }
    };

    const addStory = async (e) => {
        e.preventDefault();
        if (!newTitle.trim()) return;
        try {
            await api.post(`/sprints/${sprintId}/stories`, { title: newTitle, points: newPoints });
            setNewTitle('');
            setNewPoints(1);
            setShowAdd(false);
            fetchStories();
        } catch (err) {
            console.error(err);
            alert(err.response?.data?.detail || 'Failed to create story');
        }
    };

    const totalPoints = stories.reduce((s, st) => s + st.points, 0);
    const donePoints = stories.filter(s => s.status === 'done').reduce((s, st) => s + st.points, 0);

    return (
        <div>
            <div className="page-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <button className="btn-secondary" onClick={() => navigate(-1)}><ArrowLeft size={16} /></button>
                    <div>
                        <h1>Sprint Board</h1>
                        <p>{stories.length} stories · {donePoints}/{totalPoints} points completed</p>
                    </div>
                </div>
                <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    <button
                        className="btn-secondary"
                        onClick={syncFromJira}
                        disabled={syncing}
                        title="Pull latest statuses from Jira"
                        style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.8rem' }}
                    >
                        <RefreshCw size={14} className={syncing ? 'spin' : ''} style={syncing ? { animation: 'spin 1s linear infinite' } : {}} />
                        {syncing ? 'Syncing...' : 'Sync from Jira'}
                    </button>
                    <button className="btn-primary" onClick={() => setShowAdd(!showAdd)}>
                        <Plus size={16} /> Add Story
                    </button>
                </div>
            </div>

            {/* Sync Result Banner */}
            {syncResult && (
                <motion.div
                    initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}
                    style={{
                        padding: '0.75rem 1rem',
                        marginBottom: '1rem',
                        borderRadius: '8px',
                        fontSize: '0.8rem',
                        background: syncResult.error ? 'rgba(255,50,50,0.15)' : syncResult.synced > 0 ? 'rgba(0,180,100,0.15)' : 'rgba(100,150,255,0.1)',
                        border: `1px solid ${syncResult.error ? 'rgba(255,50,50,0.3)' : 'rgba(0,180,100,0.3)'}`,
                        color: syncResult.error ? 'var(--danger)' : 'var(--text-secondary)'
                    }}
                >
                    {syncResult.error ? (
                        <span>⚠️ Sync error: {syncResult.error}</span>
                    ) : syncResult.synced > 0 ? (
                        <span>✅ Synced {syncResult.synced} stories from Jira: {syncResult.updated?.map(u => `${u.issue_key} (${u.old_status} → ${u.new_status})`).join(', ')}</span>
                    ) : (
                        <span>✓ All stories are in sync with Jira</span>
                    )}
                </motion.div>
            )}

            {showAdd && (
                <motion.div className="glass-panel" style={{ padding: '1.25rem', marginBottom: '1.5rem' }}
                    initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}>
                    <form onSubmit={addStory} style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-end' }}>
                        <div style={{ flex: 1 }}>
                            <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.25rem', display: 'block' }}>Title</label>
                            <input className="input-field" placeholder="Story title..." value={newTitle} onChange={e => setNewTitle(e.target.value)} />
                        </div>
                        <div style={{ width: 80 }}>
                            <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.25rem', display: 'block' }}>Points</label>
                            <input className="input-field" type="number" min="1" max="21" value={newPoints} onChange={e => setNewPoints(Number(e.target.value))} />
                        </div>
                        <button type="submit" className="btn-primary">Add</button>
                    </form>
                </motion.div>
            )}

            {loading ? (
                <div style={{ textAlign: 'center', padding: '3rem' }}><span className="spinner" /></div>
            ) : (
                <div className="kanban-board">
                    {columns.map(col => {
                        const colStories = stories.filter(s => s.status === col.key);
                        return (
                            <div key={col.key} className="kanban-column">
                                <div className="kanban-column-header">
                                    <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <span style={{ width: 8, height: 8, borderRadius: '50%', background: col.color }} />
                                        {col.label}
                                    </span>
                                    <span className="kanban-count">{colStories.length}</span>
                                </div>
                                <div className="kanban-cards">
                                    {colStories.map((story, i) => (
                                        <motion.div key={story.id} className="kanban-card"
                                            initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.03 }}>
                                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                                <p style={{ fontSize: '0.85rem', fontWeight: 500, flex: 1 }}>{story.title}</p>
                                                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '0.25rem' }}>
                                                    {story.jira_issue_key && (
                                                        <span style={{ fontSize: '0.65rem', color: '#0052CC', backgroundColor: '#DEEBFF', padding: '1px 4px', borderRadius: '4px', fontWeight: 600 }}>
                                                            {story.jira_issue_key}
                                                        </span>
                                                    )}
                                                    <span className="chip" style={{ fontSize: '0.7rem', padding: '2px 8px' }}>{story.points} pts</span>
                                                </div>
                                            </div>
                                            <div className="kanban-card-actions">
                                                {columns.filter(c => c.key !== col.key).map(c => (
                                                    <button key={c.key} className="btn-tiny" onClick={() => moveStory(story.id, c.key)}
                                                        title={`Move to ${c.label}`}>
                                                        → {c.label}
                                                    </button>
                                                ))}
                                            </div>
                                        </motion.div>
                                    ))}
                                    {colStories.length === 0 && (
                                        <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', textAlign: 'center', padding: '1rem' }}>No stories</p>
                                    )}
                                </div>
                            </div>
                        );
                    })}
                </div>
            )}
        </div>
    );
};

export default SprintBoard;

