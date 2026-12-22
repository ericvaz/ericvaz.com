#!/usr/bin/env python3
"""Build the standalone Under Review site for underreviewcomic.com.

Run build-under-review.py first. This script copies the pages it wrote under
/under-review/ to the root of a second site, rewrites the links, and adds a
subscribe block, an RSS feed, a sitemap and the CNAME file. It then replaces
those pages in this repo with redirects to the new site, so always run both
scripts together.

    python3 build-under-review.py && python3 build-comic-site.py
"""
import datetime
import html
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
UR = os.path.join(ROOT, 'under-review')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(ROOT), 'underreviewcomic.com')
DOMAIN = 'underreviewcomic.com'
NEW = 'https://' + DOMAIN
OLD = 'https://ericvaz.com'

# Set this to the form address of the mailing-list service once one exists
# (the form must accept a field called "email"). While it is empty, the
# block offers the RSS feed and LinkedIn instead of an email box.
SUBSCRIBE_ACTION = ''
# The Substack sign-up form, shown in a frame when set.
SUBSTACK = 'https://underreviewcomic.substack.com'
LINKEDIN = 'https://www.linkedin.com/in/ericnvaz/'
JUMP_CSS = ('<style>.jump{border-bottom:1.5px solid var(--ink);background:var(--white)}'
            '.jump .wrap{display:flex;flex-wrap:wrap;gap:8px 10px;justify-content:center;padding-top:10px;padding-bottom:10px}'
            '.jump a{font-family:var(--sans);font-weight:700;font-size:13px;letter-spacing:.06em;text-transform:uppercase;'
            'text-decoration:none;color:var(--ink);border:1.5px solid var(--ink);border-radius:999px;padding:5px 13px;background:var(--paper)}'
            '.jump a:hover{background:var(--parch)}.jump a.hot{background:var(--burgundy);color:var(--paper)}'
            'html{scroll-behavior:smooth}#latest,#episodes,#subscribe,#apply{scroll-margin-top:70px}'
            '@media(max-width:760px){.jump .wrap{flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;scrollbar-width:none}.jump a{font-size:11.5px;padding:4px 10px;white-space:nowrap;flex:none}}</style>')

MOBILE_CSS = ('<style>.topbar a.brand{white-space:nowrap;font-weight:700;margin-right:18px}.topbar nav a{white-space:nowrap}'
              '@media(max-width:760px){.topbar .wrap{letter-spacing:.08em}.topbar nav{gap:10px}'
              '.topbar a.shop,.topbar a.coffee{font-size:14px;padding:2px 8px 1px;box-shadow:2px 2px 0 var(--ink)}'
              '#subscribe .wrap{padding-left:16px;padding-right:16px}}'
              '@media(max-width:360px){.topbar a.shop span[aria-hidden],.topbar a.coffee span[aria-hidden]{display:none}}</style>\n')
YOUTUBE = 'https://www.youtube.com/@UnderReviewComic'
TIKTOK = 'https://www.tiktok.com/@underreviewcomic'

