"""Shared page shell for the library home and all seven readers.

Every builder renders pages with page() and copies theme/style.css and
theme/reader.js with install(), so the readers share one header, footer,
preference panel and asset version. Dhammasaṅgaṇī, Kathāvatthu and Paṭṭhāna
are built inside their own book folders and cannot know where the library home
will be; build_library.py fills LIBRARY_SLOT when it copies their pages.
Design notes: theme/DESIGN.md.
"""
from pathlib import Path
import hashlib
import html
import json
import re
import shutil

REPO = Path(__file__).resolve().parents[1]
THEME = REPO / 'theme'
ASSETS = ('style.css', 'reader.js')
LIBRARY_SLOT = '<!--library-crumb-->'
LIBRARY_NAME = 'अभिधम्म ग्रंथालय'
HINDI_DIGITS = str.maketrans('0123456789', '०१२३४५६७८९')
THEMES = (
    ('system', 'उपकरण के अनुसार', 'system'),
    ('light', 'कागज़', 'light'), ('sepia', 'सेपिया', 'light'),
    ('forest', 'हरित', 'light'), ('dark', 'रात', 'dark'),
    ('contrast', 'अधिक कॉन्ट्रास्ट', 'dark'),
    ('white', 'श्वेत', 'light'), ('sand', 'रेत', 'light'),
    ('clay', 'मृत्तिका', 'light'), ('rose', 'गुलाब', 'light'),
    ('lavender', 'लैवेंडर', 'light'), ('mist', 'धुंध', 'light'),
    ('ocean', 'सागर', 'light'), ('midnight', 'मध्यरात्रि', 'dark'),
    ('graphite', 'ग्रेफाइट', 'dark'), ('coffee', 'कॉफ़ी', 'dark'),
)
FONTS = (
    ('serif', 'नोटो सेरिफ़ · पारंपरिक'), ('sans', 'नोटो सैंस · साफ़'),
    ('hind', 'हिन्द · सरल'), ('system', 'उपकरण का फ़ॉन्ट'),
    ('mukta', 'मुक्ता · सहज'), ('eczar', 'एक्ज़ार · पुस्तक शैली'),
    ('laila', 'लैला · कोमल'), ('karma', 'कर्म · संतुलित'),
    ('martel', 'मार्टेल · खुला'), ('halant', 'हलन्त · शास्त्रीय'),
    ('sahitya', 'साहित्य · साहित्यिक'), ('arya', 'आर्य · सुगठित'),
    ('rajdhani', 'राजधानी · संक्षिप्त'), ('tiro', 'तिरो देवनागरी · मुद्रित'),
)
THEME_IDS = json.dumps([key for key, _, _ in THEMES if key != 'system'])
DARK_IDS = json.dumps([key for key, _, mode in THEMES if mode == 'dark'])
FONT_IDS = json.dumps([key for key, _ in FONTS])
# Applies a saved day/night choice before first paint. Older readers stored it per book.
THEME_INIT = ("<script>try{var d=document.documentElement,s=localStorage,"
              "t=s.getItem('abhidhamma-theme')||s.getItem(d.dataset.book+'-theme'),"
              "f=s.getItem('abhidhamma-font'),a=s.getItem('abhidhamma-accent'),"
              "z=Number(s.getItem('abhidhamma-font-size')),l=s.getItem('abhidhamma-line-spacing');"
              f"if({THEME_IDS}.includes(t))d.dataset.theme=t;"
              f"d.dataset.colorMode={DARK_IDS}.includes(t)||(!d.dataset.theme&&matchMedia('(prefers-color-scheme:dark)').matches)?'dark':'light';"
              f"if({FONT_IDS}.includes(f))d.dataset.font=f;"
              "if(['blue','green','ochre','plum'].includes(a))d.dataset.accent=a;"
              "if(z>=12&&z<=30)d.style.setProperty('--reading-size',z+'px');"
              "if(['1.6','1.9','2.2'].includes(l))d.style.setProperty('--reading-leading',l)"
              "}catch(e){}</script>")


