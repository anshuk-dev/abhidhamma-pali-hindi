"""Build the private Kathāvatthu reader from the current Hindi Markdown."""
from pathlib import Path
import argparse
import hashlib
import html
import json
import re
import shutil
import sys
import tempfile
import unicodedata
from urllib.parse import quote, unquote, urlsplit
from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / 'scripts'))
import site_theme as theme  # noqa: E402  shared library shell and assets

HINDI = ROOT / '3-Abhidhammapiṭaka/05-Kathāvatthupāḷi-Hindi'
PALI = ROOT / '3-Abhidhammapiṭaka/05-Kathāvatthupāḷi'
DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')
HINDI_DIGITS = str.maketrans('0123456789', '०१२३४५६७८९')
MD = MarkdownIt('commonmark', {'html': True}).enable('table').use(footnote_plugin)
PREFIX = 'कथावत्थुपाळि — '


def name(path):
    return unicodedata.normalize('NFC', path.name)


def number(value):
    return theme.devanagari(value)


def first_unit(path):
    return int(re.search(r'^#### मूल अनुच्छेद ([0-9०-९]+)', path.read_text(), re.M)[1].translate(DIGITS))


def render(text, original=False):
    if original:
        text = re.sub(r'(?m)^(\*\*(\d+)\.\*\*)',
                      lambda m: f'<span class="unit-anchor" id="unit-{m[2]}"></span>\n\n{m[1]}', text)
    else:
        text = re.sub(r'(?m)^(#### मूल अनुच्छेद ([0-9०-९]+)[^\n]*)',
                      lambda m: f'<span class="unit-anchor" id="unit-{m[2].translate(DIGITS)}"></span>\n\n{m[1]}', text)
    tokens = MD.parse(text)
    section = 0
    for token in tokens:
        if not original and token.type == 'heading_open' and token.tag in ('h2', 'h3'):
            section += 1
            token.attrSet('id', f'section-{section}')
        for child in token.children or []:
            if child.type != 'link_open':
                continue
            href = child.attrGet('href') or ''
            parts = urlsplit(href)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            source = ((PALI if original else HINDI) / unquote(parts.path)).resolve()
            assert source.is_file(), source
            folder = 'pali' if source.parent == PALI.resolve() else 'hindi'
            child.attrSet('href', 'documents/' + folder + '/' + quote(name(source)))
    return MD.renderer.render(tokens, MD.options, {})


def page(title, body, subtitle, kind='reading'):
    return theme.page(book='kathavatthu', book_title='कथावत्थु', title=title, body=body, subtitle=subtitle, kind=kind,
                      description='मूल पाली से संदर्भ सहित हिंदी भावानुवाद, क्रमबद्ध संवाद और अलग तात्पर्य।',
                      note='मूलाधारित हिंदी प्रारूप · स्वतंत्र विशेषज्ञ समीक्षा शेष')


