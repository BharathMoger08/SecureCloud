/* auth.js - all authentication related API calls */
const BASE = 'http://127.0.0.1:8000/api/auth';

async function _fetchJSON(url, opts = {}) {
  const res = await fetch(url, opts);
  const contentType = res.headers.get('content-type') || '';
  const isJSON = contentType.includes('application/json');
  const body = isJSON ? await res.json() : await res.text();
  if (!res.ok) {
    // try to provide helpful message
    const err =
      isJSON && body.detail
        ? body.detail
        : isJSON
        ? JSON.stringify(body)
        : body;
    throw new Error(err || `HTTP ${res.status}`);
  }
  return body;
}

export async function registerUser({ username, email, password }) {
  return _fetchJSON(`${BASE}/register/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, email, password }),
  });
}

export async function loginUser({ email, password }) {
  return _fetchJSON(`${BASE}/login/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
}

/* login mfa verification */
export async function loginMFA({ mfa_token, totp_code }) {
  return _fetchJSON(`${BASE}/login/mfa/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mfa_token, totp_code }),
  });
}

/* enroll mfa - typically requires Authorization (access token) */
export async function enrollMFA({ accessToken }) {
  return _fetchJSON(`${BASE}/mfa/enroll/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({}), // backend might ignore body
  });
}

/* verify enrollment */
export async function verifyEnroll({ accessToken, totp_code }) {
  return _fetchJSON(`${BASE}/mfa/verify-enroll/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({ totp_code }),
  });
}