def devanagari(value):
    # Keep the historic helper name for existing builders; display 0-9 everywhere.
    return str(value).translate(str.maketrans('०१२३४५६७८९', '0123456789'))


def version(name):
    return hashlib.sha256((THEME / name).read_bytes()).hexdigest()[:12]


def install(folder):
    """Copy the shared stylesheet and script into a reader folder."""
    folder.mkdir(parents=True, exist_ok=True)
    for name in ASSETS:
        shutil.copyfile(THEME / name, folder / name)
    shutil.copytree(THEME / 'fonts', folder / 'fonts', dirs_exist_ok=True)


def library_crumb(href):
    return (f'<a class="crumb-library" href="{href}">{LIBRARY_NAME}</a>'
            '<span class="crumb-sep" aria-hidden="true">/</span>')


def page(*, book, book_title, title, body, kind='reading', heading=None, kicker='', subtitle='',
         note='', prefix='', description='', document_title=None, skip='पाठ पर जाएँ'):
    """Return a complete page.

    book: <html data-book>; also the prefix of the book's older storage keys.
    kind: 'home', 'index', 'reading' or 'pali'.
    title: plain-text title; heading: optional ready HTML for the visible <h1>.
    prefix: path from the page's folder to the book folder ('' or '../').
    """
    esc = html.escape
    if kind == 'home':
        crumbs = f'<a class="crumb-book" href="index.html" aria-current="page">{esc(book_title)}</a>'
    else:
        current = ' aria-current="page"' if kind == 'index' else ''
        crumbs = f'{LIBRARY_SLOT}<a class="crumb-book" href="{prefix}index.html"{current}>{esc(book_title)}</a>'
    theme_options = ''.join(f'<option value="{key}" data-mode="{mode}">{label}</option>' for key, label, mode in THEMES)
    font_options = ''.join(f'<option value="{key}">{label}</option>' for key, label in FONTS)
    preferences = f'''<div class="preferences-heading"><strong>अपने ढंग से पढ़ें</strong><span>रंग, अक्षर और आकार</span></div>
<label for="theme-choice">थीम</label>
<select id="theme-choice">{theme_options}</select>
<label for="font-choice">पाठ का फ़ॉन्ट</label>
<select id="font-choice">{font_options}</select>
<label for="width-choice">पढ़ने की चौड़ाई</label>
<select id="width-choice"><option value="small">Small · सीमित</option><option value="medium">Medium · विस्तृत</option><option value="full">Full · पूरी स्क्रीन</option><option value="custom">Custom · अपनी चौड़ाई</option></select>
<div id="custom-width-field" hidden><label for="custom-width">स्क्रीन की चौड़ाई <output id="width-value">90%</output></label><input id="custom-width" type="range" min="50" max="100" step="1" value="90"></div>
<label for="leading-choice">पंक्तियों की दूरी</label>
<select id="leading-choice"><option value="1.6">सघन · 1.6</option><option value="1.9">सामान्य · 1.9</option><option value="2.2">खुली · 2.2</option></select>
<div class="preferences-row"><div class="preference-field"><label for="accent-choice">मुख्य रंग</label>
<select id="accent-choice"><option value="default">थीम के अनुसार</option><option value="blue">नीला</option><option value="green">हरा</option><option value="ochre">गेरुआ</option><option value="plum">बैंगनी</option></select>
</div><div class="preference-field"><span id="size-label">अक्षर का आकार</span><div class="size-controls" role="group" aria-labelledby="size-label"><button type="button" id="font-dec" aria-label="अक्षर छोटे करें">अ−</button><output id="font-size" aria-live="polite"></output><button type="button" id="font-inc" aria-label="अक्षर बड़े करें">अ+</button></div><small class="preferences-note">12–30 px; मोबाइल पर 16 px से भी छोटा कर सकते हैं।</small></div></div>
<div class="preferences-row pane-colors"><div class="preference-field"><label for="source-pane-color">पाली pane</label><select id="source-pane-color"><option value="default">थीम के अनुसार</option><option value="slate">नीला-धूसर</option><option value="sand">हल्का रेत</option><option value="sage">हल्का हरा</option><option value="lavender">हल्का बैंगनी</option></select></div><div class="preference-field"><label for="translation-pane-color">हिंदी pane</label><select id="translation-pane-color"><option value="default">थीम के अनुसार</option><option value="cream">क्रीम</option><option value="blue">हल्का नीला</option><option value="peach">हल्का आड़ू</option><option value="mint">हल्का मिंट</option></select></div></div>
<label class="reading-mode-toggle"><input type="checkbox" id="independent-pane-scroll"> Pali और Hindi panes को अलग-अलग scroll करें (continuous page scroll के लिए बंद करें)</label>
<div class="appearance-sample"><span>पाठ का नमूना</span><p class="appearance-preview" aria-label="चुने हुए फ़ॉन्ट का नमूना">धम्म का अर्थ समझकर पढ़ें।</p></div>
<button type="button" id="appearance-reset">मूल रूप वापस</button><p class="preferences-note">आपकी पसंद इसी ब्राउज़र में सहेजी जाएगी।</p>'''
    meta = f'<meta name="description" content="{esc(description)}">\n' if description else ''
    top = f'<p class="page-meta">{esc(kicker)}</p>' if kicker else ''
    sub = f'<p class="subtitle">{esc(subtitle)}</p>' if subtitle else ''
    shelf = '''<details class="library-shelf" open><summary>अभिधम्म की अनुक्रमणिका</summary>
<label class="shelf-search">ग्रंथ खोजें<input id="shelf-search" type="search" placeholder="ग्रंथ या विभाग" autocomplete="off"></label>
<nav class="shelf-nav" aria-label="ग्रंथ और विभाग">
<a href="/index.html" data-shelf-item="ग्रंथालय">ग्रंथालय</a>
<details open><summary>मूल ग्रंथ</summary>
<a href="/books/01-dhammasangani/index.html" data-shelf-item="धम्मसंगणी">1. धम्मसंगणी</a>
<a href="/books/02-vibhanga/index.html" data-shelf-item="विभंग">2. विभंग</a>
<a href="/books/03-dhatukatha/index.html" data-shelf-item="धातुकथा">3. धातुकथा</a>
<a href="/books/04-puggalapannatti/index.html" data-shelf-item="पुग्गलपञ्ञत्ति">4. पुग्गलपञ्ञत्ति</a>
<a href="/books/05-kathavatthu/index.html" data-shelf-item="कथावत्थु">5. कथावत्थु</a>
<a href="/books/06-yamaka/index.html" data-shelf-item="यमक">6. यमक</a>
<a href="/books/07-patthana/index.html" data-shelf-item="पट्ठान">7. पट्ठान</a></details>
<a href="/atthakatha/index.html" data-shelf-item="अट्ठकथा">अट्ठकथा</a>
<a href="/tika/index.html" data-shelf-item="टीका">टीका</a></nav>
<nav class="page-outline" aria-label="इस पाठ की hierarchy"><div class="outline-title">इस पाठ की hierarchy</div><ol id="page-outline-list"></ol></nav>
<p id="shelf-empty" hidden>इस नाम का ग्रंथ नहीं मिला।</p>
<section class="shelf-personal" aria-label="आपका पठन"><h2>आपका पठन</h2>
<div class="shelf-personal-group"><h3>बुकमार्क</h3><ul id="bookmark-list" class="shelf-personal-list"></ul><p id="bookmark-empty" class="shelf-personal-empty">अभी कोई बुकमार्क नहीं। ऊपर “बुकमार्क” दबाकर यह पाठ सहेजें।</p></div>
<div class="shelf-personal-group"><h3>हाल में पढ़ा</h3><ul id="history-list" class="shelf-personal-list"></ul><p id="history-empty" class="shelf-personal-empty">पढ़े हुए पाठ यहाँ दिखेंगे।</p></div>
<p class="shelf-personal-note">बुकमार्क और इतिहास केवल इसी ब्राउज़र में रहते हैं।</p></section></details>'''
    return f'''<!doctype html>
<html lang="hi" data-book="{book}" data-page="{kind}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
{meta}<title>{esc(document_title or f"{title} · {book_title}")}</title>
{THEME_INIT}
<link rel="stylesheet" href="{prefix}style.css?v={version('style.css')}"><script src="{prefix}reader.js?v={version('reader.js')}" defer></script></head>
<body><a class="skip" href="#main">{esc(skip)}</a>
<header class="site-header"><div class="bar"><a class="site-brand" href="/index.html">अभिधम्म ग्रंथालय</a><nav class="crumbs" aria-label="ग्रंथालय में स्थान">{crumbs}</nav>
<div class="quick-controls" aria-label="पाठ के त्वरित विकल्प"><a class="quick-index" href="{prefix}index.html">विषय-सूची</a><button type="button" id="bookmark-toggle" aria-pressed="false" title="यह पाठ बुकमार्क करें (B)">बुकमार्क</button><button type="button" id="quick-theme" aria-label="रात की थीम चालू करें" aria-pressed="false">रात</button><button type="button" id="quick-dec" aria-label="अक्षर छोटे करें">अ−</button><button type="button" id="quick-inc" aria-label="अक्षर बड़े करें">अ+</button><label class="quick-view-label" for="quick-view">पाठ <select id="quick-view"><option value="both">दोनों</option><option value="hindi">हिंदी</option><option value="pali">पाली</option></select></label></div>
<details class="preferences"><summary><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="2.5" fill="var(--paper)"/><circle cx="15" cy="17" r="2.5" fill="var(--paper)"/></svg>रूप-रंग</summary><div class="preferences-panel" role="group" aria-label="पढ़ने के रूप-रंग के विकल्प">{preferences}</div></details></div></header>
<div class="reading-progress" aria-hidden="true"><span id="reading-progress-bar"></span></div>
<div class="site-layout"><aside class="site-shelf" aria-label="ग्रंथालय की अनुक्रमणिका">{shelf}</aside><main id="main" tabindex="-1"><div class="page-heading"><h1>{heading or esc(title)}</h1>{top}{sub}</div>
{body}
</main></div>
<footer class="site-footer"><div class="bar"><span>{esc(note)}</span><a href="#main">ऊपर जाएँ</a></div></footer></body></html>
'''.replace('href="/', 'href="__SITE_ROOT__/')


