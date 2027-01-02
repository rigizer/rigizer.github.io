"""Put a content hash on the CSS, JS and locale URLs so a new page never uses old cached files.

Run `python3 version.py` after changing any of them. `--check` only verifies."""
import hashlib, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

FILES = ['portfolio.css', 'portfolio.js', 'locales/ko.json', 'locales/en.json', 'locales/ja.json']
page = Path('index.html')
html = page.read_text(encoding='utf-8')

class Texts(HTMLParser):
    """Collect the built-in Korean text and attribute of every translated element."""
    def __init__(self):
        super().__init__()
        self.open, self.found, self.alts = [], [], []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'data-alt' in attrs:
            self.alts.append((attrs['data-alt'], attrs.get('alt')))
        if tag not in ('img', 'br', 'meta', 'link', 'input'):
            self.open.append((attrs.get('data-i18n'), []))
    def handle_endtag(self, tag):
        if self.open:
            key, text = self.open.pop()
            if key:
                self.found.append((key, ''.join(text)))
    def handle_data(self, data):
        for _, text in self.open:
            text.append(data)

parser = Texts()
parser.feed(html)
locales = {code: json.loads(Path(f'locales/{code}.json').read_text(encoding='utf-8')) for code in ('ko', 'en', 'ja')}
needed = {key for key, _ in parser.found + parser.alts} | {'theme', 'menu', 'close', 'print', 'unit', 'single', 'copy', 'error'}
errors = [f'{code}.json has no {key}' for code, texts in locales.items() for key in sorted(needed | set(locales['ko'])) if not isinstance(texts.get(key), str)]
errors += [f'index.html differs from ko.json: {key}' for key, text in parser.found + parser.alts if locales['ko'].get(key) != text]

version = hashlib.sha256(b''.join(Path(name).read_bytes() for name in FILES)).hexdigest()[:10]
updated = re.sub(r'(portfolio\.(?:css|js))(?:\?v=\w+)?"', rf'\1?v={version}"', html)
if '--check' in sys.argv:
    if updated != html:
        errors.append('index.html has an old version, run python3 version.py')
elif not errors:
    page.write_text(updated, encoding='utf-8')
if errors:
    sys.exit('\n'.join(errors))
print('version', version)
