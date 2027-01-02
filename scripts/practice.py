"""Build the paper and offline versions from the same Japanese source."""
import base64
from io import BytesIO
import json
from pathlib import Path

import markdown
from bs4 import BeautifulSoup
from pypdf import PdfReader, PdfWriter
from weasyprint import HTML

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'practice'
OUT = ROOT / 'docs/pdf'
GROUPS = [
    ('front', 'はじめに'), ('P01', 'ステッカー店'), ('A', '家計'),
    ('B', '点検'), ('C', '製造'), ('D', '通販'), ('E', 'パン屋'),
    ('end', '振り返り'), ('quick', '５分の小問'),
]


def data(path, mime):
    return f'data:image/{mime};base64,' + base64.b64encode(path.read_bytes()).decode()


def pages(solo):
    for name, label in GROUPS:
        if solo and name != 'P01':
            continue
        for k, md in enumerate((SRC / (name + '.md')).read_text().strip().split('\n---\n')):
            if name == 'front' and k == 1:
                art = data(ROOT / 'docs/assets/commerce-map.png', 'png')
                yield 'map', '関係図', (
                    '<button id="zoom" aria-pressed="false">図を拡大して横に動かす</button>'
                    '<div class="enlarge" tabindex="0" aria-label="お店と社会の関係図">'
                    f'<img class="world" src="{art}" alt="'
                    '店は仕入先に代金を払い、仕入れた商品をお客さんに渡す。代金は後日受け取ることもある。'
                    '働く人からは仕事、店からは賃金。金融機関からは借入金、店からは返済。'
                    '地域の需要や行政のルールも店の判断に影響する。"></div>')
            if solo:
                md = md.replace('関係図のすべての矢印が毎回動くわけではない。', '')
            body = markdown.markdown(md, extensions=['tables'])
            if name == 'P01' and k == 0:
                art = data(SRC / 'pair.svg', 'svg+xml')
                pair = ('<div style="display:flex;align-items:center;justify-content:center;gap:12px;margin:8px 0">'
                        '<img style="width:54%;max-width:202px;height:auto" alt="同じ柄のステッカー２枚" '
                        f'src="{art}"><strong>２枚で１組<br>１組 300円</strong></div>')
                body = body.replace('</h3>', '</h3>' + pair, 1)
            yield name, label, body


def build(solo=False):
    units = list(pages(solo))
    n = 4 if solo else 25
    if len(units) != n:
        raise ValueError('Check practice page separators')
    key = 'p01' if solo else 'practice'
    keys = json.loads((SRC / 'keys.json').read_text())
    if solo:
        keys = {'2': keys['5']}
    css = (SRC / 'theme.css').read_text()
    hint = '半角・' + (SRC / 'hint.txt').read_text()
    title = 'ステッカー店 P01' if solo else '実践編'
    head = ('<!doctype html><html lang="ja"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>中高生のための商学入門　{title} v0.4</title><style>{css}</style><body>')
    nav, paper, web = [], [], []
    seen = set()
    for i, (name, label, body) in enumerate(units, 1):
        code = {'front':'X', 'P01':'P', 'end':'Z', 'quick':'Q'}.get(name, name)
        if solo:
            label = ['取引','記録票','解答','検算と判断'][i-1]
        elif name in ('P01','A','B','C','D','E'):
            label = name + '　' + label
        if solo or name not in seen:
            nav.append(f'<a href="#p{i}">{label}</a>')
        seen.add(name)
        start = (f'<section id="p{i}" data-unit="{code}"><header>中高生のための商学入門　実践編'
                 f'<span>{i:02}　／　{label}</span></header>')
        # Keep a slot for the supplied vector PDF page so all folios agree.
        paper.append(start + ('' if name == 'map' else body) + '</section>')
        if name == 'map':
            body = '<div id="commerce-map">' + body + '</div>'
        if str(i) in keys:
            count = sum('＿＿' in c.text for c in BeautifulSoup(body,'html.parser').select('td'))
            if count != len(keys[str(i)]):
                raise ValueError(f'Answer count for {key} page {i}')
            body = body.replace('<table>',f'<p class="hint">表の数値だけを採点。説明は紙に書こう。{hint}</p><table>',1)
        if name == 'quick':
            body = body.replace('<h3>答え合わせ</h3>','<details><summary>５問の解答を開く</summary>') + '</details>'
        jump = '<a href="#toc">目次</a>'
        if i > 1:
            jump += f'<a href="#p{i-1}">前へ</a>'
        if i < n:
            jump += f'<a href="#p{i+1}">次へ</a>'
        web.append(start + body + f'<div class="jump">{jump}</div></section>')
    js = (SRC / 'reader.js').read_text().replace('__KEYS__',json.dumps(keys))
    intro = '<p>入力内容は送信・保存されません。必要な記録は紙に写してください。</p>'
    reader = (head + '<nav id="toc"><strong>実践ノート v0.4</strong><br>' + ''.join(nav)
              + intro + '</nav><main>' + ''.join(web) + '</main><script>' + js + '</script></body></html>')
    (OUT / f'{key}.html').write_text(reader)
    doc = HTML(string=head + '<main>' + ''.join(paper) + '</main></body></html>').render()
    if len(doc.pages) != n:
        raise ValueError(f'Check for overflow in {key}: {len(doc.pages)} pages')
    pdf = PdfReader(BytesIO(doc.write_pdf()))
    art = PdfReader(SRC / 'map.pdf')
    writer = PdfWriter()
    for i, (name, label, _) in enumerate(units):
        writer.add_page(art.pages[0] if name == 'map' else pdf.pages[i])
        if solo or i == 0 or units[i-1][0] != name:
            writer.add_outline_item(f'{i+1}　{label}', i)
    writer.add_metadata({'/Title': f'中高生のための商学入門　{title} v0.4'})
    writer.write(OUT / f'{key}.pdf')
    print(f'{key}.pdf: {n} pages')
