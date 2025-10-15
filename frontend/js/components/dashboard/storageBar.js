// storageBar.js
export function updateStorageBar(used, total) {
  const percent = total > 0 ? (used / total) * 100 : 0;
  const clamped = Math.min(Math.max(percent, 0), 100);
  const bar = document.getElementById('storage-bar');
  const pct = document.getElementById('storage-percent');
  if (bar) bar.style.width = clamped.toFixed(2) + '%';
  if (pct) pct.textContent = clamped.toFixed(1) + '%';

  // color change based on thresholds
  if (bar) {
    if (clamped < 60)
      bar.style.background = 'linear-gradient(90deg,#10b981,#06a56d)';
    else if (clamped < 85)
      bar.style.background = 'linear-gradient(90deg,#ffb300,#ff8a00)';
    else bar.style.background = 'linear-gradient(90deg,#ef4444,#c53030)';
  }
}
