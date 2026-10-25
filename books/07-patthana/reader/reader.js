(() => {
  'use strict';
  const read = (key, fallback) => { try { return localStorage.getItem(key) || fallback; } catch { return fallback; } };
  const save = (key, value) => { try { localStorage.setItem(key, String(value)); } catch { /* Reading works without storage. */ } };
  const themeButton = document.getElementById('theme-toggle');
  const syncTheme = () => {
    const dark = document.documentElement.dataset.theme === 'dark';
    if (themeButton) { themeButton.textContent = dark ? 'दिन का मोड' : 'रात का मोड'; themeButton.setAttribute('aria-pressed', String(dark)); }
  };
  syncTheme();
  themeButton?.addEventListener('click', () => {
    document.documentElement.dataset.theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    save('patthana-theme', document.documentElement.dataset.theme); syncTheme();
  });
  let size = Number(read('patthana-font-size', 20));
  if (!Number.isFinite(size)) size = 20;
  const setSize = () => {
    size = Math.max(16, Math.min(28, size));
    document.querySelectorAll('.reading').forEach(el => el.style.setProperty('--reading-size', size + 'px'));
    const dec = document.getElementById('font-dec'), inc = document.getElementById('font-inc');
    if (dec) dec.disabled = size <= 16;
    if (inc) inc.disabled = size >= 28;
  };
  setSize();
  for (const [id, delta] of [['font-dec', -2], ['font-inc', 2]]) document.getElementById(id)?.addEventListener('click', () => { size += delta; setSize(); save('patthana-font-size', size); });
  document.getElementById('jump-form')?.addEventListener('submit', event => {
    event.preventDefault();
    const value = Number(document.getElementById('jump-unit-input').value);
    const target = document.getElementById('unit-' + value);
    const status = document.getElementById('jump-status');
    if (!Number.isInteger(value) || !target) { status.textContent = 'इस क्रमांक का खंड नहीं मिला। ऊपर दी गई सीमा में संख्या लिखें।'; return; }
    status.textContent = '';
    history.replaceState(null, '', '#unit-' + value);
    target.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
  });
  const search = document.getElementById('chapter-search');
  const rows = [...document.querySelectorAll('.chapter-row')];
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[०-९]/g, digit => String(digit.charCodeAt(0) - 0x0966)).toLocaleLowerCase();
  search?.addEventListener('input', () => {
    const query = normalize(search.value.trim());
    let visible = 0;
    rows.forEach(row => { row.hidden = !normalize(row.textContent).includes(query); if (!row.hidden) visible++; });
    document.getElementById('search-count').textContent = visible + ' पाठ';
    document.getElementById('search-empty').hidden = visible !== 0;
  });
})();
