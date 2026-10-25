"""Build Dhammasaṅgaṇī's reader from canonical Hindi; preserve Mātikā ID scopes."""
from pathlib import Path
import argparse
import hashlib
import html
import json
import re
import shutil
import tempfile
import unicodedata
from urllib.parse import quote, unquote, urlsplit
from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin

ROOT = Path(__file__).resolve().parents[1]
PALI = ROOT / '3-Abhidhammapiṭaka/01-Dhammasaṅgaṇīpāḷi'
HINDI = ROOT / '3-Abhidhammapiṭaka/01-Dhammasaṅgaṇīpāḷi-Hindi'
ASSETS = ROOT / 'reader-dhammasangani'
FILES = ['02-Mātikā.md', '01-Cittuppādakaṇḍaṃ.md', '02-Rūpakaṇḍaṃ.md', '03-Nikkhepakaṇḍaṃ.md', '04-Aṭṭhakathākaṇḍaṃ.md']
TITLES = ['मातिका', '१. चित्तुप्पादकण्ड', '२. रूपकण्ड', '३. निक्खेपकण्ड', '४. अट्ठकथाकण्ड']
DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')
HI = str.maketrans('0123456789', '०१२३४५६७८९')
MD = MarkdownIt('commonmark', {'html': True}).enable('table').use(footnote_plugin)


def number(n):
    return str(n).translate(HI)


def filename(name):
    return unicodedata.normalize('NFC', name)


def original_ids(root, matika):
    result = []
    for match in re.finditer(r'^\*\*(\d+)\.\*\*', root, re.M):
        kind = ('duka' if '2. Dukamātikā' in root[:match.start()] else 'tika') if matika else 'unit'
        result.append(f'{kind}-{match[1]}')
    return result


def hindi_ids(text):
    kinds = {'तिक': 'tika', 'द्विक': 'duka', 'अनुच्छेद': 'unit'}
    return [kinds[m[1]] + '-' + m[2].translate(DIGITS) for m in re.finditer(r'^#### मूल (तिक|द्विक|अनुच्छेद) ([०-९]+)', text, re.M)]


def render(text, matika=False, original=False):
    if original:
        def anchor(match):
            kind = ('duka' if '2. Dukamātikā' in text[:match.start()] else 'tika') if matika else 'unit'
            return f'<span class="unit-anchor" id="{kind}-{match[2]}"></span>\n\n{match[1]}'
        text = re.sub(r'(?m)^(\*\*(\d+)\.\*\*)', anchor, text)
    else:
        kinds = {'तिक': 'tika', 'द्विक': 'duka', 'अनुच्छेद': 'unit'}
        text = re.sub(r'(?m)^(#### मूल (तिक|द्विक|अनुच्छेद) ([०-९]+)[^\n]*)',
                      lambda m: f'<span class="unit-anchor" id="{kinds[m[2]]}-{m[3].translate(DIGITS)}"></span>\n\n{m[1]}', text)
    tokens = MD.parse(text)
    section = 0
    for token in tokens:
        if token.type == 'heading_open' and token.tag in ('h2', 'h3'):
            section += 1
            token.attrSet('id', f'section-{section}')
        for child in token.children or []:
            if child.type != 'link_open':
                continue
            parts = urlsplit(child.attrGet('href') or '')
            if parts.scheme or parts.netloc or not parts.path:
                continue
            source = ((PALI if original else HINDI) / unquote(parts.path)).resolve()
            assert source.is_file(), source
            folder = 'pali' if source.parent == PALI.resolve() else 'hindi'
            child.attrSet('href', 'documents/' + folder + '/' + quote(filename(source.name)))
    rendered = MD.renderer.render(tokens, MD.options, {})
    return rendered.replace('<table>', '<div class="table-scroll" role="region" aria-label="वर्गीकरण की तालिका" tabindex="0"><table>').replace('</table>', '</table></div>')


