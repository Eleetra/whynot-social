#!/usr/bin/env python3
"""Build the daily WhyNot.lk Reel (1080x1920, ~12-16 s, with soundtrack).
Usage: python3 tools/make_reel.py tools/reel.json posts/<date>/reel.mp4 [--stills]
reel.json: {"hook":{"top","big","stamp"}, "bridge":{"big","small","cta"},
            "items":[{"tab","title","deal","unit"?,"card","note","extra"?}], "end":{"line","kicker"}}
Needs: fonts in tools/package/files (npm pack @fontsource/plus-jakarta-sans), `npm i --no-save playwright` in tools/, ffmpeg, /usr/bin/google-chrome.
--stills writes a contact sheet (<out>.png) of the key moments instead of the video, for checking.
"""
import base64, json, pathlib, subprocess, sys

here = pathlib.Path(__file__).parent
data_path, out = sys.argv[1], pathlib.Path(sys.argv[2])
data = json.loads(pathlib.Path(data_path).read_text())
fonts = ""
for w in (500, 600, 700, 800):
    b = base64.b64encode((here / "package" / "files" / f"plus-jakarta-sans-latin-{w}-normal.woff2").read_bytes()).decode()
    fonts += f"@font-face{{font-family:PJ;font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}\n"
html = (here / "reel.html").read_text()
html = html.replace("/*__FONTS__*/", fonts)
start = html.index("/*__DATA__*/") + len("/*__DATA__*/")
end = html.index(";\n", start)
html = html[:start] + json.dumps(data, ensure_ascii=False) + html[end:]
out.parent.mkdir(parents=True, exist_ok=True)
build = out.with_suffix(".build.html")
build.write_text(html)

n, item = len(data["items"]), data.get("itemSeconds", 2.2)
t3, t4 = 3.5, 3.5 + n * item
if "--stills" in sys.argv:
    times = [0.6, 1.3, 2.9] + [round(t3 + i * item + 0.6, 2) for i in range(n)] + [round(t4 + 1.8, 2)]
    cmd = ["node", str(here / "render-video.mjs"), str(build), str(out.with_suffix(".png")), "--stills", ",".join(map(str, times))]
else:
    cmd = ["node", str(here / "render-video.mjs"), str(build), str(out), "30", "1", "2"]
subprocess.run(cmd, check=True, cwd=here)
build.unlink()
print("done ->", out.with_suffix(".png") if "--stills" in sys.argv else out)
