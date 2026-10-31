"""Render Yamaka Hindi parts with file-scoped numbering and honest coverage."""
from pathlib import Path
from part_reader import Book, build

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'books/06-yamaka'
PALI = BOOK / '3-Abhidhammapiṭaka/06-Yamakapāḷi'
HINDI = BOOK / '3-Abhidhammapiṭaka/06-Yamakapāḷi-Hindi'
TITLES = ['मूलयमक', 'खन्धयमक — स्कन्ध', 'आयतनयमक', 'धातुयमक', 'सच्चयमक — सत्य', 'सङ्खारयमक — संस्कार', 'अनुसययमक — अनुशय', 'चित्तयमक', 'धम्मयमक — धर्म', 'इन्द्रिययमक']


def root_text(path, root):
    """Source-specific fixes to the Pāḷi view; the source file itself is never changed."""
    if path.name.startswith('06-'):
        root = root.replace('**4.** (ṅa) paccanīkaokāso', '###### 4. (ṅa) paccanīkaokāso')
    return root


YAMAKA = Book(
    slug='06-yamaka', key='yamaka', name='यमक', pali=PALI, hindi=HINDI, titles=TITLES,
    sources=sorted(PALI.glob('*.md'), key=lambda p: p.name),
    index_title='यमक — हिंदी अनुवाद', index_subtitle='अभिधम्मपिटक का छठा ग्रंथ',
    intro='मूल, स्कन्ध, आयतन, धातु, सत्य, संस्कार, अनुशय, चित्त, धर्म और इन्द्रिय की युग्म-प्रश्नों से जाँच। सहज अनुवाद और अलग भावार्थ। दसों पाठों में क्रमांक फिर १ से आरम्भ होते हैं; क्रमांक चुने हुए पाठ के भीतर है।',
    complete_status='दसों यमकों का उपलब्ध मूल-पाठ हिंदी में पूरा अनूदित है। पाठगत संशय सम्बन्धित अंशों में स्पष्ट हैं।',
    partial_status='उपलब्ध हिंदी की पाठवार स्थिति नीचे दी गई है।',
    noun='पाठ', count_noun='पाठ', list_label='पाठ-सूची', done_label='पाठ पूरा', jump_label='इस भाग का मूल क्रमांक',
    root_text=root_text, strict_ids=True)


def build_yamaka(out):
    return build(out, YAMAKA)
