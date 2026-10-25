"""Render the authoritative Hindi Markdown, with Pali originals kept separate."""
from __future__ import annotations
import argparse, hashlib, html, json, re, shutil, unicodedata
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin

ROOT = Path(__file__).resolve().parents[1]
HINDI = ROOT/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi'
SOURCES = ROOT/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi'
OUTPUT = ROOT/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi-HTML'
ASSETS = ROOT/'reader'
UNIT = re.compile(r'^\*\*(\d+)\.(?:\*\*| )', re.M)
FOUNDATION_TITLES = (
    'प्रत्ययों की सूची','प्रत्ययों का निर्देश','प्रश्न-वार','कुशल-तिक','वेदना-तिक','कर्मफल-तिक',
    'कर्म से ग्रहण किए धर्मों का तिक','संक्लिष्ट-तिक','वितर्क-तिक','प्रीति-तिक',
    'दर्शन से त्याज्य धर्मों का तिक','त्याज्य मूलों का तिक','संचयगामी तिक','शैक्ष-तिक',
    'परित्त-तिक','परित्त-आलम्बन-तिक','हीन-तिक','मिथ्यात्व-नियत-तिक','मार्ग-आलम्बन-तिक',
    'उत्पन्न-तिक','अतीत-तिक','अतीत-आलम्बन-तिक','आन्तरिक-बाहरी धर्मों का तिक',
    'आन्तरिक-बाहरी आलम्बनों का तिक','दृश्यता और प्रतिघात का तिक','मानसिक मूलों का समूह',
    'चूलान्तर-द्विक','आसव-समूह','संयोजन-समूह','ग्रन्थ-समूह','ओघ और योग के समूह',
    'नीवरण-समूह','परामास-समूह','महान्तर-द्विक','उपादान-समूह','क्लेश-समूह')

def frontmatter(text):
    front, body = text.split('---', 2)[1:]
    values = {}
    for line in front.splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            values[k] = v.strip().strip('"\'')
    return values, body.strip()

def hindi_view(body):
    retained_notes = []
    if '## पाळि मूल' in body:
        start = body.index('## पाळि मूल')
        end = body.index('## अर्थानुसार हिंदी अनुवाद', start)
        retained_notes = re.findall(r'(?m)^\[\^[^\]]+\]:.*$', body[start:end])
        body = body[:start] + body[end:]
    # Some legacy Hindi notes cite definitions stored in their Pali section.
    for note in retained_notes:
        ref = note.split(':', 1)[0]
        if ref in body and not re.search(r'(?m)^'+re.escape(ref)+r':', body):
            body += '\n\n' + note
    body = re.sub(r'^> स्रोत(?: पहचान)?:.*\n?', '', body, flags=re.M)
    return re.sub(r'^# .+\n?', '', body, count=1, flags=re.M).strip()

def title_for(body, fallback):
    for line in body.splitlines():
        if re.match(r'^#{1,6} ', line):
            title = line.lstrip('# ').split('—', 1)[0].strip()
            if any(s in title for s in ('अर्थानुसार हिंदी अनुवाद','सरल हिंदी में व्याख्या','पारिभाषिक शब्द')):
                continue
            if re.search(r'[\u0900-\u097f]', title):
                return re.sub(r'^[\d()\s.\-–]+(?:से\s+[\d.\-–]+\s*)?(?:आदि\.?\s*)?', '', title)
    return fallback

