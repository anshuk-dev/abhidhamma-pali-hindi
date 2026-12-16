"""Shared builder for Vibhaṅga, Dhātukathā, Puggalapaññatti and Yamaka.

Each source file gets a Pāḷi page and, once translated, a Hindi page; the index
keeps partial coverage visible. Numbering is local to each source file.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
import hashlib
import html
import json
import re
import shutil
import unicodedata
from urllib.parse import quote, unquote, urlsplit
from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin
import site_theme as theme
from pali_script import devanagari, source_markup

DIG = str.maketrans('०१२३४५६७८९', '0123456789')
MD = MarkdownIt('commonmark', {'html': True}).enable('table').use(footnote_plugin)
NOTE = 'मूलाधारित हिंदी · भावार्थ और टिप्पणी अलग'


@dataclass
class Book:
    slug: str            # folder under books/ and dist/books/
    key: str             # <html data-book>; prefix of older storage keys
    name: str
    pali: Path
    hindi: Path
    titles: list
    sources: list
    index_title: str
    index_subtitle: str
    intro: str
    complete_status: str
    partial_status: str
    noun: str            # अध्याय or पाठ
    count_noun: str      # noun used with the number of files
    list_label: str
    done_label: str
    jump_label: str
    numbering: Callable = None
    root_text: Callable = None
    strict_ids: bool = False


def fname(path):
    return unicodedata.normalize('NFC', path.name)


def split_hindi(text):
    """Leading # titles, the 'मूल: … SHA-256' source paragraph, and the remaining Markdown."""
    lines = text.split('\n')
    titles = []
    while lines and lines[0].startswith('# '):
        titles.append(lines.pop(0)[2:].strip())
    head, sep, tail = '\n'.join(lines).partition('\n## ')
    paragraphs = head.split('\n\n')
    source = ''
    for i, paragraph in enumerate(paragraphs):
        if paragraph.strip().startswith('मूल: [') and 'SHA-256' in paragraph:
            source = paragraphs.pop(i).strip()
            break
    return titles, source, '\n\n'.join(paragraphs) + sep + tail


def plain(inline):
    return ''.join(c.content for c in inline.children or [] if c.type in ('text', 'code_inline')).strip()


def render(book, text, original=False, headings=None):
    if original:
        text = re.sub(r'(?m)^(\*\*(\d+)\.\*\*)', lambda m: f'<span class="unit-anchor" id="unit-{m[2]}"></span>\n\n{m[1]}', text)
    else:
        text = re.sub(r'(?m)^(#### मूल अनुच्छेद ([0-9०-९]+)[^\n]*)',
                      lambda m: f'<span class="unit-anchor" id="unit-{m[2].translate(DIG)}"></span>\n\n{m[1]}', text)
    tokens = MD.parse(text)
    for i, t in enumerate(tokens):
        if headings is not None and t.type == 'heading_open' and t.tag in ('h2', 'h3'):
            ident = f'section-{len(headings) + 1}'
            t.attrSet('id', ident)
            headings.append((int(t.tag[1]), ident, plain(tokens[i + 1])))
        for c in t.children or []:
            if c.type != 'link_open':
                continue
            u = urlsplit(c.attrGet('href') or '')
            if u.scheme or u.netloc or not u.path:
                continue
            p = ((book.pali if original else book.hindi) / unquote(u.path)).resolve()
            assert p.is_file(), p
            if not original and p.parent == book.hindi.resolve() and p.name != 'README.md':
                c.attrSet('href', quote(unicodedata.normalize('NFC', p.stem)) + '.html' + ('#' + u.fragment if u.fragment else ''))
            else:
                c.attrSet('href', 'documents/' + ('pali' if p.parent == book.pali.resolve() else 'hindi') + '/' + quote(fname(p)))
    rendered = MD.renderer.render(tokens, MD.options, {})
    return rendered.replace('<table>', '<div class="table-scroll" tabindex="0" role="region" aria-label="विश्लेषण की तालिका"><table>').replace('</table>', '</table></div>')


