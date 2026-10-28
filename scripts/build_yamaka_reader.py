"""Render Yamaka Hindi parts with file-scoped numbering and honest coverage."""
from pathlib import Path
import hashlib,html,json,re,shutil,unicodedata
from urllib.parse import quote,unquote,urlsplit
from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin
ROOT=Path(__file__).resolve().parents[1]
BOOK=ROOT/'books/06-yamaka'
PALI=BOOK/'3-Abhidhammapiṭaka/06-Yamakapāḷi'
HINDI=BOOK/'3-Abhidhammapiṭaka/06-Yamakapāḷi-Hindi'
ASSETS=ROOT/'reader-vibhanga'
DIG=str.maketrans('०१२३४५६७८९','0123456789')
HI=str.maketrans('0123456789','०१२३४५६७८९')
TITLES=['मूलयमक', 'खन्धयमक — स्कन्ध', 'आयतनयमक', 'धातुयमक', 'सच्चयमक — सत्य', 'सङ्खारयमक — संस्कार', 'अनुसययमक — अनुशय', 'चित्तयमक', 'धम्मयमक — धर्म', 'इन्द्रिययमक']
SOURCES=sorted(PALI.glob('*.md'),key=lambda p:p.name)
MD=MarkdownIt('commonmark',{'html':True}).enable('table').use(footnote_plugin)
def number(n):return str(n).translate(HI)
def fname(p):return unicodedata.normalize('NFC',p.name)
def render(text,original=False):
 if original:text=re.sub(r'(?m)^(\*\*(\d+)\.\*\*)',lambda m:f'<span class="unit-anchor" id="unit-{m[2]}"></span>\n\n{m[1]}',text)
 else:text=re.sub(r'(?m)^(#### मूल अनुच्छेद ([०-९]+)[^\n]*)',lambda m:f'<span class="unit-anchor" id="unit-{m[2].translate(DIG)}"></span>\n\n{m[1]}',text)
 tokens=MD.parse(text)
 for t in tokens:
  for c in t.children or []:
   if c.type!='link_open':continue
   u=urlsplit(c.attrGet('href') or '')
   if u.scheme or u.netloc or not u.path:continue
   p=((PALI if original else HINDI)/unquote(u.path)).resolve();assert p.is_file(),p
   if not original and p.parent==HINDI.resolve() and p.name!='README.md':
    c.attrSet('href',quote(unicodedata.normalize('NFC',p.stem))+'.html'+('#'+u.fragment if u.fragment else ''))
   else:c.attrSet('href','documents/'+('pali' if p.parent==PALI.resolve() else 'hindi')+'/'+quote(fname(p)))
 return MD.renderer.render(tokens,MD.options,{}).replace('<table>','<div class="table-scroll" tabindex="0" role="region" aria-label="विश्लेषण की तालिका"><table>').replace('</table>','</table></div>')
def page(title,body,subtitle):
 return f'''<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} · यमक</title><meta name="color-scheme" content="light dark"><script>try{{document.documentElement.dataset.theme=localStorage.getItem('yamaka-theme')||'light'}}catch(e){{}}</script><link rel="stylesheet" href="style.css"><script src="reader.js" defer></script></head><body><nav aria-label="साझा ग्रंथालय" style="padding:10px 24px;background:#eaf4f1"><a href="../../index.html">अभिधम्म ग्रंथालय — सभी ग्रंथ</a></nav><a class="skip" href="#main">पाठ पर जाएँ</a><header class="topbar"><a class="brand" href="index.html">यमक <span>हिंदी अध्ययन</span></a><details class="preferences"><summary>पढ़ने के विकल्प</summary><div class="preferences-panel"><button id="font-dec" aria-label="अक्षर छोटे करें">अ−</button><button id="font-inc" aria-label="अक्षर बड़े करें">अ+</button><button id="theme-toggle" aria-pressed="false">रात का मोड</button></div></details></header><main id="main" tabindex="-1"><div class="page-heading"><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>{body}</main><footer>मूलाधारित हिंदी · भावार्थ और टिप्पणी अलग · <a href="#main">ऊपर जाएँ</a></footer></body></html>'''