# The printed collections on Amazon (KDP). Covers are cropped from the KDP cover previews.
BOOKS = [
    {'asin': 'B0HW8R138W', 'img': 'out-of-office.jpg', 'tag': 'New for the holidays',
     'title': 'Under Review: Out of Office', 'sub': "A Professor's Christmas in Comics",
     'blurb': 'The professor tries to take Christmas off. He sets up an automatic reply, then makes exceptions '
              'for anything that may become urgent. Twelve new Christmas strips.'},
    {'asin': 'B0HW5YJ3VQ', 'img': 'volume-one.jpg', 'tag': 'The first collection',
     'title': 'Under Review, Volume One', 'sub': 'Comics from Academic Life',
     'blurb': 'The strips that started it, from Reviewer Two to the editor who invited fourteen reviewers, '
              'in a small landscape paperback.'},
]
# The holiday banner on the home page shows only when the site is built on or before this date.
HOLIDAY_UNTIL = datetime.date(2027, 1, 6)
BOOKS_CSS = ('<style>.books .wrap{padding-top:8px;padding-bottom:8px}.books .cta{padding:26px 30px 30px}'
             '.books .grid{display:grid;grid-template-columns:1fr 1fr;gap:26px;margin-top:18px}'
             '.book{display:flex;flex-direction:column;gap:10px}'
             '.book img{width:100%;height:auto;border:1.5px solid var(--ink);border-radius:4px;box-shadow:4px 4px 0 var(--ink);background:var(--paper)}'
             '.book .tag{font-family:var(--sans);font-weight:700;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--burgundy);margin-top:6px}'
             '.book h3{font-family:var(--display);font-size:22px;line-height:1.15;margin:0}.book .sub{font-style:italic;margin:0}'
             '.book p{margin:0}.book .btns{margin-top:6px}'
             '.holiday{background:var(--burgundy);color:var(--paper);text-align:center;font-family:var(--sans);font-size:14.5px;'
             'padding:9px 16px;border-bottom:1.5px solid var(--ink)}.holiday a{color:var(--paper);font-weight:700}'
             '#books{scroll-margin-top:70px}@media(max-width:760px){.books .grid{grid-template-columns:1fr}.books .cta{padding:22px 18px}}</style>\n')

EPS = sorted(json.load(open(os.path.join(UR, 'episodes.json'))), key=lambda e: e['n'])
KEEP = ('.html', '.png', '.jpg', '.jpeg', '.webp', '.svg', '.ico')
SKIP = {'episodes.json', 'email-signature.png', 'signature-button.png'}
# Google Search Console ownership file (same Google account as ericvaz.com).
GOOGLE_VERIFY = 'google77091f53ac4d8351.html'
BY_SLUG = {e['slug']: e for e in EPS}


def structured_data(rel):
    """JSON-LD so search engines can read the series and each strip."""
    author = {'@type': 'Person', 'name': 'Eric Vaz', 'url': OLD + '/'}
    series = {'@type': 'ComicSeries', 'name': 'Under Review', 'url': NEW + '/'}
    slug = os.path.dirname(rel)
    if rel == 'index.html':
        data = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Under Review', 'url': NEW + '/',
                'description': 'A comic strip about the absurdities of academic life, by Eric Vaz.',
                'inLanguage': 'en', 'author': author,
                'about': dict(series, author=author, genre='Humour')}
    elif slug in BY_SLUG:
        e = BY_SLUG[slug]
        data = {'@context': 'https://schema.org', '@type': 'ComicStory', 'name': e['title'],
                'headline': '%s, Under Review episode %d' % (e['title'], e['n']),
                'url': '%s/%s/' % (NEW, slug), 'position': e['n'], 'inLanguage': 'en',
                'author': author, 'creator': author, 'isPartOf': series, 'genre': 'Humour',
                'image': [NEW + p['src'] for p in e['panels']],
                'description': e.get('desc', ''),
                'text': ' '.join(p['alt'] for p in e['panels'])}
    else:
        return ''
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(data, ensure_ascii=False).replace('</', '<\\/')


def subscribe_block():
    if SUBSTACK:
        text = 'One strip in your inbox every Wednesday morning. No other email, and you can leave any time.'
        form = ('<iframe src="%s/embed" title="Subscribe to Under Review by email" loading="lazy" '
                'style="width:100%%;height:150px;border:0;background:transparent;margin-top:10px" frameborder="0" scrolling="no"></iframe>'
                % SUBSTACK)
    elif SUBSCRIBE_ACTION:
        text = 'One new strip a week, sent to your inbox the morning it comes out. No other email, and you can leave any time.'
        form = ('<form action="%s" method="post" target="_blank" style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px">'
                '<input type="email" name="email" required placeholder="you@university.edu" aria-label="Email address" '
                'style="flex:1 1 240px;padding:12px 14px;border:2px solid #1b2440;border-radius:10px;font:inherit;background:#fff" />'
                '<button type="submit" class="primary" style="cursor:pointer;font:inherit">Subscribe</button></form>'
                '<div class="btns"><a href="%s">Under Review TV on YouTube</a><a href="/feed.xml">RSS feed</a></div>'
                % (html.escape(SUBSCRIBE_ACTION), YOUTUBE))
    else:
        text = 'One new strip a week. Follow along on LinkedIn or YouTube, or add the feed to your reader.'
        form = ('<div class="btns"><a class="primary" href="%s">Follow on LinkedIn</a>'
                '<a href="%s">Under Review TV on YouTube</a>'
                '<a href="/feed.xml">RSS feed</a></div>' % (LINKEDIN, YOUTUBE))
    return ('<section id="subscribe"><div class="wrap lic" style="padding-top:8px;padding-bottom:8px"><div class="cta">'
            '<h2>Get the strip every Wednesday</h2><p>' + text + '</p>' + form + '</div></div></section>\n')


