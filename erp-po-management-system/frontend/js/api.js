/**
 * API client with JWT and base URL.
 */
const API_BASE = window.API_BASE || 'http://localhost:8000';

function getHeaders(includeAuth = true) {
  const headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  };
  const token = typeof getToken !== 'undefined' ? getToken() : null;
  if (includeAuth && token) {
    headers['Authorization'] = 'Bearer ' + token;
  }
  return headers;
}

async function apiRequest(method, path, body = null, useAuth = true) {
  const options = {
    method,
    headers: getHeaders(useAuth),
  };
  if (body && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
    options.body = JSON.stringify(body);
  }
  const res = await fetch(API_BASE + path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || (Array.isArray(data.detail) ? data.detail.map(d => d.msg).join(', ') : res.statusText) || 'Request failed');
  }
  return data;
}

const api = {
  get: (path) => apiRequest('GET', path),
  post: (path, body) => apiRequest('POST', path, body),
  patch: (path, body) => apiRequest('PATCH', path, body),
  delete: (path) => apiRequest('DELETE', path),
};
