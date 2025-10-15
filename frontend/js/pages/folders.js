// frontend/js/pages/folders.js
import { getFolders, createFolder, deleteFolder } from '../api/folders.js';

document.addEventListener('DOMContentLoaded', async () => {
  const folderList = document.getElementById('folder-list');
  const createBtn = document.getElementById('create-folder-btn');
  const folderNameInput = document.getElementById('folder-name');

  async function loadFolders() {
    const folders = await getFolders();
    folderList.innerHTML = '';
    folders.forEach((folder) => {
      const li = document.createElement('li');
      li.textContent = folder.name;
      li.classList.add('folder-item');

      const delBtn = document.createElement('button');
      delBtn.textContent = '❌';
      delBtn.addEventListener('click', async () => {
        await deleteFolder(folder.id);
        loadFolders();
      });

      li.appendChild(delBtn);
      folderList.appendChild(li);
    });
  }

  createBtn.addEventListener('click', async () => {
    const name = folderNameInput.value.trim();
    if (!name) return alert('Enter folder name!');
    await createFolder(name);
    folderNameInput.value = '';
    loadFolders();
  });

  await loadFolders();
});
