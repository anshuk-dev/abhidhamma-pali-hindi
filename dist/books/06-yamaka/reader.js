/* अभिधम्म हिंदी ग्रंथालय: shared behaviour for the library home and all seven readers.
   <html data-book> names the book (it is also the prefix of older per-book storage keys);
   <html data-page> is home, index, reading or pali. */
(() => {
  'use strict';
  const root = document.documentElement;
  const book = root.dataset.book || 'library';
  const kind = root.dataset.page || '';
  const read = key => { try { return localStorage.getItem(key); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, String(value)); } catch { /* Reading works without storage. */ } };
  const digits = value => value.replace(/[०-९]/g, digit => String(digit.charCodeAt(0) - 0x0966));
  const devanagari = value => String(value).replace(/[0-9]/g, digit => '०१२३४५६७८९'[Number(digit)]);
  const smooth = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
  const page = location.pathname.split('/').pop();

  // Day/night: one choice for the whole library; without a choice, follow the system.
  const themeButton = document.getElementById('theme-toggle');
  const systemDark = matchMedia('(prefers-color-scheme: dark)');
  const theme = () => root.dataset.theme || (systemDark.matches ? 'dark' : 'light');
  const syncTheme = () => {
    if (!themeButton) return;
    const dark = theme() === 'dark';
    themeButton.textContent = dark ? 'दिन का मोड' : 'रात का मोड';
    themeButton.setAttribute('aria-pressed', String(dark));
  };
  syncTheme();
  systemDark.addEventListener?.('change', syncTheme);
  themeButton?.addEventListener('click', () => {
    root.dataset.theme = theme() === 'dark' ? 'light' : 'dark';
    save('abhidhamma-theme', root.dataset.theme);
    syncTheme();
  });

  // Reading size: shared across books, applied to the reading column only.
  // Without a saved size the stylesheet decides (smaller on phones).
  const reading = document.querySelectorAll('.reading');
  const dec = document.getElementById('font-dec');
  const inc = document.getElementById('font-inc');
  const stored = Number(read('abhidhamma-font-size') || read(book + '-font-size'));
  let size = Number.isFinite(stored) && stored > 0 ? stored : null;
  const current = () => size ?? (parseFloat(getComputedStyle(reading[0]).fontSize) || 20);
  const setSize = () => {
    if (size !== null) {
      size = Math.max(16, Math.min(28, Math.round(size)));
      reading.forEach(el => el.style.setProperty('--reading-size', size + 'px'));
    }
    if (dec) dec.disabled = current() <= 16;
    if (inc) inc.disabled = current() >= 28;
  };
  if (reading.length) {
    setSize();
    for (const [button, delta] of [[dec, -2], [inc, 2]]) {
      button?.addEventListener('click', () => { size = current() + delta; setSize(); save('abhidhamma-font-size', size); });
    }
  }

  // The preferences panel closes with Escape or a click elsewhere.
  const preferences = document.querySelector('.preferences');
  if (preferences) {
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && preferences.open) { preferences.open = false; preferences.querySelector('summary').focus(); }
    });
    document.addEventListener('click', event => { if (preferences.open && !preferences.contains(event.target)) preferences.open = false; });
  }

  // Jump to an original paragraph number (Devanagari or ASCII digits).
  document.getElementById('jump-form')?.addEventListener('submit', event => {
    event.preventDefault();
    const value = Number(digits(document.getElementById('jump-unit-input').value.trim()));
    const prefix = document.getElementById('jump-kind')?.value || 'unit';
    const target = document.getElementById(prefix + '-' + value);
    const status = document.getElementById('jump-status');
    if (!Number.isInteger(value) || !target) { status.textContent = 'इस क्रमांक का खंड नहीं मिला। ऊपर दी गई सीमा में संख्या लिखें।'; return; }
    status.textContent = '';
    history.replaceState(null, '', '#' + prefix + '-' + value);
    target.scrollIntoView({ block: 'start', behavior: smooth() });
  });

  // Filter the list of books or texts.
  const search = document.getElementById('chapter-search');
  const count = document.getElementById('search-count');
  const rows = [...document.querySelectorAll('.chapter-row')];
  const normalize = value => digits(value.normalize('NFD').replace(/[\u0300-\u036f]/g, '')).toLocaleLowerCase();
  const initialCount = count?.textContent || '';
  const arabic = /[0-9]/.test(initialCount) && !/[०-९]/.test(initialCount);
  search?.addEventListener('input', () => {
    const query = normalize(search.value.trim());
    let visible = 0;
    rows.forEach(row => { row.hidden = !normalize(row.textContent).includes(query); if (!row.hidden) visible++; });
    if (count) count.textContent = query ? `${arabic ? visible : devanagari(visible)} ${count.dataset.noun || 'पाठ'} मिले` : initialCount;
    const empty = document.getElementById('search-empty');
    if (empty) empty.hidden = visible !== 0;
  });

  // Resume reading inside this book.
  const lastKey = book + '-last-reading';
  const resume = document.getElementById('resume-reading');
  const last = read(lastKey) || '';
  if (resume && /^[^/#?]+\.html#(?:unit|tika|duka)-\d+$/.test(last) && !last.startsWith('pali-')) {
    resume.href = last;
    resume.hidden = false;
  }
  if (kind === 'reading' && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      const visible = entries.filter(entry => entry.isIntersecting);
      if (visible.length) save(lastKey, page + '#' + visible[0].target.id);
    }, { rootMargin: '-5% 0px -65% 0px' });
    document.querySelectorAll('.reading .unit-anchor').forEach(anchor => observer.observe(anchor));
  }
})();
