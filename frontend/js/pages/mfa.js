// mfa.js — verify login mfa
import { loginMFA } from '../api/auth.js';
import { saveAuth, getMfaToken, clearAuth } from '../utils/storage.js';
import { showToast } from '../components/toast.js';

const btn = document.getElementById('verifyBtn');
const input = document.getElementById('otpInput');

btn.addEventListener('click', async () => {
  const code = input.value.trim();
  if (!/^\d{6}$/.test(code)) {
    showToast('Enter a valid 6-digit code', 'error');
    return;
  }

  const mfa_token = getMfaToken();
  if (!mfa_token) {
    showToast('MFA token missing. Please login again.', 'error');
    setTimeout(() => (location.href = 'login.html'), 900);
    return;
  }

  try {
    showToast('Verifying MFA…', 'info');
    const res = await loginMFA({ mfa_token, totp_code: code });
    if (res.access) {
      saveAuth({ access: res.access, refresh: res.refresh });
      // clear mfa token after success
      localStorage.removeItem('sc_mfa_token');
      showToast('Logged in successfully', 'success');
      setTimeout(() => (location.href = 'dashboard.html'), 700);
    } else {
      showToast('Unexpected response from server', 'error');
    }
  } catch (err) {
    console.error(err);
    showToast('MFA verify failed: ' + err.message, 'error');
  }
});