def books_block():
    cards = []
    for b in BOOKS:
        com = 'https://www.amazon.com/dp/' + b['asin']
        ca = 'https://www.amazon.ca/dp/' + b['asin']
        cards.append(
            '<div class="book"><a href="%s" target="_blank" rel="noopener"><img src="/books/%s" alt="Cover of %s" loading="lazy" width="900" height="672" /></a>'
            '<div class="tag">%s</div><h3>%s</h3><p class="sub">%s</p><p>%s</p>'
            '<div class="btns"><a class="primary" href="%s" target="_blank" rel="noopener">Amazon.com</a>'
            '<a href="%s" target="_blank" rel="noopener">Amazon.ca</a></div></div>'
            % (com, b['img'], html.escape(b['title']), b['tag'], html.escape(b['title']), html.escape(b['sub']),
               html.escape(b['blurb']), com, ca))
    return ('<section id="books" class="books"><div class="wrap lic"><div class="cta">'
            '<h2>The professor in print</h2><p>Two paperbacks for the colleague who deserves a laugh, or for yourself.</p>'
            '<div class="grid">' + ''.join(cards) + '</div></div></div></section>\n')


NUDGE_CSS = ('<style>.nudge{display:flex;flex-wrap:wrap;gap:10px 12px;justify-content:center;align-items:center;margin:18px 0 4px}'
             '.nudge a{font-family:var(--sans);font-weight:700;font-size:14px;letter-spacing:.04em;text-decoration:none;'
             'border:2px solid var(--ink);border-radius:999px;padding:9px 18px;color:var(--ink);background:var(--paper);'
             'box-shadow:3px 3px 0 var(--ink);transition:transform .15s,box-shadow .15s}'
             '.nudge a:hover{transform:translate(-1px,-2px);box-shadow:5px 5px 0 var(--ink)}'
             '.nudge a.primary{background:var(--navy);color:var(--paper)}'
             '@media(max-width:760px){.nudge a{font-size:13px;padding:8px 14px;text-align:center}}</style>')


def nudge_block(ep):
    """Sign-up and forward line right under the panels, where readers from LinkedIn land."""
    from urllib.parse import quote
    url = '%s/%s/' % (NEW, ep['slug'])
    subject = quote('Under Review: %s' % ep['title'])
    body = quote('I thought you would enjoy this one: %s\n\nA new strip arrives free by email every Wednesday: %s/#subscribe' % (url, NEW))
    return ('<div class="nudge"><a class="primary" href="#subscribe">Get it free by email every Wednesday</a>'
            '<a href="mailto:?subject=%s&amp;body=%s">Forward to a colleague</a></div>' % (subject, body))


def event_block():
    """One box under every strip that points event organizers to commissioned strips."""
    return ('<section id="events"><div class="wrap lic" style="padding-top:8px;padding-bottom:8px"><div class="cta">'
            '<h2>An Under Review strip for your event</h2>'
            '<p>I draw original strips for conferences, associations, and campus events, on your theme and with the same professor.</p>'
            '<div class="btns"><a class="primary" href="/licensing/">Commission a strip</a></div></div></div></section>\n')


