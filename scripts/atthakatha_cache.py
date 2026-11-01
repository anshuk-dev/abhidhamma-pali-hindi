#!/usr/bin/env python3
"""Small, resumable Tipitaka.app source packets. No translation API or model calls.

book KEY       Cache one commentary book, reusing successfully saved chunks.
packet KEY A B Print a half-open [A,B) packet from that immutable local snapshot.
lookup WORD    Cache DPD morphology + VRI Hindi meanings, print only useful fields.
refs KEY A B   Cache the site's commentary links; verify their target text separately.
"""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'work/atthakatha/cache'
BASE = 'https://tipitaka.app/api/'


def cached(op, params):
    identity = op + '?' + urlencode(sorted(params.items()))
    name = hashlib.sha256(identity.encode()).hexdigest()[:24] + '.json'
    path = CACHE / 'requests' / name
    if path.exists():
        return json.loads(path.read_text())['data']
    result = subprocess.run(
        ['/usr/bin/curl', '--fail', '--silent', '--show-error', '--location',
         '--max-time', '30', '--max-filesize', '10485760', BASE + op + '?' + urlencode(params)],
        capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace').strip()[:240])
    data = json.loads(result.stdout)
    if isinstance(data, dict) and data.get('error'):
        raise RuntimeError(str(data['error'])[:240])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'url': BASE + identity, 'data': data}, ensure_ascii=False))
    return data


def book_path(key):
    if not re.fullmatch(r'[a-z0-9-]+', key):
        raise ValueError('Invalid book key')
    exported = ROOT / 'atthakatha' / 'sources' / (key + '.json')
    if exported.exists():
        return exported
    return CACHE / 'books' / (key + '.json')


def cache_book(key):
    path = book_path(key)
    if path.exists():
        doc = json.loads(path.read_text())
        print(f"Cached: {key}; {len(doc['paras'])} source blocks; {doc['sha256']}")
        return
    node = cached('node', {'key': key})
    if node['kind'] != 'book' or node['coll'] != 'atta':
        raise ValueError('Choose an actual Aṭṭhakathā book key')
    total = node['paraCount']
    paras, position = [], 0
    while position < total:
        chunk = cached('text', {'key': key, 'from': position, 'count': min(1000, total-position)})
        if chunk['from'] != position or chunk['to'] <= position:
            raise ValueError('Source chunk does not advance')
        if chunk['book']['paraCount'] != total:
            raise ValueError('Upstream book changed during retrieval; keep chunks and reconcile')
        paras.extend(chunk['paras'])
        position = chunk['to']
    if [p['i'] for p in paras] != list(range(total)):
        raise ValueError('Source indices have a gap or duplicate')
    payload = json.dumps(paras, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    digest = hashlib.sha256(payload.encode()).hexdigest()
    doc = {'url': 'https://tipitaka.app/romn/' + key, 'node': node,
           'children': cached('children', {'key': key}), 'sha256': digest, 'paras': paras}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False))
    print(f"Saved: {key}; {len(paras)} source blocks; {digest}")


def plain(text):
    return html.unescape(re.sub('<[^>]*>', '', text))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    b = sub.add_parser('book'); b.add_argument('key')
    p = sub.add_parser('packet'); p.add_argument('key'); p.add_argument('start', type=int); p.add_argument('end', type=int)
    l = sub.add_parser('lookup'); l.add_argument('word')
    r = sub.add_parser('refs'); r.add_argument('key'); r.add_argument('start', type=int); r.add_argument('end', type=int)
    args = parser.parse_args()
    if args.command == 'book':
        cache_book(args.key)
    elif args.command == 'packet':
        doc = json.loads(book_path(args.key).read_text())
        if not 0 <= args.start < args.end <= len(doc['paras']):
            parser.error('Packet bounds outside the saved source')
        packet = doc['paras'][args.start:args.end]
        print(f"Source: {doc['url']}#p{args.start}; saved SHA256 {doc['sha256']}")
        for item in packet:
            # Page markers remain unmodified in the source cache; omit in working view.
            print(f"\n[p{item['i']}; {item['r']}]\n" + re.sub(r'\|[^|]+\|', '', item['t']))
    elif args.command == 'lookup':
        doc = cached('lookup', {'w': args.word, 'dicts': 'dpd,hi-vri', 'limit': 5})
        result = {'word': doc['word'], 'hindi': [{'word': e['word'], 'meaning': plain(e['meaning']), 'distance': e.get('dist')}
                  for e in doc.get('entries', []) if e['dict'] == 'hi-vri'],
                  'grammar': doc.get('grammar', []),
                  'dpd': [{k: h[k] for k in ['lemma', 'pos', 'meaning', 'construction'] if k in h}
                          for h in doc.get('dpd', [])]}
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        data = cached('glosses', {'key': args.key, 'from': args.start, 'to': args.end})
        print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
