// js/utils/config.js
export const BASE_URL = 'http://127.0.0.1:8000/'; // Backend base URL

/**
 * apiUrl(path)
 * Safely builds a complete API endpoint URL.
 */
export function apiUrl(path = '') {
  path = path.replace(/^\/+/, '');
  console.log(path); // Remove leading slashes
  if (path.startsWith('api/')) {
    console.log(path);
    return `${BASE_URL}${path}`;
  }
  return `${BASE_URL}api/${path}`;
}