def row(href, number, title, meta='', end='', description=''):
    """One list row. title, description and meta are ready HTML; end is a badge or a count."""
    about = f'<span class="book-desc">{description}</span>' if description else ''
    small = f'<small>{meta}</small>' if meta else ''
    inner = f'<span class="chapter-number">{number}</span><span class="chapter-text"><strong>{title}</strong>{about}{small}</span>{end}'
    return f'<li class="chapter-row"><a href="{href}">{inner}</a></li>' if href else f'<li class="chapter-row"><div class="row">{inner}</div></li>'


def organize_catalogs(content):
    """Keep long indexes compact, with native disclosures and unchanged links."""
    def organize(match):
        rows = re.findall(r'<li class="chapter-row"[^>]*>.*?</li>', match[2], re.S)
        if len(rows) <= 24:
            return match[0]
        groups = []
        for row_html in rows:
            section = re.search(r'data-section="([^"]*)"', row_html)
            label = html.unescape(section[1]) if section else ''
            # Keep one disclosure per source chapter/परिच्छेद. The numbered
            # texts belong inside it; splitting every 25 rows made the
            # hierarchy deeper and obscured the chapter structure.
            if not groups or groups[-1][0] != label:
                groups.append((label, []))
            groups[-1][1].append(row_html)
        blocks, offset = [], 0
        for index, (label, items) in enumerate(groups, 1):
            first = re.search(r'<strong>(.*?)</strong>', items[0], re.S)
            last = re.search(r'<strong>(.*?)</strong>', items[-1], re.S)
            text = lambda m: html.unescape(re.sub('<[^>]+>', '', m[1])) if m else ''
            heading = label or text(first)
            span = f'परिच्छेद · पाठ {offset + 1}–{offset + len(items)}'
            preview = text(first) + (' … ' + text(last) if len(items) > 1 else '')
            blocks.append('<section class="catalog-group">'
                          f'<div class="catalog-group-heading"><h3>{html.escape(heading)}</h3><span>{span}</span></div>'
                          f'<p class="catalog-preview">{html.escape(preview)}</p>'
                          f'<ol class="chapter-list" start="{offset + 1}">{"".join(items)}</ol></section>')
            offset += len(items)
        return ('<div class="catalog-organized"><p class="help">परिच्छेद के शीर्षक के नीचे उसके क्रमांकित पाठ सीधे चुनें, या ऊपर खोजें।</p>'
                + ''.join(blocks) + '</div>')
    return re.sub(r'<ol class="(chapter-list[^"]*)">(.*?)</ol>', organize, content, flags=re.S)


