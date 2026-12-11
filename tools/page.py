#!/usr/bin/env python3
"""Read a whynot.lk page as plain text (WebFetch can't reach whynot.lk from scheduled runs; the shell can).
Usage: python3 tools/page.py /offers/gflock-hnb-e2481906      (path or full URL)
Prints the page text, then every /offers/... link on the page with its card text.
"""
import sys, re, html, subprocess

arg = sys.argv[1]
url = arg if arg.startswith("http") else "https://whynot.lk" + (arg if arg.startswith("/") else "/" + arg)
raw = subprocess.run(["curl", "-sL", "--max-time", "30", url], capture_output=True, text=True).stdout
if not raw:
    sys.exit(f"Could not fetch {url}")

body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<svg[\s\S]*?</svg>", "", raw)
def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

print(f"URL: {url}\n")
print(clean(body))
links, seen = [], set()
for m in re.finditer(r'<a[^>]+href="(/offers/[^"#?]+)"[^>]*>([\s\S]*?)</a>', body):
    path, text = m.group(1), clean(m.group(2))
    if path not in seen:
        seen.add(path); links.append(f"{path}  |  {text[:160]}")
if links:
    print("\nOFFER LINKS:")
    print("\n".join(links))
