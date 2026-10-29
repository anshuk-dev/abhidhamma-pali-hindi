"""Assemble complete existing readers under one private Abhidhamma library."""
from pathlib import Path
from urllib.parse import quote,unquote,urlsplit
import argparse,hashlib,html,json,re,shutil,tempfile,os
from build_vibhanga_reader import build_vibhanga
from build_dhatukatha_reader import build_dhatukatha
from build_puggalapannatti_reader import build_puggalapannatti
from build_yamaka_reader import build_yamaka
ROOT=Path(__file__).resolve().parents[1]
BOOKS=[
 ('01-dhammasangani','धम्मसंगणी','धर्म-वर्गीकरण और चित्त का विश्लेषण','मातिका और मूल १–१६१६ उपलब्ध','01-Dhammasaṅgaṇīpāḷi'),
 ('02-vibhanga','विभंग','स्कन्ध से धम्महृदय तक अठारह विभाग','अगला अनुवाद','02-Vibhaṅgapāḷi'),
 ('03-dhatukatha','धातुकथा','स्कन्ध, आयतन और धातुओं के सम्बन्ध','विभंग के बाद','03-Dhātukathāpāḷi'),
 ('04-puggalapannatti','पुग्गलपञ्ञत्ति','व्यक्तियों के प्रकारों का निरूपण','धातुकथा के बाद','04-Puggalapaññattipāḷi'),
 ('05-kathavatthu','कथावत्थु','बौद्ध मतों के प्रश्न और तार्किक प्रतिवाद','३१ पाठ; मूल १–९१८ उपलब्ध','05-Kathāvatthupāḷi'),
 ('06-yamaka','यमक','युग्म-प्रश्नों से अवधारणाओं की जाँच','अगला अनुवाद','06-Yamakapāḷi'),
 ('07-patthana','पट्ठान','धर्मों के प्रत्यय-सम्बन्धों का विस्तार','७६ हिंदी पाठ उपलब्ध','07-Paṭṭhānapāḷi')]
COMPLETE={'01-dhammasangani','05-kathavatthu','07-patthana'}
CSS='''*{box-sizing:border-box}html{color-scheme:light}body{margin:0;background:#f8fafc;color:#192c39;font-family:"Kohinoor Devanagari","Noto Sans Devanagari",sans-serif;line-height:1.8}a{color:#09675d;text-underline-offset:.2em}a:focus-visible,input:focus-visible{outline:3px solid #167a70;outline-offset:4px}header,main,footer{max-width:980px;margin:auto;padding:24px}header{display:flex;justify-content:space-between;gap:18px;align-items:center;border-bottom:1px solid #d8e2e8}.brand{font-size:1.1rem;font-weight:650}.private{font-size:.85rem;color:#586b78}h1{font-size:clamp(2rem,6vw,3.4rem);line-height:1.45;margin:26px 0 12px;font-weight:650}p{max-width:68ch}header a{text-decoration:none}.intro{padding:8px 0 25px}.status{padding:12px 16px;border-left:4px solid #167a70;background:#eaf4f1}.search{display:block;margin:12px 0 18px;font-weight:600}input{display:block;width:min(100%,520px);font:inherit;padding:10px 14px;margin-top:6px;background:white;border:1px solid #98acb8;border-radius:6px}.books{list-style:none;padding:0;margin:0;border-top:1px solid #c7d5dc}.book{padding:22px 0;border-bottom:1px solid #c7d5dc;display:grid;grid-template-columns:44px 1fr auto;gap:16px;align-items:start}.number{font-size:1.35rem;color:#7a8b97}.book h2{font-size:1.45rem;margin:0}.book p{margin:4px 0;font-size:.98rem}.progress{color:#586b78;font-size:.92rem}.action{display:block;align-self:center;background:#09675d;color:white;padding:9px 18px;border-radius:6px;text-decoration:none;white-space:nowrap}.queue{font-size:.9rem;color:#586b78;align-self:center}.help{margin-top:30px;color:#586b78;font-size:.9rem}footer{font-size:.87rem;color:#586b78}.skip{position:absolute;left:-10000px}.skip:focus{left:15px;top:15px;background:white;padding:8px;z-index:3}[hidden]{display:none!important}@media(max-width:600px){header,main,footer{padding:18px}.private{max-width:110px;text-align:right}.book{grid-template-columns:28px 1fr;gap:12px}.action,.queue{grid-column:2;justify-self:start}.book h2{font-size:1.3rem}}'''
JS='''const input=document.querySelector('#book-search');input?.addEventListener('input',()=>{let n=0;const q=input.value.trim().normalize('NFC').toLocaleLowerCase();document.querySelectorAll('.book').forEach(b=>{b.hidden=!b.textContent.normalize('NFC').toLocaleLowerCase().includes(q);if(!b.hidden)n++});document.querySelector('#search-result').textContent=q?`${n} ग्रंथ मिले`:'सात मूल ग्रंथ, पारम्परिक क्रम में';document.querySelector('#empty').hidden=n!==0});'''

