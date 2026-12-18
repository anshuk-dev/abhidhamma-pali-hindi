"""Assemble complete existing readers under one private Abhidhamma library."""
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
import argparse, hashlib, html, json, os, re, shutil, tempfile
import site_theme as theme
from number_style import visible_numbers, english_numbers
from pali_script import devanagari, source_markup
from build_vibhanga_reader import build_vibhanga
from build_dhatukatha_reader import build_dhatukatha
from build_puggalapannatti_reader import build_puggalapannatti
from build_yamaka_reader import build_yamaka
from build_atthakatha_reader import build_atthakatha
from build_tika_reader import build_tika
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
# Home-page status sentence; update it when a Yamaka text completes.
STATUS='धम्मसंगणी, विभंग, धातुकथा, पुग्गलपञ्ञत्ति, कथावत्थु, यमक और पट्ठान—सातों ग्रंथों के उपलब्ध मूल-पाठ के पूरे हिंदी अनुवाद उपलब्ध हैं। यमक के दसों पाठ, कुल २०८८ मूल अनुच्छेद और ग्रंथ-समापन सहित, पूरे हैं।'
INTRO='अभिधम्मपिटक को सहज, अर्थनिष्ठ हिंदी में पढ़ें। मूल अनुवाद के साथ अलग भावार्थ, आवश्यक पारिभाषिक स्पष्टीकरण और मूल पाली उपलब्ध हैं।'
HELP='मूल-पाठ की उपलब्धता और स्वतंत्र विशेषज्ञ अनुमोदन अलग स्थितियाँ हैं। वास्तविक अर्थ-संशय और संक्षेप-विस्तार की सीमाएँ सम्बन्धित पाठ में दिए गए हैं।'
FOOTER='यह संग्रह स्वामी के अधिकृत खाते से खुलता है। हिंदी Markdown और मूल पाली प्रत्येक ग्रंथ के रीडर में मिलेंगे।'

def link_library(out):
 """Fill each book page's library crumb with a path relative to its own folder."""
 for p in sorted((out/'books').rglob('*.html')):
  content=p.read_text()
  if theme.LIBRARY_SLOT in content:
   p.write_text(content.replace(theme.LIBRARY_SLOT,theme.library_crumb(os.path.relpath(out/'index.html',p.parent)),1))

