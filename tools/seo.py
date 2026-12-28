#!/usr/bin/env python3
"""① 페이지 안 data URI 이미지를 img/ 파일로 분리 ② 호별 페이지에 canonical·hreflang·JSON-LD(기사·FAQ)
③ RSS(feed.xml, en/feed.xml) ④ sitemap.xml·robots.txt. 다시 돌려도 같은 결과.
사용: python3 tools/seo.py
"""
import base64, glob, hashlib, html, json, os, re, sys
from email.utils import format_datetime
import datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corners_data import FAQ

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://fablens.github.io/weekly/'
D = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))
EXT = {'jpeg': 'jpg', 'jpg': 'jpg', 'png': 'png', 'webp': 'webp', 'gif': 'gif'}

def split_images():
    pages = [p for p in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'en/*.html'))]
    moved = 0
    for p in pages:
        s = open(p, encoding='utf-8').read()
        pre = '../' if os.path.dirname(p).endswith('/en') else ''
        def rep(m):
            nonlocal moved
            kind, b64 = m.group(1), m.group(2)
            raw = base64.b64decode(b64)
            name = f'img/p-{hashlib.sha1(raw).hexdigest()[:12]}.{EXT.get(kind, kind)}'
            fp = os.path.join(ROOT, name)
            if not os.path.exists(fp): open(fp, 'wb').write(raw)
            moved += 1
            return pre + name
        s2 = re.sub(r'data:image/(jpeg|jpg|png|webp|gif);base64,([A-Za-z0-9+/=]+)', rep, s)
        if s2 != s: open(p, 'w', encoding='utf-8').write(s2)
    return moved

def jsonld(i, lang):
    n = i['n']; x = i[lang] if i.get(lang) else i['ko']
    url = BASE + ('' if lang == 'ko' else 'en/') + f'gongjeong-{n:02d}.html'
    name = '공정한 시선' if lang == 'ko' else 'Lee Changwon'
    art = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': re.sub(r'\s+', ' ', x['title'])[:110],
           'datePublished': i['date'] + 'T07:00:00+09:00', 'dateModified': max('2026-12-25', i['date']) + 'T10:30:00+09:00', 'inLanguage': lang,
           'image': [BASE + f'img/og-{n:02d}.png'], 'mainEntityOfPage': url,
           'author': {'@type': 'Person', 'name': '이창원' if lang == 'ko' else 'Lee Changwon'},
           'publisher': {'@type': 'Organization', 'name': name, 'logo': {'@type': 'ImageObject', 'url': BASE + 'img/logo.png'}},
           'isPartOf': {'@type': 'Periodical', 'name': name}, 'issueNumber': str(n)}
    out = [art]
    if FAQ.get(n):
        out.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': (q[0] if lang == 'ko' else q[2]), 'acceptedAnswer': {'@type': 'Answer', 'text': (q[1] if lang == 'ko' else q[3])}} for q in FAQ[n]]})
    return ''.join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in out)

def head_tags():
    for i in D['issues']:
        n = i['n']
        for lang, p in (('ko', f'gongjeong-{n:02d}.html'), ('en', f'en/gongjeong-{n:02d}.html')):
            fp = os.path.join(ROOT, p)
            if not os.path.exists(fp): continue
            s = open(fp, encoding='utf-8').read()
            s = re.sub(r'<!--seo-->[\s\S]*?<!--/seo-->\n?', '', s)
            url = BASE + p
            tags = (f'<!--seo--><link rel="canonical" href="{url}">'
                    f'<link rel="alternate" hreflang="ko" href="{BASE}gongjeong-{n:02d}.html">'
                    f'<link rel="alternate" hreflang="en" href="{BASE}en/gongjeong-{n:02d}.html">'
                    f'<link rel="alternate" type="application/rss+xml" title="RSS" href="{BASE}{"" if lang == "ko" else "en/"}feed.xml">'
                    + jsonld(i, lang) + '<!--/seo-->')
            s = s.replace('</head>', tags + '\n</head>', 1)
            open(fp, 'w', encoding='utf-8').write(s)
    for lang, p in (('ko', 'index.html'), ('en', 'en/index.html')):
        fp = os.path.join(ROOT, p); s = open(fp, encoding='utf-8').read()
        s = re.sub(r'<!--seo-->[\s\S]*?<!--/seo-->\n?', '', s)
        site = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': '공정한 시선' if lang == 'ko' else 'Lee Changwon', 'url': BASE + ('' if lang == 'ko' else 'en/'), 'inLanguage': lang}
        tags = (f'<!--seo--><link rel="canonical" href="{BASE}{"" if lang == "ko" else "en/"}">'
                f'<link rel="alternate" hreflang="ko" href="{BASE}"><link rel="alternate" hreflang="en" href="{BASE}en/">'
                f'<link rel="alternate" type="application/rss+xml" title="RSS" href="{BASE}{"" if lang == "ko" else "en/"}feed.xml">'
                f'<script type="application/ld+json">{json.dumps(site, ensure_ascii=False)}</script><!--/seo-->')
        s = s.replace('</head>', tags + '\n</head>', 1)
        open(fp, 'w', encoding='utf-8').write(s)

def rss(lang):
    x = html.escape
    title = '공정한 시선 — 工程의 눈으로 읽는 반도체 위클리' if lang == 'ko' else "Lee Changwon — Korea's chip week through a process lens"
    link = BASE + ('' if lang == 'ko' else 'en/')
    items = []
    for i in reversed(D['issues']):
        n = i['n']; t = re.sub(r'\s+', ' ', i[lang]['title']); y, m, d = map(int, i['date'].split('-'))
        pub = format_datetime(dt.datetime(y, m, d, 7, 0, tzinfo=dt.timezone(dt.timedelta(hours=9))))
        desc = i['summary_' + lang] or ' '.join(i[lang].get('three') or [])
        u = link + f'gongjeong-{n:02d}.html'
        items.append(f'<item><title>{x(t)} — {"" if lang == "ko" else "Issue "}{n}{"호" if lang == "ko" else ""}</title><link>{u}</link><guid isPermaLink="true">{u}</guid><pubDate>{pub}</pubDate><description>{x(desc)}</description></item>')
    feed = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{x(title)}</title><link>{link}</link>'
            f'<atom:link href="{link}feed.xml" rel="self" type="application/rss+xml"/><description>{x(title)}</description><language>{lang}</language>'
            + ''.join(items) + '</channel></rss>\n')
    open(os.path.join(ROOT, ('' if lang == 'ko' else 'en/') + 'feed.xml'), 'w', encoding='utf-8').write(feed)

def sitemap():
    urls = []
    for p in sorted(glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'en/*.html'))):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel == '404.html': continue
        loc = BASE + ('' if rel == 'index.html' else 'en/' if rel == 'en/index.html' else rel)
        urls.append(f'<url><loc>{loc}</loc><lastmod>2026-12-28</lastmod></url>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(urls) + '</urlset>\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /en/src/\nSitemap: {BASE}sitemap.xml\n')

if __name__ == '__main__':
    print('images moved', split_images())
    head_tags(); rss('ko'); rss('en'); sitemap()
    print('seo ok')
