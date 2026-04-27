import React, { useState } from 'react';
import { docApi } from '../../services/api';

export const UploadZone = ({ onUploadSuccess }) => {
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    if (file.type !== 'application/pdf') {
      setError('Please upload a valid PDF file.');
      return;
    }

    setIsUploading(true);
    setError('');
    try {
      const result = await docApi.upload(file);
      onUploadSuccess(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="glass" style={{ padding: '2rem', textAlign: 'center' }}>
      <h3 style={{ marginBottom: '1rem' }}>Upload Document</h3>
      <p style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', fontSize: '0.875rem' }}>
        Support for PDFs up to 50MB
      </p>
      
      <label className="btn-primary" style={{ display: 'inline-block', cursor: 'pointer' }}>
        {isUploading ? 'Processing...' : 'Select PDF'}
        <input 
          type="file" 
          accept=".pdf" 
          onChange={handleFileChange} 
          style={{ display: 'none' }}
          disabled={isUploading}
        />
      </label>

      {error && <div style={{ color: '#ef4444', marginTop: '1rem', fontSize: '0.875rem' }}>{error}</div>}
    </div>
  );
};
