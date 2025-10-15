// js/api/activity.js
import { apiUrl, authHeaders, fetchJSON } from './utils.js';
console.log('Activity API URL =>', apiUrl('activity/?limit=10'));

/**
 * Fetch recent user activity (default 10 items).
 */
export async function getRecentActivity(limit = 10) {
  return fetchJSON(apiUrl(`activity/?limit=${limit}`), {
    headers: authHeaders(),
  });
}

/**
 * Fetch all activity logs.
 */
export async function getAllActivity() {
  return fetchJSON(apiUrl('activity/'), {
    headers: authHeaders(),
  });
}
