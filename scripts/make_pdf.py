"""Make printable PDF notes (notes/<class id>.pdf) from data/class-*.json.
Run after build.py:  python3 scripts/make_pdf.py   (needs: pip install playwright; playwright install chromium)"""
import json, glob, html, os
from playwright.sync_api import sync_playwright
import base64 as _b64
_AMIRI = _b64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','Amiri-Regular.ttf'),'rb').read()).decode()
ARFACE = "@font-face{font-family:'ArabicLocal';src:url(data:font/ttf;base64,%s) format('truetype');unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF}" % _AMIRI
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta = json.load(open(f'{ROOT}/data/meta.json'))
os.makedirs(f'{ROOT}/notes', exist_ok=True)
import re
AR_RUN = re.compile(r'[\u0621-\u064A][\u0600-\u06FF\u0750-\u077F\uFDF0-\uFDFF\uFE70-\uFEFF ،؛.…:!]*[\u0600-\u06FF\uFDFA؟!]')
AR_L = re.compile(r'[\u0621-\u064A]')
def E(t):
    t = re.sub(r'\*\*(.+?)\*\*', '\x01\\1\x02', t)
    t = html.escape(t)
    t = AR_RUN.sub(lambda m: f'<bdi class="ar" lang="ar" dir="rtl">{m.group(0)}</bdi>', t)
    return re.sub('\x01(.+?)\x02', r'<b>\1</b>', t)
def BQ(body):
    i = body.find(' — '); head = body if i < 0 else body[:i]; rest = '' if i < 0 else body[i+3:]
    if not AR_L.search(head): return f'<blockquote>{E(body)}</blockquote>'
    m = re.match(r'^(.*?)\s*\(([^()]*)\)\s*$', head); ar, ref = (m.group(1), m.group(2)) if m and not AR_L.search(m.group(2)) else (head, '')
    return (f'<blockquote><p class="arq" lang="ar" dir="rtl">{html.escape(ar)}</p>' + (f'<small>{html.escape(ref)}</small>' if ref else '') + (f'<p>{E(rest)}</p>' if rest else '') + '</blockquote>')
CSS = ARFACE + """
@page{size:A4;margin:18mm 17mm 20mm}
*{box-sizing:border-box}
body{font-family:'Noto Sans Malayalam','ArabicLocal',sans-serif;color:#1A2030;font-size:11.5pt;line-height:1.85;margin:0}
header{border-bottom:2px solid #1E3A6E;padding-bottom:10pt;margin-bottom:6pt}
.brand{font-size:9pt;color:#667085}
h1{font-family:'Noto Serif Malayalam','ArabicLocal',serif;font-size:19pt;line-height:1.45;color:#1E3A6E;margin:4pt 0 2pt}
.kick{font-size:10pt;color:#B08A3A;font-weight:600}
section{padding-top:12pt;break-inside:auto}
h2{font-family:'Noto Serif Malayalam','ArabicLocal',serif;font-size:13.5pt;line-height:1.5;color:#1E3A6E;margin:0 0 5pt;break-after:avoid}
p{margin:0 0 7pt}
ul{margin:0 0 7pt;padding-left:16pt}
li{margin-bottom:3pt}
.ar{font-family:'ArabicLocal',serif;font-size:1.15em}
.arq{font-family:'ArabicLocal',serif;font-size:15pt;line-height:1.9;text-align:right;margin:0 0 3pt}
blockquote small{display:block;color:#667085;font-size:8.5pt;margin-bottom:3pt}
blockquote{margin:4pt 0 9pt;padding:6pt 11pt;border-left:3pt solid #B08A3A;background:#FBF3E2;break-inside:avoid}
"""
def note_html(c):
    kicker, _, name = c['title'].partition(':')
    out = []
    for sec in c['notes']:
        h, inl = '', False
        for t in sec['p']:
            li = t.startswith('• ')
            if li and not inl: h += '<ul>'; inl = True
            if not li and inl: h += '</ul>'; inl = False
            if t.startswith('> '): h += BQ(t[2:])
            elif li: h += f'<li>{E(t[2:])}</li>'
            else: h += f'<p>{E(t)}</p>'
        if inl: h += '</ul>'
        out.append(f'<section><h2>{E(sec["h"])}</h2>{h}</section>')
    return f"""<!DOCTYPE html><html lang="ml"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Malayalam:wght@400;600&family=Noto+Serif+Malayalam:wght@600;700&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="brand">{E(meta.get('brand',''))} · {E(meta['title'])}</div>
<h1>{E(name.strip() or c['title'])}</h1><div class="kick">{E(kicker.strip())} · ക്ലാസ് നോട്ട്</div></header>
{''.join(out)}</body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    for n, f in enumerate(sorted(glob.glob(f'{ROOT}/data/class-*.json')), 1):
        c = json.load(open(f))
        if not c.get('notes'): continue
        pg.set_content(note_html(c), wait_until='networkidle')
        pg.evaluate('document.fonts.ready')
        pg.pdf(path=f'{ROOT}/notes/{c["id"]}.pdf', format='A4', print_background=True,
               display_header_footer=True, header_template='<span></span>',
               footer_template=f'<div style="width:100%;font-size:8px;color:#98A2B3;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
               margin={'top':'18mm','bottom':'20mm','left':'17mm','right':'17mm'})
        print(f'notes/{c["id"]}.pdf')
    b.close()