def page(title, body, subtitle):
    css = hashlib.sha256((ASSETS / 'style.css').read_bytes()).hexdigest()[:12]
    js = hashlib.sha256((ASSETS / 'reader.js').read_bytes()).hexdigest()[:12]
    return f'''<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark"><meta name="description" content="धम्मसंगणी का अर्थनिष्ठ हिंदी अनुवाद, अलग भावार्थ और मूल पाली।"><title>{html.escape(title)} · धम्मसंगणी</title>
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('dhammasangani-theme')||'light'}}catch(e){{}}</script>
<link rel="stylesheet" href="style.css?v={css}"><script src="reader.js?v={js}" defer></script></head>
<body><a class="skip" href="#main">पाठ पर जाएँ</a><header class="topbar"><a class="brand" href="index.html">धम्मसंगणी <span>हिंदी अध्ययन</span></a>
<details class="preferences"><summary>पढ़ने के विकल्प</summary><div class="preferences-panel"><button id="font-dec" aria-label="अक्षर छोटे करें">अ−</button><button id="font-inc" aria-label="अक्षर बड़े करें">अ+</button><button id="theme-toggle" aria-pressed="false">रात का मोड</button></div></details></header>
<main id="main" tabindex="-1"><div class="page-heading"><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>{body}</main>
<footer><span>मूलाधारित हिंदी प्रारूप · स्वतंत्र विशेषज्ञ समीक्षा शेष</span><a href="#main">ऊपर जाएँ</a></footer></body></html>'''