def books_data():
    author = {'@type': 'Person', 'name': 'Eric Vaz', 'url': OLD + '/'}
    data = [{'@context': 'https://schema.org', '@type': 'Book', 'name': '%s: %s' % (b['title'], b['sub']),
             'author': author, 'bookFormat': 'https://schema.org/Paperback', 'inLanguage': 'en',
             'image': '%s/books/%s' % (NEW, b['img']), 'url': 'https://www.amazon.com/dp/' + b['asin'],
             'genre': 'Comics'} for b in BOOKS]
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(data, ensure_ascii=False).replace('</', '<\\/')


def rewrite(text, rel):
    is_home = rel == 'index.html'
    text = text.replace('href="/"', 'href="%s/"' % OLD)
    text = text.replace('href="/speaking/"', 'href="%s/speaking/"' % OLD)
    text = text.replace(OLD + '/under-review/', NEW + '/')
    text = text.replace(OLD + '/under-review', NEW)
    text = text.replace('https%3A%2F%2Fericvaz.com%2Funder-review%2F', 'https%3A%2F%2F' + DOMAIN + '%2F')
    text = text.replace('"/under-review/', '"/')
    # top bar: this site's own name as the home link, and a tighter bar on phones
    text = text.replace('<a href="%s/">Eric Vaz &middot; Home</a>' % OLD, '<a class="brand" href="/">Under Review</a>', 1)
    text = text.replace('<a href="/archive/">Archive</a>', '<a class="lic-link" href="/archive/">Archive</a>', 1)
    text = text.replace('</head>', MOBILE_CSS + '</head>', 1)
    text = text.replace('<a href="/licensing/">Licensing and commissions</a>',
                        '<a href="/licensing/">Licensing and commissions</a>', 1)
    text = text.replace('<a class="lic-link" href="/licensing/">Licensing</a>',
                        '<a class="lic-link" href="/next-generation/">Next Generation</a><a class="lic-link" href="/studio/">Studio</a>'
                        '<a href="/#subscribe">Subscribe</a>', 1)
    text = text.replace('<a href="/#about">About</a>', '', 1)
    text = text.replace('</head>', '<link rel="alternate" type="application/rss+xml" title="Under Review" href="/feed.xml" />\n</head>', 1)
    text = text.replace('<a href="/licensing/">Licensing and commissions</a>',
                        '<a href="/licensing/">Licensing and commissions</a> · <a href="%s" target="_blank" rel="noopener">YouTube</a> · <a href="%s" target="_blank" rel="noopener">TikTok</a>' % (YOUTUBE, TIKTOK), 1)
    text = text.replace('</head>', JUMP_CSS + '</head>', 1)
    text = text.replace('<meta property="og:site_name" content="Eric Vaz" />', '<meta property="og:site_name" content="Under Review" />', 1)
    text = text.replace('</head>', structured_data(rel) + '</head>', 1)
    text = text.replace('<a href="/licensing/">Licensing and commissions</a>',
                        '<a href="/next-generation/">The Next Generation</a> · <a href="/studio/">Studio</a> · <a href="/licensing/">Licensing and commissions</a>', 1)
    # books: a link in the top bar on every page, the full block on the home page and under every strip
    text = text.replace('<a href="/#subscribe">Subscribe</a>',
                        '<a class="lic-link" href="/#books">Books</a><a href="/#subscribe">Subscribe</a>', 1)
    text = text.replace('</head>', BOOKS_CSS + '</head>', 1)
    if is_home:
        marker = '<section class="index">'
        assert marker in text, 'home page layout changed'
        text = text.replace(marker, subscribe_block() + books_block() + marker, 1)
        text = text.replace('</head>', books_data() + '</head>', 1)
        if datetime.date.today() <= HOLIDAY_UNTIL:
            banner = ('<div class="holiday">New for the holidays: <a href="/#books">Under Review: Out of Office</a>, '
                      'twelve Christmas strips in print.</div>\n')
            text = text.replace('<header class="mast', banner + '<header class="mast', 1)
    elif os.path.dirname(rel) in BY_SLUG and '</main>' in text:
        text = text.replace('</main>', '</main>\n' + subscribe_block() + event_block() + books_block(), 1)
        ep = BY_SLUG[os.path.dirname(rel)]
        assert '</article>' in text, 'strip page layout changed'
        text = text.replace('</article>', nudge_block(ep) + '</article>', 1)
        text = text.replace('</head>', NUDGE_CSS + '</head>', 1)
    return text


