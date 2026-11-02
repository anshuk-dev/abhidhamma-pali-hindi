"""Structured commentary readers, distinct from the seven completed Mūla books."""
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit
import hashlib
import html
import json
import os
import re
import shutil
import unicodedata

from markdown_it import MarkdownIt
import site_theme as theme

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'atthakatha'
MD = MarkdownIt('commonmark', {'html': True}).enable('table')
NOTE = 'अट्ठकथा का हिंदी अनुवाद · भावार्थ और टिप्पणी अलग'


def escaped(value):
    return html.escape(str(value), quote=True)


def plain(token):
    return ''.join(c.content for c in token.children or [] if c.type in ('text', 'code_inline'))


def render(text, chapter_links=None):
    headings = []
    tokens = MD.parse(text)
    for i, token in enumerate(tokens):
        if token.type == 'heading_open' and token.tag in ('h2', 'h3'):
            ident = 'section-' + str(len(headings) + 1)
            token.attrSet('id', ident)
            headings.append((int(token.tag[1]), ident, plain(tokens[i + 1])))
        for child in token.children or []:
            if child.type != 'link_open':
                continue
            href = child.attrGet('href') or ''
            u = urlsplit(href)
            if not u.scheme and not u.netloc and u.path:
                path = unicodedata.normalize('NFC', unquote(u.path))
                if path == 'README.md':
                    child.attrSet('href', 'index.html')
                elif path in (chapter_links or {}):
                    child.attrSet('href', urlunsplit(('', '', quote(chapter_links[path]), u.query, u.fragment)))
                else:
                    raise ValueError('Unmapped local commentary link: ' + href)
    return MD.renderer.render(tokens, MD.options, {}), headings


def shell(out, folder, collection=None, **kwargs):
    text = theme.page(**kwargs)
    crumb = theme.library_crumb(os.path.relpath(out / 'index.html', folder))
    if collection is not None:
        crumb += '<a href="../index.html">अट्ठकथा</a><span class="crumb-sep" aria-hidden="true">/</span>'
    return text.replace(theme.LIBRARY_SLOT, crumb, 1)


def search(rows, noun='पाठ'):
    return ('<section class="library" aria-label="उपलब्ध हिंदी पाठ">'
            '<label for="chapter-search">पाठ खोजें</label><input id="chapter-search" type="search" placeholder="शीर्षक का शब्द लिखें" autocomplete="off">'
            f'<p id="search-count" aria-live="polite" data-noun="{noun}">{theme.devanagari(len(rows))} {noun}</p>'
            f'<ol class="chapter-list">{"".join(rows)}</ol>'
            '<p id="search-empty" hidden>इस नाम का पाठ नहीं मिला।</p></section>')


def chapter_source(source, start, end, title):
    lines = ['# ' + title, '', 'पाली अट्ठकथा का संबंधित अंश।', '']
    for p in source['paras'][start:end]:
        text = re.sub(r'\|[^|]+\|', '', p['t'])
        if p['r'] in ('title', 'chapter', 'subhead', 'subsubhead', 'book', 'nikaya'):
            text = '## ' + text
        elif p['r'].startswith('gatha'):
            text = '> ' + text
        lines.extend([f'<span class="unit-anchor" id="source-{p["i"]}"></span>', text, ''])
    return '\n'.join(lines)


