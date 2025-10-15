import {
  getFiles,
  deleteFile,
  verifyFile,
  restoreFile,
  renameFile,
  shareFile,
} from '../../api/files.js';
import { showToast } from '../../components/toast.js';
import { apiUrl, authHeaders } from '../../api/utils.js';

/**
 * 🧩 Utility: Create a Bootstrap-style button
 */
function createButton(text, type = 'secondary', onClick) {
  const btn = document.createElement('button');
  btn.className = `btn btn-${type} btn-sm me-2`;
  btn.textContent = text;
  btn.addEventListener('click', onClick);
  return btn;
}

/**
 * 📤 Utility: Custom share modal
 */
function showShareModal(title, message, url) {
  const old = document.getElementById('shareModal');
  if (old) old.remove();

  const overlay = document.createElement('div');
  overlay.id = 'shareModal';
  overlay.className = 'custom-modal-overlay';
  overlay.innerHTML = `
    <div class="custom-modal">
      <div class="custom-modal-header">
        <h3>${title}</h3>
        <button class="close-btn" id="closeModal">&times;</button>
      </div>
      <div class="custom-modal-body">
        <p>${message}</p>
        ${
          url
            ? `<input id="shareLinkInput" type="text" readonly value="${url}" />`
            : ''
        }
      </div>
      <div class="custom-modal-footer">
        ${
          url
            ? `<button class="copy-btn" id="copyLinkBtn">Copy Link</button>`
            : ''
        }
        <button class="close-btn-secondary" id="closeBtn">Close</button>
      </div>
    </div>
  `;

  document.body.appendChild(overlay);
  overlay.querySelector('#closeModal').onclick = closeModal;
  overlay.querySelector('#closeBtn').onclick = closeModal;
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeModal();
  });

  const copyBtn = overlay.querySelector('#copyLinkBtn');
  if (copyBtn) {
    copyBtn.onclick = () => {
      const input = overlay.querySelector('#shareLinkInput');
      input.select();
      navigator.clipboard.writeText(input.value);
      showToast('🔗 Link copied to clipboard', 'success');
    };
  }

  function closeModal() {
    overlay.classList.remove('show');
    setTimeout(() => overlay.remove(), 200);
  }

  setTimeout(() => overlay.classList.add('show'), 10);
}

/**
 * 🔽 Secure download handler
 */
async function handleDownload(fileId, fileName) {
  try {
    showToast('Downloading...', 'info');
    const res = await fetch(apiUrl(`files/${fileId}/download/`), {
      method: 'GET',
      headers: authHeaders(),
    });
    if (!res.ok) throw new Error((await res.text()) || 'Download failed');

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = fileName || 'download';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    showToast('✅ Download complete', 'success');
  } catch (err) {
    console.error('Download error:', err);
    showToast('Download failed: ' + err.message, 'error');
  }
}

/**
 * 🚀 Auto-download public shared files when token is in URL
 */
