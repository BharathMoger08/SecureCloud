// js/components/navbar.js
const root = document.getElementById('navbar');

if (root) {
  root.innerHTML = `
    <nav style="display:flex;justify-content:space-between;align-items:center;padding:14px 24px;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,0.08);border-radius:0 0 12px 12px;">
      <div class="nav-left" style="display:flex;align-items:center;gap:12px;">
        <img src="../assets/images/logo.png" alt="logo" style="width:42px;height:42px;border-radius:8px;" />
        <div>
          <div class="nav-brand" style="font-weight:700;font-size:1.15rem;">SecureCloud</div>
          <div class="nav-sub" style="font-size:0.85rem;color:#6b7280;">Secure file storage</div>
        </div>
      </div>

      <div class="nav-right" style="display:flex;gap:8px;align-items:center;">
        <button id="nav-files" class="btn btn-ghost small">Files</button>
        <button id="nav-create-folder" class="btn btn-ghost small">New Folder</button>
        <button id="nav-upload-file" class="btn btn-ghost small">Upload</button>
        <button id="nav-activity" class="btn btn-ghost small">Activity</button>
        <button id="nav-trash" class="btn btn-ghost small">Trash</button>
        <button id="nav-profile" class="btn btn-ghost small">Profile</button>
        <button id="nav-logout" class="btn btn-primary small">Logout</button>
      </div>
    </nav>
  `;

  const triggerIfExists = (selector) => {
    const el = document.querySelector(selector);
    if (el) el.click();
  };

  document
    .getElementById('nav-files')
    .addEventListener('click', () => (location.href = '../views/files.html'));

  document
    .getElementById('nav-create-folder')
    .addEventListener('click', () => triggerIfExists('#create-folder-btn'));

  document
    .getElementById('nav-upload-file')
    .addEventListener('click', () => triggerIfExists('#upload-file-btn'));

  document
    .getElementById('nav-activity')
    .addEventListener(
      'click',
      () => (location.href = '../views/activityLog.html')
    );

  document
    .getElementById('nav-trash')
    .addEventListener(
      'click',
      () => (location.href = '../views/files.html#trashed')
    );

  document
    .getElementById('nav-profile')
    .addEventListener(
      'click',
      () => (location.href = '../views/settings.html')
    );

  document.getElementById('nav-logout').addEventListener('click', () => {
    localStorage.clear();
    sessionStorage.clear();
    location.href = '../views/login.html';
  });
}
