"""Check all generated local URLs, including headings and PDF downloads."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from pypdf import PdfReader

site = Path(__file__).resolve().parents[1] / 'site'
anchors = {}
refs = []
for file in [*site.rglob('index.html'), site/'pdf/practice.html', site/'pdf/p01.html']:
    dom = BeautifulSoup(file.read_bytes(), 'html.parser', from_encoding='utf-8')
    anchors[file] = {el['id'] for el in dom.select('[id]')}
    for item in dom.select('a[href], img[src], script[src], link[rel=stylesheet]'):
        link = urlsplit(item.get('href') or item.get('src'))
        if link.scheme or link.netloc:
            continue
        dest = (file.parent / unquote(link.path)).resolve() if link.path else file
        if dest.is_dir():
            dest /= 'index.html'
        refs.append((file, dest, unquote(link.fragment)))

for name, count in [('practice',25), ('p01',4)]:
    ids = anchors[site/'pdf'/f'{name}.html']
    if not all(f'p{x}' in ids for x in range(1,count+1)):
        raise ValueError(f'{name}: missing page')
    if len(PdfReader(site/'pdf'/f'{name}.pdf').pages) != count:
        raise ValueError(f'{name}: wrong PDF length')

for file, dest, fragment in refs:
    if not dest.is_relative_to(site) or not dest.is_file():
        raise ValueError(f'{file} -> {dest}')
    if fragment and dest in anchors and fragment not in anchors[dest]:
        raise ValueError(f'{file} -> {dest}#{fragment}')

for slug, n in [('01-overview',28),('02-theory',160)]:
    ids = [key for path, names in anchors.items() if slug in path.parts
           for key in names if key.startswith('p') and key[1:].isdigit()]
    if sorted(ids) != sorted(f'p{i}' for i in range(1, n+1)):
        raise ValueError(f'{slug}: check page anchors')

for file in (site / 'assets').glob('*.svg'):
    ET.parse(file)
print(f'{len(anchors)} web documents, {len(refs)} references checked.')