def copy_site():
    if os.path.isdir(OUT):
        for name in os.listdir(OUT):
            if name in ('.git', '.gitignore'):
                continue
            p = os.path.join(OUT, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)
    pages = []
    for base, _dirs, files in os.walk(UR):
        for f in files:
            if f in SKIP or not f.lower().endswith(KEEP):
                continue
            src = os.path.join(base, f)
            rel = os.path.relpath(src, UR)
            dst = os.path.join(OUT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if f.endswith('.html'):
                open(dst, 'w').write(rewrite(open(src).read(), rel))
                pages.append(rel)
            else:
                shutil.copy2(src, dst)
    shutil.copytree(os.path.join(ROOT, 'cartoons', 'img'), os.path.join(OUT, 'cartoons', 'img'))
    return pages


def write_extras(pages):
    open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN + '\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % NEW)
    shutil.copy2(os.path.join(ROOT, GOOGLE_VERIFY), os.path.join(OUT, GOOGLE_VERIFY))
    shutil.copytree(os.path.join(ROOT, 'under-review-books'), os.path.join(OUT, 'books'))
    urls = []
    for rel in sorted(pages):
        e = BY_SLUG.get(os.path.dirname(rel))
        images = ''.join('<image:image><image:loc>%s%s</image:loc></image:image>' % (NEW, p['src'])
                         for p in (e['panels'] if e else []))
        urls.append('  <url><loc>%s/%s</loc>%s</url>' % (NEW, rel.replace('index.html', ''), images))
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + '\n'.join(urls) + '\n</urlset>\n')
    items = []
    for e in reversed(EPS):
        link = '%s/%s/' % (NEW, e['slug'])
        body = ''.join('<p><img src="%s%s" alt="%s" /></p>' % (NEW, p['src'], html.escape(p['alt'], quote=True))
                       for p in e['panels'])
        items.append('<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid>'
                     '<description>%s</description></item>'
                     % (html.escape('Episode %d: %s' % (e['n'], e['title'])), link, link, html.escape(body)))
    open(os.path.join(OUT, 'feed.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        '<title>Under Review</title><link>%s/</link>'
        '<description>A weekly comic strip about academic life, by Eric Vaz.</description><language>en-ca</language>\n%s\n'
        '</channel></rss>\n' % (NEW, '\n'.join(items)))
    open(os.path.join(OUT, '404.html'), 'w').write(
        '<!doctype html><html lang="en"><head><meta charset="utf-8" /><title>Page not found, Under Review</title>'
        '<meta name="viewport" content="width=device-width, initial-scale=1" /></head>'
        '<body style="font-family:Georgia,serif;max-width:34em;margin:18vh auto;padding:0 20px;color:#1b2440">'
        '<h1>This page was desk rejected.</h1><p>It does not exist, or it has moved. '
        '<a href="/">Read the latest strip</a>.</p></body></html>\n')


def write_redirects(pages):
    """Replace the old pages under ericvaz.com/under-review/ with redirects to the new site.

    Images and other assets stay where they are, because emails and posts link to them.
    """
    for rel in pages:
        target = NEW + '/' + rel.replace('index.html', '')
        open(os.path.join(UR, rel), 'w').write(
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8" />\n'
            '<title>Under Review has moved</title>\n'
            '<link rel="canonical" href="%s" />\n<meta name="robots" content="noindex" />\n'
            '<meta http-equiv="refresh" content="0; url=%s" />\n'
            '<script>location.replace(%s + location.hash)</script>\n</head>\n'
            '<body><p>Under Review has moved to <a href="%s">underreviewcomic.com</a>.</p></body></html>\n'
            % (target, target, json.dumps(target), target))


if __name__ == '__main__':
    pages = copy_site()
    write_extras(pages)
    write_redirects(pages)
    print('wrote %d pages to %s' % (len(pages), OUT))