def generate(output):
    output.mkdir(parents=True, exist_ok=True)
    for sub in ('documents/hindi', 'documents/pali'):
        (output / sub).mkdir(parents=True, exist_ok=True)
    theme.install(output)
    entries = []
    paths = sorted((p for p in HINDI.glob('*.md') if p.name != 'README.md'), key=first_unit)
    titles = [p.read_text().splitlines()[0].lstrip('# ').replace(PREFIX, '') for p in paths]
    for index, path in enumerate(paths):
        source = PALI / path.name
        text, source_text = path.read_text(), source.read_text()
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        assert f'`{digest}`' in text, f'Original changed: {path}'
        root = source_text.split('## Mūla (root text)', 1)[1].split('## Aṭṭhakathā', 1)[0]
        source_ids = [int(x) for x in re.findall(r'^\*\*(\d+)\.\*\*', root, re.M)]
        ids = [int(x.translate(DIGITS)) for x in re.findall(r'^#### मूल अनुच्छेद ([0-9०-९]+)', text, re.M)]
        assert ids and ids == source_ids[:len(ids)], f'Ordinal gap: {path}'
        title = text.splitlines()[0].lstrip('# ')
        complete = len(ids) == len(source_ids)
        status = 'इस फ़ाइल का पूरा मूल पाठ हिंदी में उपलब्ध' if complete else 'इस स्रोत फ़ाइल का अनुवाद जारी'
        unit_range = f'{number(ids[0])}–{number(ids[-1])}'
        filename = name(path)
        slug = filename[:-3] + '.html'
        original_slug = 'pali-' + slug
        hindi_download = 'documents/hindi/' + quote(filename)
        pali_download = 'documents/pali/' + quote(filename)
        shutil.copyfile(path, output / 'documents/hindi' / filename)
        shutil.copyfile(source, output / 'documents/pali' / filename)
        controls = f'''<div class="reading-tools"><nav class="reading-nav" aria-label="पाठ के विकल्प"><a href="index.html">सभी उपलब्ध पाठ</a>
<a href="#unit-{ids[0]}">अनुवाद शुरू करें</a><a href="{quote(original_slug)}#unit-{ids[0]}">मूल पाली</a>
<a href="{hindi_download}" download>हिंदी MD</a><a href="{pali_download}" download>मूल MD</a></nav>
<form id="jump-form"><label for="jump-unit-input">मूल अनुच्छेद ({unit_range})</label>
<input id="jump-unit-input" type="text" pattern="[0-9०-९]+" required inputmode="numeric" aria-describedby="jump-status" placeholder="{number(ids[0])}">
<button type="submit">खोलें</button><span id="jump-status" role="status" aria-live="polite"></span></form></div>'''
        subtitle = f'{status} · मूल अनुच्छेद {unit_range} · विशेषज्ञ समीक्षा शेष'
        metadata, reading = text.split('\n## ', 1)
        reading = '## ' + reading
        metadata = metadata.split('\n', 1)[1]
        headings = [(len(marks), f'section-{i}', heading) for i, (marks, heading) in enumerate(re.findall(r'^(#{2,3}) (.+)$', reading, re.M), 1)]
        before = (quote(name(paths[index - 1])[:-3] + '.html'), titles[index - 1]) if index else None
        after = (quote(name(paths[index + 1])[:-3] + '.html'), titles[index + 1]) if index + 1 < len(paths) else None
        chapter_nav = theme.chapter_nav(previous=before, following=after, index=('index.html', 'सभी उपलब्ध पाठ'))
        source_details = '<details class="source-details"><summary>स्रोत और प्रारूप की जानकारी</summary>' + render(metadata) + '</details>'
        (output / slug).write_text(page(title, controls + theme.contents(headings) + '<article class="reading">' + render(reading) + '</article>' + chapter_nav + source_details, subtitle))
        notes = '\n'.join(re.findall(r'^\[\^[^\]]+\]:.*$', source_text, re.M))
        original = '<div class="reading-tools"><nav class="reading-nav" aria-label="पाठ के विकल्प"><a href="index.html">सभी उपलब्ध पाठ</a><a href="' + quote(slug) + '">हिंदी अनुवाद</a></nav></div>'
        original += '<article class="reading" lang="pi-Latn">' + render(root + '\n\n' + notes, original=True) + '</article>'
        (output / original_slug).write_text(page('मूल पाली — ' + title, original, 'पूर्ण मूल पाठ · ' + status, 'pali'))
        entries.append({'title': title, 'file': filename, 'page': slug, 'translated_units': len(ids),
                        'first_unit': ids[0], 'last_unit': ids[-1], 'complete': complete,
                        'source_units': len(source_ids), 'hindi_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                        'source_sha256': digest})
    assert entries, 'No translated files'
    rows = ''.join(theme.row(quote(e['page']), number(i), html.escape(e['title'].replace(PREFIX, '')),
                             f'मूल अनुच्छेद {number(e["first_unit"])}–{number(e["last_unit"])}',
                             theme.badge('done', 'पूरा पाठ उपलब्ध') if e['complete'] else theme.badge('progress', 'अनुवाद जारी'))
                   for i, e in enumerate(entries, 1))
    complete_count = sum(e['complete'] for e in entries)
    overview = f'''<div class="introduction"><p>मूल पाली से संदर्भ सहित हिंदी भावानुवाद। प्रश्न, प्रत्युत्तर और तर्क का आशय—क्रमबद्ध संवाद, अलग भावार्थ और आवश्यक दार्शनिक टिप्पणी के साथ।</p>
<p class="publication-status">{number(complete_count)}/३१ स्रोत फ़ाइलें हिंदी में उपलब्ध · मूल अनुच्छेद {number(entries[0]['first_unit'])}–{number(entries[-1]['last_unit'])}</p>
<p class="muted">सभी ३१ स्रोत फ़ाइलों का मूल-पाठ हिंदी में उपलब्ध है। यह पाठ-उपलब्धता की गिनती है; स्वतंत्र भाषिक तथा दार्शनिक समीक्षा और विशेषज्ञ स्वीकृति शेष हैं।</p>
<div class="start-reading"><a class="primary-link" href="{quote(entries[0]['page'])}#unit-{entries[0]['first_unit']}">पढ़ना शुरू करें</a><a id="resume-reading" hidden href="index.html">पिछला पठन खोलें</a></div></div>'''
    library = f'''<section class="library" aria-label="उपलब्ध पाठ"><label for="chapter-search">पाठ खोजें</label>
<input id="chapter-search" type="search" placeholder="व्यक्ति, Puggala…" autocomplete="off">
<p id="search-count" class="muted" aria-live="polite" data-noun="पाठ">{number(len(entries))} उपलब्ध पाठ · ग्रंथ के क्रम में</p><ol class="chapter-list">{rows}</ol>
<p id="search-empty" hidden>कोई पाठ नहीं मिला।</p></section>'''
    (output / 'index.html').write_text(page('कथावत्थु — हिंदी भावानुवाद', overview + library, 'अभिधम्मपिटक · अध्ययन के लिए निजी रीडर', 'index'))
    (output / 'catalog.json').write_text(json.dumps(entries, ensure_ascii=False, indent=2) + '\n')
    for p in output.glob('*.html'):
        for href in re.findall(r'(?:href|src)="([^"]+)"', p.read_text()):
            parts = urlsplit(href)
            if not parts.scheme and not parts.netloc and parts.path and not href.startswith('__SITE_ROOT__/'):
                assert (p.parent / unquote(parts.path)).is_file(), (p, href)
    return entries


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT / 'dist')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as directory:
            fresh = Path(directory)
            entries = generate(fresh)
            expected = {p.relative_to(fresh): p.read_bytes() for p in fresh.rglob('*') if p.is_file()}
            actual = {p.relative_to(args.output): p.read_bytes() for p in args.output.rglob('*') if p.is_file()}
            assert expected == actual, 'Generated reader is stale; rebuild and commit dist/'
    else:
        entries = generate(args.output)
    print(f'Reader valid: {len(entries)} Hindi files, {sum(e["translated_units"] for e in entries)} translated paragraphs')