def render(text, original=False, output=None):
    # Older drafts have blank lines between table rows. Normalize only the view.
    text = re.sub(r'(?m)^(\*\*\d+\.[^|\n]*?)\s*(\|[^\n]*\|)\s*$', r'\1\n\n\2', text)
    text = re.sub(r'(?m)(^\|[^\n]*\|[ \t]*\n)(?:[ \t]*\n)+(?=\|)', r'\1', text)
    ordinal = 0
    def anchor(m):
        nonlocal ordinal
        ordinal += 1
        return f'<span class="unit-anchor" id="unit-{ordinal}" data-number="{m[1]}"></span>\n\n'+m[0]
    if not original and '## सरल हिंदी में व्याख्या' in text:
        translation, explanation = text.split('## सरल हिंदी में व्याख्या',1)
        text = UNIT.sub(anchor,translation)+'## सरल हिंदी में व्याख्या'+explanation
    else:
        text = UNIT.sub(anchor, text)
    md = MarkdownIt('commonmark', {'html':True}).enable('table').use(footnote_plugin)
    tokens = md.parse(text)
    for i, token in enumerate(tokens):
        if token.type == 'heading_open':
            for label, ident in [('अर्थानुसार हिंदी अनुवाद','translation'),('सरल हिंदी में व्याख्या','explanation'),('पारिभाषिक शब्द','terms')]:
                if label in tokens[i+1].content: token.attrSet('id', ident)
        if token.type == 'inline' and token.children:
            for child in token.children:
                if child.type == 'link_open':
                    href = child.attrGet('href') or ''
                    url = urlsplit(href)
                    if url.path and not url.scheme and not url.netloc:
                        target = ((SOURCES if original else HINDI)/unquote(url.path)).resolve()
                        assert target.is_relative_to(ROOT) and target.is_file(), target
                        name = unicodedata.normalize('NFC',target.name)
                        if target.parent.samefile(SOURCES):
                            relative = 'documents/pali/'+name
                        elif target.parent.samefile(HINDI) and name != 'README.md':
                            relative = 'documents/hindi/'+name
                        else:
                            relative = 'documents/references/'+unicodedata.normalize('NFC',target.relative_to(ROOT).as_posix())
                            if output:
                                (output/relative).parent.mkdir(parents=True,exist_ok=True)
                                shutil.copyfile(target,output/relative)
                        child.attrSet('href', ('../' if original else '')+quote(relative))
    rendered = md.renderer.render(tokens, md.options, {})
    rendered = rendered.replace('<table>', '<div class="table-scroll" tabindex="0" aria-label="तालिका"><table>').replace('</table>','</table></div>')
    return rendered, ordinal

def page(title, content, controls='', prefix='', subtitle='अर्थानुसार हिन्दी'):
    return f'''<!doctype html>
<html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark"><title>{html.escape(title)} · पट्ठान</title>
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('patthana-theme')||'light'}}catch(e){{}}</script>
<link rel="stylesheet" href="{prefix}style.css"><script src="{prefix}reader.js" defer></script></head>
<body><a class="skip" href="#main">पाठ पर जाएँ</a>
<header class="topbar"><a class="brand" href="{prefix}index.html">पट्ठान <span>हिन्दी अध्ययन</span></a>
<details class="preferences"><summary>पढ़ने के विकल्प</summary><div class="preferences-panel">
<button id="font-dec" type="button" aria-label="अक्षर छोटे करें">अ−</button>
<button id="font-inc" type="button" aria-label="अक्षर बड़े करें">अ+</button>
<button id="theme-toggle" type="button" aria-pressed="false">रात का मोड</button></div></details></header>
<main id="main"><div class="page-heading"><h1>{html.escape(title)}</h1><p>{subtitle}</p></div>
{controls}{content}</main><footer>अर्थानुसार हिन्दी मसौदा · स्वतंत्र विशेषज्ञ अनुमोदन शेष है।<a href="#main">ऊपर जाएँ</a></footer></body></html>'''

