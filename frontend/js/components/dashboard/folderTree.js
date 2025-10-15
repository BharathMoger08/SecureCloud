// js/components/dashboard/folderTree.js
import {
  getFolders,
  createFolder,
  renameFolder,
  deleteFolder,
} from '../../api/files.js'; // ✅ use files.js since folder APIs are there
import { showToast } from '../../components/toast.js';
import { loadFiles } from './fileTable.js';

export async function renderFolderTree() {
  const tree = document.getElementById('folder-tree');
  if (!tree) return;
  tree.innerHTML = '';

  try {
    const isTrashedView = location.hash === '#trashed';
    const folders = await getFolders(isTrashedView);
    if (!Array.isArray(folders)) return;

    // 🌳 Root item
    const rootLi = document.createElement('li');
    rootLi.textContent = isTrashedView ? 'Trash' : 'All Files';
    rootLi.className = 'folder-root active';

    rootLi.addEventListener('click', async () => {
      document
        .querySelectorAll('#folder-tree li')
        .forEach((n) => n.classList.remove('active'));
      rootLi.classList.add('active');
      window.__CURRENT_FOLDER_ID = null;
      document.getElementById('current-folder-name').textContent = isTrashedView
        ? 'Trash'
        : 'All Files';
      await loadFiles(null, isTrashedView ? 'Trash' : 'All Files');
    });

    tree.appendChild(rootLi);

    // 📁 Subfolders
    folders.forEach((folder) => {
      const li = document.createElement('li');
      li.dataset.id = folder.id;
      li.innerHTML = `
        <span class="folder-name">${folder.name}</span>
        <div class="folder-actions">
          <button class="rename-folder" title="Rename">✏️</button>
          <button class="delete-folder" title="Delete">🗑️</button>
        </div>
      `;

      // open folder
      li.querySelector('.folder-name').addEventListener('click', async () => {
        document
          .querySelectorAll('#folder-tree li')
          .forEach((n) => n.classList.remove('active'));
        li.classList.add('active');
        window.__CURRENT_FOLDER_ID = folder.id;
        document.getElementById('current-folder-name').textContent =
          folder.name;
        await loadFiles(folder.id, folder.name); // ✅ this was broken before
      });

      // rename folder
      li.querySelector('.rename-folder').addEventListener(
        'click',
        async (e) => {
          e.stopPropagation();
          const newName = prompt('Enter new folder name:', folder.name);
          if (!newName || newName === folder.name) return;
          try {
            await renameFolder(folder.id, newName);
            showToast('Folder renamed successfully', 'success');
            await renderFolderTree();
          } catch (err) {
            console.error(err);
            showToast('Rename failed', 'error');
          }
        }
      );

      // delete folder
      li.querySelector('.delete-folder').addEventListener(
        'click',
        async (e) => {
          e.stopPropagation();
          if (!confirm(`Delete folder "${folder.name}"?`)) return;
          try {
            await deleteFolder(folder.id);
            showToast('Folder deleted successfully', 'success');
            await renderFolderTree();
          } catch (err) {
            console.error(err);
            showToast('Delete failed', 'error');
          }
        }
      );

      tree.appendChild(li);
    });
  } catch (err) {
    console.error('renderFolderTree', err);
    showToast('Could not load folders', 'error');
  }
}

export function setupFolderCreation() {
  const btn = document.getElementById('create-folder-btn');
  if (!btn) return;

  btn.addEventListener('click', async () => {
    const isTrashedView = location.hash === '#trashed';
    if (isTrashedView) {
      showToast('Cannot create folders in Trash view', 'warning');
      return;
    }
    const name = prompt('Enter folder name:');
    if (!name) return;

    try {
      await createFolder(name, window.__CURRENT_FOLDER_ID || null);
      showToast('Folder created successfully', 'success');
      await renderFolderTree();
    } catch (err) {
      console.error(err);
      showToast('Folder creation failed', 'error');
    }
  });
}
