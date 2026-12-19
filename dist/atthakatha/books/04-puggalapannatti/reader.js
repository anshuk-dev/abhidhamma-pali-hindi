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
  const devanagari = value => digits(String(value));
  const smooth = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
  const page = location.pathname.split('/').pop();
  const quickTheme = document.getElementById('quick-theme');
  const quickView = document.getElementById('quick-view');
  const syncQuickTheme = () => {
    const dark = root.dataset.colorMode === 'dark';
    if (quickTheme) { quickTheme.textContent = dark ? 'उजला' : 'रात'; quickTheme.setAttribute('aria-pressed', String(dark)); quickTheme.setAttribute('aria-label', dark ? 'उजली थीम चालू करें' : 'रात की थीम चालू करें'); }
  };
  quickTheme?.addEventListener('click', () => {
    const next = root.dataset.colorMode === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    save('abhidhamma-theme', next);
    document.getElementById('theme-choice').value = next;
    document.getElementById('theme-choice').dispatchEvent(new Event('change'));
    syncQuickTheme();
  });
  document.getElementById('quick-dec')?.addEventListener('click', () => document.getElementById('font-dec')?.click());
  document.getElementById('quick-inc')?.addEventListener('click', () => document.getElementById('font-inc')?.click());
  if (quickView) {
    const storedView = read('abhidhamma-reading-view');
    quickView.value = ['both','hindi','pali'].includes(storedView) ? storedView : 'both';
    root.dataset.readingView = quickView.value;
    quickView.addEventListener('change', () => { root.dataset.readingView = quickView.value; save('abhidhamma-reading-view', quickView.value); });
  }
  const shelf = document.querySelector('.library-shelf');
  if (shelf && matchMedia('(max-width: 1000px)').matches) shelf.open = false;
  const shelfLinks = [...document.querySelectorAll('[data-shelf-item]')];
  const shelfPath = location.pathname.replace(/index\.html$/, '').replace(/\/$/, '') || '/';
  const activeShelf = shelfLinks.filter(link => {
    const path = new URL(link.href).pathname.replace(/index\.html$/, '').replace(/\/$/, '') || '/';
    return path === '/' ? shelfPath === '/' : shelfPath === path || shelfPath.startsWith(path + '/');
  }).sort((a, b) => b.pathname.length - a.pathname.length)[0];
  activeShelf?.setAttribute('aria-current', 'location');
  const shelfSearch = document.getElementById('shelf-search');
  shelfSearch?.addEventListener('input', () => {
    const query = shelfSearch.value.trim().toLocaleLowerCase();
    let matches = 0;
    shelfLinks.forEach(link => {
      link.hidden = !link.dataset.shelfItem.toLocaleLowerCase().includes(query);
      if (!link.hidden) matches++;
    });
    const group = document.querySelector('.shelf-nav details');
    if (group && query) group.open = true;
    const empty = document.getElementById('shelf-empty');
    if (empty) empty.hidden = matches !== 0;
  });
  // Tipitaka-style page tree: derive Book → Chapter → Section headings from
  // the rendered translation, so the left outline follows every reader.
  const outline = document.getElementById('page-outline-list');
  const outlineSource = document.querySelector('.parallel-translation .reading') || document.querySelector('.parallel-source .reading');
  if (outline && outlineSource) {
    const headings = [...outlineSource.querySelectorAll('h1,h2,h3,h4,h5,h6')];
    headings.forEach((heading, index) => {
      if (!heading.id) heading.id = `outline-${index + 1}`;
      const li = document.createElement('li');
      li.className = `outline-level-${heading.tagName.slice(1)}`;
      const link = document.createElement('a');
      link.href = `#${heading.id}`;
      link.textContent = heading.textContent.trim();
      link.addEventListener('click', event => { event.preventDefault(); heading.scrollIntoView({block:'start', behavior:smooth()}); history.replaceState(null, '', `#${heading.id}`); });
      li.append(link); outline.append(li);
    });
    if (!headings.length) outline.closest('.page-outline')?.setAttribute('hidden', '');
  } else outline?.closest('.page-outline')?.setAttribute('hidden', '');

  const widthChoice = document.getElementById('width-choice');
  const customWidth = document.getElementById('custom-width');
  const widthButtons = [...document.querySelectorAll('[data-reader-width]')];
  const parallel = document.querySelector('.parallel-reader');
  const independentScroll = document.getElementById('independent-pane-scroll');
  const applyScrollMode = value => {
    const enabled = value === 'independent';
    root.dataset.paneScroll = enabled ? 'independent' : 'page';
    if (independentScroll) independentScroll.checked = enabled;
  };
  // Split readers default to independent pane scrolling; ordinary single-column
  // readers continue to use the page as the scroll container.
  applyScrollMode(read('abhidhamma-pane-scroll') || (parallel ? 'independent' : 'page'));
  independentScroll?.addEventListener('change', () => { const value = independentScroll.checked ? 'independent' : 'page'; save('abhidhamma-pane-scroll', value); applyScrollMode(value); });
  const applyWidth = value => {
    const width = ['small', 'medium', 'full', 'custom'].includes(value) ? value : (parallel ? 'full' : 'small');
    root.dataset.readerWidth = width;
    if (widthChoice) widthChoice.value = width;
    const custom = Math.min(100, Math.max(50, Number(read('abhidhamma-custom-width')) || 90));
    root.style.setProperty('--custom-reader-width', custom + 'vw');
    if (customWidth) customWidth.value = custom;
    const output = document.getElementById('width-value');
    if (output) output.textContent = custom + '%';
    const field = document.getElementById('custom-width-field');
    if (field) field.hidden = width !== 'custom';
    widthButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.readerWidth === width)));
  };
  applyWidth(read('abhidhamma-reader-width'));
  widthChoice?.addEventListener('change', () => { save('abhidhamma-reader-width', widthChoice.value); applyWidth(widthChoice.value); });
  widthButtons.forEach(button => button.addEventListener('click', () => { save('abhidhamma-reader-width', button.dataset.readerWidth); applyWidth(button.dataset.readerWidth); }));
  customWidth?.addEventListener('input', () => { save('abhidhamma-custom-width', customWidth.value); applyWidth('custom'); });
  const fullscreen = document.getElementById('reader-fullscreen');
  if (fullscreen) {
    fullscreen.hidden = !document.fullscreenEnabled;
    fullscreen.addEventListener('click', async () => {
      try { await (document.fullscreenElement ? document.exitFullscreen() : document.getElementById('main').requestFullscreen()); }
      catch { fullscreen.textContent = 'ब्राउज़र में पूर्ण स्क्रीन उपलब्ध नहीं'; }
    });
    document.addEventListener('fullscreenchange', () => { fullscreen.textContent = document.fullscreenElement ? 'पूर्ण स्क्रीन बंद करें' : 'पूर्ण स्क्रीन'; });
  }

  // Both source scripts are rendered locally from the same archived paragraphs.
  document.querySelectorAll('.pali-switch').forEach(switcher => {
    const buttons = [...switcher.querySelectorAll('[data-pali-view]')];
    const pane = switcher.closest('.parallel-source');
    const roman = pane?.querySelector('.pali-roman');
    const devanagari = pane?.querySelector('.pali-devanagari');
    const activate = button => {
      const selected = button.dataset.paliView === 'devanagari';
      buttons.forEach(item => { item.setAttribute('aria-selected', String(item === button)); item.tabIndex = item === button ? 0 : -1; item.classList.toggle('is-selected', item === button); });
      if (roman) roman.hidden = selected;
      if (devanagari) devanagari.hidden = !selected;
      save('abhidhamma-pali-script', button.dataset.paliView);
    };
    const saved = read('abhidhamma-pali-script') || 'devanagari';
    activate(buttons.find(button => button.dataset.paliView === saved) || buttons[1]);
    buttons.forEach((button, index) => {
      button.addEventListener('click', () => activate(button));
      button.addEventListener('keydown', event => {
        let next;
        if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') next = buttons[(index + 1) % buttons.length];
        if (event.key === 'Home') next = buttons[0];
        if (event.key === 'End') next = buttons[buttons.length - 1];
        if (next) { event.preventDefault(); activate(next); next.focus(); }
      });
    });
  });

  // Appearance preferences are shared by the library, Mūla and commentary readers.
  const themeChoice = document.getElementById('theme-choice');
  const fontChoice = document.getElementById('font-choice');
  const accentChoice = document.getElementById('accent-choice');
  const sourcePaneChoice = document.getElementById('source-pane-color');
  const translationPaneChoice = document.getElementById('translation-pane-color');
  const systemDark = matchMedia('(prefers-color-scheme: dark)');
  const darkThemes = new Set([...themeChoice?.options || []].filter(option => option.dataset.mode === 'dark').map(option => option.value));
  const syncAppearance = () => {
    const mode = root.dataset.theme || (systemDark.matches ? 'dark' : 'light');
    root.dataset.colorMode = darkThemes.has(mode) ? 'dark' : 'light';
    if (themeChoice) themeChoice.value = root.dataset.theme || 'system';
    if (fontChoice) fontChoice.value = root.dataset.font || 'serif';
    if (accentChoice) accentChoice.value = root.dataset.accent || 'default';
  };
  syncAppearance();
  syncQuickTheme();
  systemDark.addEventListener?.('change', syncAppearance);
  for (const [select, attribute, key, fallback] of [
    [themeChoice, 'theme', 'abhidhamma-theme', 'system'],
    [fontChoice, 'font', 'abhidhamma-font', 'serif'],
    [accentChoice, 'accent', 'abhidhamma-accent', 'default'],
  ]) select?.addEventListener('change', () => {
    if (select.value === fallback) delete root.dataset[attribute];
    else root.dataset[attribute] = select.value;
    save(key, select.value);
    syncAppearance();
    syncQuickTheme();
  });
  const paneColors = {
    source: { default: '', slate: '#eef3f6', sand: '#f5efe2', sage: '#edf4ef', lavender: '#f1eff8' },
    translation: { default: '', cream: '#fbf5e8', blue: '#eef5fa', peach: '#fbf0eb', mint: '#edf7f2' },
  };
  const applyPaneColor = (which, value) => {
    const varName = which === 'source' ? '--source-surface' : '--translation-surface';
    root.style.setProperty(varName, paneColors[which][value] || '');
    save(`abhidhamma-${which}-pane-color`, value);
  };
  for (const [select, which] of [[sourcePaneChoice, 'source'], [translationPaneChoice, 'translation']]) {
    const value = read(`abhidhamma-${which}-pane-color`) || 'default';
    if (select) select.value = value;
    applyPaneColor(which, value);
    select?.addEventListener('change', () => applyPaneColor(which, select.value));
  }

  // Reading size: shared across books, applied to the reading column only.
  // Without a saved size the stylesheet decides (smaller on phones).
  const reading = document.querySelectorAll('.reading');
  const dec = document.getElementById('font-dec');
  const inc = document.getElementById('font-inc');
  const stored = Number(read('abhidhamma-font-size') || read(book + '-font-size'));
  let size = Number.isFinite(stored) && stored > 0 ? stored : null;
  const current = () => size ?? ((reading.length ? parseFloat(getComputedStyle(reading[0]).fontSize) : parseFloat(getComputedStyle(root).getPropertyValue('--reading-size'))) || 20);
  const setSize = () => {
    if (size !== null) {
      // Mobile readers may need a compact 12px setting; keep the lower bound
      // readable while allowing the user's explicit choice to persist.
      size = Math.max(12, Math.min(30, Math.round(size)));
      root.style.setProperty('--reading-size', size + 'px');
    } else root.style.removeProperty('--reading-size');
    if (dec) dec.disabled = current() <= 12;
    if (inc) inc.disabled = current() >= 30;
    const output = document.getElementById('font-size');
    if (output) output.textContent = devanagari(Math.round(current())) + ' px';
  };
  setSize();
  for (const [button, delta] of [[dec, -2], [inc, 2]]) {
    button?.addEventListener('click', () => { size = current() + delta; setSize(); save('abhidhamma-font-size', size); });
  }
  document.getElementById('appearance-reset')?.addEventListener('click', () => {
    for (const key of ['theme', 'font', 'accent']) delete root.dataset[key];
    save('abhidhamma-theme', 'system');
    save('abhidhamma-font', 'serif');
    save('abhidhamma-accent', 'default');
    save('abhidhamma-source-pane-color', 'default');
    save('abhidhamma-translation-pane-color', 'default');
    save('abhidhamma-pane-scroll', 'page');
    applyScrollMode('page');
    applyPaneColor('source', 'default');
    applyPaneColor('translation', 'default');
    if (sourcePaneChoice) sourcePaneChoice.value = 'default';
    if (translationPaneChoice) translationPaneChoice.value = 'default';
    save('abhidhamma-font-size', '0');
    applyLeading('1.9');
    size = null;
    setSize();
    syncAppearance();
    save('abhidhamma-reader-width', parallel ? 'full' : 'small');
    save('abhidhamma-custom-width', '90');
    applyWidth(parallel ? 'full' : 'small');
  });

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
  const catalogGroups = [...document.querySelectorAll('.catalog-group')];
  let openBeforeSearch = null;
  document.querySelectorAll('[data-catalog-action]').forEach(button => {
    button.addEventListener('click', () => {
      button.closest('.catalog-organized').querySelectorAll('.catalog-group').forEach(group => {
        group.open = button.dataset.catalogAction === 'open';
      });
    });
  });
  search?.addEventListener('input', () => {
    const query = normalize(search.value.trim());
    if (query && !openBeforeSearch) openBeforeSearch = catalogGroups.map(group => group.open);
    let visible = 0;
    rows.forEach(row => { row.hidden = !normalize(row.textContent + ' ' + (row.dataset.section || '')).includes(query); if (!row.hidden) visible++; });
    catalogGroups.forEach((group, index) => {
      const matches = [...group.querySelectorAll('.chapter-row')].some(row => !row.hidden);
      group.hidden = !!query && !matches;
      group.open = query ? matches : (openBeforeSearch?.[index] ?? group.open);
    });
    if (!query) openBeforeSearch = null;
    if (count) count.textContent = query ? `${arabic ? visible : devanagari(visible)} ${count.dataset.noun || 'पाठ'} मिले` : initialCount;
    const empty = document.getElementById('search-empty');
    if (empty) empty.hidden = visible !== 0;
  });

  // Line spacing: shared across books, applied before first paint by THEME_INIT.
  const leadingChoice = document.getElementById('leading-choice');
  const applyLeading = value => {
    const leading = ['1.6', '1.9', '2.2'].includes(value) ? value : '1.9';
    root.style.setProperty('--reading-leading', leading);
    if (leadingChoice) leadingChoice.value = leading;
    save('abhidhamma-line-spacing', leading);
  };
  applyLeading(read('abhidhamma-line-spacing'));
  leadingChoice?.addEventListener('change', () => applyLeading(leadingChoice.value));

  // Reading progress: a quiet hairline under the header.
  const progressBar = document.getElementById('reading-progress-bar');
  if (progressBar) {
    let ticking = false;
    const updateProgress = () => {
      const max = document.documentElement.scrollHeight - innerHeight;
      progressBar.style.transform = `scaleX(${max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0})`;
      ticking = false;
    };
    addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(updateProgress); } }, { passive: true });
    addEventListener('resize', updateProgress);
    updateProgress();
  }

  // Bookmarks and recent history, kept only in this browser (no account).
  const parseList = key => { try { const value = JSON.parse(read(key) || '[]'); return Array.isArray(value) ? value : []; } catch { return []; } };
  const pageTitle = (document.querySelector('.page-heading h1')?.textContent || document.title).trim();
  const here = location.pathname + location.hash;
  const renderPersonal = (listId, emptyId, items) => {
    const list = document.getElementById(listId);
    const empty = document.getElementById(emptyId);
    if (!list) return;
    list.replaceChildren(...items.map(item => {
      const li = document.createElement('li');
      const link = document.createElement('a');
      link.href = item.url;
      link.textContent = item.title;
      li.append(link);
      return li;
    }));
    if (empty) empty.hidden = items.length > 0;
  };
  let bookmarks = parseList('abhidhamma-bookmarks');
  const bookmarkToggle = document.getElementById('bookmark-toggle');
  const syncBookmark = () => {
    const saved = bookmarks.some(item => item.url === here);
    if (bookmarkToggle) {
      bookmarkToggle.setAttribute('aria-pressed', String(saved));
      bookmarkToggle.textContent = saved ? 'बुकमार्क हटाएँ' : 'बुकमार्क';
    }
    renderPersonal('bookmark-list', 'bookmark-empty', bookmarks);
  };
  const toggleBookmark = () => {
    bookmarks = bookmarks.some(item => item.url === here)
      ? bookmarks.filter(item => item.url !== here)
      : [{ title: pageTitle, url: here }, ...bookmarks].slice(0, 50);
    save('abhidhamma-bookmarks', JSON.stringify(bookmarks));
    syncBookmark();
  };
  bookmarkToggle?.addEventListener('click', toggleBookmark);
  syncBookmark();
  if (kind === 'reading') {
    const historyItems = [{ title: pageTitle, url: location.pathname },
      ...parseList('abhidhamma-history').filter(item => item.url !== location.pathname)].slice(0, 8);
    save('abhidhamma-history', JSON.stringify(historyItems));
    renderPersonal('history-list', 'history-empty', historyItems);
  } else renderPersonal('history-list', 'history-empty', parseList('abhidhamma-history'));

  // Quiet keyboard shortcuts: / searches the shelf, B toggles the bookmark.
  document.addEventListener('keydown', event => {
    const target = event.target;
    if (event.metaKey || event.ctrlKey || event.altKey || target.matches('input, select, textarea, [contenteditable]')) return;
    if (event.key === '/' && shelfSearch) { event.preventDefault(); if (shelf) shelf.open = true; shelfSearch.focus(); }
    if ((event.key === 'b' || event.key === 'B') && bookmarkToggle) toggleBookmark();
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
