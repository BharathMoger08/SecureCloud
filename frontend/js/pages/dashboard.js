// js/pages/dashboard.js
/**
 * Dashboard controller - unified version
 *
 * Responsibilities:
 * - Ensure auth and redirect to login if needed
 * - Render folder tree and wire folder creation
 * - Load files list, verify/delete/download actions
 * - Upload files (via page button or navbar)
 * - Render activity feed and allow refresh
 * - Update stats (total files, storage used) and storage bar
 *
 * Uses:
 * - ../components/dashboard/folderTree.js
 * - ../components/dashboard/fileTable.js
 * - ../components/dashboard/storageBar.js
 * - ../components/dashboard/activityFeed.js
 * - ../api/files.js
 * - ../api/folders.js
 * - ../api/activity.js (via renderActivityFeed)
 * - ../components/toast.js
 * - ../utils/storage.js
 */

import {
  renderFolderTree,
  setupFolderCreation,
} from '../components/dashboard/folderTree.js';
import { loadFiles } from '../components/dashboard/fileTable.js';
import { updateStorageBar } from '../components/dashboard/storageBar.js';
import { renderActivityFeed } from '../components/dashboard/activityFeed.js';
import { getFiles, uploadFile as apiUploadFile } from '../api/files.js';
import { createFolder } from '../api/folders.js';
import { getRecentActivity } from '../api/activity.js';
import { showToast } from '../components/toast.js';
import { getAccess } from '../utils/storage.js';

/* ---------- Helpers ---------- */
console.log('Dashboard JS loaded');

function safeEl(id) {
  return document.getElementById(id);
}

/* Wire navbar buttons (navbar script injects these) */
function wireNavbarButtons() {
  // New Folder (navbar)
  const navCreate = document.getElementById('nav-create-folder');
  if (navCreate) {
    navCreate.addEventListener('click', async () => {
      // Prefer the page flow: trigger page create folder button if exists
      const pageBtn = document.getElementById('create-folder-btn');
      if (pageBtn) {
        pageBtn.click();
        return;
      }

      // Fallback: prompt + API
      const name = prompt('Enter new folder name:');
      if (!name) return;
      try {
        await createFolder(name, null);
        showToast('Folder created', 'success');
        await renderFolderTree();
      } catch (err) {
        console.error('nav create folder error', err);
        showToast('Create folder failed: ' + (err.message || ''), 'error');
      }
    });
  }

  // Upload (navbar) -> open page hidden file input
  const navUpload = document.getElementById('nav-upload-file');
  if (navUpload) {
    navUpload.addEventListener('click', () => {
      const hidden = document.getElementById('hidden-file-input');
      if (hidden) hidden.click();
      else showToast('Upload input not found', 'error');
    });
  }

  // Activity page
  const navActivity = document.getElementById('nav-activity');
  if (navActivity) {
    navActivity.addEventListener('click', () => {
      // If you're already on dashboard, scroll to feed; otherwise navigate
      if (location.pathname.endsWith('/views/dashboard.html')) {
        const feed = document.getElementById('activity-feed');
        if (feed) feed.scrollIntoView({ behavior: 'smooth', block: 'center' });
      } else {
        location.href = '/views/activityLog.html';
      }
    });
  }

  // Trash -> files page with hash
  const navTrash = document.getElementById('nav-trash');
  if (navTrash) {
    navTrash.addEventListener('click', () => {
      location.href = '/views/files.html#trashed';
    });
  }

  // Profile (nav) -> settings/profile page
  const navProfile = document.getElementById('nav-profile');
  if (navProfile) {
    navProfile.addEventListener('click', () => {
      location.href = '/views/settings.html';
    });
  }

  // Logout
  const navLogout = document.getElementById('nav-logout');
  if (navLogout) {
    navLogout.addEventListener('click', () => {
      localStorage.clear();
      sessionStorage.clear();
      location.href = '/views/login.html';
    });
  }
}

