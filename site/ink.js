// Blue-black ink. Fresh writing is blue; it dries to black in about two months, quickly at first.
// A page opens with all of its ink wet, and every entry then dries to its own age.
const DRY_AFTER = 60; // days; the same number is in tools/build.py
document.documentElement.classList.add('wet');

addEventListener('DOMContentLoaded', () => {
  for (const el of document.querySelectorAll('[data-at]')) {
    const days = Math.max(0, (Date.now() - Date.parse(el.dataset.at)) / 864e5);
    el.style.setProperty('--dry', Math.min(1, Math.log1p(days) / Math.log1p(DRY_AFTER)));
  }
  requestAnimationFrame(() => requestAnimationFrame(() => document.documentElement.classList.remove('wet')));

  // the delta: pointing at a category leaves only what runs to it
  const runs = document.querySelectorAll('.delta [data-to]');
  for (const link of document.querySelectorAll('.delta a')) {
    const show = (only) => runs.forEach((run) => run.classList.toggle('off', only && run.dataset.to !== link.hash.slice(1)));
    for (const on of ['pointerenter', 'focus']) link.addEventListener(on, () => show(true));
    for (const off of ['pointerleave', 'blur']) link.addEventListener(off, () => show(false));
  }
});
