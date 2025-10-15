// js/api/files.js
import { apiUrl, authHeaders, fetchJSON } from './utils.js';

// 🗂️ Get files (normal or trashed)
export async function getFiles(folderId = null, trashed = false) {
  const path = trashed
    ? 'files/trashed/'
    : folderId
    ? `files/?folder=${folderId}`
    : 'files/';
  return fetchJSON(apiUrl(path), { headers: authHeaders() });
}

// ⬆️ Upload file
export async function uploadFile(file, folderId = null) {
  const form = new FormData();
  form.append('file', file);
  if (folderId) form.append('folder', folderId);

  const res = await fetch(apiUrl('files/upload/'), {
    method: 'POST',
    headers: authHeaders(false),
    body: form,
  });

  const ct = res.headers.get('content-type') || '';
  const isJSON = ct.includes('application/json');
  const body = isJSON ? await res.json() : await res.text();

  if (!res.ok) {
    if (isJSON && body && body.detail) throw new Error(body.detail);
    throw new Error(isJSON ? JSON.stringify(body) : `HTTP ${res.status}`);
  }
  return body;
}

// 🗑️ Move file to trash (soft delete)
export async function deleteFile(fileId) {
  const res = await fetch(apiUrl(`files/${fileId}/trash/`), {
    method: 'POST',
    headers: authHeaders(),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || 'Failed to move to trash');
  return data;
}

// 🔄 Permanently delete file
export async function deleteFilePermanent(fileId) {
  const res = await fetch(apiUrl(`files/${fileId}/`), {
    method: 'DELETE',
    headers: authHeaders(),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || 'Permanent delete failed');
  return data;
}

// 🔍 Verify file integrity
export async function verifyFile(fileId) {
  return fetchJSON(apiUrl(`files/${fileId}/verify/`), {
    headers: authHeaders(),
  });
}

// ♻️ Get trashed files (alias)
export async function getTrashedFiles() {
  return fetchJSON(apiUrl('files/trashed/'), { headers: authHeaders() });
}

// 🚀 Restore file from trash
export async function restoreFile(fileId) {
  const res = await fetch(apiUrl(`files/${fileId}/restore/`), {
    method: 'POST',
    headers: authHeaders(),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || 'Restore failed');
  return data;
}

// ✏️ Rename a file
export async function renameFile(fileId, newName) {
  const res = await fetch(apiUrl(`files/${fileId}/rename/`), {
    method: 'POST',
    headers: {
      ...authHeaders(),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ new_name: newName }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || 'Rename failed');
  return data;
}

// 🔍 Search files
export async function searchFiles(query) {
  if (!query) return [];
  return fetchJSON(apiUrl(`files/search/?q=${encodeURIComponent(query)}`), {
    headers: authHeaders(),
  });
}

// 🗂️ FOLDER APIs -------------------------------

// 📁 Get all folders
export async function getFolders() {
  return fetchJSON(apiUrl('folders/'), { headers: authHeaders() });
}

// ➕ Create new folder
export async function createFolder(name, parent = '') {
  const res = await fetch(apiUrl('folders/'), {
    method: 'POST',
    headers: {
      ...authHeaders(),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ name, parent }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || 'Folder creation failed');
  return data;
}

// ✏️ Rename folder
export async function renameFolder(folderId, newName) {
  const res = await fetch(apiUrl(`folders/${folderId}/`), {
    method: 'PATCH',
    headers: {
      ...authHeaders(),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ name: newName }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || 'Rename folder failed');
  return data;
}

// ❌ Delete folder
export async function deleteFolder(folderId) {
  const res = await fetch(apiUrl(`folders/${folderId}/`), {
    method: 'DELETE',
    headers: authHeaders(),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || 'Delete folder failed');
  }
  return { detail: 'Folder deleted successfully' };
}

// 📤 Share file (public or user-specific)
export async function shareFile(fileId, options) {
  const res = await fetch(apiUrl(`share/${fileId}/share/`), {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(options),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || 'Share request failed');
  }

  return res.json();
}