def legacy_root(out):
 """The Site began as the Dhammasaṅgaṇī reader. Its old page addresses redirect into books/; downloads stay."""
 source=ROOT/'books/01-dhammasangani/dist'
 for p in sorted(source.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(source);target=out/rel;target.parent.mkdir(parents=True,exist_ok=True)
  if p.suffix!='.html':shutil.copyfile(p,target)
  elif rel.as_posix()!='index.html':target.write_text(theme.redirect('books/01-dhammasangani/'+quote(rel.as_posix()),'धम्मसंगणी'))

def add_static_parallel_readers(out):
 """Upgrade the completed static Mūla readers using their sibling Pāḷi pages."""
 article_re = re.compile(r'<article class="reading[^\"]*"[^>]*>.*?</article>', re.S)
 def dev_text(html_text):
  # Convert only visible source text.  Running the Pāli converter over the
  # complete HTML string turns tags/attributes (for example ``<span
  # class="unit-anchor">``) into visible Devanagari text in the reader.
  def convert(m):
   text = m.group(1)
   # Markdown/code sections may contain escaped HTML (for example
   # ``&lt;span class=&quot;unit-anchor&quot;...``).  Keep those entities
   # byte-for-byte intact; converting their tag names makes them appear as
   # broken Devanagari markup in the reader.
   entities = []
   def hold(e):
    entities.append(e.group(0))
    return f'\x00E{len(entities)-1}\x00'
   safe = re.sub(r'&(?:lt|gt|amp|quot|apos);', hold, text)
   out = devanagari(safe)
   for i, value in enumerate(entities):
    out = out.replace(f'\x00E{i}\x00', value)
   return '>' + out + '<'
  return re.sub(r'>([^<>]+)<', convert, html_text)
 for book in COMPLETE:
  folder = out / 'books' / book
  if not folder.is_dir():
   continue
  for page in sorted(folder.glob('*.html')):
   if page.name.startswith('pali-') or 'parallel-reader' in page.read_text(errors='ignore'):
    continue
   source_page = (folder / 'original' / page.name) if book == '07-patthana' else (folder / ('pali-' + page.name))
   if not source_page.is_file():
    continue
   trans = page.read_text()
   source = source_page.read_text()
   tm = article_re.search(trans); sm = article_re.search(source)
   if not tm or not sm:
    continue
   roman = source_markup(re.sub(r'id="(unit|section)-', r'id="source-\1-', sm.group(0)))
   deva = dev_text(roman).replace('lang="pi-Latn"', 'lang="pi-Deva"')
   parallel = theme.parallel_reader(roman, deva, source_markup(tm.group(0)))
   page.write_text(trans[:tm.start()] + parallel + trans[tm.end():])

def generate(out):
 out.mkdir(parents=True,exist_ok=True)
 legacy_root(out)
 reader_units={'02-vibhanga':build_vibhanga(out),'03-dhatukatha':build_dhatukatha(out),'04-puggalapannatti':build_puggalapannatti(out),'06-yamaka':build_yamaka(out)}
 entries=[]
 for i,(slug,title,desc,progress,stem) in enumerate(BOOKS,1):
  source=ROOT/'books'/slug;target=out/'books'/slug;ready=slug in COMPLETE
  if reader_units.get(slug):
   chapters=json.loads((target/'catalog.json').read_text())
   completed=sum(e['complete'] for e in chapters)
   ready=bool(chapters) and completed==len(chapters)
   hi=theme.devanagari
   progress=hi(reader_units[slug])+' मूल अनुच्छेद उपलब्ध; '+hi(completed)+'/'+hi(len(chapters))+(' अध्याय पूरे; ' if slug=='02-vibhanga' else ' पाठ पूरे; ')+('मूल-पाठ का अनुवाद पूरा' if ready else 'अनुवाद जारी')
  if ready and slug not in reader_units:
   static=source/'3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi-HTML' if slug=='07-patthana' else source/'dist'
   assert static.is_dir(),static
   shutil.copytree(static,target,dirs_exist_ok=True)
  # Completed static readers still reference their book-local stylesheet;
  # keep it in sync with the shared reader theme (including split panes).
  if target.is_dir():
   theme.install(target)
   # Bust stale browser/CDN cache keys after syncing the book stylesheet.
   style_version=theme.version('style.css')
   for page in target.rglob('*.html'):
    text=page.read_text()
    updated=re.sub(r'style\.css\?v=[0-9a-f]+', f'style.css?v={style_version}', text)
    if updated != text:
     page.write_text(updated)
  hindi=source/'3-Abhidhammapiṭaka'/(stem+'-Hindi')
  done=len([p for p in hindi.glob('*.md') if p.name!='README.md'])
  entries.append({'slug':slug,'title':title,'description':desc,'progress':progress,'complete':ready,'hindi_files':done,'reader':f'books/{slug}/index.html' if ready or reader_units.get(slug) else None})
 add_static_parallel_readers(out)
 link_library(out)
 commentary=build_atthakatha(out)
 tika=build_tika(out)
 commentary_books=json.loads((out/'atthakatha/books.json').read_text())
 completed_commentaries=sum(e['complete'] for e in commentary_books)
 commentary_status=(f'{theme.devanagari(completed_commentaries)} अट्ठकथाओं का पूरा उपलब्ध पाठ अनूदित है। '
                    + ('पट्ठान का अनुवाद जारी है।' if not commentary_books[-1]['complete'] else 'सातों अट्ठकथाएँ उपलब्ध हैं।'))
 rows=''
 for i,e in enumerate(entries,1):
  end=theme.badge('done','पूरा') if e['complete'] else theme.badge('progress','जारी') if e['reader'] else theme.badge('pending','अनुवाद शेष')
  rows+=theme.row(e['reader'],theme.devanagari(i),html.escape(e['title']),html.escape(e['progress']),end,html.escape(e['description']))
 intro=f'<div class="introduction"><p>{INTRO}</p><p class="publication-status">{STATUS}</p></div>'
 intro+='<nav class="reading-nav" aria-label="ग्रंथालय के विभाग"><a href="#mula">मूल ग्रंथ</a><a href="atthakatha/index.html">अट्ठकथा</a><a href="tika/index.html">टीका</a></nav>'
 library=('<section class="library" id="mula" aria-label="ग्रंथ-सूची"><h2>मूल ग्रंथ</h2><label for="chapter-search">मूल ग्रंथ खोजें</label>'
  '<input id="chapter-search" type="search" placeholder="विभंग, धातुकथा, पट्ठान…" autocomplete="off">'
  '<p id="search-count" aria-live="polite" data-noun="ग्रंथ">सात मूल ग्रंथ, पारम्परिक क्रम में</p>'
  f'<ol class="chapter-list book-list">{rows}</ol><p id="search-empty" hidden>इस नाम का ग्रंथ नहीं मिला।</p></section>'
  '<section class="introduction" id="atthakatha" aria-label="अट्ठकथा"><h2>अट्ठकथा</h2>'
  '<p>धम्मसंगणी से पट्ठान तक सातों मूल ग्रंथों के अनुसार व्यवस्थित अट्ठकथाएँ। प्रत्येक पुस्तक की अलग पाठ-सूची और अनुवाद की स्थिति देखें।</p>'
  f'<p>{commentary_status}</p>'
  '<div class="start-reading"><a class="primary-link" href="atthakatha/index.html">अट्ठकथाएँ खोलें</a></div></section>'
  '<section class="introduction" id="tika" aria-label="टीका"><h2>टीका</h2>'
  '<p>सभी 9 टीका-संग्रहों के पूरे उपलब्ध स्रोत का हिंदी अनुवाद और मूल पाली पाठ साथ पढ़ें।</p>'
  f'<p>{theme.devanagari(sum(b["hindi_files"] for b in tika))} हिंदी पाठ उपलब्ध हैं।</p>'
  '<div class="start-reading"><a class="primary-link" href="tika/index.html">टीकाएँ खोलें</a></div></section>'
  f'<p class="help">{HELP}</p>')
 body=theme.page(book='library',book_title='अभिधम्म हिंदी ग्रंथालय',title='सात ग्रंथ। एक ग्रंथालय।',kicker='निजी अध्ययन संग्रह',kind='home',body=intro+library,note=FOOTER,
  description='अभिधम्म के सात मूल ग्रंथों का साझा निजी हिंदी अध्ययन ग्रंथालय।',document_title='अभिधम्म — हिंदी ग्रंथालय',skip='पुस्तक-सूची पर जाएँ')
 (out/'index.html').write_text(body);theme.install(out)
 (out/'library.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
 # All static href/src paths, including Pali and MD downloads, must resolve.
 for page in out.rglob('*.html'):
  content=page.read_text()
  normalized=visible_numbers(theme.organize_catalogs(content)).replace('__SITE_ROOT__',os.path.relpath(out,page.parent))
  if content!=normalized:page.write_text(normalized)
 for metadata in out.rglob('*.json'):
  content=metadata.read_text()
  normalized=english_numbers(content)
  if content!=normalized:metadata.write_text(normalized)
 checked=0
 for p in out.rglob('*.html'):
  content=p.read_text()
  assert theme.LIBRARY_SLOT not in content,(p,'library crumb not filled')
  for href in re.findall(r'(?:href|src)="([^"]+)"',content):
   parts=urlsplit(html.unescape(href))
   if parts.scheme or parts.netloc or not parts.path:continue
   target=p.parent/unquote(parts.path)
   assert target.is_file(),(p,href)
   checked+=1
 print('Library valid:',sum(e['complete'] for e in entries),'complete Mula books;',sum(e['hindi_files'] for e in entries),'Mula Hindi files;',sum(e['hindi_files'] for e in commentary),'Atthakatha Hindi files;',checked,'local links/assets.')
 return entries

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');ap.add_argument('--output',type=Path,default=ROOT/'dist');args=ap.parse_args()
 if args.check:
  with tempfile.TemporaryDirectory() as tmp:
   generate(Path(tmp))
   def hashes(folder):return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*') if p.is_file()}
   assert hashes(Path(tmp))==hashes(args.output),'Reader stale; rebuild.'
 else:generate(args.output)
