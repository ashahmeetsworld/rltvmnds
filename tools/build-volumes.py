"""Builds the Volumes pages from volumes/volumes.json.

Run from the repo root:  python3 tools/build-volumes.py
Writes volumes/index.html and volumes/<slug>/index.html for every Volume.
The site chrome (head, nav, footer, scripts) is borrowed from resources/index.html,
so a nav or footer change there flows in on the next build.

Each Volume in volumes.json:
  title, date, opening (the first paragraph, shown to everyone),
  image (optional path inside volumes/, e.g. "01/cover.jpg"; empty = drawn art),
  body (list of paragraphs; "## " starts a heading). Empty body = "opens on <date>".
Readers sign up once (localStorage "rm-reader"); after that every Volume opens in full.
"""
import json, html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = open(os.path.join(ROOT, 'resources/index.html'), encoding='utf-8').read()
HEAD = R[:R.index('<style>\n.r-wrap')]
TAIL = R[R.index('<div hidden aria-hidden="true">'):]
V = json.load(open(os.path.join(ROOT, 'volumes/volumes.json'), encoding='utf-8'))
LIGHTS = ['#4100F5', '#F037A5', '#9BF0E1', '#FF4632']
e = lambda s: html.escape(s, quote=True)

CSS = """<style>
.v-h1{font-family:'EB Garamond',serif;font-weight:400;letter-spacing:-.01em;line-height:1}
.v-it{font-family:'EB Garamond',serif;font-style:italic}
.v-meta{font:14px 'DM Sans',sans-serif;color:#9a9a9a;letter-spacing:.02em}
.v-turn{height:190px;position:relative;background:linear-gradient(180deg,#FBFAF7 0%,#b9c0e0 20%,#4100F5 55%,#1a0a5c 78%,#000 100%)}
.v-turn::before{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(rgba(10,10,30,.32) 1.1px,transparent 1.8px) 0 0/6px 6px,radial-gradient(rgba(255,255,255,.16) 1px,transparent 1.7px) 3px 3px/6px 6px;-webkit-mask:linear-gradient(180deg,transparent,#000 40%,#000 75%,transparent);mask:linear-gradient(180deg,transparent,#000 40%,#000 75%,transparent)}
.v-grid{display:grid;grid-template-columns:repeat(3,1fr);column-gap:40px;row-gap:90px}
.v-art{position:relative;aspect-ratio:4/3;border-radius:10px;overflow:hidden;background:#050407;box-shadow:0 0 0 1px #222,0 24px 70px rgba(65,0,245,.25);display:block}
.v-art::before{content:"";position:absolute;inset:-20%;background:radial-gradient(ellipse 45% 40% at 62% 42%,var(--c) 0%,transparent 70%);opacity:.55;filter:blur(8px)}
.v-art::after{content:"";position:absolute;inset:0;background:radial-gradient(rgba(255,255,255,.14) 1px,transparent 1.7px) 0 0/5px 5px;mix-blend-mode:overlay}
.v-art .num{position:absolute;right:7%;bottom:2%;font:400 190px/1 Anton,Impact,sans-serif;color:#fff;text-shadow:0 0 18px rgba(255,255,255,.6),0 0 60px var(--c)}
.v-art .lab{position:absolute;left:7%;top:9%;font-family:'Archivo',sans-serif;font-stretch:125%;font-weight:800;letter-spacing:.3em;font-size:13px;color:#fff;text-transform:uppercase}
.v-art img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.v-hero .v-art{aspect-ratio:21/9}
.v-card h2{font-size:32px;line-height:1.12;margin:12px 0 0}.v-card p{font-size:20px;color:#bbb;margin:14px 0 24px;line-height:1.38}
.v-card:hover h2{text-decoration:underline;text-underline-offset:6px;text-decoration-thickness:1px}
.v-read{max-width:760px;margin:0 auto}
.v-read p{font-size:24px;line-height:1.55;color:#ddd;margin:0 0 26px}.v-read h3{font:400 40px/1.15 'EB Garamond',serif;color:#fff;margin:50px 0 20px}
.v-gate{position:relative;max-width:760px;margin:0 auto}
.v-fade p{font-size:24px;line-height:1.55;color:#ddd;margin:0 0 22px;filter:blur(5px);user-select:none}
.v-box{border:1px solid rgba(255,255,255,.16);border-radius:18px;padding:44px;background:#0B0A0C;box-shadow:0 0 80px rgba(65,0,245,.35);margin-top:-80px;position:relative}
.v-box h3{font:400 38px/1.15 'EB Garamond',serif;margin:0 0 10px}.v-box p{font:italic 20px/1.4 'EB Garamond',serif;color:rgba(251,250,247,.7);margin:0 0 24px}
.v-box form{display:flex;flex-direction:column;gap:12px}
.v-box input{background:transparent;border:1.5px solid rgba(251,250,247,.5);border-radius:999px;padding:14px 22px;color:#FBFAF7;font:16px 'DM Sans',sans-serif}
.v-box button{cursor:pointer;font-family:'DM Sans',sans-serif}
.v-nav{display:flex;justify-content:space-between;max-width:760px;margin:90px auto 0;font:16px 'DM Sans',sans-serif;color:#9a9a9a}.v-nav a:hover{color:#fff}
@media (min-width:1441px){.v-turn{border-image:linear-gradient(180deg,#FBFAF7 0%,#b9c0e0 20%,#4100F5 55%,#1a0a5c 78%,#000 100%) fill 0/0/0 100vmax}.v-turn::before{left:-100vmax;right:-100vmax}.day[style*="#FBFAF7"]{box-shadow:0 0 0 100vmax #FBFAF7}}
</style>"""

