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
import shutil

REPO = Path(__file__).resolve().parents[1]
THEME = REPO / 'theme'
ASSETS = ('style.css', 'reader.js')
LIBRARY_SLOT = '<!--library-crumb-->'
LIBRARY_NAME = 'अभिधम्म ग्रंथालय'
HINDI_DIGITS = str.maketrans('0123456789', '०१२३४५६७८९')
# Applies a saved day/night choice before first paint. Older readers stored it per book.
THEME_INIT = ("<script>try{var d=document.documentElement,s=localStorage,"
              "t=s.getItem('abhidhamma-theme')||s.getItem(d.dataset.book+'-theme');"
              "if(t==='dark'||t==='light')d.dataset.theme=t}catch(e){}</script>")


def devanagari(value):
    return str(value).translate(HINDI_DIGITS)


def version(name):
    return hashlib.sha256((THEME / name).read_bytes()).hexdigest()[:12]


def install(folder):
    """Copy the shared stylesheet and script into a reader folder."""
    folder.mkdir(parents=True, exist_ok=True)
    for name in ASSETS:
        shutil.copyfile(THEME / name, folder / name)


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
    sizes = ('<button type="button" id="font-dec" aria-label="अक्षर छोटे करें">अ−</button>'
             '<button type="button" id="font-inc" aria-label="अक्षर बड़े करें">अ+</button>') if kind in ('reading', 'pali') else ''
    meta = f'<meta name="description" content="{esc(description)}">\n' if description else ''
    top = f'<p class="kicker">{esc(kicker)}</p>' if kicker else ''
    sub = f'<p class="subtitle">{esc(subtitle)}</p>' if subtitle else ''
    return f'''<!doctype html>
<html lang="hi" data-book="{book}" data-page="{kind}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
{meta}<title>{esc(document_title or f"{title} · {book_title}")}</title>
{THEME_INIT}
<link rel="stylesheet" href="{prefix}style.css?v={version('style.css')}"><script src="{prefix}reader.js?v={version('reader.js')}" defer></script></head>
<body><a class="skip" href="#main">{esc(skip)}</a>
<header class="site-header"><div class="bar"><nav class="crumbs" aria-label="ग्रंथालय में स्थान">{crumbs}</nav>
<details class="preferences"><summary>पढ़ने के विकल्प</summary><div class="preferences-panel" role="group" aria-label="पढ़ने के विकल्प">{sizes}<button type="button" id="theme-toggle" aria-pressed="false">रात का मोड</button></div></details></div></header>
<main id="main" tabindex="-1"><div class="page-heading">{top}<h1>{heading or esc(title)}</h1>{sub}</div>
{body}
</main>
<footer class="site-footer"><div class="bar"><span>{esc(note)}</span><a href="#main">ऊपर जाएँ</a></div></footer></body></html>
'''


def row(href, number, title, meta='', end='', description=''):
    """One list row. title, description and meta are ready HTML; end is a badge or a count."""
    about = f'<span class="book-desc">{description}</span>' if description else ''
    small = f'<small>{meta}</small>' if meta else ''
    inner = f'<span class="chapter-number">{number}</span><span class="chapter-text"><strong>{title}</strong>{about}{small}</span>{end}'
    return f'<li class="chapter-row"><a href="{href}">{inner}</a></li>' if href else f'<li class="chapter-row"><div class="row">{inner}</div></li>'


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


def redirect(href, book_title):
    """A stub that keeps an old address working; the fragment is carried over."""
    return (f'<!doctype html><html lang="hi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta http-equiv="refresh" content="0;url={href}"><title>{html.escape(book_title)}</title>'
            f'<a href="{href}">{html.escape(book_title)} का यह पाठ खोलें</a>'
            f'<script>location.replace({json.dumps(href)}+location.hash)</script></html>\n')
