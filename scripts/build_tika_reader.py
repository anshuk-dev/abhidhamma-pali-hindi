"""Publish the separately archived Abhidhamma Tika sources and Hindi batches."""
from pathlib import Path
import hashlib
import html
import json
import re
import shutil
from urllib.parse import quote

import site_theme as theme
from pali_script import devanagari, source_markup
from build_atthakatha_reader import render, search

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'tika'
NOTE = 'टीका का अर्थनिष्ठ हिंदी अनुवाद · भावार्थ और टिप्पणी अलग'
TITLES = [
    'धम्मसंगणी-मूलटीका', 'विभंग-मूलटीका एवं अनुटीका', 'पञ्चप्रकरण-मूलटीका',
    'धम्मसंगणी-अनुटीका', 'पञ्चप्रकरण-अनुटीका',
    'अभिधम्मावतारो–नामरूपपरिच्छेदो', 'अभिधम्मत्थसंगहो',
    'अभिधम्मावतार-पुराणटीका', 'अभिधम्ममातिकापाळि',
]


def shell(out, folder, book, title, body, kind='reading'):
    crumb = theme.library_crumb('../../index.html' if folder.parent.name == 'tika' else '../index.html')
    if folder.parent.name == 'tika':
        crumb += '<a href="../index.html">टीका</a><span class="crumb-sep" aria-hidden="true">/</span>'
    return theme.page(book='tika-' + book, book_title=title, title=title,
                      kind=kind, body=body, note=NOTE).replace(theme.LIBRARY_SLOT, crumb, 1)


def source_part(source, start, end, title, deva=False):
    lines = ['# मूल पाली — ' + title, '', 'संबंधित टीका-अंश; ' + ('देवनागरी' if deva else 'रोमन') + ' पाली।', '']
    for p in source['paras'][start:end]:
        text = re.sub(r'\|[^|]+\|', '', p['t'])
        if deva:
            text = devanagari(text)
        if p['r'] in ('title', 'chapter', 'subhead', 'subsubhead', 'book', 'nikaya'):
            text = '## ' + text
        elif p['r'].startswith('gatha'):
            text = '> ' + text
        lines.extend([f'<span class="unit-anchor" id="p{p["i"]}"></span>', text, ''])
    return '\n'.join(lines)


