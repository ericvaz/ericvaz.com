"""Build the Under Review pages from under-review/episodes.json.

Writes under-review/index.html, one page per episode at under-review/<slug>/,
and a link-preview image per episode at under-review/og/<slug>.jpg.
Run from the repository root: python3 build-under-review.py
"""
import html
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
UR = os.path.join(ROOT, 'under-review')
SITE = 'https://ericvaz.com'
EPS = sorted(json.load(open(os.path.join(UR, 'episodes.json'))), key=lambda e: e['n'])
ART = {k: os.path.exists(os.path.join(UR, 'art', k + '.png')) for k in ('masthead', 'welcome', 'archive', 'footer')}

esc = html.escape


def size(src):
    with Image.open(os.path.join(ROOT, src.lstrip('/'))) as im:
        return im.size


def og_image(ep):
    os.makedirs(os.path.join(UR, 'og'), exist_ok=True)
    out = os.path.join(UR, 'og', ep['slug'] + '.jpg')
    W, H = 1200, 627
    canvas = Image.new('RGB', (W, H), (248, 245, 237))
    gh = H - 40
    gw = int(gh * 4 / 3)
    cw, ch = (gw - 6) // 2, (gh - 6) // 2
    x0, y0 = (W - gw) // 2, 20
    for i, p in enumerate(ep['panels']):
        im = Image.open(os.path.join(ROOT, p['src'].lstrip('/'))).convert('RGB').resize((cw, ch), Image.LANCZOS)
        canvas.paste(im, (x0 + (i % 2) * (cw + 6), y0 + (i // 2) * (ch + 6)))
    canvas.save(out, 'JPEG', quality=86)
    return f"{SITE}/under-review/og/{ep['slug']}.jpg"


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com" />\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
         '<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;0,900;1,700'
         '&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400'
         '&family=DM+Sans:wght@400;500;700&family=Patrick+Hand&display=swap" rel="stylesheet" />')

CLARITY = '''<script type="text/javascript">
(function(c,l,a,r,i,t,y){
c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
})(window, document, "clarity", "script", "xbox25615n");
</script>'''

NOISE = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E"
         "%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E"
         "%3CfeColorMatrix values='0 0 0 0 .14 0 0 0 0 .12 0 0 0 0 .1 0 0 0 .05 0'/%3E%3C/filter%3E"
         "%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")

CSS = '''
:root{--paper:#F8F5ED;--ink:#242424;--navy:#18283F;--burgundy:#873C40;--parch:#E8E1D4;--white:#fff;
--serif:'Source Serif 4',Georgia,serif;--display:'Playfair Display',Georgia,serif;--sans:'DM Sans',system-ui,sans-serif;--hand:'Patrick Hand','Comic Sans MS',cursive}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper) url("NOISE");color:var(--ink);font-family:var(--serif);font-size:18px;line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:var(--burgundy)}
.wrap{max-width:1040px;margin:0 auto;padding:0 28px}
.topbar{border-bottom:1px solid var(--ink);background:var(--paper)}
.topbar .wrap{display:flex;justify-content:space-between;align-items:center;height:54px;font-family:var(--sans);font-weight:500;font-size:12.5px;letter-spacing:.16em;text-transform:uppercase}
.topbar a{color:var(--ink);text-decoration:none;padding:4px 0;background:linear-gradient(var(--burgundy),var(--burgundy)) 0 100%/0 2px no-repeat;transition:background-size .25s}
.topbar a:hover{background-size:100% 2px}
.topbar nav{display:flex;gap:26px;align-items:center}
.topbar a.coffee{display:inline-flex;align-items:center;gap:7px;font-family:var(--hand);font-size:17px;letter-spacing:.03em;text-transform:uppercase;color:var(--ink);background:#FFDD00;border:2px solid var(--ink);border-radius:999px;padding:3px 14px 2px;box-shadow:3px 3px 0 var(--ink);transform:rotate(-1.5deg);transition:transform .2s,box-shadow .2s}
.topbar a.coffee:hover{background-size:0 0;transform:rotate(0) translate(-1px,-2px);box-shadow:5px 5px 0 var(--ink)}
.topbar a.coffee .short{display:none}
.topbar a.shop{display:inline-flex;align-items:center;gap:7px;font-family:var(--hand);font-size:17px;letter-spacing:.03em;text-transform:uppercase;color:var(--paper);background:var(--burgundy);border:2px solid var(--ink);border-radius:999px;padding:3px 14px 2px;box-shadow:3px 3px 0 var(--ink);transform:rotate(1.5deg);transition:transform .2s,box-shadow .2s;text-decoration:none}
.topbar a.shop:hover{transform:rotate(0) translate(-1px,-2px);box-shadow:5px 5px 0 var(--ink)}
.topbar a.shop .short{display:none}
.promo .btns a.shop{background:var(--burgundy);color:var(--paper)}
/* masthead */
.mast{position:relative;padding:58px 0 40px;border-bottom:3px double var(--ink);overflow:hidden}
.mast .wrap{display:grid;grid-template-columns:1.25fr .75fr;gap:20px;align-items:end}
.kicker{font-family:var(--sans);font-weight:700;font-size:12px;letter-spacing:.28em;text-transform:uppercase;color:var(--burgundy)}
.mast h1{font-family:var(--display);font-weight:900;font-size:clamp(64px,11vw,132px);line-height:.92;letter-spacing:-.02em;margin:.12em 0 .14em;color:var(--navy)}
.mast .sub{font-family:var(--serif);font-style:italic;font-size:clamp(20px,2.6vw,26px);margin:0 0 6px}
.mast .by{font-family:var(--sans);font-size:14px;letter-spacing:.06em;color:#555;margin:0 0 26px}
.mast .art{position:relative;text-align:center}
.mast .wrap>div:first-child{grid-row:span 2}
.mast .art{text-align:center;padding-top:22px}
.stage{position:relative;display:inline-block;transform-origin:50% 100%;animation:sway 6s ease-in-out infinite}
.stage>img{display:block;width:auto;max-width:100%;max-height:430px;height:auto;user-select:none;-webkit-user-drag:none}
.worn{position:absolute;transform:translate(-50%,-50%) rotate(var(--r,0deg));cursor:grab;touch-action:none;user-select:none;-webkit-user-drag:none;filter:drop-shadow(1px 2px 0 rgba(0,0,0,.12));transition:transform .12s}
.worn:active{cursor:grabbing}
.worn.pop{animation:pop .3s ease-out}
@keyframes pop{0%{transform:translate(-50%,-50%) rotate(var(--r,0deg)) scale(.6)}70%{transform:translate(-50%,-50%) rotate(var(--r,0deg)) scale(1.08)}100%{transform:translate(-50%,-50%) rotate(var(--r,0deg)) scale(1)}}
.ghost{position:fixed;z-index:50;pointer-events:none;transform:translate(-50%,-50%) rotate(-4deg);opacity:.9}
.rack{align-self:start;justify-self:center;width:100%;max-width:360px;margin-top:6px}
.rack-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
.rack-label{font-family:var(--hand);font-size:18px;text-transform:uppercase;letter-spacing:.03em}
.hat-reset{all:unset;cursor:pointer;font-family:var(--sans);font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--burgundy);border-bottom:1.5px solid transparent}
.hat-reset:hover{border-bottom-color:var(--burgundy)}
.hats{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.hat-btn{all:unset;cursor:grab;touch-action:none;display:grid;place-items:center;aspect-ratio:1;background:var(--white);border:1.5px solid var(--ink);border-radius:12px;box-shadow:2px 2px 0 var(--ink);transition:transform .15s,box-shadow .15s}
.hat-btn:hover,.hat-btn:focus-visible{transform:translate(-1px,-2px) rotate(-3deg);box-shadow:4px 4px 0 var(--ink)}
.hat-btn.on{background:#FFF4C2}
.hat-btn img{width:82%;height:auto;pointer-events:none;-webkit-user-drag:none}
.rack-hint{font-size:12.5px;color:#666;margin:6px 0 0;text-align:center}
@keyframes sway{0%,100%{transform:rotate(0)}50%{transform:rotate(1.2deg)}}
.halftone{position:absolute;width:220px;height:220px;background:radial-gradient(var(--ink) 18%,transparent 19%) 0 0/9px 9px;opacity:.08;border-radius:50%;pointer-events:none}
.halftone.a{right:-60px;top:-50px}.halftone.b{left:-80px;bottom:-90px}
/* speech bubbles */
.bubble{position:relative;display:inline-block;background:var(--white);border:2px solid var(--ink);border-radius:26px 30px 24px 28px/28px 24px 30px 26px;padding:12px 20px;font-family:var(--hand);font-size:20px;line-height:1.3;text-transform:uppercase;letter-spacing:.02em;box-shadow:3px 3px 0 var(--ink)}
.bubble:after{content:"";position:absolute;left:34px;bottom:-14px;width:22px;height:16px;background:var(--white);border-right:2px solid var(--ink);border-bottom:2px solid var(--ink);transform:skewX(-35deg);clip-path:polygon(0 0,100% 0,100% 100%)}
/* welcome */
.welcome{padding:54px 0 20px}
.welcome .wrap{display:grid;grid-template-columns:200px 1fr;gap:34px;align-items:center}
.welcome img{width:200px;height:auto;mix-blend-mode:multiply}
.welcome .bubble{font-size:21px;max-width:640px}
.welcome .bubble:after{left:-14px;top:40px;bottom:auto;transform:rotate(90deg) skewX(-35deg)}
.welcome p.note{font-size:16px;color:#555;margin:22px 0 0;max-width:640px}
/* index */
.index{padding:34px 0 10px}
.index h2,.archive-h{font-family:var(--sans);font-weight:700;font-size:12px;letter-spacing:.28em;text-transform:uppercase;color:var(--ink);margin:0 0 16px;display:flex;align-items:center;gap:14px}
.index h2:after,.archive-h:after{content:"";flex:1;border-top:1px solid var(--ink)}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}
.chips a{display:inline-flex;gap:8px;align-items:baseline;text-decoration:none;color:var(--ink);background:var(--white);border:1.5px solid var(--ink);border-radius:999px;padding:6px 14px;font-family:var(--serif);font-size:15px;transition:transform .15s,box-shadow .15s}
.chips a b{font-family:var(--sans);font-size:11px;color:var(--burgundy);letter-spacing:.08em}
.chips a:hover{transform:translate(-1px,-2px);box-shadow:3px 3px 0 var(--ink)}
.thumbs{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:0 0 20px;padding:0;list-style:none}
.thumbs a{display:block;text-decoration:none;color:var(--ink);font-family:var(--serif);font-size:16px;line-height:1.3}
.thumbs a b{display:block;font-family:var(--sans);font-size:11px;color:var(--burgundy);letter-spacing:.08em}
.thumbs img{display:block;width:100%;height:auto;border:2px solid var(--ink);background:var(--white);margin-bottom:8px;box-shadow:4px 4px 0 var(--parch)}
.thumbs a:hover img{transform:translate(-1px,-2px);box-shadow:6px 6px 0 var(--navy)}
.more{display:flex;flex-wrap:wrap;gap:12px;margin:0 0 8px}
.more a{font-family:var(--sans);font-weight:700;font-size:14px;letter-spacing:.04em;text-decoration:none;border:2px solid var(--ink);border-radius:999px;padding:8px 18px;color:var(--ink);background:var(--white);box-shadow:3px 3px 0 var(--ink)}
.more a.hot{background:var(--burgundy);color:var(--paper)}
.mast.slim{padding:26px 0 20px}.mast.slim .wrap{grid-template-columns:1fr;text-align:center}.mast.slim h1{margin:0 auto .1em}.mast.slim h1 img{max-width:440px;margin:0 auto}.mast.slim .by{margin:0}
.play{padding:30px 0 10px;border-top:1px solid var(--ink);margin-top:34px}.play .wrap{display:flex;flex-direction:column;align-items:center;text-align:center}
/* strips */
.strip{padding:56px 0 50px;border-bottom:3px double var(--ink)}
.strip:last-of-type{border-bottom:0}
.ep-head{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;margin-bottom:18px;flex-wrap:wrap}
.ep-no{font-family:var(--sans);font-weight:700;font-size:12.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--burgundy)}
.ep-head h3{font-family:var(--serif);font-weight:600;font-size:clamp(30px,4vw,42px);line-height:1.1;margin:4px 0 0;color:var(--navy)}
.ep-head h3 a{color:inherit;text-decoration:none}
.ep-date{font-family:var(--sans);font-size:13px;letter-spacing:.08em;color:#666;text-transform:uppercase}
.frame{background:var(--white);border:2px solid var(--ink);border-radius:3px 6px 4px 5px/5px 3px 6px 4px;padding:8px;box-shadow:6px 6px 0 var(--parch)}
.panels{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.panels button{all:unset;cursor:zoom-in;display:block;border:1.5px solid var(--ink);background:var(--white);line-height:0;transition:transform .2s}
.panels button:hover{transform:rotate(-.4deg) scale(1.01)}
.panels img{display:block;width:100%;height:auto}
.strip-foot{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-top:16px;flex-wrap:wrap}
details.transcript{font-size:15px;color:#444;max-width:620px}
details.transcript summary{cursor:pointer;font-family:var(--sans);font-size:12.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--ink)}
details.transcript ol{margin:10px 0 0;padding-left:20px}
.share{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.sharer{display:inline-flex;align-items:center;gap:4px;margin-right:4px}
.sharer img{width:48px;height:48px;border-radius:50%;border:1.5px solid var(--ink);background:var(--white);object-fit:cover;transition:transform .2s}
.share:hover .sharer img{transform:rotate(-6deg)}
.sharer .mini{position:relative;font-family:var(--hand);font-size:18px;text-transform:uppercase;line-height:1;background:var(--white);border:1.5px solid var(--ink);border-radius:14px 16px 13px 15px;padding:6px 11px 5px;margin-left:8px}
.sharer .mini:before{content:"";position:absolute;left:-9px;top:50%;width:10px;height:10px;background:var(--white);border-left:1.5px solid var(--ink);border-bottom:1.5px solid var(--ink);transform:translateY(-50%) rotate(45deg) skew(8deg,8deg)}
.share a,.share button{all:unset;cursor:pointer;display:inline-grid;place-items:center;width:36px;height:36px;border:1.5px solid var(--ink);border-radius:50%;background:var(--white);color:var(--ink);transition:transform .15s,box-shadow .15s,background .15s}
.share a:hover,.share button:hover{transform:translate(-1px,-2px);box-shadow:3px 3px 0 var(--ink);background:var(--paper)}
.share svg{width:16px;height:16px;fill:currentColor}
.promo{margin:44px 0 8px;background:var(--white);border:2px solid var(--ink);border-radius:6px 9px 7px 8px/8px 6px 9px 7px;box-shadow:6px 6px 0 var(--navy);padding:26px 30px;display:grid;grid-template-columns:120px 1fr;gap:26px;align-items:center}
.promo img{width:120px;height:120px;border-radius:50%;border:2px solid var(--ink)}
.promo img.talk{grid-column:1/-1;width:100%;height:auto;border-radius:0;border:0;mix-blend-mode:multiply}
.mast h1 img{display:block;width:100%;max-width:640px;height:auto}
.promo h3{font-family:var(--display);font-size:clamp(26px,3.4vw,34px);margin:0 0 6px;color:var(--navy)}
.promo p{margin:0 0 16px;font-size:16.5px;color:#444}
.promo .btns{display:flex;flex-wrap:wrap;gap:12px}
.promo .btns a{font-family:var(--sans);font-weight:700;font-size:14px;letter-spacing:.04em;text-decoration:none;border:2px solid var(--ink);border-radius:999px;padding:9px 18px;color:var(--ink);background:var(--paper);box-shadow:3px 3px 0 var(--ink);transition:transform .15s,box-shadow .15s}
.promo .btns a:hover{transform:translate(-1px,-2px);box-shadow:5px 5px 0 var(--ink)}
.promo .btns a.primary{background:var(--navy);color:var(--paper)}
.promo .btns a.bmc{background:#FFDD00}
.between{text-align:center;padding:6px 0 0}
.between .bubble{font-size:18px;transform:rotate(-1deg)}
/* archive art + footer */
.archive{padding:20px 0 10px;text-align:center}
.archive img{width:180px;height:auto;mix-blend-mode:multiply}
footer{border-top:3px double var(--ink);margin-top:30px;padding:40px 0 60px;font-size:15px;color:#444}
footer .wrap{display:grid;grid-template-columns:260px 1fr;gap:34px;align-items:center}
footer img{width:260px;height:auto;mix-blend-mode:multiply}
footer h4{font-family:var(--display);font-size:26px;margin:0 0 8px;color:var(--navy)}
footer .disclaimer{font-size:14px;line-height:1.55;color:#555;border-left:3px solid var(--burgundy);padding-left:14px;margin:14px 0}
footer .links{font-family:var(--sans);font-size:13px;letter-spacing:.06em;display:flex;gap:18px;flex-wrap:wrap;margin-top:14px}
.top-btn{position:fixed;right:22px;bottom:22px;font-family:var(--hand);font-size:17px;text-transform:uppercase;text-decoration:none;color:var(--ink);background:var(--white);border:2px solid var(--ink);border-radius:999px;padding:6px 14px;box-shadow:3px 3px 0 var(--ink);opacity:0;pointer-events:none;transition:opacity .3s}
.top-btn.show{opacity:1;pointer-events:auto}
.toast{position:fixed;left:50%;bottom:30px;transform:translate(-50%,20px);opacity:0;transition:all .25s;background:var(--ink);color:var(--paper);font-family:var(--hand);font-size:20px;text-transform:uppercase;padding:8px 18px;border-radius:12px;pointer-events:none;z-index:30}
.toast.show{opacity:1;transform:translate(-50%,0)}
/* lightbox */
.lightbox{position:fixed;inset:0;background:rgba(24,40,63,.9);display:none;align-items:center;justify-content:center;z-index:40;padding:24px}
.lightbox.open{display:flex}
.lightbox img{max-width:min(1100px,100%);max-height:88vh;background:var(--white);border:3px solid var(--ink);box-shadow:8px 8px 0 var(--ink)}
.lightbox button{position:absolute;top:18px;right:22px;font-family:var(--hand);font-size:22px;text-transform:uppercase;background:var(--white);border:2px solid var(--ink);border-radius:999px;padding:4px 14px;cursor:pointer}
/* licensing */
.lic{padding:44px 0 10px;max-width:860px}
.lic h2{font-family:var(--display);font-size:clamp(26px,3.4vw,34px);color:var(--navy);margin:44px 0 10px}
.lic p{margin:0 0 14px}
.lic .lead{font-size:clamp(19px,2.2vw,22px);line-height:1.5}
.rates{width:100%;border-collapse:collapse;margin:14px 0 8px;background:var(--white);border:2px solid var(--ink);box-shadow:6px 6px 0 var(--parch)}
.rates th,.rates td{text-align:left;padding:12px 16px;border-bottom:1px solid var(--parch);vertical-align:top}
.rates tr:last-child td{border-bottom:0}
.rates th{font-family:var(--sans);font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--burgundy);border-bottom:1.5px solid var(--ink)}
.rates td:last-child,.rates th:last-child{text-align:right;white-space:nowrap;font-family:var(--sans);font-weight:700;color:var(--navy);font-variant-numeric:tabular-nums}
.rates td small{display:block;font-size:14.5px;color:#555;margin-top:2px}
.lic .fine{font-size:15px;color:#555}
.lic ul{margin:0 0 14px;padding-left:22px}
.lic li{margin:0 0 6px}
.lic .sample{margin:22px 0 6px}
.lic .sample img{display:block;width:100%;height:auto}
/* next generation form */
.ng-form{margin:22px 0 8px;background:var(--white);border:2px solid var(--ink);border-radius:6px 9px 7px 8px/8px 6px 9px 7px;box-shadow:6px 6px 0 var(--navy);padding:26px 30px}
.ng-form label{display:block;font-family:var(--sans);font-weight:700;font-size:14px;letter-spacing:.03em;color:var(--navy);margin:18px 0 6px}
.ng-form label:first-of-type{margin-top:0}
.ng-form label small{font-weight:400;color:#555;letter-spacing:0}
.ng-form input[type=text],.ng-form input[type=email],.ng-form input[type=url],.ng-form textarea{width:100%;box-sizing:border-box;font:inherit;font-size:17px;padding:10px 12px;border:1.5px solid var(--ink);border-radius:4px;background:var(--paper);color:var(--ink)}
.ng-form textarea{min-height:170px;resize:vertical}
.ng-form input:focus,.ng-form textarea:focus{outline:3px solid var(--parch);outline-offset:1px}
.ng-form .count{font-family:var(--sans);font-size:13px;color:#555;text-align:right;margin-top:4px}
.ng-form .count.over{color:var(--burgundy);font-weight:700}
.ng-form .check{display:flex;gap:12px;align-items:flex-start;margin:20px 0 0;font-size:16px;line-height:1.45}
.ng-form .check input{flex:none;width:20px;height:20px;margin-top:3px;accent-color:var(--navy)}
.ng-form .check span{font-family:inherit;font-weight:400;letter-spacing:0;color:var(--ink)}
.ng-form button{margin-top:22px;font-family:var(--sans);font-weight:700;font-size:15px;letter-spacing:.04em;border:2px solid var(--ink);border-radius:999px;padding:11px 24px;color:var(--paper);background:var(--navy);box-shadow:3px 3px 0 var(--ink);cursor:pointer}
.ng-form button:hover{transform:translate(-1px,-2px);box-shadow:5px 5px 0 var(--ink)}
.ng-form button[disabled]{opacity:.6;cursor:default;transform:none}
.ng-form .err{color:var(--burgundy);font-family:var(--sans);font-size:14px;margin-top:12px}
.ng-form .hp{position:absolute;left:-9999px}
.ng-done{display:none}
.cta{margin:44px 0 8px;background:var(--white);border:2px solid var(--ink);border-radius:6px 9px 7px 8px/8px 6px 9px 7px;box-shadow:6px 6px 0 var(--navy);padding:26px 30px}
.cta h2{margin:0 0 6px}
.cta .btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px}
.cta .btns a{font-family:var(--sans);font-weight:700;font-size:14px;letter-spacing:.04em;text-decoration:none;border:2px solid var(--ink);border-radius:999px;padding:9px 18px;color:var(--ink);background:var(--paper);box-shadow:3px 3px 0 var(--ink);transition:transform .15s,box-shadow .15s}
.cta .btns a:hover{transform:translate(-1px,-2px);box-shadow:5px 5px 0 var(--ink)}
.cta .btns a.primary{background:var(--navy);color:var(--paper)}
.single-nav{display:flex;justify-content:space-between;gap:16px;font-family:var(--sans);font-size:14px;letter-spacing:.06em;padding:26px 0 0}
@media (max-width:760px){
 body{font-size:17px}
 .wrap{padding:0 18px}
 .topbar .wrap{height:48px;font-size:11px;letter-spacing:.12em}
 .topbar nav{gap:14px}
 .topbar a.coffee{font-size:15px;padding:2px 10px 1px}
 .topbar a.coffee .long{display:none}.topbar a.coffee .short{display:inline}
 .topbar a.shop{font-size:15px;padding:2px 10px 1px}
 .topbar a.shop .long{display:none}.topbar a.shop .short{display:inline}
 .mast{padding:30px 0 26px}
 .mast .wrap{grid-template-columns:1fr 34%;gap:8px;align-items:center}
 .mast h1{font-size:clamp(46px,15vw,72px)}
 .mast .sub{font-size:19px}.mast .by{font-size:12.5px;margin-bottom:16px}
 .mast .bubble{font-size:15px;padding:8px 12px}
 .stage>img{max-height:250px}
 .mast .wrap>div:first-child{grid-row:auto}
 .rack{grid-column:1/-1;max-width:none;margin-top:14px}
 .hats{gap:8px}
 .halftone{display:none}
 .bubble{font-size:17px}
 .welcome{padding:32px 0 8px}
 .welcome .wrap{grid-template-columns:90px 1fr;gap:14px;align-items:start}
 .welcome img{width:90px}
 .welcome .bubble{font-size:16px;padding:10px 14px}
 .welcome .bubble:after{left:-14px;top:22px}
 .welcome p.note{font-size:15px}
 .chips{flex-wrap:nowrap;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 10px;-webkit-overflow-scrolling:touch}
 .chips li{scroll-snap-align:start;flex:0 0 auto}
 .strip{padding:36px 0 34px}
 .ep-head{margin-bottom:12px}
 .ep-head h3,.ep-head h1{font-size:28px}
 .frame{padding:5px;box-shadow:4px 4px 0 var(--parch)}
 .panels{grid-template-columns:1fr;gap:6px}
 .panels button:hover{transform:none}
 .strip-foot{flex-direction:column;align-items:stretch;gap:14px}
 .share{justify-content:flex-start;gap:9px}
 .share a,.share button{width:42px;height:42px}
 .share svg{width:18px;height:18px}
 .sharer{flex-basis:100%;margin-bottom:2px}
 footer .wrap{grid-template-columns:1fr;gap:18px}footer img{width:190px}
 .top-btn{right:12px;bottom:12px;font-size:15px;padding:5px 12px}
 .single-nav{flex-direction:column}
 .topbar a.lic-link{display:none}
 .rates th,.rates td{padding:10px 12px}
 .rates td:last-child,.rates th:last-child{white-space:normal}
 .cta{padding:20px 18px;box-shadow:4px 4px 0 var(--navy)}
 .cta .btns a{flex:1 1 100%;text-align:center}
 .promo{grid-template-columns:1fr;gap:14px;padding:20px 18px;box-shadow:4px 4px 0 var(--navy)}
 .promo img{width:84px;height:84px}
 .promo img.talk{width:100%;height:auto}
 .promo .btns a{flex:1 1 100%;text-align:center}
 .lightbox{padding:10px}.lightbox img{max-height:80vh;border-width:2px;box-shadow:4px 4px 0 var(--ink)}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
'''.replace('NOISE', NOISE)

ICONS = {
    'linkedin': '<svg viewBox="0 0 24 24"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/></svg>',
    'x': '<svg viewBox="0 0 24 24"><path d="M17.8 3h3.1l-6.8 7.8L22 21h-6.3l-4.9-6.4L5.2 21H2.1l7.3-8.3L1.8 3h6.4l4.4 5.9zm-1.1 16.2h1.7L7.4 4.7H5.6z"/></svg>',
    'facebook': '<svg viewBox="0 0 24 24"><path d="M14 8.5V6.8c0-.8.2-1.3 1.4-1.3H17V2.3c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2H7.5V12h2.8v9.8H14V12h2.8l.4-3.5z"/></svg>',
    'email': '<svg viewBox="0 0 24 24"><path d="M3 5h18v14H3zm2 2v.5l7 4.6 7-4.6V7zm14 2.9-7 4.6-7-4.6V17h14z"/></svg>',
    'copy': '<svg viewBox="0 0 24 24"><path d="M10.6 13.4a1 1 0 0 1 0-1.4l3-3a3 3 0 0 1 4.2 4.2l-2.5 2.5-1.4-1.4 2.5-2.5a1 1 0 0 0-1.4-1.4l-3 3a1 1 0 0 1-1.4 0zm2.8-2.8a1 1 0 0 1 0 1.4l-3 3a3 3 0 0 1-4.2-4.2l2.5-2.5 1.4 1.4-2.5 2.5a1 1 0 0 0 1.4 1.4l3-3a1 1 0 0 1 1.4 0z"/></svg>',
}

# name, label, width as share of the professor drawing, centre x and y as shares of it, rotation in degrees
HATS = [
    ('halo', 'Angel halo', 0.30, 0.20, 0.180, -12),
    ('horns', 'Devil horns', 0.26, 0.195, 0.222, -12),
    ('stetson', 'Stetson', 0.40, 0.20, 0.188, -12),
    ('mortarboard', 'Mortarboard', 0.34, 0.205, 0.192, -12),
    ('wig', 'Baroque wig', 0.40, 0.20, 0.265, -10),
    ('sunglasses', 'Sunglasses', 0.21, 0.245, 0.245, -14),
]

QUIPS = {3: 'Funding pending. Results also pending.', 6: 'Reviewer Two has requested this space.',
         9: 'Please consult the syllabus.'}


def ep_url(ep):
    return f"{SITE}/under-review/{ep['slug']}/"


def share_bar(ep):
    from urllib.parse import quote
    u = quote(ep_url(ep), safe='')
    t = quote(f"Under Review, episode {ep['n']}: {ep['title']}", safe='')
    head_src = '/under-review/art/share-head.png' if os.path.exists(os.path.join(UR, 'art', 'share-head.png')) else '/under-review/professor-icon.png'
    return (f'<div class="share"><span class="sharer"><img src="{head_src}" alt="" width="48" height="48" loading="lazy" /><span class="mini">Share!</span></span>'
            f'<a href="https://www.linkedin.com/sharing/share-offsite/?url={u}" target="_blank" rel="noopener" aria-label="Share on LinkedIn">{ICONS["linkedin"]}</a>'
            f'<a href="https://twitter.com/intent/tweet?url={u}&amp;text={t}" target="_blank" rel="noopener" aria-label="Share on X">{ICONS["x"]}</a>'
            f'<a href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener" aria-label="Share on Facebook">{ICONS["facebook"]}</a>'
            f'<a href="mailto:?subject={t}&amp;body={u}" aria-label="Share by email">{ICONS["email"]}</a>'
            f'<button type="button" class="copy" data-url="{esc(ep_url(ep))}" aria-label="Copy link">{ICONS["copy"]}</button></div>')


def strip(ep, heading='h3', link=True):
    panels = []
    for i, p in enumerate(ep['panels']):
        w, h = size(p['src'])
        lazy = '' if i < 2 else ' loading="lazy"'
        panels.append(f'<button type="button" class="zoom" aria-label="Enlarge panel {i+1}"><img src="{p["src"]}" width="{w}" height="{h}" alt="{esc(p["alt"])}"{lazy} /></button>')
    title = f'<a href="/under-review/{ep["slug"]}/">{esc(ep["title"])}</a>' if link else esc(ep['title'])
    trans = ''.join(f'<li>{esc(p["alt"])}</li>' for p in ep['panels'])
    return f'''<article class="strip" id="{ep['slug']}">
  <div class="ep-head"><div><div class="ep-no">Episode {ep['n']:03d}</div><{heading}>{title}</{heading}></div></div>
  <div class="frame"><div class="panels">{''.join(panels)}</div></div>
  <div class="strip-foot"><details class="transcript"><summary>Read the transcript</summary><ol>{trans}</ol></details>{share_bar(ep)}</div>
</article>'''


SHOP = 'https://eric-vaz-shop.fourthwall.com/'
DISCLAIMER = ('Under Review is satire. The professor, his colleagues and every situation in these strips are fictional, '
              'and any resemblance to real people, journals, committees or institutions is coincidental. '
              'The views expressed are my own and do not represent my employer or any journal '
              'or organization I am affiliated with. '
              '&copy; 2026 Eric Vaz. All rights reserved.')

SCRIPT = '''<div class="lightbox" id="lb" role="dialog" aria-modal="true" aria-label="Enlarged panel"><button type="button" id="lbx">Close</button><img alt="" id="lbi" /></div>
<div class="toast" id="toast" role="status">Successfully disseminated.</div>
<a href="#top" class="top-btn" id="topbtn">Revise and return &uarr;</a>
<script>
(function(){
 var lb=document.getElementById('lb'),lbi=document.getElementById('lbi');
 document.querySelectorAll('.zoom').forEach(function(b){b.addEventListener('click',function(){var i=b.querySelector('img');lbi.src=i.src;lbi.alt=i.alt;lb.classList.add('open');document.getElementById('lbx').focus();});});
 function close(){lb.classList.remove('open');}
 lb.addEventListener('click',function(e){if(e.target===lb||e.target.id==='lbx')close();});
 document.addEventListener('keydown',function(e){if(e.key==='Escape')close();});
 var t=document.getElementById('toast');
 document.querySelectorAll('.copy').forEach(function(b){b.addEventListener('click',function(){var u=b.getAttribute('data-url');(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).catch(function(){window.prompt('Copy this link',u);}).then(function(){t.classList.add('show');setTimeout(function(){t.classList.remove('show');},1800);});});});
 var stage=document.getElementById('stage');
 if(stage){
  var worn={};
  function btnFor(n){return document.querySelector('.hat-btn[data-hat="'+n+'"]');}
  function inStage(x,y){var r=stage.getBoundingClientRect();return x>=r.left-20&&x<=r.right+20&&y>=r.top-60&&y<=r.bottom;}
  function put(b,cx,cy){
   var n=b.dataset.hat,el=worn[n];
   if(!el){el=document.createElement('img');el.src=b.querySelector('img').src;el.alt='';el.className='worn';el.draggable=false;el.dataset.hat=n;stage.appendChild(el);worn[n]=el;startDrag(el,true);}
   el.style.width=(parseFloat(b.dataset.w)*100)+'%';el.style.left=(cx*100)+'%';el.style.top=(cy*100)+'%';el.style.setProperty('--r',b.dataset.r+'deg');
   el.classList.remove('pop');void el.offsetWidth;el.classList.add('pop');b.classList.add('on');
  }
  function remove(n){if(worn[n]){worn[n].remove();delete worn[n];var b=btnFor(n);if(b)b.classList.remove('on');}}
  function frac(x,y){var r=stage.getBoundingClientRect();return [(x-r.left)/r.width,(y-r.top)/r.height];}
  function drag(e,src,onDrop){
   var sx=e.clientX,sy=e.clientY,moved=false,g=null;
   function mv(ev){if(!moved&&Math.hypot(ev.clientX-sx,ev.clientY-sy)>6){moved=true;g=document.createElement('img');g.src=src.src||src.querySelector('img').src;g.className='ghost';g.style.width=Math.max(60,(src.getBoundingClientRect().width))+'px';document.body.appendChild(g);if(src.classList.contains('worn'))src.style.visibility='hidden';}
    if(g){g.style.left=ev.clientX+'px';g.style.top=ev.clientY+'px';}}
   function up(ev){document.removeEventListener('pointermove',mv);document.removeEventListener('pointerup',up);document.removeEventListener('pointercancel',up);if(g)g.remove();onDrop(moved,ev.clientX,ev.clientY);}
   document.addEventListener('pointermove',mv);document.addEventListener('pointerup',up);document.addEventListener('pointercancel',up);
  }
  function startDrag(el){el.addEventListener('pointerdown',function(e){e.preventDefault();drag(e,el,function(moved,x,y){el.style.visibility='';if(!moved)return;if(inStage(x,y)){var f=frac(x,y);el.style.left=(f[0]*100)+'%';el.style.top=(f[1]*100)+'%';}else remove(el.dataset.hat);});});}
  document.querySelectorAll('.hat-btn').forEach(function(b){
   b.addEventListener('pointerdown',function(e){e.preventDefault();drag(e,b,function(moved,x,y){
    if(!moved){if(worn[b.dataset.hat])remove(b.dataset.hat);else put(b,parseFloat(b.dataset.cx),parseFloat(b.dataset.cy));return;}
    if(inStage(x,y)){var f=frac(x,y);put(b,f[0],f[1]);}});});
   b.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();if(worn[b.dataset.hat])remove(b.dataset.hat);else put(b,parseFloat(b.dataset.cx),parseFloat(b.dataset.cy));}});
  });
  var rs=document.getElementById('hatReset');if(rs)rs.addEventListener('click',function(){Object.keys(worn).forEach(remove);});
 }
 var tb=document.getElementById('topbtn');window.addEventListener('scroll',function(){tb.classList.toggle('show',window.scrollY>900);},{passive:true});
})();
</script>'''


def head(title, desc, url, image):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<meta name="author" content="Eric Vaz" />
<link rel="canonical" href="{url}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{url}" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:site_name" content="Eric Vaz" />
<meta property="og:image" content="{image}" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="627" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{esc(title)}" />
<meta name="twitter:description" content="{esc(desc)}" />
<meta name="twitter:image" content="{image}" />
<link rel="icon" href="/under-review/professor-icon.png" />
{FONTS}
<style>{CSS}</style>
{CLARITY}
</head>'''


def topbar():
    return ('<div class="topbar" id="top"><div class="wrap"><a href="/">Eric Vaz &middot; Home</a>'
            '<nav><a href="/under-review/archive/">Archive</a><a href="/under-review/#about">About</a><a class="lic-link" href="/under-review/licensing/">Licensing</a>'
            f'<a class="shop" href="{SHOP}" target="_blank" rel="noopener"><span aria-hidden="true">&#128085;</span><span class="long">Buy the t-shirt</span><span class="short">Shop</span></a>'
            '<a class="coffee" href="https://buymeacoffee.com/ericvaz" target="_blank" rel="noopener">'
            '<span aria-hidden="true">&#9749;</span><span class="long">Buy the professor a coffee</span><span class="short">Coffee</span></a></nav></div></div>')


def footer():
    img = '<img src="/under-review/art/footer.png" alt="The professor asleep at his desk on a stack of papers" loading="lazy" />' if ART['footer'] else '<div></div>'
    return f'''<footer id="about"><div class="wrap">{img}<div>
<h4>Under Review</h4>
<p>A comic strip about academic life, by Eric Vaz. Have a moment that deserves a strip? <a href="mailto:noronhavaz@gmail.com?subject=Under%20Review%20idea">Send it to me</a>. I keep sources anonymous.</p>
<p class="disclaimer">{DISCLAIMER} <a href="/under-review/about/">About and legal</a>.</p>
<div class="links"><a href="{SHOP}" target="_blank" rel="noopener">&#128085; Under Review shop</a><a href="https://buymeacoffee.com/ericvaz" target="_blank" rel="noopener">&#9749; Buy the professor a coffee</a><a href="/under-review/licensing/">Licensing and commissions</a><a href="/">ericvaz.com</a><a href="/under-review/archive/">All episodes</a><a href="#top">Back to top</a></div>
</div></div></footer>'''


def build_index():
    latest = EPS[-1]
    og = f"{SITE}/under-review/og.jpg"
    desc = 'Under Review, a comic strip about the absurdities of academic life, by Eric Vaz.'
    hats = [h for h in HATS if os.path.exists(os.path.join(UR, 'art', 'hats', h[0] + '.png'))]
    rack = ''
    if hats:
        btns = ''.join(f'<button type="button" class="hat-btn" data-hat="{n}" data-w="{w}" data-cx="{cx}" data-cy="{cy}" data-r="{r}" aria-label="{esc(label)}" title="{esc(label)}">'
                       f'<img src="/under-review/art/hats/{n}.png" alt="" draggable="false" /></button>' for n, label, w, cx, cy, r in hats)
        rack = (f'<div class="rack" aria-label="Dress the professor"><div class="rack-head"><span class="rack-label">Dress the professor!</span>'
                f'<button type="button" class="hat-reset" id="hatReset">Reset</button></div><div class="hats">{btns}</div>'
                f'<p class="rack-hint">Tap a hat, or drag it onto his head. Drag it away to take it off.</p></div>')
    mast_art = ('<div class="art"><div class="stage" id="stage"><img src="/under-review/art/masthead-duo.png" alt="The professor holding a manuscript, looking up at Dr. Eric Vaz, who stands a foot taller with a hand on his shoulder and gives a thumbs up" draggable="false" /></div></div>'
                + rack if ART['masthead'] else '<div class="art"></div>')
    welcome_img = ('<img src="/under-review/art/welcome.png" alt="The professor welcoming readers" />'
                   if ART['welcome'] else '<img src="/under-review/professor-icon.png" alt="" />')
    chips = ''.join(f'<li><a href="#{e["slug"]}"><b>{e["n"]:03d}</b>{esc(e["title"])}</a></li>' for e in reversed(EPS))
    promo = ('<aside class="promo" aria-label="Invite Eric to speak">'
             '<img class="talk" src="/under-review/art/time-to-talk.jpg" alt="Two panels. Dr. Eric Vaz leans back with his feet on the desk while the professor fans him with a paper. Then Eric heads for the door with his briefcase: Alright, Prof, time to go talk! The professor, still fanning: Good luck, Eric!" width="1600" height="800" loading="lazy" />'
             '<img src="/under-review/art/share-head.png" alt="" width="120" height="120" />'
             '<div><h3>Enjoying Under Review?</h3>'
             '<p>Wear the joke: the Under Review shirts, including a Christmas collection, are printed to order and shipped to you. The professor in the strip is fictional. His author, Dr. Eric Vaz, is real and speaks on academic life, '
             'peer review, neurodivergence, hyperfocus, and the future of work, for universities, conferences, and organizations.</p>'
             f'<div class="btns"><a class="shop" href="{SHOP}" target="_blank" rel="noopener">&#128085; Buy the Under Review t-shirt</a>'
             '<a class="primary" href="https://calendly.com/eric-terrasignal/speaking-workshop-inquiry" target="_blank" rel="noopener">Invite Eric to speak</a>'
             '<a href="/speaking/">Speaking topics</a>'
             '<a href="/under-review/licensing/">License or commission a strip</a>'
             '<a class="bmc" href="https://buymeacoffee.com/ericvaz" target="_blank" rel="noopener">&#9749; Buy the professor a coffee</a></div></div></aside>')
    body = []
    for e in reversed(EPS):
        body.append(strip(e))
        if e is EPS[-1]:
            body.append(promo)
        if e['n'] in QUIPS:
            body.append(f'<div class="between"><span class="bubble">{esc(QUIPS[e["n"]])}</span></div>')
    archive = ('<div class="archive"><img src="/under-review/art/archive.png" alt="The professor peering over a tall pile of manuscripts" loading="lazy" />'
               '<div class="between"><span class="bubble">That is every episode so far. The rest are still under review.</span></div></div>'
               if ART['archive'] else '')
    thumbs = ''.join(
        f'<li><a href="/under-review/{e["slug"]}/"><img src="{e["panels"][0]["src"]}" alt="" loading="lazy" /><b>{e["n"]:03d}</b>{esc(e["title"])}</a></li>'
        for e in list(reversed(EPS))[1:4])
    page = f'''{head('Under Review, a comic strip by Eric Vaz', desc, SITE + '/under-review/', og)}
<body>
{topbar()}
<header class="mast slim"><div class="wrap"><div>
<h1><img src="/under-review/art/title.png" alt="Under Review" width="1400" height="300" /></h1>
<p class="sub">The absurdities of academic life.</p>
<p class="by">A comic strip by Eric Vaz</p>
</div></div></header>
<main class="wrap" id="latest">
{strip(latest, heading='h2')}
</main>
<section class="index"><div class="wrap"><h2>Earlier episodes</h2><ul class="thumbs">{thumbs}</ul>
<p class="more"><a href="/under-review/archive/">All {len(EPS)} episodes</a><a class="hot" href="/under-review/next-generation/">Students and graduates: get featured, free</a></p></div></section>
<section class="play"><div class="wrap">{mast_art}</div></section>
{footer()}
{SCRIPT}
</body>
</html>
'''
    open(os.path.join(UR, 'index.html'), 'w').write(page)

    d = os.path.join(UR, 'archive')
    os.makedirs(d, exist_ok=True)
    page = f'''{head('Every episode of Under Review, by Eric Vaz', desc, SITE + '/under-review/archive/', og)}
<body>
{topbar()}
<header class="mast" style="padding:34px 0 26px"><div class="wrap" style="grid-template-columns:1fr"><div>
<div class="kicker"><a href="/under-review/" style="color:inherit;text-decoration:none">Under Review</a> &middot; Archive</div>
<h1 style="font-size:clamp(40px,6.4vw,72px);margin:.18em 0 .1em">Every episode</h1>
<p class="sub">{len(EPS)} episodes and counting, newest first.</p>
</div></div></header>
<section class="index"><div class="wrap"><h2>Previously published findings</h2><ul class="chips">{chips}</ul></div></section>
<main class="wrap" id="episodes">
{''.join(body)}
{archive}
</main>
{footer()}
{SCRIPT}
</body>
</html>
'''
    open(os.path.join(d, 'index.html'), 'w').write(page)


def build_episode(ep, prev, nxt):
    d = os.path.join(UR, ep['slug'])
    os.makedirs(d, exist_ok=True)
    og = og_image(ep)
    desc = ep.get('desc') or f"Episode {ep['n']} of Under Review, a comic strip about academic life by Eric Vaz."
    nav = '<div class="single-nav">'
    nav += f'<a href="/under-review/{prev["slug"]}/">&larr; Episode {prev["n"]}: {esc(prev["title"])}</a>' if prev else '<span></span>'
    nav += f'<a href="/under-review/{nxt["slug"]}/">Episode {nxt["n"]}: {esc(nxt["title"])} &rarr;</a>' if nxt else '<a href="/under-review/archive/">All episodes &rarr;</a>'
    nav += '</div>'
    page = f'''{head(f"{ep['title']}, Under Review episode {ep['n']}, by Eric Vaz", desc, ep_url(ep), og)}
<body>
{topbar()}
<header class="mast" style="padding:34px 0 26px"><div class="wrap" style="grid-template-columns:1fr"><div>
<div class="kicker"><a href="/under-review/" style="color:inherit;text-decoration:none">Under Review</a> &middot; A comic strip by Eric Vaz</div>
</div></div></header>
<main class="wrap">
{strip(ep, heading='h1', link=False)}
{nav}
<p style="text-align:center;margin:40px 0 0"><a href="/under-review/" class="bubble" style="text-decoration:none;color:var(--ink)">Read every episode</a></p>
</main>
{footer()}
{SCRIPT}
</body>
</html>
'''
    open(os.path.join(d, 'index.html'), 'w').write(page)

ENQUIRY = 'mailto:noronhavaz@gmail.com?subject=Under%20Review%20licensing%20enquiry'

LICENCES = [
    ('A single strip', 'One existing strip for a presentation, a newsletter issue, or an event.', 'from $150'),
    ('Department, centre, or faculty association', 'Twelve strips a year for your newsletter, website, and internal communications.', '$750 a year'),
    ('Department, centre, or faculty association, every strip', 'All 52 weekly strips, delivered each Wednesday.', '$1,500 a year'),
    ('Campus-wide', 'Every strip, for any unit of one university or college.', '$2,500 a year'),
    ('National association or several institutions', 'Every strip, for your publications and your members.', 'from $4,000 a year'),
    ('Publisher or company', 'Every strip, for your editorial and internal channels.', 'from $5,000 a year'),
]

COMMISSIONS = [
    ('A strip for your association or conference', 'An original four-panel strip on your theme, yours to print, project, and share.', '$1,500'),
    ('A strip for your company', 'An original four-panel strip for your campaign, newsletter, or event.', '$2,500'),
    ('A three-strip campaign', 'Three original strips that run as a series.', 'from $4,000'),
]


def rate_table(caption, rows):
    body = ''.join(f'<tr><td>{esc(a)}<small>{esc(b)}</small></td><td>{esc(c)}</td></tr>' for a, b, c in rows)
    return f'<table class="rates"><thead><tr><th scope="col">{esc(caption)}</th><th scope="col">Fee (CAD)</th></tr></thead><tbody>{body}</tbody></table>'


def build_licensing():
    d = os.path.join(UR, 'licensing')
    os.makedirs(d, exist_ok=True)
    url = SITE + '/under-review/licensing/'
    desc = ('License Under Review, the weekly comic strip about academic life, for your newsletter, association, '
            'or campus, or commission an original strip for your conference or organization.')
    welcome_img = ('<img src="/under-review/art/welcome.png" alt="The professor welcoming readers" />'
                   if ART['welcome'] else '<img src="/under-review/professor-icon.png" alt="" />')
    page = f"""{head('License or commission Under Review, by Eric Vaz', desc, url, SITE + '/under-review/og.jpg')}
<body>
{topbar()}
<header class="mast" style="padding:34px 0 26px"><div class="wrap" style="grid-template-columns:1fr"><div>
<div class="kicker"><a href="/under-review/" style="color:inherit;text-decoration:none">Under Review</a> &middot; Licensing and commissions</div>
<h1 style="font-size:clamp(40px,6.4vw,72px);margin:.18em 0 .1em">License or commission Under Review</h1>
<p class="sub">Reprint the strip, or have one drawn for your organization.</p>
</div></div></header>
<section class="welcome"><div class="wrap">{welcome_img}<div>
<span class="bubble">Reprints are available. No second round of review is required.</span>

</div></div></section>
<main class="wrap"><div class="lic">
<div class="frame sample"><img src="/under-review/samples/revise-and-resubmit.jpg" width="1442" height="1092" alt="Under Review, episode 1, Revise and Resubmit: the professor explains that the secret to an academic career is persistence, through rejection after rejection, until a paper is published and he celebrates by writing another one." loading="lazy" /></div>
<p class="fine">Episode 1, Revise and Resubmit. <a href="/under-review/">Read every episode</a>.</p>

<h2>Licences</h2>
<p>A licence lets you reprint existing strips in the channels you name. Strips arrive by email, in print and digital formats.</p>
{rate_table('Licence', LICENCES)}
<p class="fine">Fees are in Canadian dollars, plus applicable taxes. Non-profit academic publications can ask about editorial rates and a short trial.</p>

<h2>Commissions</h2>
<p>A commissioned strip is written and drawn for you, on your theme, with the same professor and the same pen-and-ink look.</p>
{rate_table('Commission', COMMISSIONS)}
<p class="fine">Each commission includes one round of revisions and the usage we agree on. A 50% deposit confirms the work. Advertising use is quoted separately.</p>

<h2>What a licence covers</h2>
<ul>
<li>Reproduction is non-exclusive and limited to the channels named in the agreement.</li>
<li>Each strip carries the credit &ldquo;Under Review by Eric Vaz&rdquo; and a link to the series.</li>
<li>Copyright, the characters, and the Under Review name stay with me.</li>
<li>Merchandise, advertising, changes to the artwork, and passing strips to third parties need a separate agreement.</li>
</ul>

<h2>Talks</h2>
<p>I also give talks, and a talk can come with a strip drawn for your event. See the <a href="/speaking/">speaking topics</a>.</p>

<div class="cta">
<h2>Start with an email</h2>
<p>Tell me who your readers are, where the strip would run, and how often. I reply with a short agreement and an invoice.</p>
<div class="btns"><a class="primary" href="{ENQUIRY}">Email me about a licence</a><a href="/under-review/">Read the strip</a></div>
</div>

<p class="fine" style="margin-top:30px">Under Review is my own work, offered through my private practice. The strips are written by me and illustrated with AI assistance. I do not license or sell to students in my courses or to authors whose manuscripts I am handling as an editor.</p>
</div></main>
{footer()}
{SCRIPT}
</body>
</html>
"""
    open(os.path.join(d, 'index.html'), 'w').write(page)


NG_FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSefnZRyULxjCtBv4z_soWRUwYzLdo_kkbpTOE6yig-fU93yTw/formResponse'
NG_CONSENT = 'v3 2026-12-11 AI tools, LinkedIn photo only'


def build_next_generation():
    d = os.path.join(UR, 'next-generation')
    os.makedirs(d, exist_ok=True)
    url = SITE + '/under-review/next-generation/'
    desc = ('Under Review: The Next Generation features a student or recent graduate looking for their next step, '
            'with a personal cartoon and an introduction to the readers of the strip. Applying is free.')
    page = f"""{head('Under Review: The Next Generation', desc, url, SITE + '/under-review/art/next-generation.jpg')}
<body>
{topbar()}
<header class="mast" style="padding:34px 0 26px"><div class="wrap" style="grid-template-columns:1fr"><div>
<div class="kicker"><a href="/under-review/" style="color:inherit;text-decoration:none">Under Review</a> &middot; The Next Generation</div>
<h1 style="font-size:clamp(40px,6.4vw,72px);margin:.18em 0 .1em">Let us get you noticed</h1>
<p class="sub">Talent should not need a 47-page CV to get noticed.</p>
<p style="margin:18px 0 0"><a href="#apply" style="font-family:var(--sans);font-weight:700;font-size:15px;letter-spacing:.04em;text-decoration:none;border:2px solid var(--ink);border-radius:999px;padding:10px 22px;color:var(--paper);background:var(--navy);box-shadow:3px 3px 0 var(--ink);display:inline-block">Apply, it is free</a></p>
</div></div></header>
<main class="wrap"><div class="lic">
<div class="frame sample"><img src="/under-review/art/next-generation.jpg" width="1448" height="1086" alt="The professor tells a student holding a one-page CV, beside a towering stack of paper, that talent should not need a 47-page CV to get noticed. He then makes a heart with his hands and says: one talent every month, let us get you noticed." /></div>
<p class="lead" style="margin-top:26px">Each month I pick one student or recent graduate, draw them as an Under Review cartoon, and introduce them to my readers. My posts drew more than 170,000 views on LinkedIn in the past four weeks, and one episode passed 130,000 within two days.</p>
<p>This is a pilot, with one person a month in January, February, and March 2027. It goes weekly if it works.</p>

<h2>How it works</h2>
<ul>
<li>Fill in the form and tell me, in up to 200 words, why I should feature you.</li>
<li>I choose one person a month, for what they have done, how they tell it, and what they want next.</li>
<li>I draw the cartoon from your LinkedIn photo. You upload nothing.</li>
<li>You approve the cartoon and the text before anything is posted.</li>
<li>The feature runs here and on LinkedIn, with a link to your profile.</li>
</ul>
<p>Applying is free, and so is being featured. Open to undergraduates, graduate students, postdoctoral fellows, and graduates of the last two years, in any field and any country. You must be 18 or older.</p>

<h2 id="apply">Apply</h2>
<form class="ng-form" id="ngf" action="{NG_FORM}" method="post" target="ngsink" novalidate>
<label for="ng1">Full name</label>
<input type="text" id="ng1" name="entry.101183980" required maxlength="120" autocomplete="name" />
<label for="ng2">Email address <small>(only used to reply to you)</small></label>
<input type="email" id="ng2" name="entry.805959046" required maxlength="160" autocomplete="email" />
<label for="ng3">University and field of study</label>
<input type="text" id="ng3" name="entry.335205206" required maxlength="200" />
<label for="ng4">LinkedIn profile <small>(the full link)</small></label>
<input type="url" id="ng4" name="entry.1141207771" required maxlength="300" placeholder="https://www.linkedin.com/in/" />
<label for="ng5">What kind of work are you looking for?</label>
<input type="text" id="ng5" name="entry.1805969750" required maxlength="300" />
<label for="ng6">Why should Under Review feature you? <small>(up to 200 words)</small></label>
<textarea id="ng6" name="entry.586325945" required></textarea>
<div class="count" id="ngc">0 of 200 words</div>
<label class="check"><input type="checkbox" id="ng7" required /><span>I am 18 or older. By applying, I give Eric Vaz permission, if I am selected, to use AI tools to create my cartoon from my LinkedIn profile photograph, to write a short profile from this application, and to edit both. Only my profile photograph is used for the drawing, and only to capture my likeness and expression. Nothing is published until I approve it. Once I approve, Under Review may publish the cartoon, my name, the profile, and my LinkedIn link on this website and on its social media channels.</span></label>
<input type="hidden" name="entry.109249950" id="ng8" value="" />
<input class="hp" type="text" id="ng9" tabindex="-1" autocomplete="off" aria-hidden="true" />
<div class="err" id="nge" role="alert"></div>
<button type="submit" id="ngb">Send my application</button>
</form>
<iframe name="ngsink" id="ngsink" title="Form submission" style="display:none"></iframe>
<div class="cta ng-done" id="ngd" role="status">
<h2>Application received</h2>
<p>Thank you. I read every application myself. If you are selected, I will write to the email address you gave.</p>
<div class="btns"><a class="primary" href="/under-review/">Read the strip</a></div>
</div>

<h2>Your information</h2>
<ul>
<li>Only I read your application, and it is never published.</li>
<li>I use a LinkedIn photo only for the person selected, only to draw the cartoon. I keep no copy once it is approved.</li>
<li>Applications not selected are deleted after twelve months, or sooner if you ask.</li>
<li>If you are featured and want it taken down, I remove it from this site and my own channels. Copies shared by others may stay online.</li>
</ul>

<p class="fine" style="margin-top:30px">This is my own project and is not affiliated with or endorsed by any university. A feature is not a job offer or a promise of employment. I do not feature students in my courses or under my supervision.</p>
</div></main>
{footer()}
{SCRIPT}
<script>
(function(){{
var f=document.getElementById('ngf'),t=document.getElementById('ng6'),c=document.getElementById('ngc'),e=document.getElementById('nge'),b=document.getElementById('ngb'),sent=false;
function words(){{var v=t.value.trim();return v?v.split(/\\s+/).length:0}}
t.addEventListener('input',function(){{var n=words();c.textContent=n+' of 200 words';c.className='count'+(n>200?' over':'')}});
f.addEventListener('submit',function(ev){{
 e.textContent='';
 var bad='';
 ['ng1','ng2','ng3','ng4','ng5','ng6'].forEach(function(id){{if(!bad&&!document.getElementById(id).value.trim())bad='Please fill in every field.'}});
 if(!bad&&!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(document.getElementById('ng2').value.trim()))bad='Please check your email address.';
 if(!bad&&!/linkedin\\.com\\//i.test(document.getElementById('ng4').value))bad='Please paste the full link to your LinkedIn profile.';
 if(!bad&&words()>200)bad='Please keep your answer to 200 words.';
 if(!bad&&!document.getElementById('ng7').checked)bad='Please tick the consent box.';
 if(bad||document.getElementById('ng9').value){{ev.preventDefault();e.textContent=bad;return}}
 document.getElementById('ng8').value='Agreed, {NG_CONSENT}, '+new Date().toISOString();
 sent=true;b.disabled=true;b.textContent='Sending';
}});
document.getElementById('ngsink').addEventListener('load',function(){{
 if(!sent)return;f.style.display='none';var d=document.getElementById('ngd');d.style.display='block';d.scrollIntoView({{behavior:'smooth',block:'center'}});
}});
}})();
</script>
</body>
</html>
"""
    open(os.path.join(d, 'index.html'), 'w').write(page)


# Stripe payment links; while one is empty its button falls back to an email enquiry
PAY_SPOTLIGHT = ''
PAY_STRIP = ''
STUDIO = [
    ('A personal cartoon', 'One person in one panel, ready to print and frame.', '$295'),
    ('A personal four-panel strip', 'A funny true story about one person, in four panels.', '$595'),
    ('A date of your choice', 'Delivery is normally the next open week. A set date, such as a convocation, adds 25%.', '+25%'),
]


def build_studio():
    d = os.path.join(UR, 'studio')
    os.makedirs(d, exist_ok=True)
    url = SITE + '/under-review/studio/'
    desc = ('Commission a personal Under Review cartoon or a four-panel strip about a graduate, a colleague, '
            'a supervisor, or yourself, drawn by Eric Vaz.')
    enquiry = ENQUIRY.replace('licensing%20enquiry', 'personal%20cartoon')
    def pay(link, label, subject):
        mail = enquiry.replace('personal%20cartoon', subject)
        return f'<a class="primary" href="{link}">{label}</a>' if link else f'<a class="primary" href="{mail}">{label}</a>'
    page = f"""{head('Under Review Studio: personal cartoons and strips', desc, url, SITE + '/under-review/og.jpg')}
<body>
{topbar()}
<header class="mast" style="padding:34px 0 26px"><div class="wrap" style="grid-template-columns:1fr"><div>
<div class="kicker"><a href="/under-review/" style="color:inherit;text-decoration:none">Under Review</a> &middot; Studio</div>
<h1 style="font-size:clamp(40px,6.4vw,72px);margin:.18em 0 .1em">Put someone in the strip</h1>
<p class="sub">A cartoon or a full strip as a gift, for a graduation, a defence, a retirement, or a new hire.</p>
</div></div></header>
<main class="wrap"><div class="lic">
<p class="lead">The person is drawn in the same pen-and-ink style as the weekly strip, with AI-assisted illustration that I direct and finish myself. The piece is theirs to print, frame, and share.</p>
{rate_table('Personal commission', STUDIO)}
<p class="fine">Fees are in Canadian dollars, plus applicable taxes. I take one cartoon and one strip a week, booked in the order payments arrive.</p>

<h2>How it works</h2>
<ul>
<li>You pay to book the next open place, then send a photograph and a few lines about the person. For a strip, send the story too.</li>
<li>I send the drawing for approval. One round of changes is included.</li>
<li>You get print and screen files.</li>
<li>If I cannot take the work, I refund you in full.</li>
</ul>

<div class="cta">
<h2>Book a place</h2>
<p>{'Payment is by card through Stripe. I write to you within two working days to collect the photograph and the details.' if PAY_SPOTLIGHT and PAY_STRIP else 'Email me the occasion and the date. I reply within two working days with the next open place and a payment link.'}</p>
<div class="btns">{pay(PAY_SPOTLIGHT, 'Book a cartoon, $295', 'personal%20cartoon')}{pay(PAY_STRIP, 'Book a strip, $595', 'personal%20strip')}</div>
</div>

<h2>Ordering for an organization?</h2>
<p>A strip for a graduating class, an award, or a conference needs an organizational licence. See <a href="/under-review/licensing/">licensing and commissions</a>.</p>

<p class="fine" style="margin-top:30px">A personal commission is a gift or a keepsake, with no promotion on my channels. <a href="/under-review/next-generation/">The Next Generation</a> is separate, free, chosen on merit, and cannot be bought. The personal-use licence covers printing and sharing by the buyer and the person drawn. Advertising and merchandise need a separate agreement. Under Review is my own work, offered through my private practice. I do not take commissions from students in my courses or under my supervision.</p>
</div></main>
{footer()}
{SCRIPT}
</body>
</html>
"""
    open(os.path.join(d, 'index.html'), 'w').write(page)


def build_about():
    d = os.path.join(UR, 'about')
    os.makedirs(d, exist_ok=True)
    url = SITE + '/under-review/about/'
    desc = 'About Under Review, the comic strip by Eric Vaz: ownership, copyright, fictional characters, and whose views these are.'
    page = f"""{head('About Under Review and legal notice', desc, url, SITE + '/under-review/og.jpg')}
<body>
{topbar()}
<header class="mast" style="padding:34px 0 26px"><div class="wrap" style="grid-template-columns:1fr"><div>
<div class="kicker"><a href="/under-review/" style="color:inherit;text-decoration:none">Under Review</a> &middot; About</div>
<h1 style="font-size:clamp(40px,6.4vw,72px);margin:.18em 0 .1em">About</h1>
<p class="sub">Who makes the strip, why, and the small print.</p>
</div></div></header>
<main class="wrap"><div class="lic">
<img src="/under-review/art/professor-heart.jpg" width="650" height="511" alt="The professor smiling and making a heart with his hands" style="display:block;width:min(100%,360px);height:auto;margin:0 auto 6px;mix-blend-mode:multiply" />
<h2 style="margin-top:14px">Hello</h2>
<p class="lead">I'm Eric Vaz, Comedian-in-Chief of Under Review.</p>
<p>I started this strip during a hard stretch in my own academic life, and found that a smile, a laugh, and a little hope did more for me than most remedies.</p>
<p>I love academia, the generous people in it, and the joy of learning something new. Under Review teases a world I care about.</p>
<p>I am also autistic. I tend to notice what others take for granted, and many of these strips begin with exactly those observations.</p>
<p>I hope they make you smile, remind you that you are in good company, and brighten someone else's day.</p>
<p><em>Support neurodivergence. Give your students hope and the opportunity to grow. Always.</em></p>

<h2>The small print</h2>
<p>Under Review is a comic strip about academic life, written and published by Eric Vaz. It is a personal creative project.</p>

<h2>Ownership and copyright</h2>
<p>&copy; 2026 Eric Vaz. All rights reserved. The Under Review name and title lettering, the Professor and the other characters, the scripts, the strips, and the contents of this website belong to Eric Vaz.</p>
<ul>
<li>You are welcome to share a link to any strip, or to repost a whole, unaltered strip on social media with the credit &ldquo;Under Review by Eric Vaz&rdquo; and a link to this site.</li>
<li>Any other use needs my written permission. That includes reprinting in a publication, newsletter, or presentation, commercial or promotional use, merchandise, editing or adapting a strip or a character, and use in training or building software or artificial intelligence systems.</li>
<li>Licences are described on the <a href="/under-review/licensing/">licensing</a> page.</li>
</ul>

<h2>Fiction and satire</h2>
<p>Under Review is a work of satire and fiction. The Professor, his colleagues, his students, and every name, journal, committee, institution, and event in the strips are invented. Any resemblance to actual persons, living or dead, or to actual organizations or events is coincidental and unintended.</p>
<p>There are two exceptions. I sometimes appear in the strip as a cartoon of myself, and people featured in <a href="/under-review/next-generation/">The Next Generation</a> or drawn on commission are real people who are shown with their consent.</p>

<h2>Views and affiliation</h2>
<p>The opinions and content on this website are mine alone. They do not represent the views of my employer, or of any university, journal, publisher, professional association, or other organization I work with or belong to. Under Review is not affiliated with, sponsored by, or endorsed by any of them, and it is produced on my own time and with my own resources.</p>

<h2>How the strips are made</h2>
<p>The characters, the writing, and the ideas are my own. I use digital tools, including artificial intelligence, to help illustrate, animate, and refine the strips, and I direct and edit every one.</p>

<h2>No advice, no warranty</h2>
<p>The strips are humour. Nothing on this website is professional, academic, legal, or career advice, and the website is provided as it is, without warranties of any kind. Links to other websites are offered for convenience, and I am not responsible for their content.</p>

<h2>Corrections and removal</h2>
<p>If you believe something here infringes your rights or concerns you personally, <a href="{ENQUIRY.replace('licensing%20enquiry', 'notice')}">write to me</a> and I will look at it promptly.</p>

<p class="fine" style="margin-top:30px">This notice is governed by the laws of Ontario and the federal laws of Canada that apply there. Last updated December 2026.</p>
</div></main>
{footer()}
{SCRIPT}
</body>
</html>
"""
    open(os.path.join(d, 'index.html'), 'w').write(page)


if __name__ == '__main__':
    for i, e in enumerate(EPS):
        build_episode(e, EPS[i - 1] if i else None, EPS[i + 1] if i + 1 < len(EPS) else None)
    build_index()
    build_licensing()
    build_next_generation()
    build_studio()
    build_about()
    print('built', len(EPS), 'episodes; art:', ART)