def build(output=OUTPUT):
    output.mkdir(parents=True, exist_ok=True)
    for folder in ('original','documents/hindi','documents/pali'): (output/folder).mkdir(parents=True, exist_ok=True)
    for name in ('style.css','reader.js'): shutil.copyfile(ASSETS/name,output/name)
    chapters = []
    for path in HINDI.glob('*.md'):
        if path.name == 'README.md': continue
        name = unicodedata.normalize('NFC', path.name)
        meta, body = frontmatter(path.read_text())
        source = SOURCES/name
        assert hashlib.sha256(source.read_bytes()).hexdigest() == meta['source_sha256'],path
        order = int(re.search(r'2g(\d+)\.txt',meta['source_file_id'])[1])
        rendered, count = render(hindi_view(body),output=output)
        title = FOUNDATION_TITLES[order] if order < len(FOUNDATION_TITLES) else title_for(body,path.stem)
        chapters.append(dict(order=order,file=name,page=Path(name).stem+'.html',title=title,
                             units=count,source_id=meta['source_file_id'],source_sha256=meta['source_sha256'],
                             hindi_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),rendered=rendered))
        shutil.copyfile(path,output/'documents/hindi'/name)
        shutil.copyfile(source,output/'documents/pali'/name)
    chapters.sort(key=lambda c:c['order'])
    assert [c['order'] for c in chapters] == list(range(76)), 'Expected all 76 canonical sources'
    legacy = json.loads((ASSETS/'legacy-order.json').read_text())
    for i,c in enumerate(chapters):
        href = quote(c['page'])
        jump = f'''<form id="jump-form"><label for="jump-unit-input">क्रमिक खंड</label>
<input id="jump-unit-input" type="number" inputmode="numeric" min="1" max="{c['units']}" required>
<button type="submit">जाएँ</button><span class="muted">कुल {c['units']}</span>
<span id="jump-status" role="status" aria-live="polite"></span></form>''' if c['units'] else ''
        controls = f'''<nav class="reading-nav" aria-label="पाठ के भाग"><a href="index.html">सभी पाठ</a>
<a href="#translation">हिन्दी पाठ</a><a href="#explanation">व्याख्या</a><a href="#terms">शब्दार्थ</a>
<a href="original/{href}">पालि मूल</a></nav>{jump}'''
        links = []
        if i: links.append(f'<a rel="prev" href="{quote(chapters[i-1]["page"])}">पिछला पाठ</a>')
        links.append('<a href="index.html">विषय सूची</a>')
        if i+1<len(chapters): links.append(f'<a rel="next" href="{quote(chapters[i+1]["page"])}">अगला पाठ</a>')
        details = f'''<details class="source-details"><summary>स्रोत और डाउनलोड</summary>
<p>Tipiṭaka.app · Chaṭṭha Saṅgāyana Tipiṭaka · Vipassana Research Institute</p>
<p>स्रोत पहचान: {c['source_id']}</p><p class="hash">SHA-256: {c['source_sha256']}</p>
<a href="documents/hindi/{quote(c['file'])}" download>हिन्दी Markdown</a> ·
<a href="documents/pali/{quote(c['file'])}" download>मूल Markdown</a></details>'''
        content = '<article class="reading">'+c['rendered']+'</article>'+details
        content += '<nav class="chapter-nav" aria-label="अगला या पिछला पाठ">'+''.join(links)+'</nav>'
        (output/c['page']).write_text(page(c['title'],content,controls,subtitle=f'पाठ {i+1} / 76 · अर्थानुसार हिन्दी और सरल व्याख्या'))
        s=(SOURCES/c['file']).read_text().split('## Mūla (root text)',1)[1]
        s=re.split(r'^## ',s,maxsplit=1,flags=re.M)[0].strip()
        original_html,_=render(s,True,output)
        back=f'<nav class="reading-nav"><a href="../{href}">हिन्दी पाठ पर लौटें</a></nav>'
        (output/'original'/c['page']).write_text(page(c['title'],'<article class="reading pali">'+original_html+'</article>',back,'../','पालि मूल · केवल मूल-पाठ'))
        alias=legacy[i]+'.html'
        if alias!=c['page']:
            (output/alias).write_text(f'<!doctype html><html lang="hi"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={href}"><title>पट्ठान</title><a href="{href}">अद्यतन पाठ खोलें</a><script>location.replace({json.dumps(href)}+location.hash)</script></html>')
    rows=[]
    for i,c in enumerate(chapters,1):
        rows.append(f'<li class="chapter-row"><a href="{quote(c["page"])}"><span class="chapter-number">{i:02}</span><span><strong>{html.escape(c["title"])}</strong><small>{html.escape(c["file"].removesuffix(".md"))}</small></span><span class="chapter-length">{c["units"] or "परिचय"}{" खंड" if c["units"] else ""}</span></a></li>')
    content='''<section class="library"><label for="chapter-search">प्रकरण खोजें</label>
<input id="chapter-search" type="search" placeholder="नाम या क्रमांक लिखें" autocomplete="off">
<p id="search-count" class="muted" aria-live="polite">76 पाठ</p>
<p id="search-empty" hidden>कोई पाठ नहीं मिला। छोटा शब्द या दूसरा क्रमांक लिखें।</p><ol class="chapter-list">'''+''.join(rows)+'</ol></section>'
    (output/'index.html').write_text(page('पट्ठान — हिन्दी में',content,subtitle='76 मूल पाठ · अर्थानुसार अनुवाद, सरल व्याख्या और शब्दार्थ'))
    (output/'catalog.json').write_text(json.dumps([{k:v for k,v in c.items() if k!='rendered'} for c in chapters],ensure_ascii=False,indent=2)+'\n')
    print(f'Built {len(chapters)} current Hindi chapters, {sum(c["units"] for c in chapters)} unit anchors, 76 separate Pali originals: {output}')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=OUTPUT)
    build(parser.parse_args().output.resolve())

