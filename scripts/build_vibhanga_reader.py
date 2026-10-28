"""Render available Vibhanga Hindi chapters, preserving partial coverage honestly."""
from pathlib import Path
import hashlib,html,json,re,shutil,unicodedata
from urllib.parse import quote,unquote,urlsplit
from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin
ROOT=Path(__file__).resolve().parents[1]
BOOK=ROOT/'books/02-vibhanga'
PALI=BOOK/'3-Abhidhammapiṭaka/02-Vibhaṅgapāḷi'
HINDI=BOOK/'3-Abhidhammapiṭaka/02-Vibhaṅgapāḷi-Hindi'
ASSETS=ROOT/'reader-vibhanga'
DIG=str.maketrans('०१२३४५६७८९','0123456789')
HI=str.maketrans('0123456789','०१२३४५६७८९')
TITLES=['खन्धविभंग — स्कन्धों का विश्लेषण','आयतनविभंग','धातुविभंग','सच्चविभंग — सत्य','इन्द्रियविभंग','प्रतीत्यसमुत्पादविभंग','सतिपट्ठानविभंग','सम्मप्पधानविभंग','इद्धिपादविभंग','बोज्झंगविभंग','मग्गंगविभंग','झानविभंग','अप्पमञ्ञाविभंग','सिक्खापदविभंग','पटिसम्भिदाविभंग','ञाणविभंग — ज्ञान','खुद्दकवत्थुविभंग','धम्महदयविभंग']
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
 return f'''<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} · विभंग</title><meta name="color-scheme" content="light dark"><script>try{{document.documentElement.dataset.theme=localStorage.getItem('vibhanga-theme')||'light'}}catch(e){{}}</script><link rel="stylesheet" href="style.css"><script src="reader.js" defer></script></head><body><nav aria-label="साझा ग्रंथालय" style="padding:10px 24px;background:#eaf4f1"><a href="../../index.html">अभिधम्म ग्रंथालय — सभी ग्रंथ</a></nav><a class="skip" href="#main">पाठ पर जाएँ</a><header class="topbar"><a class="brand" href="index.html">विभंग <span>हिंदी अध्ययन</span></a><details class="preferences"><summary>पढ़ने के विकल्प</summary><div class="preferences-panel"><button id="font-dec" aria-label="अक्षर छोटे करें">अ−</button><button id="font-inc" aria-label="अक्षर बड़े करें">अ+</button><button id="theme-toggle" aria-pressed="false">रात का मोड</button></div></details></header><main id="main" tabindex="-1"><div class="page-heading"><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>{body}</main><footer>मूलाधारित हिंदी · भावार्थ और टिप्पणी अलग · <a href="#main">ऊपर जाएँ</a></footer></body></html>'''
def build_vibhanga(out):
 target=out/'books/02-vibhanga';target.mkdir(parents=True,exist_ok=True)
 for kind in ['pali','hindi']:(target/'documents'/kind).mkdir(parents=True,exist_ok=True)
 for a in ['style.css','reader.js']:shutil.copy2(ASSETS/a,target/a)
 if (HINDI/'README.md').is_file():shutil.copy2(HINDI/'README.md',target/'documents/hindi/README.md')
 rows=[];entries=[]
 for i,p in enumerate(sorted(PALI.glob('*.md'))):
  s=p.read_text();root=s.split('## Mūla (root text)',1)[1].split('## Aṭṭhakathā',1)[0];ids=re.findall(r'^\*\*(\d+)\.\*\*',root,re.M);digest=hashlib.sha256(p.read_bytes()).hexdigest();h=HINDI/p.name;t=h.read_text() if h.exists() else '';done=[m.translate(DIG) for m in re.findall(r'^#### मूल अनुच्छेद ([०-९]+)',t,re.M)]
  assert len(done)==len(set(done)) and done==ids[:len(done)],(h,'ID order differs')
  assert not t or digest in t,(h,'source hash absent')
  for src,kind in [(p,'pali'),(h,'hindi')]:
   if src.exists():shutil.copy2(src,target/'documents'/kind/fname(src))
  slug=unicodedata.normalize('NFC',p.stem)+'.html';orig='pali-'+slug
  if done:
   body='<nav class="reading-nav"><a href="index.html">अध्याय-सूची</a><a href="'+quote(orig)+'">मूल पाली</a><a download href="documents/hindi/'+quote(fname(h))+'">हिंदी MD</a></nav>'
   body+='<form id="jump-form"><label for="jump-unit-input">मूल क्रमांक</label><input id="jump-unit-input" inputmode="numeric" required><button>खोलें</button><span id="jump-status" role="status"></span></form><article class="reading">'+render(t)+'</article>'
   (target/slug).write_text(page(TITLES[i],body,'हिंदी उपलब्ध: मूल '+number(done[0])+'–'+number(done[-1])+('; अध्याय पूरा' if done==ids else '; आगे अनुवाद जारी')))
  obody='<nav class="reading-nav"><a href="index.html">अध्याय-सूची</a>'+('<a href="'+quote(slug)+'">उपलब्ध हिंदी</a>' if done else '')+'<a download href="documents/pali/'+quote(fname(p))+'">मूल MD</a></nav><article class="reading">'+render(root,True)+'</article>'
  (target/orig).write_text(page('मूल पाली — '+TITLES[i],obody,'पूरा स्थानीय मूल; हिंदी की उपलब्धता अलग है'))
  link=quote(slug if done else orig);status=('हिंदी '+number(done[0])+'–'+number(done[-1])+(' — अध्याय पूरा' if done==ids else '')) if done else 'अभी मूल पाली'
  rows.append(f'<li class="chapter-row"><a href="{link}"><span class="chapter-number">{number(i+1)}</span><span><strong>{TITLES[i]}</strong><small>{status}</small></span></a></li>')
  entries.append({'file':fname(p),'source_sha256':digest,'source_ids':ids,'hindi_ids':done,'complete':done==ids,'page':slug if done else orig})
 status='अठारहों अध्यायों के उपलब्ध मूल-पाठ का हिंदी अनुवाद पूरा है। पाठगत संशय सम्बन्धित अंशों में स्पष्ट हैं।' if all(e['complete'] for e in entries) else 'उपलब्ध हिंदी की अध्यायवार स्थिति नीचे दी गई है।'
 intro='<div class="introduction"><p>अठारह विभागों में अभिधम्म का विश्लेषण। सहज अनुवाद, अलग भावार्थ और आवश्यक अट्ठकथा-स्पष्टीकरण।</p><p>'+status+'</p><a id="resume-reading" hidden href="index.html">पिछला पठन खोलें</a></div>'
 body=intro+'<section class="library"><label for="chapter-search">अध्याय खोजें</label><input id="chapter-search" type="search"><p id="search-count" aria-live="polite">१८ अध्याय</p><ol class="chapter-list">'+''.join(rows)+'</ol><p id="search-empty" hidden>कोई अध्याय नहीं मिला।</p></section>'
 (target/'index.html').write_text(page('विभंग — हिंदी अनुवाद',body,'अभिधम्मपिटक का दूसरा ग्रंथ'))
 (target/'catalog.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
 return sum(len(e['hindi_ids']) for e in entries)
