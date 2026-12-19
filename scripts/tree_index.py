"""Deep contents-tree index for the shelf (Tipitaka.app-style hierarchy).

Extracts the real hierarchy from the generated reader pages: collection ->
book -> chapter page -> in-page headings (h2/h3/h4 carrying an id anchor,
from the Hindi translation pane). Writes one compact JSON per book under
<out>/tree/ so reader.js can lazy-load a book only when it is expanded.
Every href/anchor is verified against the generated output; a bad link
fails the build instead of reaching the shelf.
"""
import html
import json
import re
from pathlib import Path

from number_style import english_numbers

MULA_NAMES = {
    '01-dhammasangani': 'धम्मसङ्गणीपाळि',
    '02-vibhanga': 'विभङ्गपाळि',
    '03-dhatukatha': 'धातुकथापाळि',
    '04-puggalapannatti': 'पुग्गलपञ्ञत्तिपाळि',
    '05-kathavatthu': 'कथावत्थुपाळि',
    '06-yamaka': 'यमकपाळि',
    '07-patthana': 'पट्ठानपाळि',
}
SKIP_HEADINGS = {'हिंदी अनुवाद', 'मूल पाली', 'आपका पठन', 'बुकमार्क', 'हाल में पढ़ा'}


def clean(fragment):
    text = html.unescape(re.sub(r'<[^>]+>', '', fragment))
    return english_numbers(re.sub(r'\s+', ' ', text).strip())


def page_title(content, fallback):
    match = re.search(r'<h1[^>]*>(.*?)</h1>', content, re.S)
    return clean(match.group(1)) if match else fallback


def heading_tree(content, page_href):
    """Nested nodes from anchored h2/h3/h4 in the translation pane."""
    start = content.find('parallel-translation')
    if start < 0:
        start = content.find('<main')
    segment = content[start:] if start >= 0 else content
    roots, stack = [], []
    for level, attrs, text in re.findall(r'<(h[234])([^>]*)>(.*?)</\1>', segment, re.S):
        anchor = re.search(r'id="([^"]+)"', attrs)
        if not anchor:
            continue
        name = clean(text)
        if not name or name in SKIP_HEADINGS or name.startswith('Footnotes'):
            continue
        node = {'n': name, 'h': f'{page_href}#{anchor.group(1)}'}
        depth = int(level[1])
        while stack and stack[-1][0] >= depth:
            stack.pop()
        if stack:
            stack[-1][1].setdefault('c', []).append(node)
        else:
            roots.append(node)
        stack.append((depth, node))
    return roots


def chapter_node(out, rel_href, title=None):
    page = out / rel_href
    content = page.read_text(encoding='utf-8')
    node = {'n': title or page_title(content, page.stem), 'h': rel_href}
    children = heading_tree(content, rel_href)
    if children:
        node['c'] = children
    return node


def verify(out, node):
    href = node['h']
    path, _, anchor = href.partition('#')
    target = out / path
    assert target.is_file(), ('tree href missing', href)
    if anchor:
        assert f'id="{anchor}"' in target.read_text(encoding='utf-8'), ('tree anchor missing', href)
    for child in node.get('c', []):
        verify(out, child)


def count(node):
    return 1 + sum(count(child) for child in node.get('c', []))


def depth(node):
    return 1 + max((depth(child) for child in node.get('c', [])), default=0)


def mula_books(out):
    books = []
    for slug, name in MULA_NAMES.items():
        catalog = json.loads((out / 'books' / slug / 'catalog.json').read_text(encoding='utf-8'))
        chapters = []
        for entry in catalog:
            page = entry.get('page') or (Path(entry['file']).stem + '.html')
            chapters.append(chapter_node(out, f'books/{slug}/{page}'))
        books.append((f'mula-{slug}', {'n': name, 'h': f'books/{slug}/index.html', 'c': chapters}))
    return books


def atthakatha_books(out):
    catalog = json.loads((out / 'atthakatha' / 'catalog.json').read_text(encoding='utf-8'))
    books = []
    for entry in catalog:
        folder = out / 'atthakatha' / entry['slug']
        chapters = [chapter_node(out, f"atthakatha/{entry['slug']}/{page.name}")
                    for page in sorted(folder.glob('*.html'))
                    if page.name != 'index.html' and not page.name.startswith('pali-')]
        books.append((f"atthakatha-{entry['slug']}",
                      {'n': entry['title'], 'h': f"atthakatha/{entry['reader']}", 'c': chapters}))
    return books


def tika_books(out):
    catalog = json.loads((out / 'tika' / 'catalog.json').read_text(encoding='utf-8'))
    books = []
    for entry in catalog:
        folder = Path(entry['reader']).parent.as_posix()
        chapters = [chapter_node(out, f"tika/{folder}/{chapter['reader']}", chapter.get('title'))
                    for chapter in entry.get('chapters', [])]
        books.append((f"tika-{entry['key']}",
                      {'n': entry['title'], 'h': f"tika/{entry['reader']}", 'c': chapters}))
    return books


def generate_tree(out):
    """Write dist/tree/<book>.json for every book; return summary rows."""
    out = Path(out)
    tree_dir = out / 'tree'
    tree_dir.mkdir(parents=True, exist_ok=True)
    summary = []
    for collection, books in (('mula', mula_books(out)),
                              ('atthakatha', atthakatha_books(out)),
                              ('tika', tika_books(out))):
        for key, book in books:
            verify(out, book)
            payload = json.dumps(book, ensure_ascii=False, separators=(',', ':')) + '\n'
            (tree_dir / f'{key}.json').write_text(payload, encoding='utf-8')
            summary.append((collection, key, count(book), depth(book), len(payload.encode())))
    return summary
