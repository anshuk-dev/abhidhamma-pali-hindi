"""Render available Dhatukatha Hindi chapters, preserving partial coverage honestly."""
from pathlib import Path
import re
from part_reader import Book, build
from site_theme import devanagari

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'books/03-dhatukatha'
PALI = BOOK / '3-Abhidhammapiṭaka/03-Dhātukathāpāḷi'
HINDI = BOOK / '3-Abhidhammapiṭaka/03-Dhātukathāpāḷi-Hindi'
TITLES = ['उद्देस — मूल रूपरेखा', '१. प्रथम नय — संग्रह और असंग्रह', '२. द्वितीय नय', '३. तृतीय नय', '४. चतुर्थ नय', '५. पंचम नय', '६. षष्ठ नय', '७. सप्तम नय', '८. अष्टम नय', '९. नवम नय', '१०. दशम नय', '११. एकादश नय', '१२. द्वादश नय', '१३. त्रयोदश नय', '१४. चतुर्दश नय']
SOURCES = sorted(PALI.glob('*.md'), key=lambda p: int(re.search(r'^\*\*(\d+)\.\*\*', p.read_text(), re.M)[1]))
DHATUKATHA = Book(
    slug='03-dhatukatha', key='dhatukatha', name='धातुकथा', pali=PALI, hindi=HINDI, titles=TITLES, sources=SOURCES,
    index_title='धातुकथा — हिंदी अनुवाद', index_subtitle='अभिधम्मपिटक का तीसरा ग्रंथ',
    intro='उद्देस और चौदह नयों में स्कन्ध, आयतन और धातुओं का संग्रह-असंग्रह तथा सम्प्रयोग-विप्रयोग। सहज अनुवाद, अलग भावार्थ और आवश्यक स्रोत-स्पष्टीकरण।',
    complete_status='उद्देस और चौदहों नयों के उपलब्ध मूल-पाठ का हिंदी अनुवाद पूरा है। पाठगत संशय सम्बन्धित अंशों में स्पष्ट हैं।',
    partial_status='उपलब्ध हिंदी की पाठवार स्थिति नीचे दी गई है।',
    noun='पाठ', count_noun='पाठ', list_label='पाठ-सूची', done_label='पाठ पूरा', jump_label='मूल क्रमांक',
    numbering=lambda i: devanagari(i) if i else 'उ')


def build_dhatukatha(out):
    return build(out, DHATUKATHA)
