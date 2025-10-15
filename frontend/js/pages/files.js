// js/pages/files.js - controller for Files page
import {
  renderFolderTree,
  setupFolderCreation,
} from '../components/dashboard/folderTree.js';
import { loadFiles } from '../components/dashboard/fileTable.js';
import {
  uploadFile,
  getTrashedFiles,
  restoreFile,
  deleteFilePermanent,
  renameFile,
  searchFiles,
  renameFolder,
  deleteFolder,
} from '../api/files.js';
import { showToast } from '../components/toast.js';
import { getAccess } from '../utils/storage.js';

async function loadTrashedFiles() {
  try {
    const tbody = document.querySelector('#file-table tbody');
    const emptyMsg = document.getElementById('file-empty');
    const title = document.getElementById('current-folder-name');

    tbody.innerHTML = '';
    emptyMsg.style.display = 'none';
    if (title) title.textContent = 'Trashed Files';

    const files = await getTrashedFiles();
    if (!files.length) {
      emptyMsg.textContent = 'No trashed files found.';
      emptyMsg.style.display = 'block';
      return;
    }

    const sortedFiles = [...files].reverse();

    sortedFiles.forEach((f) => {
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${f.file_name}</td>
        <td>${(f.size / 1024 / 1024).toFixed(2)} MB</td>
        <td>${f.version || '-'}</td>
        <td>${new Date(f.updated_at).toLocaleString()}</td>
        <td>
          <button class="btn btn-primary btn-sm" data-id="${
            f.id
          }" data-action="restore">Restore</button>
          <button class="btn btn-danger btn-sm" data-id="${
            f.id
          }" data-action="delete-permanent">Delete</button>
        </td>
      `;
      tbody.appendChild(row);
    });

    tbody.querySelectorAll('button').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const fileId = btn.dataset.id;
        const action = btn.dataset.action;

        if (action === 'restore') {
          try {
            showToast('Restoring file...', 'info');
            const result = await restoreFile(fileId);
            showToast(result.detail || 'File restored successfully', 'success');
            await loadTrashedFiles();
          } catch (err) {
            console.error(err);
            showToast(err.message || 'Restore failed', 'error');
          }
        }

        if (action === 'delete-permanent') {
          if (!confirm('Permanently delete this file?')) return;
          try {
            showToast('Deleting permanently...', 'info');
            const result = await deleteFilePermanent(fileId);
            showToast(result.detail || 'File permanently deleted', 'success');
            await loadTrashedFiles();
          } catch (err) {
            console.error(err);
            showToast(err.message || 'Permanent delete failed', 'error');
          }
        }
      });
    });

    showToast('Trashed files loaded', 'info');
  } catch (err) {
    console.error('Error loading trashed files:', err);
    showToast('Could not load trashed files', 'error');
  }
}

async function handleRename(entity, id) {
  const newName = prompt(`Enter new name for this ${entity}:`);
  if (!newName) return;

  try {
    showToast('Renaming...', 'info');
    if (entity === 'file') await renameFile(id, newName);
    else await renameFolder(id, newName);
    showToast('Renamed successfully', 'success');
    await renderFolderTree();
    await loadFiles(window.__CURRENT_FOLDER_ID || null);
  } catch (err) {
    console.error(err);
    showToast(err.message || 'Rename failed', 'error');
  }
}

async function handleSearch(e) {
  const query = e.target.value.trim();
  const tableBody = document.querySelector('#file-table tbody');
  const emptyMsg = document.getElementById('file-empty');
  tableBody.innerHTML = '';

  if (!query) {
    await loadFiles(window.__CURRENT_FOLDER_ID || null);
    return;
  }

  try {
    const results = await searchFiles(query);
    if (results.length === 0) {
      emptyMsg.textContent = 'No matching files found.';
      emptyMsg.style.display = 'block';
      return;
    }
    results.forEach((f) => {
      const row = document.createElement('tr');
      row.innerHTML = `
    <td>${f.file_name}</td>
    <td>${(f.size / 1024).toFixed(1)} KB</td>
    <td>${f.version || '-'}</td>
    <td>${new Date(f.updated_at).toLocaleString()}</td>
    <td></td>
  `;
      tableBody.appendChild(row);
    });
  } catch (err) {
    console.error(err);
    showToast('Search failed', 'error');
  }
}

async function init() {
  try {
    if (!getAccess()) {
      location.href = '../views/login.html';
      return;
    }

    const createFolderBtn = document.getElementById('create-folder-btn');
    const uploadBtn = document.getElementById('upload-file-btn');
    const folderSidebar = document.querySelector('.sidebar');
    const searchInput = document.getElementById('search-input');
    const title = document.getElementById('current-folder-name');
    const isTrashedView = location.hash === '#trashed';

    if (searchInput) searchInput.addEventListener('input', handleSearch);

    if (isTrashedView) {
      document.body.classList.add('trashed-view');
      if (createFolderBtn) createFolderBtn.style.display = 'none';
      if (uploadBtn) uploadBtn.style.display = 'none';
      if (folderSidebar) folderSidebar.style.display = 'none';
      if (title) title.textContent = 'Trashed Files';
      await loadTrashedFiles();
      return;
    } else {
      document.body.classList.remove('trashed-view');
    }

    // Normal files view
    if (createFolderBtn) createFolderBtn.style.display = 'inline-block';
    if (uploadBtn) uploadBtn.style.display = 'inline-block';
    if (folderSidebar) folderSidebar.style.display = 'block';
    if (title) title.textContent = 'All Files';

    setupFolderCreation();
    await renderFolderTree();

    const hiddenInput = document.getElementById('hidden-file-input');
    uploadBtn.addEventListener('click', () => hiddenInput.click());

    hiddenInput.addEventListener('change', async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const currentFolderId = window.__CURRENT_FOLDER_ID || null;

      try {
        showToast('Uploading...', 'info');
        const res = await uploadFile(file, currentFolderId);
        if (res && res.id) {
          showToast('Upload successful', 'success');
          await loadFiles(currentFolderId);
          await renderFolderTree();
        } else {
          showToast('Upload failed', 'error');
        }
      } catch (err) {
        console.error(err);
        showToast('Upload error: ' + (err.message || 'server error'), 'error');
      } finally {
        hiddenInput.value = '';
      }
    });

    await loadFiles();
  } catch (err) {
    console.error('Files init error', err);
    showToast('Could not initialize Files page', 'error');
  }
}

window.addEventListener('DOMContentLoaded', init);
window.addEventListener('hashchange', init);
