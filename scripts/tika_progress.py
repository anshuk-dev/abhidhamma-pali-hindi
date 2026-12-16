#!/usr/bin/env python3
"""Register an actually translated Hindi batch and save its recovery boundary."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'tika'


def register(key, file, start, end, title, following):
    path = DATA / 'catalog.json'
    config = json.loads(path.read_text())
    assert config['all_originals_saved'], 'All originals must precede Hindi translation'
    book = next(b for b in config['books'] if b['key'] == key)
    src = DATA / 'hindi' / key / file
    assert src.resolve().parent == (DATA / 'hindi' / key).resolve() and src.suffix == '.md'
    # The list supplies the serial; do not repeat the filename's serial in its label.
    serial = src.stem.split('-', 1)[0]
    if serial.isdigit():
        title = re.sub(r'^\s*' + str(int(serial)) + r'\.\s+', '', title)
    assert re.search(r'[\u0900-\u097F]', title), 'Reader title must be Hindi, not a Roman filename slug'
    assert start == book['translated_to'] < end <= book['source_total']
    text = src.read_text().translate(str.maketrans('०१२३४५६७८९', '0123456789'))
    src.write_text(text)
    assert book['source_sha256'] in text
    for heading in ['## सहज एवं अर्थनिष्ठ हिंदी अनुवाद', '## संक्षिप्त भावार्थ']:
        assert heading in text and text.split(heading, 1)[1].strip()
    entry = {'file': src.relative_to(DATA).as_posix(), 'title': title,
             'source_from': start, 'source_to': end, 'status': 'translated'}
    assert all(ch['file'] != entry['file'] for b in config['books'] for ch in b['hindi'])
    book['hindi'].append(entry)
    book['translated_to'] = end
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n')

    lines = ['# अभिधम्म की टीकाएँ — मूल पाठ और हिंदी', '',
             'Tipitaka.app के अभिधम्म-टीका विभाग के सभी नौ स्रोत-संग्रह सुरक्षित हैं। मूलटीका, अनुटीका और सहायक ग्रंथों के वास्तविक नाम तथा रचना-स्तर अलग हैं। विनय और सुत्त की टीकाएँ इस अभिधम्म कार्य में नहीं हैं।', '',
             '| क्रम | स्रोत-संग्रह | मूल पाली Markdown | स्रोत-स्थान | हिंदी पाठ |',
             '| --- | --- | --- | --- | --- |']
    for b in config['books']:
        lines.append(f"| {b['order']} | {b['title']} | [सहेजा गया]({b['original']}) | {b['source_total']} | {len(b['hindi'])} |")
    total = sum(b['source_total'] for b in config['books'])
    lines += ['', f'मूल संग्रह: 9/9; कुल {total} स्रोत-स्थान। शीर्षक और गाथा-पंक्तियाँ भी गणना में हैं; यह शब्द-संख्या अथवा हिंदी की पूर्णता नहीं है।', '',
              'मूल रोमन पाली में अलग सुरक्षित है। कैनॉनिकल हिंदी `hindi/<पुस्तक-कुंजी>/` में है; पूरा अनुवाद, अलग भावार्थ और आवश्यक टिप्पणी साथ हैं।', '', '## हिंदी अनुवाद', '']
    for b in config['books']:
        if not b['hindi']:
            continue
        state = 'पूरा उपलब्ध पाठ अनूदित' if b['translated_to'] == b['source_total'] else f"अगला स्रोत p{b['translated_to']}; शेष अनुवाद जारी"
        lines += [f"### {b['title']}", '', state + '।', '']
        lines += [f"{i}. [{ch['title']}]({ch['file']}) — p{ch['source_from']}–p{ch['source_to'] - 1}।" for i, ch in enumerate(b['hindi'], 1)]
        lines += ['']
    (DATA / 'README.md').write_text('\n'.join(lines))

    checkpoint = ROOT / 'TIKA_LAST_SESSION.md'
    lines = checkpoint.read_text().splitlines()
    count = sum(len(b['hindi']) for b in config['books'])
    for i, line in enumerate(lines):
        if line.startswith('- कैनॉनिकल हिंदी'):
            lines[i] = f"- कैनॉनिकल हिंदी {count} अंश COMPLETE; वर्तमान {book['title']} `[0,{end})`। नवीन `{entry['file']}` स्रोत[{start},{end}) पूरा हिंदी/अलग भावार्थ/आवश्यक टिप्पणी। मूल से एक वास्तविक अर्थ-जाँच हुई; स्वतंत्र विशेषज्ञ-प्रमाण नहीं।"
        elif line.startswith('- ठीक अगला:'):
            lines[i] = f'- ठीक अगला: {following} पूरे सही अंश दोबारा न करें।'
        elif line.startswith('- Catalog half-open coverage'):
            lines[i] = f"- Catalog half-open coverage: {key} `[0,{end})`; सभी9मूल संग्रह पहले से पूरे। हिंदी{count}अंश; पूरी नौ-संग्रह हिंदी का लक्ष्य अभी सक्रिय। स्रोत-स्थान प्रतिशत श्रम/शब्द-प्रतिशत नहीं है।"
    updated = '\n'.join(lines) + '\n'
    checkpoint.write_text(updated)
    (ROOT / 'LAST_SESSION.md').write_text(updated)
    print(f'Saved {key} [{start},{end}); {count} Hindi files; next p{end}.')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('key')
    p.add_argument('file')
    p.add_argument('start', type=int)
    p.add_argument('end', type=int)
    p.add_argument('title')
    p.add_argument('following')
    a = p.parse_args()
    register(a.key, a.file, a.start, a.end, a.title, a.following)
