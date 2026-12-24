#!/usr/bin/env python3
"""모아보기 페이지: 용어 사전, 주제별, 기업별 타임라인, K-클러스터 지도, 주제 관계도, 원문 자료실 (KO·EN).
data/site.json(tools/site_data.py)과 호별 페이지를 읽어 만든다. 다시 돌려도 같은 결과.
사용: python3 tools/collect_pages.py
"""
import html, json, math, os, re
from collections import defaultdict
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = lambda s: html.escape(str(s), quote=True)
D = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))
ISS = D['issues']
MON = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
clean = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()

def dlabel(i, lang):
    y, m, d = i['date'].split('-')
    return f'{y}. {int(m)}. {int(d)}.' if lang == 'ko' else f'{MON[int(m)]} {int(d)}, {y}'

def ino(n, lang):
    return f'{n}호' if lang == 'ko' else f'Issue {n}'

NAV = {
 'ko': [('index.html', '대문'), ('about.html', '소개'), ('stories.html', '이야기'), ('glossary.html', '용어 사전'), ('topics.html', '주제별'), ('companies.html', '기업별'), ('map.html', '클러스터 지도'),
        ('graph.html', '관계도'), ('process-map.html', '공정 지도'), ('sources.html', '원문 자료실'), ('dashboard.html', '지표'), ('calendar.html', '일정'), ('scorecard.html', '성적표')],
 'en': [('index.html', 'Home'), ('about.html', 'About'), ('stories.html', 'Stories'), ('glossary.html', 'Glossary'), ('topics.html', 'Topics'), ('companies.html', 'Companies'), ('map.html', 'Cluster map'),
        ('graph.html', 'Graph'), ('process-map.html', 'Process map'), ('sources.html', 'Sources'), ('dashboard.html', 'Metrics'), ('calendar.html', 'Calendar'), ('scorecard.html', 'Scorecard')],
}
BRAND = {'ko': '공정한 시선', 'en': 'Lee Changwon'}

CSS = """:root{color-scheme:light dark;--y:#ffc400;--bg:light-dark(#fff,#141310);--ink:light-dark(#141414,#f1eee6);--body:light-dark(#2b2b2b,#d9d5ca);--mut:light-dark(#5f5f5f,#a8a497);--line:light-dark(#e2e2e2,#34322b);--panel:light-dark(#f5f5f3,#1d1c17);--soft:light-dark(#fff6d6,#2a2510)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--body);font-family:'IBM Plex Sans KR','Apple SD Gothic Neo','Noto Sans KR',system-ui,sans-serif;line-height:1.7;word-break:keep-all}
a{color:var(--ink)}.wrap{max-width:1120px;margin:0 auto;padding:0 max(5vw,16px)}
.top{background:var(--y);color:#111}.top .wrap{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;padding-top:14px;padding-bottom:14px}
.top .brand{font-weight:700;font-size:18px;text-decoration:none;color:#111;margin-right:10px}.top nav a{color:#111;text-decoration:none;font-size:14px;font-weight:600}
.top nav{display:flex;flex-wrap:wrap;gap:4px 14px}.top nav a[aria-current]{border-bottom:3px solid #111}
.top .lang{margin-left:auto;background:#111;color:#ffc400;font-weight:700;padding:4px 10px;text-decoration:none;font-size:13px}
h1{font-size:clamp(30px,4.4vw,46px);line-height:1.15;color:var(--ink);margin:40px 0 8px}.lead{color:var(--mut);margin:0 0 28px;max-width:760px}
h2{font-size:22px;color:var(--ink);margin:36px 0 10px;padding-top:8px;border-top:3px solid var(--ink)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px}.chips a{font-size:13.5px;padding:4px 12px;border:1px solid var(--ink);border-radius:99px;text-decoration:none}
.term{padding:14px 0;border-bottom:1px solid var(--line)}.term h3{margin:0;font-size:18px;color:var(--ink)}.term h3 small{font-weight:400;color:var(--mut);font-size:14px;margin-left:8px}
.term p{margin:4px 0}.refs{font-size:13px;color:var(--mut)}.refs a{margin-right:6px}
.tl{list-style:none;margin:0;padding:0;border-left:3px solid var(--y)}.tl li{position:relative;padding:6px 0 10px 18px}
.tl li::before{content:'';position:absolute;left:-8px;top:14px;width:13px;height:13px;background:var(--bg);border:3px solid var(--ink);border-radius:50%}
.tl .d{font-size:13px;color:var(--mut)}.tl a{text-decoration:none}.tl a b{color:var(--ink)}
.src{font-size:14.5px;padding:6px 0;border-bottom:1px solid var(--line)}.src .refs{display:inline;margin-left:6px}
.badge{display:inline-block;font-size:11.5px;font-weight:700;background:var(--y);color:#111;padding:0 6px;margin-right:6px}
.grid2{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:28px;align-items:start}
.box{border:1px solid var(--line);padding:16px 18px}
svg text{font-family:inherit}
footer{margin:56px 0 0;padding:22px 0 40px;border-top:1px solid var(--line);font-size:13px;color:var(--mut)}
@media(max-width:820px){.grid2{grid-template-columns:minmax(0,1fr)}}
@media print{.top nav,.top .lang{display:none}a{text-decoration:none}}
"""

