#!/usr/bin/env python3
"""호마다 '읽기 도우미'(읽는 법·예상 질문·용어 풀이·검수 방식)를 넣는다. KO·EN 모두.
다시 돌려도 같은 결과(<!--corners--> 표지 사이를 갈아 끼운다). 한국어판 꼬리말의 빈칸도 채운다.
사용: python3 tools/corners.py
"""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corners_data import GLOSSARY, FAQ

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def issue_count():  # 저장소에 있는 가장 큰 호 번호
    return max(int(f[10:12]) for f in os.listdir(ROOT) if re.fullmatch(r'gongjeong-\d\d\.html', f))
e = lambda s: html.escape(str(s), quote=False)

CSS = """<style id="corners-css">
.helper .hgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:18px}
.helper .hbox{border:1px solid var(--line);padding:18px 20px;background:var(--bg)}
.helper .hbox h4{font-size:16px;font-weight:700;color:var(--ink);margin:0 0 10px;display:flex;gap:8px;align-items:center}
.helper .hbox h4 i{font-style:normal;background:#ffc400;color:#111;font-size:12px;padding:1px 7px}
.helper dl{margin:0}.helper dt{font-weight:700;color:var(--ink);font-size:14.5px;margin-top:10px}
.helper dd{margin:3px 0 0;font-size:14px;color:var(--body);line-height:1.6}
.helper details{border-top:1px solid var(--line);padding:9px 0}.helper details:first-of-type{border-top:0}
.helper summary{cursor:pointer;font-weight:700;color:var(--ink);font-size:14.5px;list-style:none}
.helper summary::before{content:'Q ';color:var(--accent)}
.helper details p{margin:6px 0 0;font-size:14px;color:var(--body);line-height:1.65}
.helper ul{margin:0;padding-left:18px;font-size:14px;color:var(--body);line-height:1.7}
.helper .tag{display:inline-block;font-size:12px;padding:0 6px;border:1px solid var(--line);margin-right:4px}
@media print{.helper details{display:block}.helper details p{display:block}}
</style>"""

T = {
 'ko': dict(title='읽기 도우미', desc='처음 오신 분을 위한 읽는 법과, 이번 호에서 나올 법한 질문과 용어를 모았습니다.',
            how='읽는 법', faq='예상 질문', terms='용어 풀이', check='검수 방식',
            how_items=['<b>핵심 3줄</b>만 읽어도 이번 주 흐름은 따라갑니다.',
                       '<b>So what?</b>은 뉴스를 팹의 현실로 옮긴 해설, <b>기업 시사점</b>·<b>정책 시사점</b>은 판단에 쓸 결론입니다.',
                       '<b>(보도)</b>는 2차 보도 기반, <b>(필자 해석)</b>은 공개 정보에 대한 개인 견해, <b>(필자 계산)</b>은 발표 수치로 직접 계산한 값입니다.',
                       '<b>지난 호 후속</b> 배지가 붙은 카드는 앞선 호의 예고나 질문을 이어 받습니다.',
                       '<b>공정 한 컷</b>은 용어 하나를 현장 비유로 푸는 코너입니다.'],
            chk_line='이 호의 출처 링크 {src}건 · 공식 자료 표기 {prim}곳 · (보도) 표기 {rep}곳 · 필자 해석·계산 표기 {interp}곳.',
            chk_items=['모든 수치에 출처를 달고, 확인 못 한 값은 싣지 않고 다음 호 트래킹으로 넘깁니다.',
                       '전망은 확정 로드맵·업계 컨센서스·필자 해석으로 나눠 적습니다.',
                       '발행 전에 모든 링크와 출처 표기를 다시 확인합니다.',
                       '본 브리핑은 투자 권유가 아닙니다.'],
            more='용어 사전 전체 보기', more_href='../glossary.html'),
 'en': dict(title='Reading guide', desc='How to read this brief, plus questions and terms likely to come up in this issue.',
            how='How to read', faq='Likely questions', terms='Terms', check='How we check',
            how_items=['Reading just the <b>Top 3</b> keeps you up with the week.',
                       '<b>So what?</b> translates the news into fab reality; <b>Business</b> and <b>Policy takeaways</b> are conclusions for decisions.',
                       '<b>(reported)</b> means based on secondary reports; <b>(Author\'s interpretation)</b> is a personal view on public information; <b>(author\'s calculation)</b> is computed from announced figures.',
                       'Cards with a <b>follow-up</b> badge pick up a preview or question from an earlier issue.',
                       '<b>Fab Note</b> explains one term with an analogy from the fab floor.'],
            chk_line='Source links in this issue: {src} · official-source labels: {prim} · (reported) labels: {rep} · author interpretation/calculation labels: {interp}.',
            chk_items=['Every figure carries a source; values we could not confirm are left out and tracked from a later issue.',
                       'Outlooks are labeled as firm roadmap, industry consensus or author\'s interpretation.',
                       'Every link and source label is checked again before publishing.',
                       'This brief is not investment advice.'],
            more='See the full glossary', more_href='../en/glossary.html'),
}

