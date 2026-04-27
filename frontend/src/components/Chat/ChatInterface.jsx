import React, { useState, useRef, useEffect } from 'react';
import { chatApi } from '../../services/api';

export const ChatInterface = ({ activePdfId }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMsg = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await chatApi.ask(input, activePdfId);
      const aiMsg = { role: 'ai', content: response.answer };
      setMessages(prev => [...prev, aiMsg]);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'error', content: err.message }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="glass" style={{ display: 'flex', flexDirection: 'column', height: '600px' }}>
      <div 
        ref={scrollRef}
        style={{ 
          flex: 1, 
          overflowY: 'auto', 
          padding: '1.5rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1rem'
        }}
      >
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', color: 'var(--text-muted)', marginTop: '2rem' }}>
            Ask anything about your document...
          </div>
        )}
        {messages.map((msg, i) => (
          <div 
            key={i}
            style={{ 
              alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '80%',
              padding: '0.75rem 1rem',
              borderRadius: '12px',
              background: msg.role === 'user' ? 'var(--primary)' : 'rgba(255,255,255,0.05)',
              color: 'white',
              fontSize: '0.9375rem'
            }}
          >
            {msg.content}
          </div>
        ))}
        {isLoading && (
          <div style={{ alignSelf: 'flex-start', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
            Thinking...
          </div>
        )}
      </div>

      <form 
        onSubmit={handleSend}
        style={{ padding: '1.5rem', borderTop: '1px solid var(--glass-border)' }}
      >
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <input
            className="input-field"
            style={{ marginBottom: 0 }}
            placeholder="Type your question..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button className="btn-primary" type="submit" disabled={isLoading}>
            Send
          </button>
        </div>
      </form>
    </div>
  );
};
