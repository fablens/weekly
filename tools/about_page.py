#!/usr/bin/env python3
"""처음 온 독자용 소개 페이지 about.html (KO·EN). collect_pages.page() 틀을 쓴다. 다시 돌려도 같은 결과.
사용: python3 tools/about_page.py
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_pages as C
import dash_pages as DP

e, ISS = C.e, {i['n']: i for i in C.ISS}
PICKS = [  # (호, 고른 이유 KO, EN)
 (22, '수출 1조 달러라는 큰 숫자를 반도체를 뺀 순위로 다시 읽은 호입니다.',
      'Reads the $1 trillion export headline again, ranked without chips.'),
 (20, '엔비디아가 TSMC에 3D D램 생산을 요청했다는 보도를 면적당 가치로 따지고, 3D D램이 왜 어려운지 공정으로 풀어 본 호입니다.',
      'Weighs the report that Nvidia asked TSMC to consider making 3D DRAM, using value per area, and explains in process terms why 3D DRAM is hard.'),
 (25, '석 달 전에 적어 둔 네 가지 질문을 12월 IEDM 발표와 맞춰 본 호입니다.',
      'Checks four questions written down three months earlier against the December IEDM papers.'),
]
FIXES = [  # (날짜, KO, EN) 발행 뒤 고친 기록. 새로 고치면 맨 위에 추가
 ('2026.12.24', '1·3·19·25·26호 8곳 표기 보강. 근거의 성격을 밝힌 곳 3곳((회사 측 설명)·(보도)·(발표 기준)), 필자 해석임을 밝힌 곳 2곳, 뜻을 더 분명히 쓴 곳 3곳입니다. 바뀐 수치는 없습니다.',
  'Labels clarified in 8 places across Issues 1, 3, 19, 25 and 26: 3 now state the kind of source (company statement, press report, as announced), 2 are marked as the author\'s interpretation, and 3 were reworded for clarity. No figures changed.'),
]
SUB = 'https://manufacturinginsight.substack.com/subscribe?utm_source=site&amp;utm_medium=about'

def title_of(i, lang):
    m = re.search(r"'title': ['\"](.+?)['\"],", str(i[lang]))
    return m.group(1) if m else ''

def build(lang):
    ko = lang == 'ko'
    own = [p for p in DP.PRED if p[1] == '이 브리핑']; cnt = {k: sum(1 for p in DP.PRED if p[-1] == k) for k in DP.VERD}
    nsrc = len(re.findall(r'<div class="src">', open(os.path.join(C.ROOT, 'sources.html' if ko else 'en/sources.html'), encoding='utf-8').read()))
    corners = [('So what? 해설', '이미 아는 뉴스를 팹의 현실로 옮겨 "그래서 무엇이 달라지나"를 씁니다.'),
               ('K-클러스터 레이더', '용인·평택·이천 등 국내 투자 소식을 기업 시사점과 정책 시사점으로 나눠 씁니다.'),
               ('논문에서 온 신호', '학회와 논문에서 뉴스보다 2~3년 빠른 신호를 골라 양산까지의 시간표와 함께 풉니다.'),
               ('공정 한 컷', '매호 공정 하나를 현장의 비유 하나로 설명합니다.')] if ko else \
              [('So what?', 'Turns news you already know into what it means on the fab floor.'),
               ('K-Radar', "Korea's cluster and investment news, with separate takeaways for companies and for policy."),
               ('Signals from papers', 'Conference and journal results that run two to three years ahead of the news, with a timeline to volume production.'),
               ('Fab Note', 'One process step each issue, explained with one image from the fab.')]
    b = '<h2>' + ('무엇을 쓰나' if ko else 'What this is') + '</h2>'
    b += ('<p>전직 팹 엔지니어가 매주 월요일 쓰는 반도체 위클리입니다. 한 주의 뉴스를 공정(工程)의 눈으로 해설하고, 기업과 정책 양쪽에 공정(公正)하게 번역합니다. 읽는 데 10분쯤 걸립니다.</p>' if ko else
          '<p>A weekly on Korean semiconductors, written every Monday by a former fab engineer. It reads the week\'s news through the process line and translates it fairly for both companies and policymakers. About a ten-minute read.</p>')
    b += '<div class="grid2">' + ''.join(f'<div class="box"><b>{e(t)}</b><p style="margin:4px 0 0">{e(d)}</p></div>' for t, d in corners) + '</div>'
    b += '<h2>' + ('먼저 읽어 볼 세 편' if ko else 'Three issues to start with') + '</h2>'
    for n, wk, we in PICKS:
        i = ISS[n]
        b += (f'<div class="term"><h3><a href="gongjeong-{n:02d}.html">{e(title_of(i, lang))}</a><small>{C.ino(n, lang)} · {C.dlabel(i, lang)}</small></h3>'
              f'<p>{e(wk if ko else we)}</p></div>')
    b += '<h2>' + ('숫자를 확인하는 방법' if ko else 'How the numbers are checked') + '</h2><ul>'
    rules = [f'모든 수치에 기관과 날짜를 붙입니다. 보도에 기댄 수치는 (보도), 추정은 (추정)으로 표시합니다.',
             '전망은 확정된 계획, 업계 컨센서스, 필자 해석으로 나눠 씁니다.',
             '발표 수치로 직접 계산한 값에는 (필자 계산)을 붙입니다.',
             '확인하지 못한 숫자는 싣지 않고 다음 호에서 다시 확인합니다.',
             '조사·번역·사이트 제작에 AI를 씁니다. 판정과 해석은 필자가 직접 합니다.',
             '필자는 이 발행물에서 다루는 개별 반도체 종목을 직접 보유하지 않습니다.',
             f'본문에 단 출처 {nsrc}건은 <a href="sources.html">원문 자료실</a>에 모아 두었습니다.',
             f'지난 호에 기록한 회사·시장·증권사와 이 브리핑의 전망이 맞았는지 <a href="scorecard.html">예측 성적표</a>에서 채점합니다. 기록한 {len(DP.PRED)}건 가운데 적중 {cnt["hit"]}, 부분 적중 {cnt["part"]}, 벗어남 {cnt["off"]}, 진행 중 {cnt["open"]}건이고, 이 중 {len(own)}건이 이 브리핑 자신의 예측입니다.'] if ko else \
            ['Every number carries its source and date. Figures that rest on press reports are marked (reported); estimates are marked (est.).',
             'Outlooks are split into confirmed plans, industry consensus and the author\'s reading.',
             'Values the author calculated from published figures are marked (author\'s calculation).',
             'Numbers that could not be confirmed are left out and checked again the next week.',
             'AI is used for research, translation and building this site. The calls and interpretations are the author\'s own.',
             'The author does not directly hold shares in the individual chip companies covered here.',
             f'All {nsrc} sources cited in the text are collected in the <a href="sources.html">source library</a>.',
             f'Forecasts recorded in past issues, from companies, markets, brokers and this brief, are graded on the <a href="scorecard.html">scorecard</a>: of {len(DP.PRED)} recorded, {cnt["hit"]} hit, {cnt["part"]} partly, {cnt["off"]} off and {cnt["open"]} open; {len(own)} are this brief\'s own calls.']
    b += ''.join(f'<li>{r}</li>' for r in rules) + '</ul>'
    b += '<h2>' + ('고친 기록' if ko else 'Corrections log') + '</h2>'
    b += ('<p>발행한 뒤 고친 곳은 숨기지 않고 여기에 적습니다. 수치를 바꾸면 무엇을 왜 바꿨는지 함께 적습니다.</p><ul>' if ko else
          '<p>Changes made after publication are logged here, not hidden. When a number changes, the log says what changed and why.</p><ul>')
    b += ''.join(f'<li><b>{d}</b> {e(k if ko else en)}</li>' for d, k, en in FIXES) + '</ul>'
    b += ('<p class="refs">공개된 자료만 씁니다. 본 발행물은 투자 권유가 아닙니다.</p>' if ko else
          '<p class="refs">Public sources only. Not investment advice.</p>')
    b += '<h2>' + ('받아 보기' if ko else 'Follow') + '</h2>'
    b += (f'<p><a href="{SUB}" target="_blank" rel="noopener">Substack에서 구독하기</a> · <a href="feed.xml">RSS</a> · <a href="index.html">지난 호 전체</a></p>' if ko else
          f'<p><a href="{SUB}" target="_blank" rel="noopener">Subscribe on Substack</a> (Korean) · <a href="feed.xml">RSS</a> · <a href="index.html">All issues</a></p>')
    t = ('처음 오신 분께', '「공정한 시선」이 어떤 발행물인지, 무엇부터 읽으면 좋은지, 숫자를 어떻게 확인하는지 한 쪽에 모았습니다.') if ko else \
        ('New here?', 'What this weekly is, where to start, and how its numbers are checked, on one page.')
    C.write(lang, 'about.html', C.page(lang, 'about.html', t[0], t[1], b))

if __name__ == '__main__':
    for lang in ('ko', 'en'): build(lang)
    print('about ok')