def badge(state, label):
    """state: done, progress or pending. The label keeps the builder's own wording."""
    return f'<span class="badge badge-{state}">{html.escape(label)}</span>'


def contents(headings):
    """headings: (level, id, text) for h2/h3 in reading order."""
    if not headings:
        return ''
    items = ''.join(f'<li class="toc-h{level}"><a href="#{ident}">{html.escape(text)}</a></li>' for level, ident, text in headings)
    return f'<details class="contents"><summary>इस पाठ के विषय</summary><ol>{items}</ol></details>'


def chapter_nav(previous=None, following=None, index=None, noun='पाठ'):
    """previous, following and index are (href, label) pairs or None."""
    links = []
    if previous:
        links.append(f'<a class="prev" rel="prev" href="{previous[0]}"><small>← पिछला {noun}</small><span>{html.escape(previous[1])}</span></a>')
    if following:
        links.append(f'<a class="next" rel="next" href="{following[0]}"><small>अगला {noun} →</small><span>{html.escape(following[1])}</span></a>')
    if index:
        links.append(f'<a class="up" href="{index[0]}">{html.escape(index[1])}</a>')
    return f'<nav class="chapter-nav" aria-label="पाठों के बीच जाएँ">{"".join(links)}</nav>' if links else ''


def parallel_reader(roman_html, devanagari_html, translation_html):
    """Shared local Pali-script switch and Hindi parallel reading surface."""
    return ('<section class="parallel-reader" aria-label="पाली और हिंदी समानांतर पाठ">'
            '<div class="parallel-pane parallel-source"><div class="parallel-pane-head"><h2>मूल पाली</h2>'
            '<div class="pali-switch" role="tablist" aria-label="पाली लिपि चुनें">'
            '<button id="pali-tab-roman" type="button" role="tab" aria-controls="pali-roman" aria-selected="false" tabindex="-1" data-pali-view="roman">Roman</button>'
            '<button id="pali-tab-deva" type="button" role="tab" aria-controls="pali-deva" aria-selected="true" data-pali-view="devanagari" class="is-selected">देवनागरी</button>'
            '</div></div>'
            f'<div id="pali-roman" role="tabpanel" aria-labelledby="pali-tab-roman" lang="pi-Latn" class="reading pali-view pali-roman" hidden>{roman_html}</div>'
            f'<div id="pali-deva" role="tabpanel" aria-labelledby="pali-tab-deva" lang="pi-Deva" class="reading pali-view pali-devanagari">{devanagari_html}</div></div>'
            '<div class="parallel-pane parallel-translation"><div class="parallel-pane-head"><h2>हिंदी अनुवाद</h2></div>'
            f'<article class="reading">{translation_html}</article></div></section>')


def redirect(href, book_title):
    """A stub that keeps an old address working; the fragment is carried over."""
    return (f'<!doctype html><html lang="hi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta http-equiv="refresh" content="0;url={href}"><title>{html.escape(book_title)}</title>'
            f'<a href="{href}">{html.escape(book_title)} का यह पाठ खोलें</a>'
            f'<script>location.replace({json.dumps(href)}+location.hash)</script></html>\n')
