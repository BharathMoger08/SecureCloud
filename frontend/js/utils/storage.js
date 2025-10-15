// js/utils/storage.js
const ACCESS_KEY = 'sc_access'; // stores JWT access token
const REFRESH_KEY = 'sc_refresh';
const MFA_TOKEN_KEY = 'sc_mfa_token';

export function saveAuth({ access, refresh }) {
  if (access) localStorage.setItem(ACCESS_KEY, access);
  if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
}

export function getAccess() {
  return localStorage.getItem(ACCESS_KEY);
}

export function getRefresh() {
  return localStorage.getItem(REFRESH_KEY);
}

export function clearAuth() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

export function saveMfaToken(token) {
  if (token) localStorage.setItem(MFA_TOKEN_KEY, token);
}
export function getMfaToken() {
  return localStorage.getItem(MFA_TOKEN_KEY);
}
export function clearMfaToken() {
  localStorage.removeItem(MFA_TOKEN_KEY);
}

export function logoutAll() {
  localStorage.clear();
  sessionStorage.clear();
}