def backlinks(folder,out):
 for p in folder.rglob('*.html'):
  rel=os.path.relpath(out/'index.html',p.parent)
  content=p.read_text()
  nav=f'<nav aria-label="साझा ग्रंथालय" style="padding:10px 24px;background:#eaf4f1;font-family:sans-serif"><a href="{rel}" style="color:#09675d">अभिधम्म ग्रंथालय — सभी ग्रंथ</a></nav>'
  content=re.sub(r'(<body[^>]*>)',lambda m:m[1]+nav,content,count=1)
  p.write_text(content)

def generate(out):
 out.mkdir(parents=True,exist_ok=True)
 # Keep old Dhammasangani deep links and downloads working.
 shutil.copytree(ROOT/'books/01-dhammasangani/dist',out,dirs_exist_ok=True)
 reader_units={'02-vibhanga':build_vibhanga(out),'03-dhatukatha':build_dhatukatha(out),'04-puggalapannatti':build_puggalapannatti(out),'06-yamaka':build_yamaka(out)}
 entries=[]
 for i,(slug,title,desc,progress,stem) in enumerate(BOOKS,1):
  source=ROOT/'books'/slug;target=out/'books'/slug;ready=slug in COMPLETE
  if reader_units.get(slug):
   chapters=json.loads((target/'catalog.json').read_text())
   completed=sum(e['complete'] for e in chapters)
   ready=bool(chapters) and completed==len(chapters)
   hi=lambda n:str(n).translate(str.maketrans('0123456789','०१२३४५६७८९'))
   progress=hi(reader_units[slug])+' मूल अनुच्छेद उपलब्ध; '+hi(completed)+'/'+hi(len(chapters))+(' अध्याय पूरे; ' if slug=='02-vibhanga' else ' पाठ पूरे; ')+('मूल-पाठ का अनुवाद पूरा' if ready else 'अनुवाद जारी')
  if ready and slug not in reader_units:
   static=source/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi-HTML' if slug=='07-patthana' else source/'dist'
   assert static.is_dir(),static
   shutil.copytree(static,target,dirs_exist_ok=True);backlinks(target,out)
  hindi=source/'3-Abhidhammapiṭaka'/(stem+'-Hindi')
  done=len([p for p in hindi.glob('*.md') if p.name!='README.md'])
  entries.append({'slug':slug,'title':title,'description':desc,'progress':progress,'complete':ready,'hindi_files':done,'reader':f'books/{slug}/index.html' if ready or reader_units.get(slug) else None})
 rows=''
 for i,e in enumerate(entries,1):
  action=f'<a class="action" href="{e["reader"]}" aria-label="{e["title"]} पढ़ें">पढ़ें</a>' if e['reader'] else '<span class="queue">अनुवाद शेष</span>'
  rows+=f'<li class="book"><span class="number">{str(i).translate(str.maketrans("0123456789","०१२३४५६७८९"))}</span><div><h2>{e["title"]}</h2><p>{e["description"]}</p><span class="progress">{e["progress"]}</span></div>{action}</li>'
 body=f'''<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>अभिधम्म — हिंदी ग्रंथालय</title><meta name="description" content="अभिधम्म के सात मूल ग्रंथों का साझा निजी हिंदी अध्ययन ग्रंथालय।"><link rel="stylesheet" href="library.css"><script src="library.js" defer></script></head><body><a class="skip" href="#main">पुस्तक-सूची पर जाएँ</a><header><span class="brand">अभिधम्म हिंदी ग्रंथालय</span><span class="private">निजी अध्ययन संग्रह</span></header><main id="main"><div class="intro"><h1>सात ग्रंथ। एक ग्रंथालय।</h1><p>अभिधम्मपिटक को सहज, अर्थनिष्ठ हिंदी में पढ़ें। मूल अनुवाद के साथ अलग भावार्थ, आवश्यक पारिभाषिक स्पष्टीकरण और मूल पाली उपलब्ध हैं।</p><p class="status">धम्मसंगणी, विभंग, धातुकथा, पुग्गलपञ्ञत्ति, कथावत्थु और पट्ठान—छह ग्रंथों के पूरे अनुवाद उपलब्ध हैं। यमक के मूलयमक और खन्धयमक पाठ पूरे हैं। आयतनयमक का प्रज्ञप्तिवार १–१७, उत्पत्ति-विभाग का वर्तमान १८–३७, अतीत ३८–५१ और भविष्य ५२–६९ तथा वर्तमान–अतीत के सकारात्मक और नकारात्मक प्रश्न ७०–८५ तथा वर्तमान–भविष्य के सकारात्मक और नकारात्मक प्रश्न ८६–१०३ तथा अतीत–भविष्य के सकारात्मक प्रश्न १०४–११२ भी उपलब्ध हैं; आगे का अनुवाद जारी है।</p></div><label class="search" for="book-search">ग्रंथ खोजें<input id="book-search" type="search" placeholder="विभंग, धातुकथा, पट्ठान…" autocomplete="off"></label><p id="search-result" aria-live="polite">सात मूल ग्रंथ, पारम्परिक क्रम में</p><ol class="books">{rows}</ol><p id="empty" hidden>इस नाम का ग्रंथ नहीं मिला।</p><p class="help">यमक का अनुवाद जारी है। मूल-पाठ की उपलब्धता और स्वतंत्र विशेषज्ञ अनुमोदन अलग स्थितियाँ हैं। वास्तविक अर्थ-संशय सम्बन्धित पाठ में दिए गए हैं।</p></main><footer>यह संग्रह स्वामी के अधिकृत खाते से खुलता है। हिंदी Markdown और मूल पाली प्रत्येक ग्रंथ के रीडर में मिलेंगे।</footer></body></html>'''
 (out/'index.html').write_text(body);(out/'library.css').write_text(CSS);(out/'library.js').write_text(JS)
 (out/'library.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
 # All static href/src paths, including Pali and MD downloads, must resolve.
 checked=0
 for p in out.rglob('*.html'):
  for href in re.findall(r'(?:href|src)="([^"]+)"',p.read_text()):
   parts=urlsplit(html.unescape(href))
   if parts.scheme or parts.netloc or not parts.path:continue
   target=p.parent/unquote(parts.path)
   assert target.is_file(),(p,href)
   checked+=1
 print('Library valid:',sum(e['complete'] for e in entries),'complete books;',sum(e['hindi_files'] for e in entries),'Hindi files;',checked,'local links/assets.')
 return entries

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');ap.add_argument('--output',type=Path,default=ROOT/'dist');args=ap.parse_args()
 if args.check:
  with tempfile.TemporaryDirectory() as tmp:
   generate(Path(tmp))
   def hashes(folder):return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*') if p.is_file()}
   assert hashes(Path(tmp))==hashes(args.output),'Reader stale; rebuild.'
 else:generate(args.output)
