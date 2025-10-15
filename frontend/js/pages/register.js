// register.js
import { registerUser, enrollMFA } from '../api/auth.js';
import { saveAuth } from '../utils/storage.js';
import { showToast } from '../components/toast.js';

const form = document.getElementById('registerForm');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const username = document.getElementById('regUsername').value.trim();
  const email = document.getElementById('regEmail').value.trim();
  const password = document.getElementById('regPassword').value;

  if (!username || !email || password.length < 8) {
    showToast('Fill all fields and ensure password ≥8 chars', 'error');
    return;
  }

  try {
    showToast('Creating account…', 'info', 2000);
    const reg = await registerUser({ username, email, password });

    // registration succeeded; now login automatically to obtain tokens & enroll MFA
    // try login
    const loginRes = await (
      await fetch('http://127.0.0.1:8000/api/auth/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      })
    ).json();

    if (loginRes.access) {
      saveAuth({ access: loginRes.access, refresh: loginRes.refresh });
      showToast('Registered and logged in. Enrolling MFA…', 'success', 1800);

      // call enroll endpoint using access token
      const enrollRes = await enrollMFA({ accessToken: loginRes.access });

      // store enroll result temporarily in sessionStorage to show on enroll page
      sessionStorage.setItem('mfa_enroll', JSON.stringify(enrollRes));
      // redirect to enroll page
      setTimeout(() => (window.location.href = 'mfa-enroll.html'), 900);
    } else {
      // If backend didn't return tokens or returned mfa_required (rare on fresh register)
      showToast('Registered. Please login to continue.', 'success', 2200);
      setTimeout(() => (window.location.href = 'login.html'), 900);
    }
  } catch (err) {
    console.error(err);
    showToast(`Registration failed: ${err.message}`, 'error', 4500);
  }
});
