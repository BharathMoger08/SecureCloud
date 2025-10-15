/* toast.js - global toast utility. Attach to window for simple calls. */

const toastContainer = (() => {
  let el = document.querySelector('.toast-wrap');
  if (!el) {
    el = document.createElement('div');
    el.className = 'toast-wrap';
    document.body.appendChild(el);
  }
  return el;
})();

function _makeIcon(type) {
  if (type === 'success') return '✓';
  if (type === 'error') return '✕';
  return 'ℹ';
}

/**
 * showToast(message, type='success', duration=3500)
 */
export function showToast(message, type = 'success', duration = 3500) {
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.innerHTML = `<div class="icon">${_makeIcon(
    type
  )}</div><div class="text">${message}</div>`;
  toastContainer.appendChild(t);
  // force reflow to allow transition
  requestAnimationFrame(() => t.classList.add('show'));
  setTimeout(() => {
    t.classList.remove('show');
    setTimeout(() => t.remove(), 320);
  }, duration);
}

window.showToast = showToast;
