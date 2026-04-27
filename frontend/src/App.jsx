import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AuthForm } from './components/Auth/AuthForm';
import { UploadZone } from './components/Upload/UploadZone';
import { ChatInterface } from './components/Chat/ChatInterface';

const Dashboard = () => {
  const [activePdfId, setActivePdfId] = useState(null);
  const { logout } = useAuth();

  return (
    <div className="container animate-fade-in">
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '3rem' }}>
        <div>
          <h1 style={{ fontSize: '2rem', fontWeight: '800', background: 'linear-gradient(to right, #6366f1, #10b981)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            AI PDF Chat
          </h1>
          <p style={{ color: 'var(--text-muted)' }}>Production-grade RAG Assistant</p>
        </div>
        <button onClick={logout} style={{ background: 'rgba(239, 68, 68, 0.1)', color: '#ef4444' }}>
          Logout
        </button>
      </header>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '2rem' }}>
        <aside>
          <UploadZone onUploadSuccess={(data) => setActivePdfId(data.pdf_id)} />
          {activePdfId && (
            <div className="glass" style={{ marginTop: '1.5rem', padding: '1rem', borderLeft: '4px solid var(--accent)' }}>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>Active Document</p>
              <p style={{ fontWeight: '600' }}>ID: {activePdfId.substring(0, 8)}...</p>
            </div>
          )}
        </aside>

        <main>
          <ChatInterface activePdfId={activePdfId} />
        </main>
      </div>
    </div>
  );
};

const AppContent = () => {
  const { token } = useAuth();

  return (
    <div style={{ minHeight: '100vh', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
      {!token ? <AuthForm /> : <Dashboard />}
    </div>
  );
};
// 
// 
function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