def page(lang, slug, title, lead, body, extra_head=''):
    pre = '' if lang == 'ko' else '../'
    other = (f'en/{slug}' if lang == 'ko' else f'../{slug}')
    nav = ''.join(f'<a href="{h}"' + (' aria-current="page"' if h == slug else '') + f'>{e(t)}</a>' for h, t in NAV[lang])
    url = 'https://fablens.github.io/weekly/' + ('' if lang == 'ko' else 'en/') + slug
    full = f'{title} — {BRAND[lang]}'
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-CJ2MYKK22Q"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-CJ2MYKK22Q');
</script>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(full)}</title>
<meta name="description" content="{e(lead)}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(lead)}">
<meta property="og:image" content="https://fablens.github.io/weekly/img/og-site.png"><meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ko" href="https://fablens.github.io/weekly/{slug}"><link rel="alternate" hreflang="en" href="https://fablens.github.io/weekly/en/{slug}">
<link rel="icon" type="image/svg+xml" href="{pre}img/logo.svg"><link rel="icon" type="image/png" sizes="32x32" href="{pre}img/favicon-32.png"><link rel="apple-touch-icon" href="{pre}img/apple-touch-icon.png">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style>{extra_head}
</head>
<body>
<header class="top"><div class="wrap"><a class="brand" href="index.html">{BRAND[lang]}</a><nav>{nav}</nav><a class="lang" href="{other}">{'EN' if lang == 'ko' else '한국어'}</a></div></header>
<main class="wrap">
<h1>{e(title)}</h1>
<p class="lead">{e(lead)}</p>
{body}
</main>
<footer><div class="wrap">{'공정한 시선 · 발행인 이창원 · 본 발행물은 투자 권유가 아닙니다' if lang == 'ko' else 'Lee Changwon · Semiconductor Weekly · Not investment advice'}</div></footer>
</body>
</html>
"""

def write(lang, slug, s):
    p = os.path.join(ROOT, slug if lang == 'ko' else 'en/' + slug)
    open(p, 'w', encoding='utf-8').write(s)

def ilink(n, lang, anchor=''):
    return f'<a href="gongjeong-{n:02d}.html{anchor}">{ino(n, lang)}</a>'

# ---------- 용어 사전
TOPIC_NAMES = {'memory': ('메모리', 'Memory'), 'price': ('가격', 'Prices'), 'market': ('실적·시장', 'Earnings & markets'),
               'process': ('공정', 'Process'), 'packaging': ('패키징', 'Packaging'), 'materials': ('소재', 'Materials'),
               'research': ('학회·논문', 'Research'), 'cluster': ('클러스터', 'Clusters'), 'policy': ('정책·통상', 'Policy & trade')}

def glossary(lang):
    li = 0 if lang == 'ko' else 1
    by = defaultdict(list)
    for g in D['glossary']: by[g['topic']].append(g)
    chips = '<div class="chips">' + ''.join(f'<a href="#t-{k}">{e(TOPIC_NAMES[k][li])}</a>' for k in TOPIC_NAMES if by[k]) + '</div>'
    body = chips
    for k in TOPIC_NAMES:
        if not by[k]: continue
        body += f'<h2 id="t-{k}">{e(TOPIC_NAMES[k][li])}</h2>'
        for g in sorted(by[k], key=lambda g: g[lang].lower()):
            other = g['en'] if lang == 'ko' else g['ko']
            refs = ' '.join(ilink(n, lang, '#s-help') for n in g['issues'][-8:])
            body += (f'<div class="term" id="{e(g["en"])}"><h3>{e(g[lang])}<small>{e(other)}</small></h3><p>{e(g["d_" + lang])}</p>'
                     + (f'<div class="refs">{"나온 호" if lang == "ko" else "Appears in"}: {refs}</div>' if refs else '') + '</div>')
    t = ('용어 사전', f'1~{ISS[-1]["n"]}호에 나온 반도체 용어 {len(D["glossary"])}개를 한 줄씩 풀었습니다. 각 용어가 나온 호로 바로 갈 수 있습니다.') if lang == 'ko' else \
        ('Glossary', f'{len(D["glossary"])} chip terms from Issues 1–{ISS[-1]["n"]}, each in one line, with links to the issues where they appear.')
    write(lang, 'glossary.html', page(lang, 'glossary.html', t[0], t[1], body))

# ---------- 주제별
def topics(lang):
    li = 'ko' if lang == 'ko' else 'en'
    body = '<div class="chips">' + ''.join(f'<a href="#{t["key"]}">{e(t[li])} ({sum(1 for i in ISS if t["key"] in i["topics"])})</a>' for t in D['topics']) + '</div>'
    for t in D['topics']:
        items = [i for i in ISS if t['key'] in i['topics']][::-1]
        body += f'<h2 id="{t["key"]}">{e(t[li])}</h2><ul class="tl">'
        for i in items:
            x = i[lang]
            body += f'<li><span class="d">{ino(i["n"], lang)} · {dlabel(i, lang)}</span><br><a href="gongjeong-{i["n"]:02d}.html"><b>{e(x["title"])}</b></a><br><span style="font-size:14px">{e(" · ".join((x.get("heads") or [])[:3]))}</span></li>'
        body += '</ul>'
    t = ('주제별 모아보기', '아홉 개 주제로 지난 호를 묶었습니다. 한 호가 여러 주제에 들어갈 수 있습니다. 주제는 각 호의 헤드라인과 핵심 3줄에서 자동으로 붙였습니다.') if lang == 'ko' else \
        ('By topic', 'Past issues grouped into nine topics. One issue can sit under several. Topics are tagged automatically from each issue\'s headlines and Top 3.')
    write(lang, 'topics.html', page(lang, 'topics.html', t[0], t[1], body))

# ---------- 기업별 타임라인
COMPANIES = [('samsung', '삼성전자', 'Samsung Electronics', r'삼성', r'Samsung'), ('skhynix', 'SK하이닉스', 'SK hynix', r'SK하이닉스|SKHY|하이닉스', r'SK hynix|SKHY'),
             ('micron', '마이크론', 'Micron', r'마이크론', r'Micron'), ('tsmc', 'TSMC', 'TSMC', r'TSMC', r'TSMC'), ('nvidia', '엔비디아', 'Nvidia', r'엔비디아', r'Nvidia'),
             ('asml', 'ASML', 'ASML', r'ASML', r'ASML'), ('intel', '인텔', 'Intel', r'인텔', r'Intel'), ('cxmt', 'CXMT', 'CXMT', r'CXMT', r'CXMT')]

def companies(lang):
    li = 1 if lang == 'ko' else 2; pi = 3 if lang == 'ko' else 4
    body = '<div class="chips">' + ''.join(f'<a href="#{c[0]}">{e(c[li])}</a>' for c in COMPANIES) + '</div>'
    for c in COMPANIES:
        rows = []
        for i in ISS:
            x = i[lang]; lines = (x.get('heads') or []) + (x.get('three') or [])
            hit = [h for h in lines if re.search(c[pi], h)]
            if hit: rows.append((i, hit[:2]))
        if not rows: continue
        body += f'<h2 id="{c[0]}">{e(c[li])} <small style="font-size:14px;color:var(--mut);font-weight:400">{len(rows)}{"개 호" if lang == "ko" else " issues"}</small></h2><ul class="tl">'
        for i, hit in rows[::-1]:
            body += f'<li><span class="d">{ino(i["n"], lang)} · {dlabel(i, lang)}</span><br>' + '<br>'.join(f'<a href="gongjeong-{i["n"]:02d}.html"><b>{e(h)}</b></a>' for h in hit) + '</li>'
        body += '</ul>'
    t = ('기업별 타임라인', '삼성전자·SK하이닉스·마이크론·TSMC·엔비디아·ASML·인텔·CXMT가 각 호 헤드라인에 어떻게 등장했는지 최신 순으로 모았습니다.') if lang == 'ko' else \
        ('Company timelines', 'How Samsung, SK hynix, Micron, TSMC, Nvidia, ASML, Intel and CXMT appeared in each issue\'s headlines, newest first.')
    write(lang, 'companies.html', page(lang, 'companies.html', t[0], t[1], body))

# ---------- K-클러스터 지도 (개략도: 위치는 실제 축척이 아님)
PLACES = [  # 키, 한국어, 영어, 찾을 말(한), 찾을 말(영), x, y (개략 좌표 0~100)
 ('yongin', '용인', 'Yongin', r'용인', r'Yongin', 50, 31), ('pyeongtaek', '평택', 'Pyeongtaek', r'평택', r'Pyeongtaek', 41, 37),
 ('icheon', '이천', 'Icheon', r'이천', r'Icheon', 58, 29), ('cheongju', '청주', 'Cheongju', r'청주', r'Cheongju', 55, 45),
 ('hwaseong', '화성·기흥', 'Hwaseong·Giheung', r'화성|기흥', r'Hwaseong|Giheung', 40, 31), ('pangyo', '판교', 'Pangyo', r'판교', r'Pangyo', 49, 24),
 ('onyang', '온양·천안·아산', 'Onyang·Cheonan·Asan', r'온양|천안|아산', r'Onyang|Cheonan|Asan', 43, 44),
 ('honam', '호남(광주·전남)', 'Honam (Gwangju·Jeonnam)', r'호남|광주|전남|서남권', r'Honam|Gwangju|southwest', 30, 78),
 ('gumi', '구미', 'Gumi', r'구미', r'Gumi', 72, 58)]
LEFT = {'hwaseong', 'pyeongtaek', 'onyang', 'honam'}
# 남한 외곽선 개략(손으로 단순화한 다각형, 축척·해안선 정확도 없음)
OUTLINE = '38,8 52,6 62,10 70,14 78,22 84,34 88,48 88,60 84,72 76,82 64,88 52,92 40,94 28,92 20,86 22,76 18,68 24,60 22,50 28,42 26,32 32,22 34,14'

def body_text(n, lang):
    p = os.path.join(ROOT, f'gongjeong-{n:02d}.html' if lang == 'ko' else f'en/gongjeong-{n:02d}.html')
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<!--(figs|corners)-->[\s\S]*?<!--/\1-->', '', s)
    s = re.sub(r'<(script|style|svg|head)[\s\S]*?</\1>', '', s)
    s = s.split('<footer')[0]
    return clean(s)

def cluster_map(lang):
    li = 1 if lang == 'ko' else 2; pi = 3 if lang == 'ko' else 4
    texts = {i['n']: body_text(i['n'], lang) for i in ISS}
    found = []
    for p in PLACES:
        ns = [n for n, t in texts.items() if re.search(p[pi], t)]
        found.append((p, ns))
    mx = max(len(ns) for _, ns in found) or 1
    svg = [f'<svg viewBox="0 0 100 100" role="img" aria-label="{"한국 반도체 클러스터 개략도" if lang == "ko" else "Schematic map of Korean chip clusters"}" style="width:100%;max-width:520px;height:auto">',
           f'<polygon points="{OUTLINE}" fill="var(--panel)" stroke="var(--mut)" stroke-width=".4"/>']
    for p, ns in found:
        if not ns: continue
        r = 1.6 + 3.4 * math.sqrt(len(ns) / mx)
        svg.append(f'<a href="#{p[0]}"><circle cx="{p[5]}" cy="{p[6]}" r="{r:.2f}" fill="#ffc400" stroke="#111" stroke-width=".4"><title>{e(p[li])} {len(ns)}</title></circle>'
                   + (f'<text x="{p[5] - r - 1:.1f}" y="{p[6] + 1.2}" text-anchor="end"' if p[0] in LEFT else f'<text x="{p[5] + r + 1:.1f}" y="{p[6] + 1.2}"')
                   + f' font-size="3.2" font-weight="700" fill="var(--ink)">{e(p[li].split("(")[0])}</text></a>')
    svg.append('</svg>')
    lst = ''
    for p, ns in sorted(found, key=lambda x: -len(x[1])):
        if not ns: continue
        lst += f'<div class="term" id="{p[0]}"><h3>{e(p[li])}<small>{len(ns)}{"개 호" if lang == "ko" else " issues"}</small></h3><div class="refs">' + ' '.join(ilink(n, lang) for n in ns[::-1]) + '</div></div>'
    note = ('지도는 위치 관계만 보여 주는 개략도입니다. 축척과 해안선은 정확하지 않습니다. 원의 크기는 그 지명이 본문에 나온 호의 수입니다.' if lang == 'ko'
            else 'This is a schematic showing relative positions only; scale and coastline are not accurate. Circle size is the number of issues mentioning the place.')
    body = f'<div class="grid2"><div class="box">{"".join(svg)}<p class="refs">{e(note)}</p></div><div>{lst}</div></div>'
    t = ('K-클러스터 지도', '용인·평택·청주·호남 등 한국 반도체 거점이 지난 호에서 몇 번, 어느 호에 나왔는지 지도로 봅니다.') if lang == 'ko' else \
        ('K-cluster map', 'Where Korea\'s chip hubs — Yongin, Pyeongtaek, Cheongju, Honam and more — appeared across past issues.')
    write(lang, 'map.html', page(lang, 'map.html', t[0], t[1], body))

# ---------- 주제 관계도 (같은 호에 함께 붙은 주제를 선으로)
def graph(lang):
    li = 'ko' if lang == 'ko' else 'en'
    T = D['topics']; k = len(T)
    cnt = {t['key']: sum(1 for i in ISS if t['key'] in i['topics']) for t in T}
    co = defaultdict(int)
    for i in ISS:
        ts = i['topics']
        for a in range(len(ts)):
            for b in range(a + 1, len(ts)): co[tuple(sorted((ts[a], ts[b])))] += 1
    pos = {t['key']: (50 + 36 * math.cos(2 * math.pi * j / k - math.pi / 2), 50 + 36 * math.sin(2 * math.pi * j / k - math.pi / 2)) for j, t in enumerate(T)}
    mx = max(co.values()) if co else 1
    svg = [f'<svg viewBox="0 0 100 100" role="img" aria-label="{"주제 관계도" if lang == "ko" else "Topic relation graph"}" style="width:100%;max-width:620px;height:auto">']
    for (a, b), w in sorted(co.items(), key=lambda x: x[1]):
        if w < 2: continue
        (x1, y1), (x2, y2) = pos[a], pos[b]
        svg.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="var(--ink)" stroke-opacity="{0.12 + 0.6 * w / mx:.2f}" stroke-width="{0.3 + 1.6 * w / mx:.2f}"><title>{w}</title></line>')
    mc = max(cnt.values()) or 1
    for t in T:
        x, y = pos[t['key']]; r = 3 + 4 * math.sqrt(cnt[t['key']] / mc)
        anchor = 'middle'; ty = y + r + 4 if y >= 50 else y - r - 1.6
        svg.append(f'<a href="topics.html#{t["key"]}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#ffc400" stroke="#111" stroke-width=".4"/>'
                   f'<text x="{x:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="3.3" font-weight="700" fill="var(--ink)">{e(t[li])} {cnt[t["key"]]}</text></a>')
    svg.append('</svg>')
    pairs = sorted(co.items(), key=lambda x: -x[1])[:10]
    names = {t['key']: t[li] for t in T}
    tbl = '<table style="width:100%;border-collapse:collapse;font-size:14.5px">' + ''.join(
        f'<tr style="border-bottom:1px solid var(--line)"><td style="padding:6px 0">{e(names[a])} — {e(names[b])}</td><td style="text-align:right">{w}{"개 호" if lang == "ko" else ""}</td></tr>' for (a, b), w in pairs) + '</table>'
    note = ('원은 주제, 크기는 그 주제가 붙은 호의 수입니다. 선은 두 주제가 같은 호에 함께 붙은 횟수이고, 두 번 이상만 그렸습니다.' if lang == 'ko'
            else 'Circles are topics, sized by number of issues. Lines show how often two topics share an issue (drawn when 2 or more).')
    body = (f'<div class="grid2"><div class="box">{"".join(svg)}<p class="refs">{e(note)}</p></div><div><h2 style="margin-top:0">{"자주 함께 나온 주제" if lang == "ko" else "Topics that often appear together"}</h2>{tbl}</div></div>')
    t = ('주제 관계도', '어떤 주제가 같은 호에 자주 함께 나왔는지 선으로 이었습니다. 원을 누르면 주제별 모아보기로 갑니다.') if lang == 'ko' else \
        ('Topic graph', 'Which topics tend to appear in the same issue. Click a circle to open that topic.')
    write(lang, 'graph.html', page(lang, 'graph.html', t[0], t[1], body))

# ---------- 원문 자료실
def sources(lang):
    by = {}
    for i in ISS:
        s = open(os.path.join(ROOT, f'gongjeong-{i["n"]:02d}.html'), encoding='utf-8').read()
        if lang == 'en' and os.path.exists(os.path.join(ROOT, f'en/gongjeong-{i["n"]:02d}.html')):
            s = open(os.path.join(ROOT, f'en/gongjeong-{i["n"]:02d}.html'), encoding='utf-8').read()
        box = re.search(r'<details class="srcbox">[\s\S]*?</details>', s)
        if not box: continue
        for href, txt in re.findall(r'<a href="(https?://[^"]+)"[^>]*>([\s\S]*?)</a>', box.group(0)):
            k = href.split('#')[0].rstrip('/')
            if k not in by: by[k] = dict(href=href, text=clean(txt), issues=[])
            if i['n'] not in by[k]['issues']: by[k]['issues'].append(i['n'])
    prim_pat = r'공식|1차|official|primary'
    groups = defaultdict(list)
    for v in by.values():
        dom = urlparse(v['href']).netloc.replace('www.', '')
        v['dom'] = dom; v['prim'] = bool(re.search(prim_pat, v['text'], re.I))
        groups['prim' if v['prim'] else 'other'].append(v)
    lab = {'prim': ('공식·1차 자료', 'Official and primary sources'), 'other': ('보도·분석', 'Reports and analysis')}
    li = 0 if lang == 'ko' else 1
    body = f'<p class="refs">{"출처" if lang == "ko" else "Sources"}: {len(by)} · {"공식·1차" if lang == "ko" else "official/primary"}: {len(groups["prim"])}</p>'
    for g in ('prim', 'other'):
        items = sorted(groups[g], key=lambda v: (-max(v['issues']), v['dom']))
        body += f'<h2>{lab[g][li]} <small style="font-size:14px;color:var(--mut);font-weight:400">{len(items)}</small></h2>'
        for v in items:
            badge = '<span class="badge">1차</span>' if (v['prim'] and lang == 'ko') else ('<span class="badge">Primary</span>' if v['prim'] else '')
            body += f'<div class="src">{badge}<a href="{e(v["href"])}" target="_blank" rel="noopener">{e(v["text"])}</a> <span class="refs">{e(v["dom"])} · ' + ' '.join(ilink(n, lang) for n in sorted(v['issues'])) + '</span></div>'
    t = ('원문 자료실', '1호부터 지금까지 본문에 단 출처를 한곳에 모았습니다. 공식·1차 자료와 보도·분석을 나누고, 그 출처를 쓴 호를 붙였습니다.') if lang == 'ko' else \
        ('Source library', 'Every source cited since Issue 1, in one place — official and primary sources separated from reports and analysis, with the issues that used them.')
    write(lang, 'sources.html', page(lang, 'sources.html', t[0], t[1], body))


def build_404():
    """GitHub Pages 404. 어느 깊이의 주소에서도 뜨므로 링크는 절대 주소로 바꾼다."""
    B = 'https://fablens.github.io/weekly/'
    body = ('<p><a href="index.html">대문으로 가기</a> · <a href="index.html#tools">검색·물어보기 상자</a> · <a href="topics.html">주제별 모아보기</a></p>'
            '<p lang="en">Page not found. <a href="en/index.html">Go to the English edition</a>.</p>')
    s = page('ko', '404.html', '페이지를 찾을 수 없습니다', '주소가 바뀌었거나 없는 호입니다. 호 파일은 gongjeong-NN.html(두 자리 호수) 형식입니다.', body)
    s = re.sub(r'(href|src)="(?!https?:|#|mailto:)([^"]+)"', lambda m: f'{m.group(1)}="{B}{m.group(2)}"', s)
    s = s.replace('<link rel="alternate" hreflang="en" href="https://fablens.github.io/weekly/en/404.html">', '')
    s = s.replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"', 1)
    open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    for lang in ('ko', 'en'):
        glossary(lang); topics(lang); companies(lang); cluster_map(lang); graph(lang); sources(lang)
    build_404()
    print('collections ok')
