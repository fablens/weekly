#!/usr/bin/env python3
"""호 끝에 '같이 읽으면 좋은 호' 3개와 이전·다음 호 링크를 단다.
점수: 본문이 직접 부르는 호(예: '23호에서')·그 호를 부르는 뒤 호 3점 + 같은 용어 1점씩 + 같은 주제 비율 2점.
site_data.py 다음에 돌린다(<!--related--> 표지, 다시 돌려도 같은 결과). 사용: python3 tools/related.py
"""
import html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))
I = {i['n']: i for i in D['issues']}
e = lambda s: html.escape(re.sub(r'\s+', ' ', str(s)), quote=False)

def body(n):
    s = open(os.path.join(ROOT, f'gongjeong-{n:02d}.html'), encoding='utf-8').read()
    s = re.sub(r'<!--(figs|guess|corners|related)-->[\s\S]*?(<!--/\1-->|$)', ' ', s)
    s = re.sub(r'<(script|style|svg)[\s\S]*?</\1>', ' ', s)
    return re.sub(r'<[^>]+>', ' ', s)

REFS = {n: {int(m) for m in re.findall(r'(\d{1,2})호(?:에서|의|를|가|와|·|\)| 참조| 후속| 캘린더| 예고)', body(n)) if 0 < int(m) < n} for n in I}

def score(a, b):
    s = 3 * ((b in REFS[a]) + (a in REFS[b]))
    s += len(set(I[a]['terms']) & set(I[b]['terms']))
    ta, tb = set(I[a]['topics']), set(I[b]['topics'])
    s += 2 * len(ta & tb) / (len(ta | tb) or 1)
    return s

def related(n):
    c = sorted((m for m in I if m != n and abs(m - n) > 1), key=lambda m: (-score(n, m), -m))
    return c[:3]

L = dict(ko=dict(h='같이 읽으면 좋은 호', prev='← 이전 호', next='다음 호 →', why='이 호가 부르는 호' , n='{n}호'),
         en=dict(h='Read with this issue', prev='← Previous issue', next='Next issue →', why='', n='Issue {n}'))
CSS = """<style id="related-css">
.related .rgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:14px;margin-top:14px}
.related .rc{display:block;padding:16px 18px;border:1px solid var(--line);text-decoration:none;color:var(--body);background:var(--bg)}
.related .rc:hover{border-color:var(--ink)}.related .rc small{display:block;font-size:12px;color:var(--mut);margin-bottom:6px}
.related .rc b{display:block;font-size:17px;color:var(--ink);line-height:1.4}
.related .rnav{display:flex;justify-content:space-between;gap:12px;margin-top:22px;font-weight:700}
.related .rnav a{color:var(--ink);text-decoration:none;border-bottom:2px solid #ffc400}
@media print{.related{display:none}}
</style>"""

def block(n, lang):
    t = L[lang]
    cards = []
    for m in related(n):
        i = I[m]; x = i[lang]
        date = i['date_ko'] if lang == 'ko' else i['date']
        cards.append(f'<a class="rc" href="gongjeong-{m:02d}.html"><small>{t["n"].format(n=m)} · {e(date)}</small><b>{e(x["title"])}</b></a>')
    nav = []
    nav.append(f'<a href="gongjeong-{n - 1:02d}.html">{t["prev"]}</a>' if n - 1 in I else '<span></span>')
    if n + 1 in I: nav.append(f'<a href="gongjeong-{n + 1:02d}.html">{t["next"]}</a>')
    return (f'<!--related--><section class="block related" id="s-rel"><div class="wrap"><div class="sec-title">{t["h"]}</div>'
            f'<div class="rgrid">{"".join(cards)}</div><div class="rnav">{"".join(nav)}</div></div></section><!--/related-->\n')

def main():
    for n in I:
        for lang, p in (('ko', f'gongjeong-{n:02d}.html'), ('en', f'en/gongjeong-{n:02d}.html')):
            fp = os.path.join(ROOT, p); s = open(fp, encoding='utf-8').read()
            s = re.sub(r'<!--related-->[\s\S]*?<!--/related-->\n', '', s)
            s = re.sub(r'\n?<style id="related-css">[\s\S]*?</style>', '', s)
            k = s.find('<!--corners-->')
            if k < 0: k = s.find('<section class="sub-cta"')
            if k < 0: print('no anchor', p); continue
            s = s[:k] + block(n, lang) + s[k:]
            s = s.replace('</head>', CSS + '\n</head>', 1)
            open(fp, 'w', encoding='utf-8').write(s)
    print('related ok', {n: related(n) for n in (1, 13, 26)})

if __name__ == '__main__':
    main()
