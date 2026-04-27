const API_URL = 'http://127.0.0.1:8000';

export const apiRequest = async (endpoint, options = {}) => {
  const token = localStorage.getItem('token');
  const headers = {
    ...options.headers,
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Something went wrong');
  }

  return response.json();
};

export const authApi = {
  login: (email, password) => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    return apiRequest('/auth/login', {
      method: 'POST',
      body: formData,
    });
  },
  register: (email, password, fullName) => {
    return apiRequest('/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password, full_name: fullName }),
    });
  },
};

export const docApi = {
  upload: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiRequest('/documents/upload', {
      method: 'POST',
      body: formData,
    });
  },
};

export const chatApi = {
  ask: (question, pdfId = null) => {
    return apiRequest('/chat/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question, pdf_id: pdfId }),
    });
  },
};
