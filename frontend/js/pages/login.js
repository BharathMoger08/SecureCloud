// login.js
import { loginUser, loginMFA } from '../api/auth.js';
import { saveAuth, saveMfaToken } from '../utils/storage.js';
import { showToast } from '../components/toast.js';

const form = document.getElementById('loginForm');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const email = document.getElementById('loginEmail').value.trim();
  const password = document.getElementById('loginPassword').value;

  if (!email || !password) {
    showToast('Please enter email and password', 'error');
    return;
  }

  try {
    showToast('Signing in…', 'info');
    const res = await loginUser({ email, password });

    if (res.access) {
      saveAuth({ access: res.access, refresh: res.refresh });
      showToast('Login successful — redirecting', 'success');
      setTimeout(() => (location.href = 'dashboard.html'), 800);
      return;
    }

    // handle MFA required response
    if (res.mfa_required) {
      // save mfa_token for the next step
      saveMfaToken(res.mfa_token);
      showToast('MFA required — enter code', 'info');
      // redirect to mfa verify page
      setTimeout(() => (location.href = 'mfa.html'), 700);
      return;
    }

    showToast('Unexpected response from server', 'error');
  } catch (err) {
    console.error(err);
    showToast('Login failed: ' + err.message, 'error');
  }
});
