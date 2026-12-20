"""Build the portfolio from one work list: _tools/works.json

    python3 -I _tools/build_site.py

Writes:
  portfolio/index.html       work cards, WORKS list and structured data (only between the BUILD markers)
  portfolio/<id>/index.html  one real page per work: text, tags, video, project facts, structured data
  sitemap.xml                every page under portfolio/ (articles/ or open-source/ are picked up when they exist)

Everything is plain HTML, so search engines and AI crawlers that don't run JavaScript can read it.
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = os.path.join(ROOT, 'portfolio')
SITE = 'https://cookiegame911.github.io/portfolio/'
NAME = 'Sheng Wang'
LINKEDIN = 'https://www.linkedin.com/in/sheng-wang-2b592712/'
MAIL = 'gwangmarc@gmail.com'

works = json.load(open(os.path.join(ROOT, '_tools', 'works.json'), encoding='utf-8'))
esc = lambda s: html.escape(s, quote=True)
ld = lambda o: '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace('</', '<\\/') + '</script>'
PLAY = '<div class="play"><svg viewBox="0 0 10 12"><path d="M0 0l10 6-10 6z" fill="#fff"/></svg></div>'

PERSON = {
    '@type': 'Person', '@id': SITE + '#person', 'name': NAME, 'url': SITE, 'jobTitle': 'VFX Lead / Technical Artist',
    'email': MAIL, 'sameAs': [LINKEDIN], 'worksFor': {'@type': 'Organization', 'name': 'Cookie Games'},
    'description': '18 years in US game studios with 13 shipped titles. Real-time VFX and custom shaders.',
    'knowsAbout': ['Real-time VFX', 'Visual effects for games', 'Custom shaders', 'Unity', 'Shader Graph', 'VFX art direction', 'Performance optimization', 'Technical documentation'],
}


def thumb_of(w): return f"media/{w.get('thumb', w['id'])}.jpg"


# ---------- main page ----------
def thumb(w):
    return (f'<a class="thumb" href="{w["id"]}/"><img src="{thumb_of(w)}" alt="{esc(w["title"])} VFX by {NAME}" loading="lazy">'
            f'<video data-src="media/{w.get("preview", w["id"] + "-preview")}.mp4" muted loop playsinline preload="none" disablepictureinpicture></video>'
            f'{PLAY}<div class="live">Preview</div><div class="dur">{w["dur"]}</div></a>')


def h3(w): return f'<h3><a href="{w["id"]}/">{esc(w["title"])}</a></h3>'


def meta(w): return f'<div class="meta">{esc(w["meta"])} <a class="more-link" href="{w["id"]}/" aria-label="More about {esc(w["title"])}">…more</a></div>'


def tagrow(w): return '<div class="tagrow">' + ''.join(f'<span>{esc(t)}</span>' for t in w.get('tags', [])) + '</div>'


def featured(w, i):
    return (f'    <article class="item feat{" rev" if i % 2 else ""} rv" data-id="{w["id"]}">{thumb(w)}<div class="txt"><div class="role">{esc(w["role"])}</div>'
            f'{h3(w)}{meta(w)}{tagrow(w)}<div class="yrs">{esc(w["years"])}</div></div></article>')


def card(w):
    return (f'    <article class="item card rv" data-id="{w["id"]}">{thumb(w)}<div class="info"><div class="role">{esc(w["role"])}</div>'
            f'{h3(w)}{meta(w)}{tagrow(w)}</div></article>')


def put(src, key, body, start, end):
    """Replace what is between the two BUILD markers of this key."""
    a, b = f'{start}BUILD:{key}{end}', f'{start}/BUILD:{key}{end}'
    out, n = re.subn(re.escape(a) + r'.*?' + re.escape(b), lambda _: f'{a}\n{body}\n{b}', src, flags=re.S)
    assert n == 1, f'marker {key}: {n}'
    return out


index = os.path.join(PORT, 'index.html')
src = open(index, encoding='utf-8').read()
feats = [w for w in works if w.get('featured')]
src = put(src, 'featured', '\n'.join(featured(w, i) for i, w in enumerate(feats)), '<!-- ', ' -->')
src = put(src, 'grid', '\n'.join(card(w) for w in works if w not in feats), '<!-- ', ' -->')
src = put(src, 'ld', ld({'@context': 'https://schema.org', '@graph': [
    {'@type': 'ProfilePage', '@id': SITE, 'url': SITE, 'name': f'{NAME} — VFX Lead / Technical Artist', 'inLanguage': 'en', 'mainEntity': {'@id': SITE + '#person'}},
    PERSON,
    {'@type': 'ItemList', 'name': 'Selected Work', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': w['title'], 'url': f"{SITE}{w['id']}/"} for i, w in enumerate(works)]},
]}), '<!-- ', ' -->')
PLAYER_KEYS = ('id', 'title', 'role', 'portrait', 'thumb', 'credit', 'hd')
src = put(src, 'works', 'const WORKS = [\n' + ',\n'.join('  ' + json.dumps({k: w[k] for k in PLAYER_KEYS if k in w}, ensure_ascii=False) for w in works) + '\n];', '/* ', ' */')
open(index, 'w', encoding='utf-8').write(src)

# ---------- one page per work ----------
CSS = """:root{--bg:#06070a;--bg2:#0c0e13;--line:#1a1d25;--text:#eef0f4;--mute:#9aa0ad;--dim:#7d8492;--accent:#ffad4d;--pad:clamp(20px,5vw,72px)}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:var(--text);font-family:"Avenir Next","Helvetica Neue",Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
nav{height:72px;display:flex;justify-content:space-between;align-items:center;padding:0 var(--pad);font-size:12px;letter-spacing:.22em;text-transform:uppercase;border-bottom:1px solid var(--line)}
nav .logo{font-weight:600}
nav .links a{margin-left:32px;color:var(--mute);transition:color .2s}
nav .links a:hover{color:var(--text)}
main{max-width:1280px;margin:0 auto;padding:clamp(40px,6vw,72px) var(--pad) 0}
.role{color:var(--accent);font-size:12px;letter-spacing:.22em;text-transform:uppercase;font-weight:600}
h1{font-size:clamp(32px,4.6vw,60px);line-height:1.08;letter-spacing:-.02em;font-weight:700;margin:14px 0 18px}
.sum{font-size:clamp(17px,1.5vw,20px);line-height:1.65;color:#d5d9e2;max-width:820px}
.txt{color:var(--mute);font-size:16px;line-height:1.75;margin-top:12px;max-width:820px}
.tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}.tags span{font-size:12px;color:#c2c7d2;border:1px solid #2a2e39;padding:5px 12px;border-radius:20px}
video{display:block;width:100%;aspect-ratio:16/9;background:#000;margin-top:36px}
.facts{margin-top:44px;max-width:820px}
h2{font-size:22px;font-weight:600;margin-bottom:14px}
dl{display:grid;grid-template-columns:auto 1fr;font-size:15px;line-height:1.5}
dt,dd{padding:11px 0;border-bottom:1px solid var(--line)}
dt{color:var(--dim);padding-right:24px}dd{color:#d5d9e2}
.credit{color:var(--mute);font-size:13px;line-height:1.6;margin-top:16px}.credit a{text-decoration:underline}
.portrait{display:grid;grid-template-columns:minmax(0,400px) minmax(0,1fr);gap:clamp(32px,6vw,88px);align-items:start}
.portrait video{aspect-ratio:9/16;margin-top:0}
.more{margin-top:96px}
.more ul{list-style:none;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px 20px}
.more img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;filter:saturate(.9) brightness(.82);transition:filter .3s}
.more a:hover img{filter:none}
.more b{display:block;font-size:16px;font-weight:600;margin-top:12px}
.more span{display:block;color:var(--mute);font-size:13px;margin-top:4px}
footer{margin-top:110px;padding:56px var(--pad);background:var(--bg2);border-top:1px solid var(--line);color:#c2c7d2;font-size:16px;line-height:1.9}
footer a{display:block}footer a:hover{color:var(--accent)}
footer small{display:block;margin-top:36px;font-size:12px;color:var(--dim)}
@media (max-width:900px){.portrait{grid-template-columns:1fr}.portrait video{max-width:420px;margin:0 auto}.more ul{grid-template-columns:repeat(2,minmax(0,1fr))}nav .links a{margin-left:18px}}
@media (max-width:520px){nav .links a:nth-child(2){display:none}.more ul{grid-template-columns:1fr}}"""

JS = """const v=document.querySelector('video');
if(v.dataset.hd && Math.max(screen.width,screen.height)*(devicePixelRatio||1)>=2560) v.src=v.dataset.hd;   // 4K file only where it shows
v.addEventListener('contextmenu',e=>e.preventDefault());"""


def work_page(w):
    p, e = w['page'], {k: esc(v) for k, v in w.items() if isinstance(v, str)}
    url, img = f"{SITE}{w['id']}/", SITE + thumb_of(w)
    m, s = map(int, w['dur'].split(':'))
    game = {'@type': 'VideoGame', 'name': re.sub(r' \(.*\)$', '', w['title']), 'gamePlatform': p['platform'].split(', ')}
    if 'genre' in p: game['genre'] = p['genre']
    data = ld({'@context': 'https://schema.org', '@graph': [
        {'@type': 'VideoObject', '@id': url + '#video', 'name': f"{w['title']} VFX — {NAME}", 'description': f"{p['summary']} {p['text']}",
         'thumbnailUrl': img, 'uploadDate': p['uploaded'] + 'T00:00:00+08:00', 'duration': f'PT{m}M{s}S', 'contentUrl': f"{SITE}media/{w['id']}.mp4",
         'url': url, 'inLanguage': 'en', 'creator': {'@id': SITE + '#person'}, 'about': game, 'keywords': ', '.join(w['tags'])},
        PERSON,
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': NAME, 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': w['title'], 'item': url}]},
    ]})
    hd = f' data-hd="../media/{w["id"]}-4k.mp4"' if w.get('hd') else ''
    poster = f'../media/{p["poster"]}.jpg' if 'poster' in p else '../' + thumb_of(w)
    video = f'<video src="../media/{w["id"]}.mp4"{hd} poster="{poster}" controls playsinline preload="metadata" controlslist="nodownload" disablepictureinpicture></video>'
    head = f'<div class="role">{e["role"]}</div>\n<h1>{e["title"]} VFX</h1>\n<p class="sum">{esc(p["summary"])}</p>\n<p class="txt">{esc(p["text"])}</p>\n<div class="tags">' + ''.join(f'<span>{esc(t)}</span>' for t in w['tags']) + '</div>'
    facts = [('Role', w['role']), ('Studio', p['studio']), ('Years', p['date']), ('Genre', p.get('genre')), ('Platform', p['platform']), ('Engine', p['engine']), ('VFX', p.get('vfx', w['meta']))]
    info = ('<section class="facts"><h2>Project</h2>\n<dl>' + ''.join(f'<dt>{k}</dt><dd>{esc(x)}</dd>' for k, x in facts if x) + '</dl>'
            + (f'\n<p class="credit">{w["credit"]}</p>' if 'credit' in w else '') + '</section>')
    body = f'<div class="portrait">\n{video}\n<div>\n{head}\n{info}\n</div>\n</div>' if w.get('portrait') else f'{head}\n{video}\n{info}'
    more = '\n'.join(f'<li><a href="../{o["id"]}/"><img src="../{thumb_of(o)}" alt="{esc(o["title"])} VFX by {NAME}" loading="lazy"><b>{esc(o["title"])}</b><span>{esc(o["role"])}</span></a></li>' for o in works if o is not w)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e['title']} VFX — {NAME}, {e['role']}</title>
<meta name="description" content="{esc(p['summary'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e['title']} — {NAME} VFX">
<meta property="og:description" content="{e['role']} · {e['meta']}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="720">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
{data}
<style>
{CSS}
</style>
</head>
<body>
<nav><a class="logo" href="../">{NAME}</a><div class="links"><a href="../#work">Work</a><a href="../#about">About</a><a href="#contact">Contact</a></div></nav>
<main>
{body}
<section class="more"><h2>More work</h2>
<ul>
{more}
</ul></section>
</main>
<footer id="contact"><a href="mailto:{MAIL}">{MAIL}</a><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>
<small>© 2026 {NAME}. Game footage shown for portfolio purposes; all game titles belong to their respective owners.</small></footer>
<script>
{JS}
</script>
</body>
</html>
"""


for w in works:
    d = os.path.join(PORT, w['id'])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(work_page(w))

# ---------- sitemap ----------
pages = sorted(os.path.relpath(os.path.dirname(f), PORT) for f in glob.glob(os.path.join(PORT, '**', 'index.html'), recursive=True))
urls = [SITE if p == '.' else f'{SITE}{p}/' for p in pages]
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
print('\n'.join(urls))
