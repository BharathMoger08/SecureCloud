// js/api/user.js
import { apiUrl } from '../utils/config.js';
import { authHeaders, fetchJSON } from './utils.js';

// 🧩 Get profile info
export async function getUserProfile() {
  return fetchJSON(apiUrl('auth/profile/'), {
    method: 'GET',
    headers: authHeaders(),
  });
}

// 🖼️ Upload profile image
export async function uploadProfileImage(file) {
  const formData = new FormData();
  formData.append('profile_image', file);

  const tokenHeaders = authHeaders(false); // no JSON content-type
  const res = await fetch(apiUrl('auth/profile/image/'), {
    method: 'PUT',
    headers: tokenHeaders,
    body: formData,
  });

  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`Upload failed: ${errText}`);
  }

  return res.json();
}

// 🔐 Enroll MFA
export async function enrollMFA() {
  return fetchJSON(apiUrl('auth/mfa/enroll/'), {
    method: 'POST',
    headers: authHeaders(),
  });
}

// 🔓 Disable MFA
export async function disableMFA(data) {
  return fetchJSON(apiUrl('auth/mfa/disable/'), {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(data),
  });
}

// 🔑 Change Password
export async function changePassword(data) {
  return fetchJSON(apiUrl('auth/change-password/'), {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(data),
  });
}

export async function verifyEnrollMFA(data) {
  const res = await fetch('http://127.0.0.1:8000/api/auth/mfa/verify-enroll/', {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(data),
  });

  if (!res.ok) {
    const errData = await res.json();
    throw new Error(errData.detail || 'MFA verification failed');
  }

  return await res.json();
}
