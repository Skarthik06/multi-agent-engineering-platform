import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Lock, User, Zap } from 'lucide-react';

const Login = () => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const { login } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');
        try {
            const success = await login(username, password);
            if (success) {
                navigate('/dashboard');
            }
        } catch (err) {
            setError('Invalid credentials');
        }
        setLoading(false);
    };

    return (
        <div className="login-container">
            <motion.div
                className="glass-panel"
                style={{ padding: '3rem', width: '100%', maxWidth: '420px' }}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.3 }}
            >
                <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
                    <div style={{ display: 'inline-flex', padding: '12px', borderRadius: '12px', background: 'var(--accent-glow)', marginBottom: '1rem' }}>
                        <Zap size={28} color="var(--accent-primary)" />
                    </div>
                    <h2 style={{
                        fontSize: '1.75rem',
                        background: 'linear-gradient(to right, var(--accent-primary), var(--accent-secondary))',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent'
                    }}>
                        Major SK
                    </h2>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginTop: '0.25rem' }}>Engineering Intelligence Platform</p>
                </div>

                <div style={{ backgroundColor: 'rgba(56, 189, 248, 0.1)', border: '1px solid rgba(56, 189, 248, 0.2)', padding: '0.75rem', borderRadius: '8px', marginBottom: '1.5rem', textAlign: 'center' }}>
                    <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--accent-primary)' }}>
                        <strong>Demo Access:</strong> admin / admin123
                    </p>
                </div>

                {error && <p style={{ color: 'var(--danger)', textAlign: 'center', fontSize: '0.85rem', marginBottom: '1rem' }}>{error}</p>}

                <form onSubmit={handleSubmit}>
                    <div style={{ marginBottom: '1.25rem', position: 'relative' }}>
                        <User size={18} style={{ position: 'absolute', top: '13px', left: '12px', color: 'var(--text-muted)' }} />
                        <input
                            type="text"
                            className="input-field"
                            placeholder="Username"
                            style={{ paddingLeft: '40px' }}
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            required
                        />
                    </div>
                    <div style={{ marginBottom: '1.75rem', position: 'relative' }}>
                        <Lock size={18} style={{ position: 'absolute', top: '13px', left: '12px', color: 'var(--text-muted)' }} />
                        <input
                            type="password"
                            className="input-field"
                            placeholder="Password"
                            style={{ paddingLeft: '40px' }}
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>
                    <button type="submit" className="btn-primary" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
                        {loading ? 'Signing in...' : 'Sign In'}
                    </button>
                </form>
            </motion.div>
        </div>
    );
};

export default Login;
