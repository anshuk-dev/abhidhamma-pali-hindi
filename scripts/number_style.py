"""Use English numerals in displayed text without changing links or source files."""
from html.parser import HTMLParser
import re

DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')


def english_numbers(text):
    return str(text).translate(DIGITS)


def visible_numbers(source):
    class Reader(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.hidden = []
            self.changes = []
            self.lines = [0]
            self.lines.extend(m.end() for m in re.finditer('\n', source))

        def source_position(self):
            line, col = self.getpos()
            return self.lines[line - 1] + col

        def handle_starttag(self, tag, attrs):
            if tag in ('script', 'style'):
                self.hidden.append(tag)
            raw = self.get_starttag_text()
            new = re.sub(r'((?:title|aria-label|placeholder)\s*=\s*)([\"\'])(.*?)\2',
                         lambda m: m[1] + m[2] + english_numbers(m[3]) + m[2], raw)
            if raw != new:
                self.changes.append((self.source_position(), len(raw), new))

        def handle_endtag(self, tag):
            if self.hidden and self.hidden[-1] == tag:
                self.hidden.pop()

        def handle_data(self, data):
            if not self.hidden and data != english_numbers(data):
                self.changes.append((self.source_position(), len(data), english_numbers(data)))

    parser = Reader()
    parser.feed(source)
    for start, length, replacement in reversed(parser.changes):
        source = source[:start] + replacement + source[start + length:]
    return source
