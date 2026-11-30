/**
 * Central API client with normalized error handling according to Appendix C.
 */

const API_BASE = import.meta.env.VITE_API_URL || (import.meta.env.PROD ? 'https://promptiq-2ifl.onrender.com' : '');

export class ApiError extends Error {
  constructor(code, message, details = []) {
    super(message);
    this.name = 'ApiError';
    this.code = code;
    this.details = details;
  }
}

async function request(url, options = {}) {
  const token = localStorage.getItem('promptiq_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const targetUrl = url.startsWith('http') ? url : `${API_BASE}${url}`;

  try {
    const response = await fetch(targetUrl, { ...options, headers });
    let data;
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      data = await response.json();
    } else {
      data = await response.text();
    }

    if (!response.ok) {
      if (data && data.error) {
        throw new ApiError(data.error.code, data.error.message, data.error.details || []);
      }
      throw new ApiError(
        response.status === 404 ? 'NOT_FOUND' : 'INTERNAL_ERROR',
        typeof data === 'string' ? data : 'An unexpected server error occurred.'
      );
    }

    return data;
  } catch (err) {
    if (err instanceof ApiError) {
      throw err;
    }
    // Network or connection failure
    throw new ApiError('SERVICE_UNAVAILABLE', "Can't reach the PromptIQ server. Make sure the backend is running on port 8000.");
  }
}

export const api = {
  getHealth: () => request('/api/health'),
  evaluatePrompt: (prompt, category) => request('/api/evaluate', {
    method: 'POST',
    body: JSON.stringify({ prompt, category }),
  }),
  improvePrompt: ({ prompt, category, evaluation_id, mode }) => request('/api/improve', {
    method: 'POST',
    body: JSON.stringify({ prompt, category, evaluation_id, mode }),
  }),
  getHistory: (limit = 50, offset = 0) => request(`/api/history?limit=${limit}&offset=${offset}`),
  deleteHistoryItem: (id) => request(`/api/history/${id}`, {
    method: 'DELETE',
  }),
};
