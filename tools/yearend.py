#!/usr/bin/env python3
"""2026 결산 특별호 (KO·EN). 숫자는 모두 1~26호 본문에 실린 값이고, 줄마다 그 숫자가 실린 호를 단다.
사용: python3 tools/yearend.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collect_pages import page, write, e, ilink, ROOT
from dash_pages import SERIES, line_svg, PRED

D = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))

T = dict(
 ko=dict(title='2026 결산 — 절반을 넘은 해', lead='스물여섯 번의 월요일을 숫자 다섯 줄, 장면 다섯 개, 채점표 한 장으로 다시 봅니다.',
   three=[('반도체가 수출의 절반을 넘었다.', '7월 40.3%에서 출발해 9월 49.86%, 10월 49.0%로 문턱에서 멈췄다가 11월 51.8%로 처음 넘었다.', [7, 15, 19, 24]),
          ('슈퍼사이클은 손익계산서에 찍혔다.', '삼성전자 3분기 잠정 영업이익 107.4조 원, SK하이닉스 분기 매출 첫 100조(104.6조), 마이크론 회계 1분기 매출 636억 달러.', [16, 19, 26]),
          ('연말, 기울기가 꺾이는 신호가 나왔다.', '128Gb 낸드 고정가가 23개월 만에 처음 내렸고, D램 현물과 고정가의 차이는 1.50달러까지 줄었다.', [24, 26])],
   h_num='숫자로 본 하반기', h_scene='올해의 장면 다섯', h_score='예측 성적표', h_fab='공정 한 컷 26편', h_watch='2027년에 지켜볼 것',
   scenes=[('7월 10일, 나스닥', 'SK하이닉스 ADR 공모가 149달러, 첫 거래 170달러 안팎.', 3),
           ('9월 16일, 연준', '3년 만의 금리 인상(0.25%p)에도 필라델피아 반도체지수는 +3.14%.', 13),
           ('11월 19일 오후 2시 9분', '연간 수출 1조 달러 돌파. 미국·독일·중국에 이어 세계 네 번째.', 22),
           ('11월, 51.8%', '절반 문턱에서 네 번 멈춘 뒤 다섯 번째에 넘었다.', 24),
           ('12월 15일, IEDM 메모리 세션', 'D램을 세우고 쌓는 두 갈래가 같은 무대에 올랐다.', 25)],
   score='판정이 끝난 {d}건 중 적중 {h}건, 부분 적중 {p}건, 벗어남 {m}건이고 진행 중은 {o}건이다. 벗어난 세 건 중 두 건은 컨센서스가 실적보다 높았고, 한 건은 실적이 회사 가이던스보다 높았다.',
   watch=[('D램 고정거래가가 처음 내리는 달', 24), ('현물−고정 차이가 0 아래로 내려가는지', 26), ('새 클린룸이 같은 반기에 열리는 2027년 하반기', 26),
          ('ISSCC 2027(2월 14~18일 잠정), VLSI 2027(6월 20~24일, 교토)', None), ('3D D램 양산 시계: 업계 발언 기준 4~5년', 23)],
   ics='2027 일정 캘린더 받기(.ics)', more='지표 대시보드', more2='예측 성적표 전체', note='숫자는 각 호 발행 시점의 잠정치·보도 기준이며 이후 확정치와 다를 수 있습니다. 본 브리핑은 투자 권유가 아닙니다.'),
 en=dict(title='2026 in review — the year chips passed half', lead='Twenty-six Mondays, revisited in five numbers, five scenes and one scorecard.',
   three=[('Chips passed half of all exports.', 'From 40.3% in July to 49.86% in September and 49.0% in October — stalled at the threshold — then 51.8% in November, the first time over.', [7, 15, 19, 24]),
          ('The supercycle hit the income statement.', "Samsung's Q3 preliminary operating profit ₩107.4 trillion, SK hynix's first ₩100 trillion quarter (₩104.6T), Micron's fiscal Q1 revenue $63.6 billion.", [16, 19, 26]),
          ('By year-end, the slope began to bend.', 'The 128Gb NAND contract price fell for the first time in 23 months, and the DRAM spot premium over contract shrank to $1.50.', [24, 26])],
   h_num='The second half in numbers', h_scene='Five scenes of the year', h_score='Prediction scorecard', h_fab='26 Fab Notes', h_watch='What to watch in 2027',
   scenes=[('July 10, Nasdaq', 'SK hynix ADR priced at $149, first trade around $170.', 3),
           ('September 16, the Fed', 'The first rate hike in three years (0.25pp), yet the Philadelphia Semiconductor Index rose 3.14%.', 13),
           ('November 19, 2:09 p.m.', 'Annual exports passed $1 trillion — fourth in the world after the US, Germany and China.', 22),
           ('November, 51.8%', 'Four stops at the halfway mark, over on the fifth try.', 24),
           ('December 15, the IEDM memory session', 'Two paths to vertical and stacked DRAM on the same stage.', 25)],
   score='Of {d} settled forecasts, {h} hit, {p} partly hit and {m} were off; {o} are still open. Of the three that were off, two had consensus above actual results and one had results above company guidance.',
   watch=[('The first month DRAM contract prices fall', 24), ('Whether the spot–contract gap goes below zero', 26), ('2H 2027, when new cleanrooms open in the same half-year', 26),
          ('ISSCC 2027 (Feb 14–18, tentative), VLSI 2027 (June 20–24, Kyoto)', None), ('The 3D DRAM clock: 4–5 years to volume, per industry remarks', 23)],
   ics='Download the 2027 calendar (.ics)', more='Metrics dashboard', more2='Full scorecard', note='Figures are preliminary or reported as of each issue and may differ from final data. Not investment advice.'))

CSS = """<style>.y3{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:14px;margin:18px 0 8px}
.y3 div{padding:18px;background:var(--soft);border-top:4px solid var(--y)}.y3 b{display:block;font-size:19px;color:var(--ink);margin-bottom:8px}
.ycards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}.ycards .card{border:1px solid var(--line);padding:14px}
.ycards h3{font-size:15px;margin:0 0 6px;color:var(--ink)}.scene{display:grid;grid-template-columns:44px 1fr;gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.scene .k{font:800 26px/1 'Inter Tight',sans-serif;color:var(--y)}.scene b{color:var(--ink)}.fabl{columns:2 300px;font-size:14.5px}.fabl li{break-inside:avoid;margin:0 0 6px}
.watch li{margin:0 0 8px}.btnrow a{display:inline-block;margin:6px 10px 0 0;padding:10px 16px;border:1.5px solid var(--ink);color:var(--ink);text-decoration:none;font-weight:700}
h2{margin-top:44px}</style>"""

def build(lang):
    t = T[lang]
    refs = lambda ns: ' · '.join(ilink(n, lang) for n in ns)
    three = ''.join(f'<div><b>{e(a)}</b>{e(b)}<br><small>{refs(ns)}</small></div>' for a, b, ns in t['three'])
    cards = ''
    for s in SERIES:
        cards += f'<div class="card"><h3>{e(s[lang])}</h3>{line_svg(s, lang)}<small>{refs(sorted({p[3] for p in s["pts"]}))}</small></div>'
    scenes = ''.join(f'<div class="scene"><span class="k">{i + 1}</span><div><b>{e(a)}</b> — {e(b)} <small>{ilink(n, lang)}</small></div></div>'
                     for i, (a, b, n) in enumerate(t['scenes']))
    done = [p for p in PRED if p[8] != 'open']; hit = sum(1 for p in done if p[8] == 'hit')
    score = t['score'].format(d=len(done), h=hit, p=sum(1 for x in done if x[8] == 'part'), m=sum(1 for x in done if x[8] == 'off'), o=len(PRED) - len(done))
    fabs = ''.join(f'<li>{ilink(i["n"], lang, "#s-5")} {e(i[lang]["fab"])}</li>' for i in D['issues'] if i[lang].get('fab'))
    watch = ''.join(f'<li>{e(a)}' + (f' <small>{ilink(n, lang)}</small>' if n else '') + '</li>' for a, n in t['watch'])
    pre = '' if lang == 'ko' else '../'
    body = (f'<div class="y3">{three}</div>'
            f'<h2>{t["h_num"]}</h2><div class="ycards">{cards}</div>'
            f'<h2>{t["h_scene"]}</h2>{scenes}'
            f'<h2>{t["h_score"]}</h2><p style="font-size:18px;font-weight:700;color:var(--ink)">{e(score)}</p>'
            f'<h2>{t["h_fab"]}</h2><ol class="fabl">{fabs}</ol>'
            f'<h2>{t["h_watch"]}</h2><ul class="watch">{watch}</ul>'
            f'<div class="btnrow"><a href="{pre}calendar.ics" download>{t["ics"]}</a><a href="calendar.html">{"반도체 일정 페이지" if lang == "ko" else "Chip calendar page"}</a><a href="dashboard.html">{t["more"]}</a><a href="scorecard.html">{t["more2"]}</a></div>'
            f'<p class="refs" style="margin-top:28px">{e(t["note"])}</p>')
    write(lang, 'yearend-2026.html', page(lang, 'yearend-2026.html', t['title'], t['lead'], body, CSS).replace('img/og-site.png', 'img/og-yearend-2026.png' if lang == 'ko' else 'img/og-yearend-2026-en.png'))

if __name__ == '__main__':
    import shutil
    src = '/mnt/project-files/gongjeong/renewal/drafts/calendar-2027.ics'
    if os.path.exists(src): shutil.copy(src, os.path.join(ROOT, 'data/calendar-2027.ics'))
    for lang in ('ko', 'en'): build(lang)
    print('yearend ok')
