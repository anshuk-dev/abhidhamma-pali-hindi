"""Render available Vibhanga Hindi chapters, preserving partial coverage honestly."""
from pathlib import Path
from part_reader import Book, build

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'books/02-vibhanga'
PALI = BOOK / '3-Abhidhammapiṭaka/02-Vibhaṅgapāḷi'
HINDI = BOOK / '3-Abhidhammapiṭaka/02-Vibhaṅgapāḷi-Hindi'
TITLES = ['खन्धविभंग — स्कन्धों का विश्लेषण', 'आयतनविभंग', 'धातुविभंग', 'सच्चविभंग — सत्य', 'इन्द्रियविभंग', 'प्रतीत्यसमुत्पादविभंग', 'सतिपट्ठानविभंग', 'सम्मप्पधानविभंग', 'इद्धिपादविभंग', 'बोज्झंगविभंग', 'मग्गंगविभंग', 'झानविभंग', 'अप्पमञ्ञाविभंग', 'सिक्खापदविभंग', 'पटिसम्भिदाविभंग', 'ञाणविभंग — ज्ञान', 'खुद्दकवत्थुविभंग', 'धम्महदयविभंग']
VIBHANGA = Book(
    slug='02-vibhanga', key='vibhanga', name='विभंग', pali=PALI, hindi=HINDI, titles=TITLES,
    sources=sorted(PALI.glob('*.md')),
    index_title='विभंग — हिंदी अनुवाद', index_subtitle='अभिधम्मपिटक का दूसरा ग्रंथ',
    intro='अठारह विभागों में अभिधम्म का विश्लेषण। सहज अनुवाद, अलग भावार्थ और आवश्यक अट्ठकथा-स्पष्टीकरण।',
    complete_status='अठारहों अध्यायों के उपलब्ध मूल-पाठ का हिंदी अनुवाद पूरा है। पाठगत संशय सम्बन्धित अंशों में स्पष्ट हैं।',
    partial_status='उपलब्ध हिंदी की अध्यायवार स्थिति नीचे दी गई है।',
    noun='अध्याय', count_noun='अध्याय', list_label='अध्याय-सूची', done_label='अध्याय पूरा', jump_label='मूल क्रमांक')


def build_vibhanga(out):
    return build(out, VIBHANGA)
