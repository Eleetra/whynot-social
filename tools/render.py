#!/usr/bin/env python3
"""WhyNot.lk post image renderer.
Usage: python3 render.py post.json outdir
post.json = {"hook": "...", "kicker": "...", "offers": [{"shop","deal","card","valid","print"}], "theme": "green"}
Writes outdir/slide-01.png ... (1080x1350): cover, one slide per offer, close; plus outdir/summary.png (all offers on one image, for Facebook).
Needs: npm pack @fontsource/plus-jakarta-sans (fonts in ./package/files), playwright python, google-chrome.
"""
import json, sys, html, base64, pathlib
from playwright.sync_api import sync_playwright

post = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
fdir = pathlib.Path(__file__).parent / "package" / "files"
def font(w):
    b = base64.b64encode((fdir / f"plus-jakarta-sans-latin-{w}-normal.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:PJ;font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
e = lambda s: html.escape(str(s or ""))

LOGO = ('<svg viewBox="0 0 640 640" width="{s}" height="{s}"><rect width="640" height="640" rx="120" fill="{bg}"/>'
        '<rect x="152" y="152" width="90" height="90" rx="20" fill="{fg}"/><rect x="398" y="398" width="90" height="90" rx="20" fill="{fg}"/>'
        '<rect x="195" y="277" width="250" height="86" rx="22" fill="{fg}" transform="rotate(-45 320 320)"/></svg>')
def logo(s, dark): return LOGO.format(s=s, bg="#FFFFFF" if dark else "#0A7F55", fg="#0A7F55" if dark else "#F6F7F6")
def brand(dark=False):
    c = "#fff" if dark else "#0B3D2E"
    return f'<div class="brand">{logo(68, dark)}<span style="color:{c}">WhyNot.lk</span></div>'

CSS = font(500) + font(700) + font(800) + """
*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:PJ;overflow:hidden}
.s{width:1080px;height:1350px;padding:84px;display:flex;flex-direction:column;position:relative}.mid{margin:auto 0}.big{position:absolute;right:-110px;bottom:-110px;opacity:.10}
.g{background:#0A7F55;color:#fff}.d{background:#0B3D2E;color:#fff}.l{background:#F4FBF7;color:#0B3D2E}
.brand{display:flex;align-items:center;gap:18px;font-weight:800;font-size:40px}
.kick{display:inline-block;background:#A7F3D0;color:#0B3D2E;font-weight:800;font-size:34px;padding:14px 28px;border-radius:999px;margin-top:auto;align-self:flex-start}
.hook{font-weight:800;font-size:118px;line-height:1.04;letter-spacing:-2px;margin:36px 0 0}
.swipe{margin-top:56px;font-weight:700;font-size:36px;color:#A7F3D0}
.num{font-weight:800;font-size:36px;color:#0A7F55}
.shop{font-weight:800;font-size:88px;line-height:1.05;margin-top:16px;letter-spacing:-1px}
.deal{font-weight:800;font-size:170px;line-height:1;color:#0A7F55;margin-top:40px;letter-spacing:-3px}
.deal.sm{font-size:104px}
.card{margin-top:52px;background:#fff;border:3px solid #CDEBDC;border-radius:28px;padding:30px 36px;font-size:44px;font-weight:700;line-height:1.3}
.card b{display:block;font-size:26px;color:#0A7F55;font-weight:800;letter-spacing:1px;text-transform:uppercase;margin-bottom:6px}
.when{margin-top:34px;font-size:44px;font-weight:800;color:#0B3D2E}.meta{margin-top:14px;font-size:36px;font-weight:500;line-height:1.45;color:#2E5E4E}
.tc{position:absolute;bottom:72px;left:84px;right:84px;display:flex;justify-content:space-between;font-size:28px;font-weight:700;color:#2E5E4E}
.close .hook{font-size:96px}.url{margin-top:48px;background:#fff;color:#0A7F55;font-weight:800;font-size:56px;padding:22px 40px;border-radius:24px;align-self:flex-start}
.row{display:flex;gap:28px;align-items:center;padding:28px 0;border-top:2px solid rgba(255,255,255,.18)}
.row .p{font-weight:800;font-size:48px;line-height:1.1}.row .q{font-size:32px;font-weight:500;color:#D1FAE5;margin-top:8px;line-height:1.35}
.row .v{margin-left:auto;font-weight:800;font-size:60px;color:#A7F3D0;white-space:nowrap;text-align:right}
"""
def page(body): return f"<html><head><style>{CSS}</style></head><body>{body}</body></html>"

offers = post["offers"]; n = len(offers)
slides = []
slides.append(page(f'<div class="s g"><div class="big">{LOGO.format(s=720, bg="none", fg="#FFFFFF")}</div>{brand(True)}<div class="mid"><div class="hook">{e(post["hook"])}</div>'
                   f'<div class="swipe">Swipe for {n} offers &rarr;</div></div><div class="kick" style="margin-top:0">{e(post.get("kicker","Before you pay, why not check?"))}</div></div>'))
for i, o in enumerate(offers, 1):
    sm = " sm" if len(o["deal"]) > 9 else ""
    meta = o.get("print", "")
    slides.append(page(f'<div class="s l">{brand()}<div class="mid"><div class="num">{i:02d} / {n:02d}</div><div class="shop">{e(o["shop"])}</div>'
                       f'<div class="deal{sm}">{e(o["deal"])}</div><div class="card"><b>Pay with</b>{e(o["card"])}</div>'
                       f'<div class="when">{e(o.get("valid",""))}</div><div class="meta">{e(meta)}</div></div><div class="tc"><span>T&amp;Cs apply</span><span>whynot.lk</span></div></div>'))
slides.append(page(f'<div class="s d close"><div class="big">{LOGO.format(s=720, bg="none", fg="#FFFFFF")}</div>{brand(True)}<div class="hook" style="margin-top:auto">Before you pay,<br>why not check?</div>'
                   f'<div class="url">whynot.lk</div><div class="swipe">Every bank card offer and shop deal in Sri Lanka, free.</div></div>'))
rows = "".join(f'<div class="row"><div><div class="p">{e(o.get("title") or o["shop"])}</div><div class="q">{e(" · ".join(x for x in [None if o.get("title") else o["card"], o.get("valid")] if x))}</div></div>'
               f'<div class="v">{e(o["deal"])}</div></div>' for o in offers)
hs = 92 if len(post["hook"]) < 28 and n <= 3 else 72
summary = page(f'<div class="s g">{brand(True)}<div class="mid"><div class="hook" style="font-size:{hs}px;margin:0 0 36px">{e(post["hook"])}</div>{rows}</div>'
               f'<div class="tc" style="position:static;margin-top:24px;color:#D1FAE5"><span>T&amp;Cs apply</span><span>Before you pay, why not check?</span></div></div>')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for i, h in enumerate(slides, 1):
        pg.set_content(h); pg.wait_for_timeout(150); pg.screenshot(path=str(out / f"slide-{i:02d}.png"))
    pg.set_content(summary); pg.wait_for_timeout(150); pg.screenshot(path=str(out / "summary.png"))
    b.close()
print("\n".join(sorted(str(x) for x in out.glob("*.png"))))
