"""Check reader freshness, complete numeric tables, footnotes and internal links."""
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi-HTML'


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids=[];self.links=[];self.rows=[];self.row=None;self.cell=None;self.cells=[]
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.append(a['id'])
        if tag in ('a','link','script') and (a.get('href') or a.get('src')):
            self.links.append(a.get('href') or a['src'])
        if tag=='tr':self.row=[]
        if tag in ('th','td') and self.row is not None:self.cell=[]

    def handle_data(self, data):
        if self.cell is not None:self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ('td','th') and self.cell is not None:
            self.row.append(''.join(self.cell).strip());self.cell=None
        if tag=='tr' and self.row is not None:self.rows.append(self.row);self.row=None


def main():
    catalog=json.loads((OUT/'catalog.json').read_text())
    assert len(catalog)==76 and [c['order'] for c in catalog]==list(range(76))
    docs={};table_rows=0;footnotes=0
    paths=[OUT/'index.html']
    for c in catalog:
        raw=(ROOT/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi'/c['file']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==c['hindi_sha256'],c['file']
        assert (OUT/'documents/hindi'/c['file']).read_bytes()==raw,c['file']
        source=(ROOT/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi'/c['file']).read_bytes()
        assert hashlib.sha256(source).hexdigest()==c['source_sha256'],c['file']
        assert (OUT/'documents/pali'/c['file']).read_bytes()==source,c['file']
        mula=source.decode().split('## Mūla (root text)',1)[1].split('\n## ',1)[0]
        assert len(re.findall(r'^\*\*\d+\.\*\*',mula,re.M))==c['units'],(c['file'],'source/reader ordinal count')
        p=OUT/c['page'];doc=Document(p.read_text());docs[p]=doc
        assert len(doc.ids)==len(set(doc.ids)),(p,'duplicate anchors')
        assert {'translation','explanation','terms'}<=set(doc.ids),(p,'missing section')
        assert sum(i.startswith('unit-') for i in doc.ids)==c['units'],p
        expected=[(a.strip(),int(n)) for a,n in re.findall(r'^\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*$',raw.decode(),re.M)]
        actual=[(r[0],int(r[1])) for r in doc.rows if len(r)==2 and r[1].isdigit()]
        assert actual==expected,(p,'lost or reordered numeric table rows')
        table_rows+=len(actual)
        hindi_text=raw.decode()
        if '## पाळि मूल' in hindi_text:
            a=hindi_text.index('## पाळि मूल');b=hindi_text.index('## अर्थानुसार हिंदी अनुवाद',a)
            hindi_text=hindi_text[:a]+hindi_text[b:]
        no_defs=re.sub(r'(?m)^\[\^[^\]]+\]:.*$','',hindi_text)
        count=len(re.findall(r'\[\^[^\]]+\]',no_defs))
        assert sum(bool(re.fullmatch(r'#fn\d+',h)) for h in doc.links)==count,(p,'footnote links')
        footnotes+=count
        paths.extend([p,OUT/'original'/c['page']])
    for p in paths:
        if p not in docs:docs[p]=Document(p.read_text())
        doc=docs[p]
        for href in doc.links:
            u=urlsplit(href)
            if u.scheme or u.netloc or href.startswith('__SITE_ROOT__/'):continue  # resolved by build_library.py
            target=(p.parent/unquote(u.path)).resolve() if u.path else p.resolve()
            assert target.is_relative_to(OUT.resolve()),(p,href,'link escapes the offline reader')
            assert target.is_file(),(p,href,'missing file')
            if u.fragment and target.suffix=='.html':
                if target not in docs:docs[target]=Document(target.read_text())
                other=docs[target]
                assert unquote(u.fragment) in other.ids,(p,href,'missing anchor')
    print(f'PASS:76 current Hindi files+76 Pali originals;{table_rows} numeric rows;{footnotes} footnote links;all section/unit/internal links and original Markdown hashes.')


if __name__=='__main__':main()