def build_tika(out):
    config = json.loads((DATA / 'catalog.json').read_text())
    assert config['all_originals_saved'] and len(config['books']) == len(TITLES)
    target = out / 'tika'
    theme.install(target)
    originals = target / 'originals'
    originals.mkdir(exist_ok=True)
    summaries, overview = [], []
    for b, title in zip(config['books'], TITLES):
        key = b['key']
        assert re.fullmatch(r'[a-z0-9-]+', key)
        source = json.loads((DATA / b['snapshot']).read_text())
        encoded = json.dumps(source['paras'], ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
        assert hashlib.sha256(encoded).hexdigest() == source['sha256'] == b['source_sha256']
        assert [p['i'] for p in source['paras']] == list(range(b['source_total']))
        original = DATA / b['original']
        assert original.resolve().parent == (DATA / 'pali').resolve()
        original_text = original.read_text()
        assert re.findall(r'<a id="p([0-9]+)"></a>', original_text) == [str(i) for i in range(b['source_total'])]
        assert b['source_sha256'] in original_text
        shutil.copyfile(original, originals / original.name)
        folder = target / key
        theme.install(folder)
        docs = folder / 'documents'
        docs.mkdir(exist_ok=True)
        mapping = {
            '../../' + other['original']: '../originals/' + Path(other['original']).name
            for other in config['books']
        }
        rows, chapters, cursor = [], [], 0
        for index, ch in enumerate(b['hindi']):
            start, end = ch['source_from'], ch['source_to']
            assert start == cursor and start < end <= b['source_total']
            cursor = end
            src = DATA / ch['file']
            assert src.resolve().parent == (DATA / 'hindi' / key).resolve() and src.suffix == '.md'
            text = src.read_text()
            assert b['source_sha256'] in text
            assert '## सहज एवं अर्थनिष्ठ हिंदी अनुवाद' in text and '## संक्षिप्त भावार्थ' in text
            shutil.copyfile(src, docs / src.name)
            page = src.stem + '.html'
            pali_page = 'pali-' + page
            pali_name = 'pali-' + src.name
            content = re.sub(r'^# [^\n]+\n', '', text, count=1).lstrip()
            paragraphs = content.split('\n\n')
            provenance = next(p for p in paragraphs if p.startswith('स्रोत: ') and 'SHA-256' in p)
            paragraphs.remove(provenance)
            rendered, headings = render('\n\n'.join(paragraphs), mapping)
            original_part = source_part(source, start, end, ch['title'])
            pali_rendered = render(source_markup(re.sub(r'^# [^\n]+\n', '', original_part, count=1)))[0]
            deva_part = source_part(source, start, end, ch['title'], deva=True)
            deva_rendered = render(source_markup(re.sub(r'^# [^\n]+\n', '', deva_part, count=1)))[0]
            # Both panes share a document; source heading IDs must not collide
            # with Hindi's table-of-contents targets.
            pali_rendered = re.sub(r'id="(section-|p)(\d+)"', r'id="roman-\1\2"', pali_rendered)
            deva_rendered = re.sub(r'id="(section-|p)(\d+)"', r'id="deva-\1\2"', deva_rendered)
            links = ('<nav class="reading-nav" aria-label="पाठ और स्रोत"><a href="index.html">पाठ-सूची</a>'
                     f'<a href="{pali_page}">संबंधित मूल पाली</a>'
                     f'<a href="documents/{src.name}" download>हिंदी Markdown</a></nav>')
            previous = (Path(b['hindi'][index - 1]['file']).stem + '.html', b['hindi'][index - 1]['title']) if index else None
            following = (Path(b['hindi'][index + 1]['file']).stem + '.html', b['hindi'][index + 1]['title']) if index + 1 < len(b['hindi']) else None
            deva_url = f'https://tipitaka.app/deva/{key}#p{start}'
            parallel = ('<section class="parallel-reader" aria-label="पाली और हिंदी समानांतर पाठ">'
                        '<div class="parallel-pane parallel-source"><div class="parallel-pane-head"><h2>मूल पाली</h2>'
                        '<div class="pali-switch" role="tablist" aria-label="पाली लिपि चुनें" '
                        f'data-devanagari-url="{html.escape(deva_url, quote=True)}">'
                        '<button id="pali-tab-roman" type="button" role="tab" aria-controls="pali-roman" aria-selected="false" tabindex="-1" data-pali-view="roman">Roman</button>'
                        '<button id="pali-tab-deva" type="button" role="tab" aria-controls="pali-deva" aria-selected="true" data-pali-view="devanagari" class="is-selected">देवनागरी</button>'
                        '</div></div>'
                        f'<div id="pali-roman" role="tabpanel" aria-labelledby="pali-tab-roman" lang="pi-Latn" class="reading pali-view pali-roman" hidden>{pali_rendered}</div>'
                        f'<div id="pali-deva" role="tabpanel" aria-labelledby="pali-tab-deva" lang="pi-Deva" class="reading pali-view pali-devanagari">{deva_rendered}'
                        '</div></div><div class="parallel-pane parallel-translation">'
                        '<div class="parallel-pane-head"><h2>हिंदी अनुवाद</h2></div>'
                        f'<article class="reading">{rendered}</article></div></section>')
            width_tools = ('<div class="reader-layout-tools" aria-label="पढ़ने की जगह">'
                           '<span>चौड़ाई</span><div role="group" aria-label="पाठ की चौड़ाई">'
                           '<button type="button" data-reader-width="small">Small</button>'
                           '<button type="button" data-reader-width="medium">Medium</button>'
                           '<button type="button" data-reader-width="full">Full</button></div>'
                           '<button type="button" id="reader-fullscreen">पूर्ण स्क्रीन</button></div>')
            body = links + theme.contents(headings) + width_tools + parallel
            body += '<details class="source-details"><summary>स्रोत और अनुवाद की सीमा</summary>' + render(provenance, mapping)[0] + '</details>'
            body += theme.chapter_nav(previous, following, ('index.html', title + ' की पाठ-सूची'))
            (folder / page).write_text(shell(out, folder, key, ch['title'], body))
            (docs / pali_name).write_text(original_part)
            pali_body = ('<nav class="reading-nav" aria-label="मूल और अनुवाद"><a href="index.html">पाठ-सूची</a>'
                         f'<a href="{page}">हिंदी अनुवाद</a><a href="documents/{pali_name}" download>पाली Markdown</a>'
                         f'<a href="https://tipitaka.app/deva/{key}#p{start}">Tipitaka.app पर स्रोत</a></nav>')
            pali_body += '<article class="reading pali">' + render(source_markup(re.sub(r'^# [^\n]+\n', '', original_part, count=1)))[0] + '</article>'
            (folder / pali_page).write_text(shell(out, folder, key, 'मूल पाली — ' + ch['title'], pali_body, 'pali'))
            # A batch can cross a chapter boundary; group it by its starting
            # source chapter while retaining its full original coverage.
            section = next((p['t'] for p in reversed(source['paras'][:start + 1])
                            if p['r'] in ('chapter', 'book')), title)
            section = devanagari(re.sub(r'\|[^|]+\|', '', section))
            row = theme.row(page, theme.devanagari(index + 1), html.escape(ch['title']))
            rows.append(row.replace('<li class="chapter-row"',
                                   '<li class="chapter-row" data-section="' + html.escape(section, quote=True) + '"', 1))
            chapters.append({**ch, 'reader': page, 'pali_reader': pali_page})
        assert cursor == b['translated_to']
        complete = cursor == b['source_total']
        state = 'पूरा उपलब्ध पाठ अनूदित' if complete else ('हिंदी अनुवाद जारी' if chapters else 'हिंदी अनुवाद शेष')
        body = (f'<div class="introduction"><p>{html.escape(b["title"])}</p><p class="publication-status">{state}</p>'
                f'<p>पूरा मूल सुरक्षित है। {theme.devanagari(len(chapters))} हिंदी पाठ उपलब्ध; '
                f'{theme.devanagari(cursor)} / {theme.devanagari(b["source_total"])} स्रोत-स्थान अनूदित।</p></div>')
        if b.get('parts'):
            part_rows = []
            part_cursor = 0
            for part in b['parts']:
                start, end = part['source_from'], part['source_to']
                assert start == part_cursor < end <= b['source_total']
                done = max(0, min(cursor, end) - start)
                status = 'पूरा' if done == end - start else 'जारी' if done else 'शेष'
                part_rows.append(f'<li>{html.escape(part["title"])}: {status} — '
                                 f'{done} / {end - start} स्रोत-स्थान।</li>')
                part_cursor = end
            assert part_cursor == b['source_total']
            body += '<section aria-label="संग्रह के अलग ग्रंथ"><h2>इस संग्रह के ग्रंथ</h2><ul>' + ''.join(part_rows) + '</ul></section>'
        if chapters:
            body += f'<div class="start-reading"><a class="primary-link" href="{chapters[0]["reader"]}">हिंदी पढ़ें</a></div>' + search(rows)
        body += (f'<nav class="reading-nav" aria-label="मूल स्रोत"><a href="../originals/{quote(original.name)}" download>पूरा मूल पाली Markdown</a>'
                 f'<a href="https://tipitaka.app/deva/{key}">Tipitaka.app पर देवनागरी पाठ</a><a href="../index.html">सभी टीका-संग्रह</a></nav>'
                 '<p class="help">स्रोत-स्थानों में शीर्षक और गाथा-पंक्तियाँ भी हैं; यह शब्द-संख्या अथवा श्रम का प्रतिशत नहीं है।</p>')
        (folder / 'index.html').write_text(shell(out, folder, key, title, body, 'index'))
        summaries.append({'key': key, 'title': title, 'original_title': b['title'], 'source_total': b['source_total'],
                          'source_sha256': b['source_sha256'], 'translated_to': cursor, 'hindi_files': len(chapters),
                          'complete': complete, 'reader': key + '/index.html', 'original': 'originals/' + original.name,
                          'chapters': chapters})
        overview.append(theme.row(key + '/index.html', theme.devanagari(b['order']), html.escape(title), state,
                                  theme.badge('done' if complete else 'progress' if chapters else 'pending', 'पूरा' if complete else 'जारी' if chapters else 'शेष')))
    count = sum(s['hindi_files'] for s in summaries)
    body = ('<div class="introduction"><p>अभिधम्म की मूलटीका, अनुटीका और संबंधित सहायक ग्रंथ। मूल पाली तथा हिंदी अलग पढ़ें।</p>'
            f'<p class="publication-status">नौ मूल संग्रह सुरक्षित हैं। अभी {theme.devanagari(count)} हिंदी पाठ उपलब्ध हैं; अनुवाद क्रमशः जारी है।</p></div>'
            + search(overview, 'ग्रंथ') + '<nav class="reading-nav" aria-label="ग्रंथालय के विभाग"><a href="../index.html">मूल ग्रंथ</a><a href="../atthakatha/index.html">अट्ठकथा</a></nav>')
    (target / 'index.html').write_text(shell(out, target, 'index', 'अभिधम्म की टीकाएँ', body, 'index'))
    (target / 'catalog.json').write_text(json.dumps(summaries, ensure_ascii=False, indent=2) + '\n')
    print('Tika valid:', len(summaries), 'original collections;', count, 'Hindi files.')
    return summaries
