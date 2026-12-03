/**
 * Central API client with normalized error handling according to Appendix C.
 */

const rawBase = (import.meta.env.VITE_API_URL || 'https://promptiq-2ifl.onrender.com').trim().replace(/\/+$/, '');
const API_BASE = rawBase.includes('promptiq-2if1') ? rawBase.replace('promptiq-2if1', 'promptiq-2ifl') : rawBase;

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
  evaluatePrompt: (prompt, category, target_model = 'general') => request('/api/evaluate', {
    method: 'POST',
    body: JSON.stringify({ prompt, category, target_model }),
  }),
  improvePrompt: ({ prompt, category, target_model = 'general', evaluation_id, mode }) => request('/api/improve', {
    method: 'POST',
    body: JSON.stringify({ prompt, category, target_model, evaluation_id, mode }),
  }),
  getHistory: (limit = 50, offset = 0) => request(`/api/history?limit=${limit}&offset=${offset}`),
  deleteHistoryItem: (id) => request(`/api/history/${id}`, {
    method: 'DELETE',
  }),
};