def generate(output):
    output.mkdir(parents=True, exist_ok=True)
    for sub in ('documents/hindi', 'documents/pali'):
        (output / sub).mkdir(parents=True, exist_ok=True)
    for asset in ('style.css', 'reader.js'):
        shutil.copyfile(ASSETS / asset, output / asset)
    entries = []
    for index, (name, title) in enumerate(zip(FILES, TITLES)):
        source, hindi = PALI / name, HINDI / name
        source_text = source.read_text()
        root = source_text.split('## Mūla (root text)', 1)[1].split('## Aṭṭhakathā', 1)[0]
        matika = index == 0
        all_ids = original_ids(root, matika)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        text = hindi.read_text() if hindi.exists() else ''
        ids = hindi_ids(text)
        assert ids == all_ids[:len(ids)], f'Ordinal gap: {name}'
        if text:
            assert f'`{digest}`' in text, f'Original changed: {name}'
            shutil.copyfile(hindi, output / 'documents/hindi' / filename(name))
        shutil.copyfile(source, output / 'documents/pali' / filename(name))
        slug = filename(name[:-3]) + '.html'
        original_slug = 'pali-' + slug
        complete = bool(ids) and ids == all_ids
        progress = ('२२ तिक और १४२ द्विक · मातिका पूर्ण' if complete else 'मातिका का अनुवाद जारी') if matika else (f'मूल अनुच्छेद {number(ids[0].split("-")[1])}–{number(ids[-1].split("-")[1])}' if ids else 'हिंदी अनुवाद अभी शेष')
        if ids:
            controls = f'<nav class="reading-nav" aria-label="पाठ के विकल्प"><a href="index.html">ग्रंथ की विषय-सूची</a><a href="#{ids[0]}">अनुवाद शुरू करें</a><a href="{quote(original_slug)}#{ids[0]}">मूल पाली</a><a download href="documents/hindi/{quote(filename(name))}">हिंदी MD</a><a download href="documents/pali/{quote(filename(name))}">मूल MD</a></nav>'
            kind = '<label for="jump-kind">वर्ग</label><select id="jump-kind"><option value="tika">तिक (१–२२)</option><option value="duka">द्विक (१–१४२)</option></select>' if matika else ''
            controls += f'<form id="jump-form">{kind}<label for="jump-unit-input">मूल क्रमांक</label><input id="jump-unit-input" type="text" pattern="[0-9०-९]+" inputmode="numeric" required aria-describedby="jump-status"><button type="submit">खोलें</button><span id="jump-status" role="status" aria-live="polite"></span></form>'
            metadata, reading = text.split('\n## ', 1)
            reading = '## ' + reading
            headings = re.findall(r'^#{2,3} (.+)$', reading, re.M)
            toc = '<details class="contents"><summary>इस पाठ के विषय</summary><ol>' + ''.join(f'<li><a href="#section-{i}">{html.escape(h)}</a></li>' for i, h in enumerate(headings, 1)) + '</ol></details>'
            body = controls + toc + '<article class="reading">' + render(reading) + '</article>'
            body += '<details class="source-details"><summary>स्रोत और प्रारूप की जानकारी</summary>' + render(metadata.split('\n', 1)[1]) + '</details>'
            (output / slug).write_text(page(title, body, progress + ' · विशेषज्ञ समीक्षा शेष'))
        notes = '\n'.join(re.findall(r'^\[\^[^\]]+\]:.*$', root, re.M))
        original = f'<nav class="reading-nav"><a href="index.html">ग्रंथ की विषय-सूची</a>' + (f'<a href="{quote(slug)}">हिंदी अनुवाद</a>' if ids else '<span>इस कण्ड का हिंदी अनुवाद अभी शेष है</span>') + f'<a download href="documents/pali/{quote(filename(name))}">मूल MD</a></nav>'
        original += '<article class="reading">' + render(root, matika, True) + '</article>'
        (output / original_slug).write_text(page('मूल पाली — ' + title, original, 'पूर्ण मूल पाठ · ' + progress))
        entries.append({'title': title, 'file': name, 'page': slug if ids else original_slug, 'ids': ids, 'source_units': len(all_ids), 'translated_units': len(ids), 'complete': complete, 'hindi_sha256': hashlib.sha256(hindi.read_bytes()).hexdigest() if text else None, 'source_sha256': digest})
    rows = ''.join(f'<li class="chapter-row{empty}"><a href="{quote(e["page"])}"><span class="chapter-number">{number(i)}</span><span><strong>{html.escape(e["title"])}</strong><small>{number(e["translated_units"])}/{number(e["source_units"])} मूल वर्ग/अनुच्छेद हिंदी में</small></span><span class="chapter-length">{status}</span></a></li>' for i, e in enumerate(entries, 1) for empty, status in [('', 'पूरा पाठ उपलब्ध') if e['complete'] else ('', 'अनुवाद जारी') if e['ids'] else (' pending', 'अभी मूल पाली पढ़ें')])
    body_count = sum(e['translated_units'] for e in entries[1:])
    intro = f'''<div class="introduction"><p>अभिधम्म के धर्म-वर्गीकरण और चित्त के विश्लेषण को सहज हिंदी में पढ़ें। पूरा मूल-अर्थ, उससे अलग भावार्थ और जहाँ आवश्यक हो वहाँ पारिभाषिक तथा अट्ठकथा/टीका-स्पष्टीकरण।</p>
<p class="publication-status">मातिका: {number(entries[0]['translated_units'])}/१६४ वर्ग · चार कण्ड: {number(body_count)}/१६१६ मूल अनुच्छेद</p>
<p class="muted">अनुवाद क्रमशः जोड़ा जा रहा है। ये पाठ-उपलब्धता की गिनतियाँ हैं; अनुच्छेदों की लम्बाई अलग है। स्वतंत्र विशेषज्ञ समीक्षा शेष है।</p>
<div class="start-reading"><a class="primary-link" href="{quote(entries[0]['page'])}">मातिका से पढ़ें</a><a id="resume-reading" hidden href="index.html">पिछला पठन खोलें</a></div></div>'''
    library = '<section class="library" aria-label="ग्रंथ की विषय-सूची"><label for="chapter-search">पाठ खोजें</label><input id="chapter-search" type="search" placeholder="मातिका, चित्त, रूप…" autocomplete="off"><p id="search-count" class="muted" aria-live="polite">५ मूल खण्ड · ग्रंथ के क्रम में</p><ol class="chapter-list">' + rows + '</ol><p id="search-empty" hidden>कोई पाठ नहीं मिला।</p></section>'
    (output / 'index.html').write_text(page('धम्मसंगणी — हिंदी भावानुवाद', intro + library, 'अभिधम्मपिटक · अध्ययन के लिए निजी रीडर'))
    (output / 'catalog.json').write_text(json.dumps(entries, ensure_ascii=False, indent=2) + '\n')
    for p in output.glob('*.html'):
        content = p.read_text()
        anchors = re.findall(r'\bid="([^"]+)"', content)
        assert len(anchors) == len(set(anchors)), f'Duplicate anchors: {p}'
        for href in re.findall(r'(?:href|src)="([^"]+)"', content):
            parts = urlsplit(href)
            if parts.scheme or parts.netloc:
                continue
            target = p.parent / unquote(parts.path) if parts.path else p
            assert target.is_file(), (p, href)
            if parts.fragment and target.suffix == '.html':
                assert f'id="{parts.fragment}"' in target.read_text(), (p, href)
    return entries


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT / 'dist')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as folder:
            fresh = Path(folder)
            entries = generate(fresh)
            expected = {p.relative_to(fresh): p.read_bytes() for p in fresh.rglob('*') if p.is_file()}
            actual = {p.relative_to(args.output): p.read_bytes() for p in args.output.rglob('*') if p.is_file()}
            assert expected == actual, 'Reader is stale; rebuild dist/'
    else:
        entries = generate(args.output)
    print(f'Reader valid: Mātikā {entries[0]["translated_units"]}/164; body {sum(e["translated_units"] for e in entries[1:])}/1616')