def build(out, book):
    number = theme.devanagari
    numbering = book.numbering or (lambda i: number(i + 1))
    target = out / 'books' / book.slug
    for kind in ('pali', 'hindi'):
        (target / 'documents' / kind).mkdir(parents=True, exist_ok=True)
    theme.install(target)
    if (book.hindi / 'README.md').is_file():
        shutil.copy2(book.hindi / 'README.md', target / 'documents/hindi/README.md')
    files = []
    for i, p in enumerate(book.sources):
        root = p.read_text().split('## Mūla (root text)', 1)[1].split('## Aṭṭhakathā', 1)[0]
        if book.root_text:
            root = book.root_text(p, root)
        ids = re.findall(r'^\*\*(\d+)\.\*\*', root, re.M)
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        h = book.hindi / p.name
        t = h.read_text() if h.exists() else ''
        done = [m.translate(DIG) for m in re.findall(r'^#### मूल अनुच्छेद ([0-9०-९]+)', t, re.M)]
        if book.strict_ids:
            assert ids == [str(n) for n in range(1, len(ids) + 1)], (p, 'source IDs differ')
        assert len(done) == len(set(done)) and done == ids[:len(done)], (h, 'ID order differs')
        assert not t or digest in t, (h, 'source hash absent')
        for src, kind in [(p, 'pali'), (h, 'hindi')]:
            if src.exists():
                shutil.copy2(src, target / 'documents' / kind / fname(src))
        slug = unicodedata.normalize('NFC', p.stem) + '.html'
        files.append(dict(i=i, p=p, h=h, t=t, root=root, ids=ids, done=done, digest=digest, slug=slug, orig='pali-' + slug))
    translated = [f for f in files if f['done']]
    for f in files:
        i, p, h, done, ids, slug, orig = f['i'], f['p'], f['h'], f['done'], f['ids'], f['slug'], f['orig']
        title = book.titles[i]
        if done:
            titles, source, markdown = split_hindi(f['t'])
            first, last = number(done[0]), number(done[-1])
            tools = (f'<div class="reading-tools"><nav class="reading-nav" aria-label="पाठ के विकल्प"><a href="index.html">{book.list_label}</a>'
                     f'<a href="{quote(orig)}">मूल पाली</a><a download href="documents/hindi/{quote(fname(h))}">हिंदी MD</a></nav>'
                     f'<form id="jump-form"><label for="jump-unit-input">{book.jump_label} ({first}–{last})</label>'
                     f'<input id="jump-unit-input" type="text" inputmode="numeric" pattern="[0-9०-९]+" required aria-describedby="jump-status" placeholder="{first}">'
                     '<button type="submit">खोलें</button><span id="jump-status" role="status" aria-live="polite"></span></form></div>')
            headings = []
            article = render(book, markdown, headings=headings)
            k = translated.index(f)
            before = translated[k - 1] if k else None
            after = translated[k + 1] if k + 1 < len(translated) else None
            nav = theme.chapter_nav(previous=(quote(before['slug']), book.titles[before['i']]) if before else None,
                                    following=(quote(after['slug']), book.titles[after['i']]) if after else None,
                                    index=('index.html', book.list_label), noun=book.noun)
            details = ('<details class="source-details"><summary>स्रोत और डाउनलोड</summary>' + (render(book, source) if source else '')
                       + f'<p><a download href="documents/hindi/{quote(fname(h))}">हिंदी Markdown</a> · '
                       f'<a download href="documents/pali/{quote(fname(p))}">मूल Markdown</a></p></details>')
            roman_article = render(book, source_markup(f['root']), True)
            # Preserve HTML markup while converting only the visible Pāli.
            deva_markup = re.sub(r'>([^<>]+)<', lambda m: '>' + devanagari(m.group(1)) + '<', source_markup(f['root']))
            deva_article = render(book, deva_markup, True)
            roman_article = re.sub(r'id="(unit|section)-', r'id="source-\1-', roman_article)
            deva_article = re.sub(r'id="(unit|section)-', r'id="deva-\1-', deva_article)
            body = tools + theme.contents(headings) + theme.parallel_reader(roman_article, deva_article, article) + nav + details
            subtitle = f'हिंदी उपलब्ध: मूल {first}–{last}' + (f'; {book.done_label}' if done == ids else '; आगे अनुवाद जारी')
            (target / slug).write_text(theme.page(
                book=book.key, book_title=book.name, title=title, kind='reading', note=NOTE, subtitle=subtitle, body=body,
                heading=MD.renderInline(titles[-1]) if titles else None, kicker=' · '.join(titles[:-1])))
        otools = (f'<div class="reading-tools"><nav class="reading-nav" aria-label="पाठ के विकल्प"><a href="index.html">{book.list_label}</a>'
                  + (f'<a href="{quote(slug)}">उपलब्ध हिंदी</a>' if done else '')
                  + f'<a download href="documents/pali/{quote(fname(p))}">मूल MD</a></nav></div>')
        obody = otools + f'<article class="reading" lang="pi-Latn">{render(book, f["root"], True)}</article>'
        (target / orig).write_text(theme.page(book=book.key, book_title=book.name, title='मूल पाली — ' + title, kind='pali',
                                              note=NOTE, subtitle='पूरा स्थानीय मूल; हिंदी की उपलब्धता अलग है', body=obody))
    rows = []
    entries = []
    for f in files:
        done, ids = f['done'], f['ids']
        if not done:
            state, label, meta = 'pending', 'अभी मूल पाली', 'हिंदी अनुवाद अभी शेष'
        else:
            state, label = ('done', book.done_label) if done == ids else ('progress', 'अनुवाद जारी')
            meta = f'हिंदी {number(done[0])}–{number(done[-1])}'
        page = f['slug'] if done else f['orig']
        rows.append(theme.row(quote(page), numbering(f['i']), html.escape(book.titles[f['i']]), meta, theme.badge(state, label)))
        entries.append({'file': fname(f['p']), 'source_sha256': f['digest'], 'source_ids': ids, 'hindi_ids': done, 'complete': done == ids, 'page': page})
    status = book.complete_status if all(e['complete'] for e in entries) else book.partial_status
    start = f'<a class="primary-link" href="{quote(translated[0]["slug"])}">पढ़ना शुरू करें</a>' if translated else ''
    intro = (f'<div class="introduction"><p>{book.intro}</p><p class="publication-status">{status}</p>'
             f'<div class="start-reading">{start}<a id="resume-reading" hidden href="index.html">पिछला पठन खोलें</a></div></div>')
    library = (f'<section class="library" aria-label="{book.list_label}"><label for="chapter-search">{book.noun} खोजें</label>'
               '<input id="chapter-search" type="search" placeholder="नाम या क्रमांक लिखें" autocomplete="off">'
               f'<p id="search-count" aria-live="polite" data-noun="{book.count_noun}">{number(len(files))} {book.count_noun}</p>'
               f'<ol class="chapter-list">{"".join(rows)}</ol><p id="search-empty" hidden>कोई {book.noun} नहीं मिला।</p></section>')
    (target / 'index.html').write_text(theme.page(book=book.key, book_title=book.name, title=book.index_title, kind='index', note=NOTE,
                                                  subtitle=book.index_subtitle, body=intro + library))
    (target / 'catalog.json').write_text(json.dumps(entries, ensure_ascii=False, indent=2) + '\n')
    return sum(len(e['hindi_ids']) for e in entries)
