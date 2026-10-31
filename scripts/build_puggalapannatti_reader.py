"""Render Puggalapannatti Hindi parts with file-scoped numbering and honest coverage."""
from pathlib import Path
from part_reader import Book, build

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'books/04-puggalapannatti'
PALI = BOOK / '3-Abhidhammapiṭaka/04-Puggalapaññattipāḷi'
HINDI = BOOK / '3-Abhidhammapiṭaka/04-Puggalapaññattipāḷi-Hindi'
TITLES = ['मातिका — विषयों की रूपरेखा', 'निर्देश — व्यक्ति-प्रकारों का विस्तार']
PUGGALAPANNATTI = Book(
    slug='04-puggalapannatti', key='puggala', name='पुग्गलपञ्ञत्ति', pali=PALI, hindi=HINDI, titles=TITLES,
    sources=sorted(PALI.glob('*.md'), key=lambda p: p.name),
    index_title='पुग्गलपञ्ञत्ति — हिंदी अनुवाद', index_subtitle='अभिधम्मपिटक का चौथा ग्रंथ',
    intro='मातिका और निर्देश में व्यक्ति-प्रकारों का निरूपण। सहज अनुवाद, अलग भावार्थ और आवश्यक स्रोत-स्पष्टीकरण। दोनों भागों में मूल क्रमांक फिर १ से आरम्भ होते हैं; क्रमांक चुने हुए भाग के भीतर है।',
    complete_status='मातिका और निर्देश का उपलब्ध मूल-पाठ हिंदी में पूरा अनूदित है। पाठगत संशय सम्बन्धित अंशों में स्पष्ट हैं।',
    partial_status='उपलब्ध हिंदी की पाठवार स्थिति नीचे दी गई है।',
    noun='पाठ', count_noun='भाग', list_label='पाठ-सूची', done_label='पाठ पूरा', jump_label='इस भाग का मूल क्रमांक')


def build_puggalapannatti(out):
    return build(out, PUGGALAPANNATTI)
