// js/components/dashboard/activityFeed.js
import { getRecentActivity } from '../../api/activity.js';
import { showToast } from '../../components/toast.js';

export async function renderActivityFeed() {
  const feed = document.getElementById('activity-feed');
  if (!feed) return;
  feed.innerHTML = '';

  try {
    const activities = await getRecentActivity(8);
    console.log('🪶 Recent activity data:', activities);

    if (!Array.isArray(activities) || activities.length === 0) {
      feed.innerHTML = '<li class="text-muted">No recent activity</li>';
      return;
    }

    activities.slice(0, 8).forEach((a) => {
      const user = a.user?.username || a.username || a.user || 'You';
      const action =
        a.action || a.action_type || a.event || a.message || 'did something';
      const fileOrFolder =
        a.file_name || a.file || a.folder || a.target_name || '';
      const time = a.time_ago || a.created_at || a.timestamp || '';

      const li = document.createElement('li');
      li.textContent = `${user} ${action} ${fileOrFolder} — ${time}`;
      feed.appendChild(li);
    });
  } catch (err) {
    console.error('renderActivityFeed error:', err);
    showToast('Could not load activity', 'error');
    feed.innerHTML = '<li class="text-muted">Could not load activity</li>';
  }

  const refreshBtn = document.getElementById('refresh-activity');
  if (refreshBtn) refreshBtn.onclick = renderActivityFeed;
}