GATE_JS = """<script>(function(){var K='rm-reader',on=false;try{on=localStorage.getItem(K)==='1'}catch(_){}
function show(){document.querySelectorAll('[data-locked]').forEach(function(x){x.hidden=true});document.querySelectorAll('[data-open]').forEach(function(x){x.hidden=false});document.querySelectorAll('[data-cta]').forEach(function(a){a.textContent='read it'})}
if(on)show();
document.querySelectorAll('form[data-join]').forEach(function(f){f.onsubmit=function(e){e.preventDefault();try{localStorage.setItem(K,'1')}catch(_){}show();var t=document.getElementById('top-of-text');if(t)t.scrollIntoView({block:'start'})}})})();</script>"""

def art(v, i, depth):
    c = LIGHTS[i % len(LIGHTS)]
    img = ''
    if v.get('image'):
        img = '<img src="%s%s" alt="">' % ('' if depth == 1 else '../', e(v['image']))
    return '<span class="v-art" style="--c:%s">%s<span class="lab">Volume</span><span class="num">%s</span></span>' % (c, img, v['slug'])

def chrome(title, depth):
    h = HEAD.replace('<title>Resources · RLTVMNDS</title>', '<title>%s · RLTVMNDS</title>' % e(title))
    t = TAIL
    if depth == 2:
        h = h.replace('href="../', 'href="../../')
        t = t.replace('href="../', 'href="../../')
    h = h.replace('<a href="../../volumes/">Volumes</a>' if depth == 2 else '<a href="../volumes/">Volumes</a>',
                  '<a class="b" href="%s">Volumes</a>' % ('../' if depth == 2 else './'))
    return h + CSS, t

# index
h, t = chrome('Volumes', 1)
cards = ''
for i, v in enumerate(V):
    cards += ('<a class="v-card" href="%s/">%s<div class="v-meta" style="margin:26px 0 0">Volume %s · %s</div>'
              '<h2 class="v-h1">%s</h2><p class="v-it">%s</p><span class="pill" data-cta>sign up to read</span></a>') % (
        v['slug'], art(v, i, 1), v['slug'], e(v['date']), e(v['title']), e(v['opening']))
page = (h + '<section class="day" style="padding:190px 70px 0;background:#FBFAF7"><h1 class="v-h1" style="font-size:120px">Volumes</h1>'
        '<p class="v-it" style="font-size:28px;color:#555;margin-top:22px;max-width:680px">Twelve long reads on making the impossible feel close. Sign up once and every Volume is yours.</p></section>'
        '<div class="v-turn"></div><section class="night" style="padding:40px 70px 160px"><div class="v-grid">' + cards + '</div></section>' + t + GATE_JS)
open(os.path.join(ROOT, 'volumes/index.html'), 'w', encoding='utf-8').write(page)

# one page per Volume
for i, v in enumerate(V):
    h, t = chrome(v['title'], 2)
    body = ''
    for para in v.get('body') or []:
        body += ('<h3>%s</h3>' % e(para[3:])) if para.startswith('## ') else ('<p>%s</p>' % e(para))
    if not body:
        body = '<p><em>This Volume opens on %s. You\'re on the list, so it\'s yours the moment it lands.</em></p>' % e(v['date'])
    prev = V[i - 1] if i else None
    nxt = V[i + 1] if i + 1 < len(V) else None
    nav = '<div class="v-nav"><span>%s</span><a href="../">All Volumes</a><span>%s</span></div>' % (
        ('<a href="../%s/">&larr; Volume %s</a>' % (prev['slug'], prev['slug'])) if prev else '',
        ('<a href="../%s/">Volume %s &rarr;</a>' % (nxt['slug'], nxt['slug'])) if nxt else '')
    page = h + ('<section class="day" style="padding:190px 70px 0;background:#FBFAF7"><div class="v-meta" style="color:#777">Volume %s · %s</div>'
            '<h1 class="v-h1" style="font-size:84px;max-width:1100px;margin-top:18px">%s</h1></section><div class="v-turn"></div>'
            '<section class="night" style="padding:40px 70px 160px"><div class="v-hero" style="max-width:1000px;margin:0 auto 80px">%s</div>'
            '<div class="v-read" id="top-of-text"><p>%s</p></div>'
            '<div class="v-gate" data-locked><div class="v-fade" aria-hidden="true"><p>The rest of this Volume is for readers. It takes about fifteen minutes, and it is worth every one of them.</p><p>Sign up once and every Volume opens, today and every one after.</p></div>'
            '<div class="v-box"><h3>Sign up to read</h3><p>One sign-up opens all twelve Volumes. Free.</p>'
            '<form data-join><input name="name" placeholder="Your first name" required autocomplete="given-name"><input name="email" type="email" placeholder="your@email.com" required autocomplete="email"><button class="pill f" type="submit">open every Volume</button></form></div></div>'
            '<div class="v-read" data-open hidden>%s</div>%s</section>') % (
        v['slug'], e(v['date']), e(v['title']), art(v, i, 2), e(v['opening']), body, nav) + t + GATE_JS
    os.makedirs(os.path.join(ROOT, 'volumes', v['slug']), exist_ok=True)
    open(os.path.join(ROOT, 'volumes', v['slug'], 'index.html'), 'w', encoding='utf-8').write(page)
print('built', len(V), 'Volumes')