def build_atthakatha(out):
    target = out / 'atthakatha'
    target.mkdir(parents=True, exist_ok=True)
    theme.install(target)
    config = json.loads((DATA / 'catalog.json').read_text())
    overview, result = [], []
    for number, c in enumerate(config['collections'], 1):
        folder = target / c['slug']
        folder.mkdir(parents=True, exist_ok=True)
        theme.install(folder)
        source = json.loads((DATA / 'sources' / (c['source_key'] + '.json')).read_text())
        encoded = json.dumps(source['paras'], ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
        assert hashlib.sha256(encoded).hexdigest() == source['sha256'] == c['source_sha256']
        assert [p['i'] for p in source['paras']] == list(range(c['source_total']))
        chapters = c['chapters']
        chapter_links = {unicodedata.normalize('NFC', ch['file']): unicodedata.normalize('NFC', ch['file']).removesuffix('.md') + '.html' for ch in chapters}
        rows, ranges, rendered = [], [], []
        for index, chapter in enumerate(chapters):
            start, end = chapter['source_from'], chapter['source_to']
            assert 0 <= start < end <= c['source_total']
            assert start == (ranges[-1][1] if ranges else 0), 'Translated ranges must continue without gaps'
            ranges.append((start, end))
            name = unicodedata.normalize('NFC', chapter['file'])
            src = DATA / c['slug'] / 'hindi' / name
            assert src.resolve().parent == (DATA / c['slug'] / 'hindi').resolve() and src.suffix == '.md'
            text = src.read_text()
            assert c['source_sha256'] in text, (src, 'source snapshot identity absent')
            doc_dir = folder / 'documents'
            doc_dir.mkdir(exist_ok=True)
            shutil.copyfile(src, doc_dir / name)
            page = name.removesuffix('.md') + '.html'
            original_page = 'pali-' + page
            # File/part titles become the page title; keep the translation's own headings.
            text = re.sub(r'^# [^\n]+\n', '', text, count=1).lstrip()
            text = re.sub(r'^## [^\n]+\n', '', text, count=1).lstrip()
            paragraphs = text.split('\n\n')
            provenance = next((p for p in paragraphs if p.startswith('स्रोत: ') and 'SHA-256' in p), '')
            if provenance:
                paragraphs.remove(provenance)
            content, headings = render('\n\n'.join(paragraphs), chapter_links)
            tools = ('<div class="reading-tools"><nav class="reading-nav" aria-label="पाठ और स्रोत">'
                     f'<a href="index.html">पाठ-सूची</a><a href="{quote(original_page)}">मूल पाली अट्ठकथा</a>'
                     f'<a href="documents/{quote(name)}" download>हिंदी Markdown</a></nav></div>')
            details = '<details class="source-details"><summary>स्रोत और अनुवाद की सीमा</summary>' + render(provenance)[0] + '</details>'
            previous = (quote(chapters[index - 1]['file'].removesuffix('.md') + '.html'), chapters[index - 1]['title']) if index else None
            following = (quote(chapters[index + 1]['file'].removesuffix('.md') + '.html'), chapters[index + 1]['title']) if index + 1 < len(chapters) else None
            body = tools + theme.contents(headings) + f'<article class="reading"><span class="unit-anchor" id="unit-{start}"></span>{content}</article>' + details
            body += theme.chapter_nav(previous, following, ('index.html', 'अट्ठकथा की पाठ-सूची'))
            (folder / page).write_text(shell(out, folder, c, book=c['slug'], book_title=c['title'], title=chapter['title'], body=body, note=NOTE))
            original = chapter_source(source, start, end, chapter['title'])
            pali_name = 'pali-' + name
            (doc_dir / pali_name).write_text(original)
            pali_body = ('<div class="reading-tools"><nav class="reading-nav" aria-label="पाठ और स्रोत">'
                         f'<a href="{quote(page)}">हिंदी अनुवाद</a><a href="documents/{quote(pali_name)}" download>पाली Markdown</a>'
                         f'<a href="https://tipitaka.app/deva/{c["source_key"]}#p{start}">Tipitaka.app पर स्रोत</a></nav></div>')
            pali_body += '<article class="reading pali">' + render(re.sub(r'^# [^\n]+\n', '', original, count=1))[0] + '</article>'
            (folder / original_page).write_text(shell(out, folder, c, book=c['slug'], book_title=c['title'], title='मूल पाली — ' + chapter['title'], kind='pali', body=pali_body, note='केवल संबंधित अट्ठकथा-अंश; मूल पिटक से अलग परत'))
            rows.append(theme.row(quote(page), theme.devanagari(index + 1), escaped(chapter['title']), escaped(chapter['status']), theme.badge('progress', 'उपलब्ध अंश')))
            rendered.append({'page': page, 'from': start, 'to': end, 'headings': headings})
        complete = bool(ranges) and ranges[-1][1] == c['source_total']
        state = 'पूरा संग्रह अनूदित' if complete else ('आरम्भिक हिंदी अंश उपलब्ध; अनुवाद जारी' if chapters else 'हिंदी अनुवाद शेष')
        intro = f'<div class="introduction"><p>{escaped(c["description"])}</p><p class="publication-status">{state}</p></div>'
        if rows:
            first_page = quote(rendered[0]['page'])
            intro += f'<div class="start-reading"><a class="primary-link" href="{first_page}">हिंदी पढ़ें</a><a id="resume-reading" href="{first_page}" hidden>पिछला पठन जारी रखें</a></div>'
            intro += '<h2>उपलब्ध हिंदी पाठ</h2>' + search(rows)
        else:
            intro += '<p>इस संग्रह का हिंदी अनुवाद अभी उपलब्ध नहीं है। नीचे उसका अध्याय-क्रम दिया गया है।</p>'
        outline = []
        for section in c['sections']:
            covered = sum(max(0, min(b, section['to']) - max(a, section['from'])) for a, b in ranges)
            status = 'अनूदित' if covered == section['to'] - section['from'] else ('आरम्भिक अंश उपलब्ध' if covered else 'अनुवाद शेष')
            link = None
            for item in rendered:
                if item['from'] < section['to'] and item['to'] > section['from']:
                    link = quote(item['page'])
                    break
            label = escaped(section['title'])
            if link:
                label = f'<a href="{link}">{label}</a>'
            outline.append(f'<li>{label} — {status}</li>')
        intro += '<section aria-label="अध्याय-क्रम"><h2>ग्रंथ का क्रम</h2><ol>' + ''.join(outline) + '</ol></section>'
        intro += f'<p class="help"><a href="https://tipitaka.app/deva/{c["source_key"]}">Tipitaka.app पर पूरी पाली अट्ठकथा</a></p>'
        (folder / 'index.html').write_text(shell(out, folder, c, book=c['slug'], book_title=c['title'], title=c['title'], kind='index', body=intro, note=NOTE))
        overview.append(theme.row(c['slug'] + '/index.html', theme.devanagari(number), escaped(c['title']), state, theme.badge('done' if complete else ('progress' if chapters else 'pending'), 'पूरा' if complete else ('जारी' if chapters else 'शेष')), escaped(c['description'])))
        result.append({'slug': c['slug'], 'title': c['title'], 'source_key': c['source_key'], 'complete': complete, 'hindi_files': len(chapters), 'reader': c['slug'] + '/index.html'})
    body = ('<div class="introduction"><p>अभिधम्म के मूल ग्रंथों की अर्थ-व्याख्या। पहले अट्ठसालिनी, फिर सम्मोहविनोदनी और उसके बाद शेष पाँच ग्रंथों की अट्ठकथाएँ पढ़ें।</p>'
            '<p class="publication-status">अनुवाद जारी है। प्रत्येक संग्रह में तैयार हिंदी पाठ और शेष अध्यायों का क्रम अलग दिखता है।</p></div>'
            '<h2>संग्रह के क्रम में पढ़ें</h2>' + search(overview, 'संग्रह'))
    (target / 'index.html').write_text(shell(out, target, book='atthakatha', book_title='अट्ठकथा', title='अभिधम्म की अट्ठकथाएँ', kind='index', body=body, note=NOTE))
    (target / 'catalog.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print('Atthakatha valid:', len(result), 'collections;', sum(c['hindi_files'] for c in result), 'Hindi files.')
    return result
