// js/pages/activityLog.js

import { getAllActivity } from '../api/activity.js';
console.log('activityLog.js loaded ✅');

function formatDate(dateString) {
  const date = new Date(dateString);
  return date.toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  });
}

function formatActionIcon(action) {
  const icons = {
    upload: '⬆️',
    download: '⬇️',
    delete: '🗑️',
    restore: '♻️',
    trash: '🗂️',
    rename: '✏️',
    verify: '✅',
  };
  return icons[action] || '⚙️';
}

function formatActionText(activity) {
  const username = activity.username || 'You';
  const action = activity.action_type || 'did something';
  const target = activity.target_type || '';
  const detail = activity.detail || {};
  const fileName =
    detail.file_name ||
    detail.new_name ||
    detail.old_name ||
    activity.target_id ||
    '';

  let description = '';

  switch (action) {
    case 'upload':
      description = `${username} uploaded ${
        fileName ? `"${fileName}"` : 'a file'
      }`;
      break;
    case 'download':
      description = `${username} downloaded ${
        fileName ? `"${fileName}"` : 'a file'
      }`;
      break;
    case 'delete':
      description = `${username} deleted ${
        fileName ? `"${fileName}"` : 'a file'
      }`;
      break;
    case 'restore':
      description = `${username} restored ${
        fileName ? `"${fileName}"` : 'a file'
      }`;
      break;
    case 'trash':
      description = `${username} moved ${
        fileName ? `"${fileName}"` : 'a file'
      } to trash`;
      break;
    case 'rename':
      if (detail.old_name && detail.new_name) {
        description = `${username} renamed "${detail.old_name}" → "${detail.new_name}"`;
      } else {
        description = `${username} renamed a ${target}`;
      }
      break;
    case 'verify':
      description = `${username} verified ${
        fileName ? `"${fileName}"` : 'a file'
      }`;
      break;
    default:
      description = `${username} performed ${action} on a ${target}`;
  }

  return description;
}

async function loadAllActivity() {
  const list = document.getElementById('activity-list');
  list.innerHTML = '<li>Loading...</li>';

  try {
    const data = await getAllActivity();
    console.log('API returned:', data);
    list.innerHTML = '';

    if (!data.length) {
      list.innerHTML = '<li>No activity found.</li>';
      return;
    }

    data.forEach((a) => {
      const li = document.createElement('li');
      const icon = formatActionIcon(a.action_type);
      const text = formatActionText(a);
      const time = formatDate(a.created_at);

      li.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>${icon} ${text}</span>
          <span style="color:#666; font-size: 0.85em;">${time}</span>
        </div>
      `;

      list.appendChild(li);
    });
  } catch (err) {
    list.innerHTML = `<li>Error loading activity: ${err.message}</li>`;
  }
}

loadAllActivity();