def body_text(s):
    s = re.sub(r'<!--(figs|corners)-->[\s\S]*?<!--/\1-->', '', s)
    s = re.sub(r'<(script|style|svg|head)[\s\S]*?</\1>', '', s)
    return html.unescape(re.sub(r'<[^>]+>', ' ', s))

def terms_for(text_ko):
    found = []
    for g in GLOSSARY:
        # '12나노'에서 '2나노'를 찾지 않도록 앞자리 숫자를 막는다
        pos = [m.start() for a in g[1] for m in [re.search(r'(?<!\d)' + re.escape(a), text_ko)] if m]
        if pos: found.append((min(pos), g))
    found.sort(key=lambda x: x[0])
    return [g for _, g in found[:6]]

def counts(s, lang):
    srcbox = re.search(r'<details class="srcbox">[\s\S]*?</details>', s)
    src = len(set(re.findall(r'href="(https?://[^"]+)"', srcbox.group(0)))) if srcbox else 0
    t = body_text(s)
    if lang == 'ko':
        prim = t.count('(공식') + t.count('공식,') + len(re.findall(r'\((?:회사 발표|[^()공]*1차)\)', t)); rep = t.count('(보도'); interp = t.count('필자 해석') + t.count('필자 계산') + t.count('필자 추정') + t.count('필자 어림')
    else:
        prim = t.count('(official') + t.count('official,') + len(re.findall(r'\((?:company statement|(?:(?!official)[^()])*primary)\)', t)); rep = t.count('(reported') + t.count('as reported'); interp = len(re.findall(r"[Aa]uthor's (interpretation|calculation|estimate|rough estimate)", t))
    return dict(src=src, prim=prim, rep=rep, interp=interp)

def block(n, lang, s, terms):
    L = T[lang]
    how = '<ul>' + ''.join(f'<li>{x}</li>' for x in L['how_items']) + '</ul>'
    qa = ''
    for q in FAQ.get(n, []):
        Q, A = (q[0], q[1]) if lang == 'ko' else (q[2], q[3])
        qa += f'<details><summary>{e(Q)}</summary><p>{e(A)}</p></details>'
    dl = '<dl>' + ''.join(
        f'<dt>{e(g[0] if lang == "ko" else g[2])}</dt><dd>{e(g[3] if lang == "ko" else g[4])}</dd>' for g in terms) + '</dl>'
    dl += f'<p style="margin:12px 0 0;font-size:13px"><a href="glossary.html">{L["more"]} →</a></p>'
    c = counts(s, lang)
    chk = f'<p style="margin:0 0 8px;font-size:14px;color:var(--ink)">{L["chk_line"].format(**c)}</p><ul>' + ''.join(f'<li>{e(x)}</li>' for x in L['chk_items']) + '</ul>'
    box = lambda t, i, b: f'<div class="hbox"><h4><i>{i}</i>{t}</h4>{b}</div>'
    return (f'<!--corners--><section class="block helper" id="s-help"><div class="wrap">'
            f'<div class="sec-title">{L["title"]}</div><div class="sec-desc">{L["desc"]}</div><div class="hgrid">'
            + box(L['how'], '1', how) + box(L['faq'], '2', qa) + box(L['terms'], '3', dl) + box(L['check'], '4', chk)
            + '</div></div></section><!--/corners-->')

def run():
    for n in range(1, issue_count() + 1):
        ko = os.path.join(ROOT, f'gongjeong-{n:02d}.html'); en = os.path.join(ROOT, f'en/gongjeong-{n:02d}.html')
        sko = open(ko, encoding='utf-8').read()
        terms = terms_for(body_text(sko))
        for lang, p in (('ko', ko), ('en', en)):
            if not os.path.exists(p): continue
            s = open(p, encoding='utf-8').read()
            s = re.sub(r'<!--corners-->[\s\S]*?<!--/corners-->\n?', '', s)
            s = re.sub(r'<style id="corners-css">[\s\S]*?</style>\n?', '', s)
            if lang == 'ko':
                s = s.replace('발행인: (이름) · 구독: (뉴스레터 주소)', '발행인 이창원 · 구독 manufacturinginsight.substack.com')
            blk = block(n, lang, s, terms)
            i = s.find('<section class="sub-cta"')
            if i < 0: print('NO sub-cta', p); continue
            s = s[:i] + blk + '\n' + s[i:]
            s = s.replace('</head>', CSS + '\n</head>', 1)
            open(p, 'w', encoding='utf-8').write(s)
    print('corners ok')

if __name__ == '__main__':
    run()
