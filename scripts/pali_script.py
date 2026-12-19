"""Local Pali Roman → Devanagari display conversion; archived sources stay intact.

Pali has no ai/au diphthongs: adjacent vowels remain separate. Digits remain 0–9.
"""
import re
import unicodedata

CONSONANTS = dict(zip(
    'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v s h ḷ'.split(),
    'क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व स ह ळ'.split()))
VOWELS = dict(zip('a ā i ī u ū e o'.split(), 'अ आ इ ई उ ऊ ए ओ'.split()))
SIGNS = dict(zip('a ā i ī u ū e o'.split(), ['', 'ा', 'ि', 'ी', 'ु', 'ू', 'े', 'ो']))
TOKENS = re.compile(r'[kgcjṭḍtdpb]h|[aāiīuūeokgṅcjñṭḍṇtdnpbmyrlvshḷṃṁ]', re.I)


def devanagari(text):
    text = unicodedata.normalize('NFC', text)
    output, pending, cursor = [], False, 0
    for match in TOKENS.finditer(text):
        if match.start() != cursor:
            if pending:
                output.append('्')
            output.append(text[cursor:match.start()])
            pending = False
        token = match.group().lower()
        if token in CONSONANTS:
            if pending:
                output.append('्')
            output.append(CONSONANTS[token])
            pending = True
        elif token in VOWELS:
            output.append(SIGNS[token] if pending else VOWELS[token])
            pending = False
        else:
            if pending:
                output.append('्')
            output.append('ं')
            pending = False
        cursor = match.end()
    if pending:
        output.append('्')
    output.append(text[cursor:])
    return ''.join(output)


def devanagari_markup(text):
    """Convert visible Pāli text to Devanagari, keeping markup intact.

    Works on Markdown or HTML: HTML tags/attributes, entities and code spans
    are preserved byte-for-byte; every other text run is converted, including
    a trailing paragraph with no following tag. (The previous ``>([^<>]+)<``
    pattern silently left that final run in Roman script.)
    """
    text = text.replace('Footnotes — mūla', 'पादटिप्पणी — मूल')
    text = text.replace('Source file:', 'स्रोत फ़ाइल:')
    parts = re.split(r'(<[^>]+>)', text)
    for i, part in enumerate(parts):
        if part.startswith('<'):
            continue
        held = []

        def hold(m):
            held.append(m.group(0))
            return f'\x00{len(held) - 1}\x00'

        safe = re.sub(r'&(?:lt|gt|amp|quot|apos);|`[^`]*`', hold, part)
        out = devanagari(safe)
        for j, value in enumerate(held):
            out = out.replace(f'\x00{j}\x00', value)
        parts[i] = out
    return ''.join(parts)


def source_markup(text):
    # Source **bold** can touch suffixes/quotes; CommonMark's delimiter rules
    # intentionally reject some of these. Render the source convention explicitly.
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text, flags=re.S)