def build_yamaka(out):
 target=out/'books/06-yamaka';target.mkdir(parents=True,exist_ok=True)
 for kind in ['pali','hindi']:(target/'documents'/kind).mkdir(parents=True,exist_ok=True)
 shutil.copy2(ASSETS/'style.css',target/'style.css')
 (target/'reader.js').write_text((ASSETS/'reader.js').read_text().replace('vibhanga-','yamaka-'))
 if (HINDI/'README.md').is_file():shutil.copy2(HINDI/'README.md',target/'documents/hindi/README.md')
 rows=[];entries=[]
 for i,p in enumerate(SOURCES):
  s=p.read_text();root=s.split('## Mūla (root text)',1)[1].split('## Aṭṭhakathā',1)[0];root=root.replace('**4.** (ṅa) paccanīkaokāso','###### 4. (ṅa) paccanīkaokāso') if p.name.startswith('06-') else root;ids=re.findall(r'^\*\*(\d+)\.\*\*',root,re.M);digest=hashlib.sha256(p.read_bytes()).hexdigest();h=HINDI/p.name;t=h.read_text() if h.exists() else '';done=[m.translate(DIG) for m in re.findall(r'^#### मूल अनुच्छेद ([०-९]+)',t,re.M)]
  assert ids==[str(n) for n in range(1,len(ids)+1)],(p,'source IDs differ')
  assert len(done)==len(set(done)) and done==ids[:len(done)],(h,'ID order differs')
  assert not t or digest in t,(h,'source hash absent')
  for src,kind in [(p,'pali'),(h,'hindi')]:
   if src.exists():shutil.copy2(src,target/'documents'/kind/fname(src))
  slug=unicodedata.normalize('NFC',p.stem)+'.html';orig='pali-'+slug
  if done:
   body='<nav class="reading-nav"><a href="index.html">पाठ-सूची</a><a href="'+quote(orig)+'">मूल पाली</a><a download href="documents/hindi/'+quote(fname(h))+'">हिंदी MD</a></nav>'
   body+='<form id="jump-form"><label for="jump-unit-input">इस भाग का मूल क्रमांक</label><input id="jump-unit-input" inputmode="numeric" required><button>खोलें</button><span id="jump-status" role="status"></span></form><article class="reading">'+render(t)+'</article>'
   (target/slug).write_text(page(TITLES[i],body,'हिंदी उपलब्ध: मूल '+number(done[0])+'–'+number(done[-1])+('; पाठ पूरा' if done==ids else '; आगे अनुवाद जारी')))
  obody='<nav class="reading-nav"><a href="index.html">पाठ-सूची</a>'+('<a href="'+quote(slug)+'">उपलब्ध हिंदी</a>' if done else '')+'<a download href="documents/pali/'+quote(fname(p))+'">मूल MD</a></nav><article class="reading">'+render(root,True)+'</article>'
  (target/orig).write_text(page('मूल पाली — '+TITLES[i],obody,'पूरा स्थानीय मूल; हिंदी की उपलब्धता अलग है'))
  link=quote(slug if done else orig);status=('हिंदी '+number(done[0])+'–'+number(done[-1])+(' — पाठ पूरा' if done==ids else '')) if done else 'अभी मूल पाली'
  rows.append(f'<li class="chapter-row"><a href="{link}"><span class="chapter-number">{number(i+1)}</span><span><strong>{TITLES[i]}</strong><small>{status}</small></span></a></li>')
  entries.append({'file':fname(p),'source_sha256':digest,'source_ids':ids,'hindi_ids':done,'complete':done==ids,'page':slug if done else orig})
 status='दसों यमकों का उपलब्ध मूल-पाठ हिंदी में पूरा अनूदित है। पाठगत संशय सम्बन्धित अंशों में स्पष्ट हैं।' if all(e['complete'] for e in entries) else 'उपलब्ध हिंदी की पाठवार स्थिति नीचे दी गई है।'
 intro='<div class="introduction"><p>मूल, स्कन्ध, आयतन, धातु, सत्य, संस्कार, अनुशय, चित्त, धर्म और इन्द्रिय की युग्म-प्रश्नों से जाँच। सहज अनुवाद और अलग भावार्थ। दसों पाठों में क्रमांक फिर १ से आरम्भ होते हैं; क्रमांक चुने हुए पाठ के भीतर है।</p><p>'+status+'</p><a id="resume-reading" hidden href="index.html">पिछला पठन खोलें</a></div>'
 body=intro+'<section class="library"><label for="chapter-search">पाठ खोजें</label><input id="chapter-search" type="search"><p id="search-count" aria-live="polite">१० पाठ</p><ol class="chapter-list">'+''.join(rows)+'</ol><p id="search-empty" hidden>कोई अध्याय नहीं मिला।</p></section>'
 (target/'index.html').write_text(page('यमक — हिंदी अनुवाद',body,'अभिधम्मपिटक का छठा ग्रंथ'))
 (target/'catalog.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
 return sum(len(e['hindi_ids']) for e in entries)
