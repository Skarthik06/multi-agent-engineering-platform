import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';
import { motion } from 'framer-motion';
import { FolderPlus, Folder, User, GitBranch, Plus, Layers, ArrowRight } from 'lucide-react';

const Projects = () => {
    const navigate = useNavigate();
    const [projects, setProjects] = useState([]);
    const [newName, setNewName] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [creating, setCreating] = useState(false);
    const [expandedId, setExpandedId] = useState(null);
    const [projectDetail, setProjectDetail] = useState(null);
    const [repoName, setRepoName] = useState('');
    const [repoUrl, setRepoUrl] = useState('');

    // Jira Link State
    const [jiraProjectKey, setJiraProjectKey] = useState('');
    const [jiraBoardId, setJiraBoardId] = useState('');
    const [linkingJira, setLinkingJira] = useState(false);

    const fetchProjects = async () => {
        setLoading(true);
        try {
            const res = await api.get('/projects');
            setProjects(res.data);
        } catch (err) {
            setError('Failed to fetch projects');
        }
        setLoading(false);
    };

    useEffect(() => {
        fetchProjects();
    }, []);

    const handleCreate = async (e) => {
        e.preventDefault();
        if (!newName.trim()) return;
        setCreating(true);
        setError(null);
        try {
            await api.post('/projects', { name: newName.trim() });
            setNewName('');
            fetchProjects();
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to create project');
        }
        setCreating(false);
    };

    const toggleExpand = async (projectId) => {
        if (expandedId === projectId) {
            setExpandedId(null);
            setProjectDetail(null);
            return;
        }
        setExpandedId(projectId);
        try {
            const res = await api.get(`/projects/${projectId}`);
            setProjectDetail(res.data);
        } catch (err) {
            console.error(err);
        }
    };

    const addRepo = async (e, projectId) => {
        e.preventDefault();
        if (!repoName.trim() || !repoUrl.trim()) return;
        try {
            await api.post(`/projects/${projectId}/repositories`, { name: repoName, url: repoUrl });
            setRepoName('');
            setRepoUrl('');
            const res = await api.get(`/projects/${projectId}`);
            setProjectDetail(res.data);
            fetchProjects();
        } catch (err) {
            console.error(err);
        }
    };

    const linkJira = async (e, projectId) => {
        e.preventDefault();
        if (!jiraProjectKey.trim() || !jiraBoardId.trim()) return;
        setLinkingJira(true);
        try {
            await api.post(`/projects/${projectId}/jira-link`, {
                project_key: jiraProjectKey.trim(),
                board_id: parseInt(jiraBoardId.trim())
            });
            setJiraProjectKey('');
            setJiraBoardId('');
            const res = await api.get(`/projects/${projectId}`);
            setProjectDetail(res.data);
            fetchProjects();
        } catch (err) {
            alert(err.response?.data?.detail || 'Failed to link Jira project');
            console.error(err);
        } finally {
            setLinkingJira(false);
        }
    };

    const createSprint = async (projectId) => {
        try {
            const res = await api.post(`/projects/${projectId}/sprints`, { velocity: 20 });
            navigate(`/sprints/${res.data.id}`);
        } catch (err) {
            console.error(err);
            alert(err.response?.data?.detail || 'Failed to create sprint');
        }
    };

    return (
        <div>
            <div className="page-header">
                <h1>Projects</h1>
                <p>Manage projects, repositories, and sprints</p>
            </div>

            {/* Create */}
            <motion.div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '2rem' }}
                initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
                <h3 style={{ fontSize: '0.95rem', marginBottom: '1rem' }}>Create New Project</h3>
                <form onSubmit={handleCreate} style={{ display: 'flex', gap: '0.75rem' }}>
                    <input className="input-field" placeholder="Project name..." value={newName} onChange={e => setNewName(e.target.value)} style={{ flex: 1 }} />
                    <button type="submit" className="btn-primary" disabled={creating || !newName.trim()}>
                        <FolderPlus size={16} /> {creating ? 'Creating...' : 'Create'}
                    </button>
                </form>
                {error && <p style={{ color: 'var(--danger)', fontSize: '0.8rem', marginTop: '0.75rem' }}>{error}</p>}
            </motion.div>

            {/* Project List */}
            {loading ? (
                <div style={{ textAlign: 'center', padding: '3rem' }}><span className="spinner" /></div>
            ) : projects.length === 0 ? (
                <motion.div className="glass-panel" style={{ padding: '3rem', textAlign: 'center' }}
                    initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                    <Folder size={48} color="var(--text-muted)" style={{ marginBottom: '1rem' }} />
                    <p style={{ color: 'var(--text-secondary)' }}>No projects yet. Create one above!</p>
                </motion.div>
            ) : (
                <div style={{ display: 'grid', gap: '0.75rem' }}>
                    {projects.map((project, i) => (
                        <motion.div key={project.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}>
                            <div className="glass-panel project-card" onClick={() => toggleExpand(project.id)} style={{ cursor: 'pointer' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flex: 1 }}>
                                    <div style={{ background: 'var(--accent-glow)', padding: '8px', borderRadius: '8px' }}>
                                        <Folder size={18} color="var(--accent-primary)" />
                                    </div>
                                    <div style={{ flex: 1 }}>
                                        <h4 style={{ fontSize: '0.95rem', fontWeight: 600 }}>{project.name}</h4>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginTop: '0.2rem' }}>
                                            <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                                <User size={12} /> {project.owner}
                                            </span>
                                            <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                                <GitBranch size={12} /> {project.repos} repos
                                            </span>
                                            <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                                <Layers size={12} /> {project.sprints} sprints
                                            </span>
                                            {projectDetail?.id === project.id && projectDetail.jira_project_key && (
                                                <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.75rem', color: '#0052CC', backgroundColor: '#DEEBFF', padding: '2px 6px', borderRadius: '4px', fontWeight: 600 }}>
                                                    JIRA: {projectDetail.jira_project_key}
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                    <ArrowRight size={16} color="var(--text-muted)" style={{ transform: expandedId === project.id ? 'rotate(90deg)' : 'none', transition: 'transform 0.2s' }} />
                                </div>
                            </div>

                            {/* Expanded Detail */}
                            {expandedId === project.id && projectDetail && (
                                <motion.div className="glass-panel" style={{ padding: '1.25rem', marginTop: '2px', borderTopLeftRadius: 0, borderTopRightRadius: 0 }}
                                    initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}>

                                    {/* Repositories */}
                                    <div style={{ marginBottom: '1.5rem' }}>
                                        <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>Repositories</h4>
                                        {projectDetail.repositories?.length > 0 ? (
                                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginBottom: '0.75rem' }}>
                                                {projectDetail.repositories.map(r => (
                                                    <div key={r.id} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                                                        <GitBranch size={14} color="var(--accent-primary)" />
                                                        <span style={{ fontWeight: 500 }}>{r.name}</span>
                                                        <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>— {r.url}</span>
                                                    </div>
                                                ))}
                                            </div>
                                        ) : <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>No repositories</p>}

                                        <form onSubmit={e => addRepo(e, project.id)} style={{ display: 'flex', gap: '0.5rem', marginTop: '0.5rem' }}>
                                            <input className="input-field" placeholder="Repo name" value={repoName} onChange={e => setRepoName(e.target.value)} style={{ flex: 1 }} />
                                            <input className="input-field" placeholder="URL" value={repoUrl} onChange={e => setRepoUrl(e.target.value)} style={{ flex: 1 }} />
                                            <button type="submit" className="btn-secondary"><Plus size={14} /></button>
                                        </form>
                                    </div>

                                    {/* Atlassian Jira Link */}
                                    <div style={{ marginBottom: '1.5rem', padding: '1rem', backgroundColor: 'var(--bg-secondary)', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                                        <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                            <span style={{ color: '#0052CC', fontWeight: 600 }}>Atlassian Jira Link</span>
                                            {projectDetail.jira_project_key && (
                                                <span style={{ fontSize: '0.7rem', color: 'var(--success)', border: '1px solid var(--success)', padding: '2px 6px', borderRadius: '4px' }}>Connected</span>
                                            )}
                                        </h4>

                                        {projectDetail.jira_project_key ? (
                                            <div style={{ fontSize: '0.85rem' }}>
                                                <p><strong>Project Key:</strong> {projectDetail.jira_project_key}</p>
                                                <p><strong>Board ID:</strong> {projectDetail.jira_board_id}</p>
                                                <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginTop: '0.5rem' }}>If you create a sprint or story below, it will automatically mirror to Jira.</p>
                                            </div>
                                        ) : (
                                            <form onSubmit={e => linkJira(e, project.id)} style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                                                <input className="input-field" placeholder="Jira Project Key (e.g. SCRUM)" value={jiraProjectKey} onChange={e => setJiraProjectKey(e.target.value)} style={{ flex: 1, minWidth: '150px' }} />
                                                <input className="input-field" type="number" placeholder="Jira Board ID (e.g. 1)" value={jiraBoardId} onChange={e => setJiraBoardId(e.target.value)} style={{ flex: 1, minWidth: '150px' }} />
                                                <button type="submit" className="btn-secondary" disabled={linkingJira}>
                                                    {linkingJira ? 'Linking...' : 'Link Jira'}
                                                </button>
                                            </form>
                                        )}
                                    </div>

                                    {/* Sprints */}
                                    <div>
                                        <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>Sprints</h4>
                                        {projectDetail.sprints?.length > 0 ? (
                                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginBottom: '0.75rem' }}>
                                                {projectDetail.sprints.map(s => (
                                                    <div key={s.id} className="btn-secondary" onClick={() => navigate(`/sprints/${s.id}`)}
                                                        style={{ cursor: 'pointer', justifyContent: 'space-between' }}>
                                                        <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                                            <Layers size={14} />
                                                            Sprint #{s.id}
                                                            <span className={`status-badge ${s.status}`}>{s.status}</span>
                                                        </span>
                                                        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{s.velocity} velocity</span>
                                                    </div>
                                                ))}
                                            </div>
                                        ) : <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>No sprints</p>}

                                        <button className="btn-primary" onClick={() => createSprint(project.id)} style={{ fontSize: '0.8rem' }}>
                                            <Plus size={14} /> New Sprint
                                        </button>
                                    </div>
                                </motion.div>
                            )}
                        </motion.div>
                    ))}
                </div>
            )}

        </div>
    );
};

export default Projects;
