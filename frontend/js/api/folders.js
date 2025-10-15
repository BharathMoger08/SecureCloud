// js/api/folders.js
import { apiUrl, authHeaders, fetchJSON } from './utils.js';

export async function getFolders() {
  return fetchJSON(apiUrl('folders/'), { headers: authHeaders() });
}

export async function createFolder(name, parent = null) {
  return fetchJSON(apiUrl('folders/'), {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify({ name, parent }),
  });
}

export async function renameFolder(id, newName) {
  return fetchJSON(apiUrl(`folders/${id}/`), {
    method: 'PATCH',
    headers: authHeaders(),
    body: JSON.stringify({ name: newName }),
  });
}

export async function deleteFolder(id) {
  return fetchJSON(apiUrl(`folders/${id}/`), {
    method: 'DELETE',
    headers: authHeaders(),
  });
}

export async function getFolder(id) {
  return fetchJSON(apiUrl(`folders/${id}/`), { headers: authHeaders() });
}
