import {
  getUserProfile,
  uploadProfileImage,
  enrollMFA,
  verifyEnrollMFA,
  disableMFA,
  changePassword,
} from '../api/user.js';
import { showToast } from '../components/toast.js';

const imgEl = document.getElementById('profile-image');
const uploadBtn = document.getElementById('upload-btn');
const imgInput = document.getElementById('image-input');
const mfaStatus = document.getElementById('mfa-status');
const mfaToggle = document.getElementById('mfa-toggle');
const mfaInfo = document.getElementById('mfa-info');
const mfaQrContainer = document.getElementById('mfa-qr-container');

async function loadProfile() {
  try {
    const data = await getUserProfile();
    document.getElementById('user-name').textContent = data.user;
    document.getElementById('user-email').textContent = data.email || '';
    imgEl.src = data.profile_image_url || '../assets/default-avatar.png';

    mfaStatus.textContent = data.mfa_enabled ? 'Enabled ✅' : 'Disabled ❌';
    mfaToggle.textContent = data.mfa_enabled ? 'Disable MFA' : 'Enable MFA';
    mfaInfo.textContent = data.mfa_enabled
      ? `MFA enrolled on ${new Date(data.mfa_enrolled_at).toLocaleString()}`
      : '';

    if (data.mfa_enabled) {
      mfaQrContainer.style.display = 'none';
      mfaQrContainer.innerHTML = '';
    }
  } catch (err) {
    console.error(err);
    showToast('Failed to load profile', 'error');
  }
}

uploadBtn.addEventListener('click', () => imgInput.click());
imgInput.addEventListener('change', async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    showToast('Uploading image...', 'info');
    const res = await uploadProfileImage(file);
    imgEl.src = res.profile_image;
    showToast('Profile picture updated!', 'success');
  } catch (err) {
    console.error(err);
    showToast('Image upload failed', 'error');
  }
});

// 🔐 MFA Enable/Disable
mfaToggle.addEventListener('click', async () => {
  try {
    if (mfaToggle.textContent.includes('Enable')) {
      const res = await enrollMFA();
      showToast('✓ MFA Enrollment started!', 'success');

      const qrWindow = window.open('', 'MFA_QR', 'width=420,height=520');

      if (qrWindow) {
        qrWindow.document.write(`
          <html>
            <head><title>MFA Setup</title></head>
            <body style="font-family:sans-serif; text-align:center; padding:20px;">
              <h2>Scan this QR with your Authenticator App</h2>
              <img src="${res.qr_code_data_url}" width="250" height="250" />
              <p><strong>Secret Key:</strong></p>
              <pre>${res.provisioning_uri}</pre>
              <h3>Recovery Codes (store safely):</h3>
              <pre>${res.recovery_codes.join('\n')}</pre>
              <hr />
              <p>After scanning, enter your 6-digit code below to verify:</p>
              <input id="totp-input" type="text" maxlength="6" placeholder="123456" style="padding:8px;font-size:16px;text-align:center" />
              <button id="verify-btn" style="margin-top:10px;padding:8px 12px;">Verify</button>

              <script>
                document.getElementById('verify-btn').addEventListener('click', async () => {
                  const code = document.getElementById('totp-input').value.trim();
                  if (!code) { alert('Enter your 6-digit code'); return; }
                  try {
                    const response = await fetch('http://127.0.0.1:8000/api/auth/mfa/verify-enroll/', {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + localStorage.getItem('access') },
                      body: JSON.stringify({ totp_code: code })
                    });
                    if (!response.ok) throw new Error('Verification failed');
                    alert('✅ MFA successfully verified!');
                    window.close();
                    location.reload();
                  } catch (err) {
                    alert('Invalid or expired code');
                  }
                });
              </script>
            </body>
          </html>
        `);
        qrWindow.document.close();
      } else {
        showToast('Popup blocked — showing MFA QR below.', 'warning');
        mfaQrContainer.style.display = 'block';
        mfaQrContainer.innerHTML = `
          <h3>Scan this QR in your Authenticator App</h3>
          <img src="${res.qr_code_data_url}" alt="MFA QR Code" />
          <p><strong>Secret Key:</strong></p>
          <pre>${res.provisioning_uri}</pre>
          <h4>Recovery Codes (store safely):</h4>
          <pre>${res.recovery_codes.join('\n')}</pre>
          <p>Enter your 6-digit code to verify:</p>
          <input id="totp-input" type="text" maxlength="6" placeholder="123456" />
          <button id="verify-btn">Verify</button>
        `;

        document
          .getElementById('verify-btn')
          .addEventListener('click', async () => {
            const totp_code = document
              .getElementById('totp-input')
              .value.trim();
            if (!totp_code)
              return showToast('Enter your 6-digit code', 'warning');
            try {
              await verifyEnrollMFA({ totp_code });
              showToast('✅ MFA verified and enabled!', 'success');
              await loadProfile();
            } catch (err) {
              showToast('Invalid code', 'error');
            }
          });
      }
    } else {
      const password = prompt('Enter your password:');
      const totp_code = prompt('Enter your 6-digit code:');
      if (!password || !totp_code) return;
      await disableMFA({ password, totp_code });
      showToast('MFA disabled successfully ✅', 'success');
      await loadProfile();
    }
  } catch (err) {
    console.error(err);
    showToast('✕ MFA operation failed', 'error');
  }
});

document
  .getElementById('change-password')
  .addEventListener('click', async () => {
    const old_password = document.getElementById('old-password').value;
    const new_password = document.getElementById('new-password').value;
    if (!old_password || !new_password) {
      showToast('Please fill both fields', 'warning');
      return;
    }
    try {
      const res = await changePassword({ old_password, new_password });
      showToast(res.detail || 'Password updated!', 'success');
    } catch (err) {
      console.error(err);
      showToast('Password change failed', 'error');
    }
  });

loadProfile();
