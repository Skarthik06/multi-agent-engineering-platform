import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import AgentConsole from './pages/AgentConsole';
import Projects from './pages/Projects';
import Evaluation from './pages/Evaluation';
import SprintBoard from './pages/SprintBoard';
import CodeReviews from './pages/CodeReviews';
import TestRuns from './pages/TestRuns';
import AgentExecutions from './pages/AgentExecutions';
import AuditLog from './pages/AuditLog';
import KnowledgeBase from './pages/KnowledgeBase';
import JiraIntegrator from './pages/JiraIntegrator';
import Layout from './components/Layout';

const ProtectedRoute = ({ children }) => {
    const { user, loading } = useAuth();

    if (loading) return (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', color: 'white' }}>
            <span className="spinner" style={{ width: 32, height: 32 }} />
        </div>
    );

    if (!user) {
        return <Navigate to="/login" replace />;
    }

    return <Layout>{children}</Layout>;
};

function App() {
    return (
        <Router>
            <AuthProvider>
                <Routes>
                    <Route path="/login" element={<Login />} />
                    <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
                    <Route path="/console" element={<ProtectedRoute><AgentConsole /></ProtectedRoute>} />
                    <Route path="/projects" element={<ProtectedRoute><Projects /></ProtectedRoute>} />
                    <Route path="/jira" element={<ProtectedRoute><JiraIntegrator /></ProtectedRoute>} />
                    <Route path="/evaluation" element={<ProtectedRoute><Evaluation /></ProtectedRoute>} />
                    <Route path="/sprints/:sprintId" element={<ProtectedRoute><SprintBoard /></ProtectedRoute>} />
                    <Route path="/reviews" element={<ProtectedRoute><CodeReviews /></ProtectedRoute>} />
                    <Route path="/test-runs" element={<ProtectedRoute><TestRuns /></ProtectedRoute>} />
                    <Route path="/executions" element={<ProtectedRoute><AgentExecutions /></ProtectedRoute>} />
                    <Route path="/audit" element={<ProtectedRoute><AuditLog /></ProtectedRoute>} />
                    <Route path="/knowledge" element={<ProtectedRoute><KnowledgeBase /></ProtectedRoute>} />
                    <Route path="/" element={<Navigate to="/dashboard" replace />} />
                </Routes>
            </AuthProvider>
        </Router>
    );
}

export default App;