/* Wire page-level buttons (create folder, upload button) */
function wirePageControls() {
  // Create folder (page)
  const createBtn = safeEl('create-folder-btn');
  if (createBtn) {
    createBtn.addEventListener('click', async () => {
      const name = prompt('Enter folder name:');
      if (!name) return;
      try {
        await createFolder(name, null);
        showToast('Folder created', 'success');
        await renderFolderTree();
      } catch (err) {
        console.error('createFolder', err);
        showToast('Create folder failed', 'error');
      }
    });
  }

  // Upload file (page) - hidden input will be used
  const uploadBtn = safeEl('upload-file-btn');
  const hiddenInput = safeEl('hidden-file-input');
  if (uploadBtn && hiddenInput) {
    uploadBtn.addEventListener('click', () => hiddenInput.click());
  }

  if (hiddenInput) {
    hiddenInput.addEventListener('change', async (e) => {
      const file = e.target.files ? e.target.files[0] : null;
      if (!file) return;
      showToast('Uploading file...', 'info');
      try {
        const currentFolderId = window.__CURRENT_FOLDER_ID || null;
        const res = await apiUploadFile(file, currentFolderId);
        if (res && res.id) {
          showToast('Upload successful', 'success');
          const folderName =
            (safeEl('current-folder-name') &&
              safeEl('current-folder-name').textContent) ||
            'All Files';
          await loadFiles(currentFolderId, folderName);
          await refreshDashboardData();
          await renderFolderTree();
        } else {
          showToast('Upload may have failed', 'error');
        }
      } catch (err) {
        console.error('upload hidden input', err);
        showToast('Upload error: ' + (err.message || 'server'), 'error');
      } finally {
        hiddenInput.value = '';
      }
    });
  }
}

/* Load activity feed (uses component renderActivityFeed if present) */
async function loadActivityFeed() {
  const feed = safeEl('activity-feed');
  if (!feed) return;

  // Prefer the dashboard component renderer (already exists)
  try {
    if (typeof renderActivityFeed === 'function') {
      await renderActivityFeed();
      // Wire refresh button (component also may wire it, double ensure)
      const refreshBtn = safeEl('refresh-activity');
      if (refreshBtn) refreshBtn.onclick = renderActivityFeed;
      return;
    }
  } catch (err) {
    console.warn('renderActivityFeed failed, fallback to direct API', err);
  }

  // Fallback: call API directly
  try {
    const activities = await getRecentActivity(8);
    feed.innerHTML = '';
    if (!Array.isArray(activities) || activities.length === 0) {
      feed.innerHTML = '<li class="text-muted">No recent activity</li>';
      return;
    }
    activities.slice(0, 8).forEach((a) => {
      const li = document.createElement('li');
      const label = a.action || a.message || 'Activity';
      const time = a.time_ago || a.created_at || '';
      li.textContent = `${label} — ${time}`;
      feed.appendChild(li);
    });
    const refreshBtn = safeEl('refresh-activity');
    if (refreshBtn) refreshBtn.onclick = loadActivityFeed;
  } catch (err) {
    console.error('loadActivityFeed', err);
    feed.innerHTML = '<li class="text-muted">Could not load activity</li>';
  }
}

/* Refresh stats (files count and storage used) and storage bar */
async function refreshDashboardData() {
  try {
    const files = await getFiles();
    const totalFiles = Array.isArray(files) ? files.length : 0;
    const totalSize = Array.isArray(files)
      ? files.reduce((s, f) => s + (f.size || 0), 0)
      : 0;

    const usedMB = (totalSize / (1024 * 1024)).toFixed(2);

    const totalFilesEl = safeEl('total-files');
    const storageUsedEl = safeEl('storage-used');

    if (totalFilesEl) totalFilesEl.textContent = totalFiles;
    if (storageUsedEl) storageUsedEl.textContent = `${usedMB} MB`;

    // update storage bar (1 GB quota assumed)
    const totalCapacity = 1024 * 1024 * 1024 * 1;
    updateStorageBar(totalSize, totalCapacity);

    // refresh activity & folder tree for consistency
    await loadActivityFeed();
    await renderFolderTree();
  } catch (err) {
    console.error('refreshDashboardData error', err);
    showToast('Failed to refresh dashboard data', 'error');
  }
}

/* ---------- Init ---------- */
async function init() {
  try {
    // Authentication guard
    if (!getAccess()) {
      location.href = '../views/login.html';
      return;
    }

    // Wire navbar (nav is injected separately)
    wireNavbarButtons();

    // Wire page-level controls (create folder, upload)
    wirePageControls();

    // Initialize folder tree
    await setupFolderCreation(); // harmless if create folder button absent
    await renderFolderTree();

    // Load files table
    await loadFiles(); // default: all files

    // Load activity feed
    await loadActivityFeed();

    // Load stats
    await refreshDashboardData();
  } catch (err) {
    console.error('Dashboard init error', err);
    showToast(
      'Could not initialize dashboard: ' + (err.message || ''),
      'error'
    );
  }
}

/* allow other components to call refresh */
window.__refreshDashboard = refreshDashboardData;

/* start when DOM ready */
window.addEventListener('DOMContentLoaded', init);
