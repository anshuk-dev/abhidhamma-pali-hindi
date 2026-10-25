(() => {
  'use strict';
  const read = (key, fallback) => { try { return localStorage.getItem(key) || fallback; } catch { return fallback; } };
  const save = (key, value) => { try { localStorage.setItem(key, String(value)); } catch { /* Reading works without storage. */ } };
  const digits = value => value.replace(/[०-९]/g, digit => String(digit.charCodeAt(0) - 0x0966));
  const displayNumber = value => String(value).replace(/[0-9]/g, digit => '०१२३४५६७८९'[Number(digit)]);
  const themeButton = document.getElementById('theme-toggle');
  const syncTheme = () => {
    const dark = document.documentElement.dataset.theme === 'dark';
    if (themeButton) { themeButton.textContent = dark ? 'दिन का मोड' : 'रात का मोड'; themeButton.setAttribute('aria-pressed', String(dark)); }
  };
  syncTheme();
  themeButton?.addEventListener('click', () => {
    document.documentElement.dataset.theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    save('dhammasangani-theme', document.documentElement.dataset.theme); syncTheme();
  });
  let size = Number(read('dhammasangani-font-size', 20));
  if (!Number.isFinite(size)) size = 20;
  const setSize = () => {
    size = Math.max(16, Math.min(28, size));
    document.querySelectorAll('.reading').forEach(el => el.style.setProperty('--reading-size', size + 'px'));
    const dec = document.getElementById('font-dec'), inc = document.getElementById('font-inc');
    if (dec) dec.disabled = size <= 16;
    if (inc) inc.disabled = size >= 28;
  };
  setSize();
  for (const [id, delta] of [['font-dec', -2], ['font-inc', 2]]) document.getElementById(id)?.addEventListener('click', () => { size += delta; setSize(); save('dhammasangani-font-size', size); });
  document.getElementById('jump-form')?.addEventListener('submit', event => {
    event.preventDefault();
    const value = Number(digits(document.getElementById('jump-unit-input').value.trim()));
    const prefix = document.getElementById('jump-kind')?.value || 'unit';
    const target = document.getElementById(prefix + '-' + value);
    const status = document.getElementById('jump-status');
    if (!Number.isInteger(value) || !target) { status.textContent = 'इस क्रमांक का खंड नहीं मिला। ऊपर दी गई सीमा में संख्या लिखें।'; return; }
    status.textContent = '';
    history.replaceState(null, '', '#' + prefix + '-' + value);
    target.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
  });
  const search = document.getElementById('chapter-search');
  const rows = [...document.querySelectorAll('.chapter-row')];
  const normalize = value => digits(value.normalize('NFD').replace(/[\u0300-\u036f]/g, '')).toLocaleLowerCase();
  search?.addEventListener('input', () => {
    const query = normalize(search.value.trim());
    let visible = 0;
    rows.forEach(row => { row.hidden = !normalize(row.textContent).includes(query); if (!row.hidden) visible++; });
    document.getElementById('search-count').textContent = displayNumber(visible) + ' उपलब्ध पाठ';
    document.getElementById('search-empty').hidden = visible !== 0;
  });
  const resume = document.getElementById('resume-reading');
  const last = read('dhammasangani-last-reading', '');
  if (resume && /^[^/#?]+\.html#(?:unit|tika|duka)-\d+$/.test(last) && !last.startsWith('pali-')) {
    resume.href = last; resume.hidden = false;
  }
  if (!location.pathname.split('/').pop().startsWith('pali-') && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      const visible = entries.filter(entry => entry.isIntersecting);
      if (visible.length) save('dhammasangani-last-reading', location.pathname.split('/').pop() + '#' + visible[0].target.id);
    }, {rootMargin:'-5% 0px -65% 0px'});
    document.querySelectorAll('.reading .unit-anchor').forEach(anchor => observer.observe(anchor));
  }
})();
