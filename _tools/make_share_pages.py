"""Build one share page per work: portfolio/<id>/index.html

Each page carries that work's own title, description and thumbnail (Open Graph tags,
which LinkedIn and other sites read for the link preview), then sends the visitor to
/portfolio/#<id>, which opens that work's player. The redirect is JavaScript only on purpose:
link-preview crawlers don't run it, so they read this page's tags instead of following a
meta refresh or canonical link to the main page (which would show the wrong thumbnail).

Reads the WORKS list in portfolio/index.html, so run it again after adding a work:
    python3 -I _tools/make_share_pages.py
"""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://cookiegame911.github.io/portfolio/'
NAME = 'Sheng Wang'

src = open(os.path.join(ROOT, 'portfolio', 'index.html'), encoding='utf-8').read()
block = re.search(r'const WORKS = \[(.*?)\n\];', src, re.S).group(1)
works = []
for entry in re.findall(r'\{(.*?)\}', block, re.S):
    f = dict(re.findall(r"(\w+):'((?:[^'\\]|\\.)*)'", entry))
    if 'id' in f:
        works.append(f)
if not works:
    sys.exit('no works found')

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — {name} VFX</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title} — {name} VFX">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}media/{thumb}.jpg">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="720">
<meta property="og:url" content="{site}{id}/">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace('../#{id}');</script>
<style>body{{background:#06070a;color:#9aa0ad;font-family:"Avenir Next",Helvetica,Arial,sans-serif;display:grid;place-items:center;height:100vh;margin:0}}a{{color:#ffad4d}}</style>
</head>
<body><a href="../#{id}">{title} — watch the VFX reel</a></body>
</html>
"""

for w in works:
    d = os.path.join(ROOT, 'portfolio', w['id'])
    os.makedirs(d, exist_ok=True)
    e = {k: html.escape(v.replace("\\'", "'"), quote=True) for k, v in w.items()}
    page = TEMPLATE.format(title=e['title'], desc=f"{e['role']} · {e['meta']}", id=w['id'], thumb=w.get('thumb', w['id']), site=SITE, name=NAME)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)
    print(f"{SITE}{w['id']}/")
