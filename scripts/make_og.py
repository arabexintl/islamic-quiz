"""Render the link-preview image og-v3.png (1200x630). Run: python3 scripts/make_og.py"""
import os
from playwright.sync_api import sync_playwright
import base64 as _b64
_AMIRI = _b64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','Amiri-Regular.ttf'),'rb').read()).decode()
ARFACE = "@font-face{font-family:'ArabicLocal';src:url(data:font/ttf;base64,%s) format('truetype');unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF}" % _AMIRI
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
star = '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#E4C886" stroke-width="{w}"><rect x="6" y="6" width="12" height="12"/><rect x="6" y="6" width="12" height="12" transform="rotate(45 12 12)"/><circle cx="12" cy="12" r="2.2" fill="#E4C886" stroke="none"/></svg>'
HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Sans+Malayalam:wght@500;600&family=Noto+Serif+Malayalam:wght@700&display=block" rel="stylesheet">
<style>
""" + ARFACE + f"""
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#1E3A6E;font-family:'Noto Sans Malayalam','ArabicLocal',sans-serif;color:#fff;position:relative;overflow:hidden}}
.pat{{position:absolute;right:-230px;top:-170px;opacity:.07}}
.pat2{{position:absolute;left:-120px;bottom:-160px;opacity:.06}}
.wrap{{position:absolute;inset:0;padding:70px 90px;display:flex;flex-direction:column;justify-content:center}}
.brand{{display:flex;align-items:center;gap:14px;font-size:27px;font-weight:600;color:#E4C886}}
.ar{{font-family:'ArabicLocal',serif;font-size:58px;color:#E4C886;line-height:1.5;margin-top:26px;direction:rtl;text-align:left}}
h1{{white-space:nowrap;font-family:'Noto Serif Malayalam','ArabicLocal',serif;font-size:70px;line-height:1.3;font-weight:700;letter-spacing:-.5px}}
.rad{{font-family:'ArabicLocal';font-weight:400;font-size:.5em;color:#E4C886;vertical-align:.35em;margin-inline-start:.15em;white-space:nowrap}}
.saw{{font-family:'ArabicLocal';font-weight:400;font-size:.9em}}
.rule{{width:120px;height:3px;background:#B08A3A;margin:34px 0 28px}}
.feat{{font-size:30px;font-weight:500;color:#D8E0EE}}
.feat b{{color:#fff;font-weight:600}}
.url{{position:absolute;right:90px;bottom:56px;font-family:system-ui,sans-serif;font-size:22px;color:#9FB0CF;letter-spacing:.3px}}
</style></head><body>
<div class="pat">{star.format(s=620,w=.5)}</div><div class="pat2">{star.format(s=420,w=.5)}</div>
<div class="wrap">
 <div class="brand">{star.format(s=34,w=1.8)}മുജാഹിദ് അൽ ഹികമി ക്ലാസുകൾ</div>
 <p class="ar">أبو بكر الصديق رضي الله عنه</p>
 <h1>നബി <span class="saw">ﷺ</span> യുടെ അബൂബക്ർ <span class="rad">رضي الله عنه</span></h1>
 <div class="rule"></div>
 <p class="feat"><b>Quiz</b> · ക്ലാസ് നോട്ട് · കളികൾ · Weekly Challenge</p>
</div>
<div class="url">arabexinternational.com/islamic-quiz</div>
</body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1200,'height':630})
    pg.set_content(HTML, wait_until='networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{ROOT}/og-v3.png'); b.close()
print('og-v3.png')
