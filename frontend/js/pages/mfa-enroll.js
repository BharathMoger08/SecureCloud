// mfa-enroll.js
import { verifyEnroll } from '../api/auth.js';
import { getAccess } from '../utils/storage.js';
import { showToast } from '../components/toast.js';

const enrollRaw = sessionStorage.getItem('mfa_enroll');
if (!enrollRaw) {
  showToast('No MFA enrollment found. Please sign up/login first.', 'error');
  setTimeout(() => (location.href = 'login.html'), 900);
} else {
  try {
    const enroll = JSON.parse(enrollRaw);
    renderEnroll(enroll);
  } catch (e) {
    console.error(e);
    showToast('Bad enroll data. Please login and try again.', 'error');
    setTimeout(() => (location.href = 'login.html'), 900);
  }
}

function renderEnroll(enroll) {
  const qrWrap = document.getElementById('qrWrap');
  qrWrap.innerHTML = '';

  const qrBox = document.createElement('div');
  qrBox.className = 'qr-img';
  const img = document.createElement('img');
  img.src = enroll.qr_code_data_url;
  img.alt = 'mfa-qr';
  img.style.width = '100%';
  img.style.height = '100%';
  img.style.objectFit = 'contain';
  qrBox.appendChild(img);

  const right = document.createElement('div');
  right.style.flex = '1';
  right.style.minWidth = '180px';

  const secretBlock = document.createElement('div');
  secretBlock.className = 'small text-muted';
  secretBlock.innerHTML = `<strong>Secret</strong><div style="margin-top:8px;font-family:monospace">${extractSecret(
    enroll.provisioning_uri
  )}</div>`;

  const rcTitle = document.createElement('div');
  rcTitle.className = 'mt-8 small';
  rcTitle.innerText = 'Recovery Codes (store them safely)';

  const recovWrap = document.createElement('div');
  recovWrap.className = 'recovery mt-8';
  enroll.recovery_codes.forEach((c) => {
    const el = document.createElement('div');
    el.className = 'code';
    el.innerText = c;
    recovWrap.appendChild(el);
  });

  right.appendChild(secretBlock);
  right.appendChild(rcTitle);
  right.appendChild(recovWrap);

  qrWrap.appendChild(qrBox);
  qrWrap.appendChild(right);
}

/* helper to parse secret from otpauth URI */
function extractSecret(uri) {
  try {
    const m = uri.match(/secret=([A-Z0-9]+)/i);
    return m ? m[1] : '(secret not found)';
  } catch (e) {
    return '(secret parse error)';
  }
}

/* verify enrollment */
document
  .getElementById('verifyEnrollBtn')
  .addEventListener('click', async () => {
    const code = document.getElementById('verifyCode').value.trim();
    if (!/^\d{6}$/.test(code)) {
      showToast('Enter a 6-digit code', 'error');
      return;
    }
    const access = getAccess();
    if (!access) {
      showToast('No access token, please login again', 'error');
      setTimeout(() => (location.href = 'login.html'), 900);
      return;
    }

    try {
      showToast('Verifying...', 'info');
      const res = await verifyEnroll({ accessToken: access, totp_code: code });
      if (res.mfa_enabled) {
        showToast('MFA enabled! Redirecting to dashboard', 'success', 2200);
        sessionStorage.removeItem('mfa_enroll');
        setTimeout(() => (location.href = 'dashboard.html'), 1000);
      } else {
        showToast('Unexpected response during verify', 'error');
      }
    } catch (err) {
      console.error(err);
      showToast('Verify failed: ' + err.message, 'error', 4200);
    }
  });
