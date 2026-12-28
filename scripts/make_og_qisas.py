"""Render the link-preview image qisas/og-v1.png (1200x630). Run: python3 scripts/make_og_qisas.py
WhatsApp keeps old previews, so give the file a new version number (here and in src/qisas.html) when it changes."""
import base64, math, pathlib
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).parent.parent
b64 = lambda f: base64.b64encode((root / "scripts" / "fonts" / f).read_bytes()).decode()


def star(cx, cy, r):
    """Eight-pointed star outline."""
    k = r * 0.7654
    pts = [(cx + (r if i % 2 == 0 else k) * math.cos(math.pi * i / 8), cy + (r if i % 2 == 0 else k) * math.sin(math.pi * i / 8)) for i in range(16)]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


S = 120
tiles = "".join(
    f'<path d="{star(x * S, y * S, S / 2)}"/><path d="{star(x * S, y * S, S / 3.4)}"/>' for x in range(11) for y in range(7))
book = '<svg width="92" height="70" viewBox="0 0 92 70" fill="none" stroke="#E4C886" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"><path d="M46 14C36 5 20 4 5 7v50c15-3 31-2 41 7 10-9 26-10 41-7V7C72 4 56 5 46 14Z"/><path d="M46 14v50"/><path d="M16 21c7-1 14 0 20 4M16 33c7-1 14 0 20 4M76 21c-7-1-14 0-20 4M76 33c-7-1-14 0-20 4" stroke-width="2.5" opacity=".75"/></svg>'
HTML = f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{{font-family:A;font-weight:400;src:url(data:font/ttf;base64,{b64('Amiri-Regular.ttf')})}}
@font-face{{font-family:A;font-weight:700;src:url(data:font/woff2;base64,{b64('Amiri-Bold-arabic.woff2')})}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#1E3A6E;color:#fff;font-family:A;position:relative;overflow:hidden}}
.pat{{position:absolute;inset:0;opacity:.2;-webkit-mask:radial-gradient(ellipse 62% 78% at center,transparent 62%,#000 100%)}}
.frame{{position:absolute;inset:26px;border:2px solid #B08A3A}}
.wrap{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:8px}}
.k{{font-size:54px;line-height:1.3;color:#E4C886;margin-top:10px}}
h1{{font-size:124px;line-height:1.35;font-weight:700;margin-top:-6px;white-space:nowrap}}
.r{{font-size:44px;line-height:1.3;color:#E4C886}}
.f{{font-size:38px;line-height:1.4;color:#E3E9F4;margin-top:26px}}
</style></head><body>
<svg class="pat" width="1200" height="630" fill="none" stroke="#E4C886" stroke-width="1.6">{tiles}</svg>
<div class="frame"></div>
<div class="wrap">{book}<p class="k">قصص</p><h1>أبي بكر الصديق</h1><p class="r">رضي الله عنه</p>
<p class="f">من كتب الحديث والتاريخ، بمصادرها ودروسها</p></div>
</body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.set_content(HTML)
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(root / "qisas" / "og-v1.png"))
    b.close()
print("qisas/og-v1.png")
