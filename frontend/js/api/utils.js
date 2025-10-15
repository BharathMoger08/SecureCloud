// js/api/utils.js
import { BASE_URL, apiUrl } from '../utils/config.js';
import { getAccess } from '../utils/storage.js';

/**
 * Returns headers with optional Content-Type and JWT token.
 */
export function authHeaders(addContentType = true) {
  const token = getAccess();
  const base = token ? { Authorization: `Bearer ${token}` } : {};
  return addContentType
    ? { 'Content-Type': 'application/json', ...base }
    : base;
}

/**
 * Generic fetch wrapper that returns JSON or throws an error.
 */
export async function fetchJSON(url, options = {}) {
  const res = await fetch(url, options);
  const ct = res.headers.get('content-type') || '';
  const isJSON = ct.includes('application/json');
  const body = isJSON ? await res.json() : await res.text();

  if (!res.ok) {
    const errorMsg =
      (isJSON && body?.detail) ||
      (typeof body === 'string' ? body : JSON.stringify(body));
    throw new Error(errorMsg || `HTTP ${res.status}`);
  }
  return body;
}

export { BASE_URL, apiUrl };