async function checkForPublicToken() {
  const params = new URLSearchParams(window.location.search);
  const token = params.get('token');
  if (!token) return;

  try {
    showToast('🔐 Accessing shared file...', 'info');
    const res = await fetch(apiUrl(`share/download/${token}/`));
    if (!res.ok) throw new Error('Invalid or expired link.');

    const disposition = res.headers.get('Content-Disposition');
    const filename =
      (disposition && disposition.split('filename=')[1])?.replace(/"/g, '') ||
      'downloaded_file';

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    showToast('✅ File downloaded successfully', 'success');
  } catch (err) {
    console.error('Public share error:', err);
    showToast('⚠️ This link is invalid or expired.', 'error');
  }
}

/**
 * 📄 Load files into table
 */
export async function loadFiles(folderId = null, folderName = 'All Files') {
  const tbody = document.querySelector('#file-table tbody');
  const emptyEl = document.getElementById('file-empty');
  if (!tbody) return;

  tbody.innerHTML = '';
  if (emptyEl) emptyEl.style.display = 'none';

  try {
    const isTrashedView = location.hash === '#trashed';
    const files = await getFiles(folderId, isTrashedView);

    if (!Array.isArray(files) || files.length === 0) {
      if (emptyEl) {
        emptyEl.textContent = isTrashedView
          ? '🗑️ No trashed files found.'
          : '📁 No files found.';
        emptyEl.style.display = 'block';
      }
      return;
    }

    files.forEach((f) => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${f.file_name}</td>
        <td>${(f.size / 1024).toFixed(1)} KB</td>
        <td>${f.version || 1}</td>
        <td>${new Date(f.updated_at).toLocaleString()}</td>
        <td class="text-end"></td>
      `;

      const actionsTd = tr.querySelector('td:last-child');

      if (isTrashedView) {
        actionsTd.appendChild(
          createButton('Restore', 'primary', async () => {
            try {
              showToast('Restoring...', 'info');
              await restoreFile(f.id);
              showToast('✅ File restored successfully', 'success');
              await loadFiles(folderId, folderName);
            } catch (err) {
              showToast('Restore failed', 'error');
            }
          })
        );
        actionsTd.appendChild(
          createButton('Delete Permanently', 'danger', async () => {
            if (
              !confirm('Are you sure? This will permanently delete the file.')
            )
              return;
            try {
              showToast('Deleting permanently...', 'info');
              await deleteFile(f.id, true);
              showToast('🗑️ File permanently deleted', 'success');
              await loadFiles(folderId, folderName);
            } catch {
              showToast('Permanent delete failed', 'error');
            }
          })
        );
      } else {
        actionsTd.appendChild(
          createButton('Download', 'outline-primary', () =>
            handleDownload(f.id, f.file_name)
          )
        );
        actionsTd.appendChild(
          createButton('Rename', 'outline-secondary', async () => {
            const newName = prompt('Enter new name:', f.file_name);
            if (!newName || newName === f.file_name) return;
            try {
              showToast('Renaming...', 'info');
              await renameFile(f.id, newName);
              showToast('✅ Renamed successfully', 'success');
              await loadFiles(folderId, folderName);
            } catch {
              showToast('Rename failed', 'error');
            }
          })
        );
        actionsTd.appendChild(
          createButton('Verify', 'outline-success', async () => {
            try {
              showToast('Verifying...', 'info');
              const res = await verifyFile(f.id);
              if (res.verified) showToast('✅ Integrity OK', 'success');
              else showToast('⚠️ Verification failed', 'error');
            } catch {
              showToast('Verification failed', 'error');
            }
          })
        );
        actionsTd.appendChild(
          createButton('Share', 'outline-info', async () => {
            try {
              showToast('Sharing file...', 'info');
              const res = await shareFile(f.id, {
                is_public: true,
                permission: 'view',
              });
              const msg = `
                <strong>Permission:</strong> ${res.permission}<br>
                <strong>Expires:</strong> ${new Date(
                  res.expires_at
                ).toLocaleString()}
              `;
              showShareModal('File Shared Successfully', msg, res.share_url);
              showToast('✅ File shared successfully', 'success');
            } catch (err) {
              showToast('Share failed: ' + err.message, 'error');
            }
          })
        );
        actionsTd.appendChild(
          createButton('Delete', 'danger', async () => {
            if (!confirm('Move this file to trash?')) return;
            try {
              showToast('Deleting...', 'info');
              await deleteFile(f.id);
              showToast('🗑️ Moved to trash', 'success');
              await loadFiles(folderId, folderName);
            } catch {
              showToast('Delete failed', 'error');
            }
          })
        );
      }

      tbody.appendChild(tr);
    });
  } catch {
    showToast('Could not load files', 'error');
  }
}

// 🚀 Run public share detection when dashboard loads
window.addEventListener('DOMContentLoaded', checkForPublicToken);
