"""Build A5 books, A4 practice PDFs, offline readers and the site. Run from repository root."""
import re
import subprocess
import sys
from pathlib import Path
from html import escape

import markdown
from bs4 import BeautifulSoup
from pypdf import PdfReader
from weasyprint import HTML

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
OUT = DOCS / 'pdf'
MARK = re.compile(r'^<!-- page (\d+) \| (.*?) \| (.*?) \| (.*?) -->$', re.M)
BOOKS = [
    ('01-overview', 'overview', 'まちのパン屋から見る経済・経営・会計', 28),
    ('02-theory', 'theory', '経済と企業活動の仕組み', 160),
]


def body_html(source, folder, number):
    html = markdown.markdown(source, extensions=['tables','attr_list'])
    soup = BeautifulSoup(html, 'html.parser')
    if not soup.h2 or soup.h2.get('id') != f'p{number}':
        raise ValueError(f'{folder} p{number}: missing page heading or ID')
    del soup.h2['id']
    for name, new in [('h2','h1'),('h3','h2'),('th','td')]:
        for node in soup.find_all(name):
            node.name = new
    for node in soup.select('thead,tbody'):
        node.unwrap()
    for quote in soup.select('blockquote'):
        tag = quote.p['class'][0]
        quote.p.unwrap()
        quote.name = tag
    for node in soup.select('p.skip,p.end'):
        node.name = 'div'
    for node in soup.select('a[href*="#p"]'):
        node['href'] = '#' + node['href'].split('#')[-1]
    if folder.name=='02-theory' and number in ('3','4'):
        for link in soup.select('p > a'):
            if re.fullmatch(r'\d{2} .+ \d{3}', link.text):
                title, page = link.text.rsplit(' ', 1)
                line = link.parent
                line.name = 'div'
                line['class'] = 'idx'
                link.string = title
                label = soup.new_tag('small')
                label.string = page
                line.append(label)
    for node in soup.select('img'):
        file = (folder / node['src']).resolve()
        if file.parent != DOCS / 'assets' or file.suffix != '.svg':
            raise ValueError(file)
        if node.parent.name == 'p':
            node.parent.unwrap()
        node.replace_with(BeautifulSoup(file.read_text(), 'html.parser').svg)
    return str(soup).replace('viewbox=', 'viewBox=')


def book(slug, key, title, count):
    folder = DOCS / slug
    css = (ROOT / 'templates' / (key + '.css')).read_text()
    css += '.contents main p{margin:0;font-size:10.8pt;padding:4px 0;border-bottom:1px solid #d3e3e3}'
    pages = []
    for file in [folder/'index.md', *sorted(folder.glob('[0-9][0-9].md'))]:
        chunks = MARK.split(file.read_text())[1:]
        if not chunks:
            raise ValueError(file)
        for i in range(0, len(chunks), 5):
            n, label, kind, cls, source = chunks[i:i+5]
            if int(n) != len(pages)+1:
                raise ValueError(f'{file}: unexpected page {n}')
            body = body_html(source, folder, n)
            foot = '経済・経営・会計の入門ノート　改訂版' if key=='overview' else '<a href="#p3">商学入門　／　理論編　　目次へ</a>'
            pages.append(f'<section id="p{n}" class="{escape(cls)}"><header>{escape(label)}<span>{escape(kind)}</span></header>'
                         f'<main>{body}</main><footer><span>{foot}</span><span>{n.zfill(len(str(count)))}　/　{count}</span></footer></section>')
    if len(pages) != count:
        raise ValueError(f'{slug}: {len(pages)} pages')
    raw = f'<html lang="ja"><title>{title}</title><style>{css}</style><body>' + ''.join(pages) + '</body></html>'
    doc = HTML(string=raw).render()
    for i, pg in enumerate(doc.pages, 1):
        boxes = [x for x in pg._page_box.descendants() if x.element_tag=='main' and x.__class__.__name__=='BlockBox']
        if len(boxes)!=1 or boxes[0].position_y + boxes[0].height > 730:
            raise ValueError(f'{slug}: layout overflow on p{i}')
    path = OUT / (key + '.pdf')
    doc.write_pdf(path)
    pdf = PdfReader(path)
    if len(pdf.pages)!=count or 'パン' not in pdf.pages[0].extract_text():
        raise ValueError(f'{path}: check page count or Japanese fonts')
    print(f'{path.name}: {count} pages')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for args in BOOKS:
        book(*args)
    import practice
    practice.build()
    practice.build(solo=True)
    subprocess.run([sys.executable, '-m', 'mkdocs', 'build', '--strict', '--clean'], cwd=ROOT, check=True)
