#!/usr/bin/env python3
"""반도체 일정 calendar.html (KO·EN) + calendar.ics (휴대폰 달력 구독용). 2027년 상반기.
날짜는 주최 측 공지(링크) 또는 관례(변동 가능 표시). 오늘 기준 지난 일정·다음 일정 표시는 브라우저에서 계산한다.
다시 돌려도 같은 결과. 사용: python3 tools/calendar_page.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_pages as C

e = C.e
K = {'data': ('수출·지표', 'Data'), 'earn': ('실적', 'Earnings'), 'conf': ('학회·전시', 'Conference'), 'pol': ('정책', 'Policy'), 'rate': ('금리', 'Rates')}
FOMC = 'https://www.federalreserve.gov/newsevents/pressreleases/monetary20250905a.htm'
# (시작, 끝, 종류, KO, EN, 왜 보나 KO, EN, 출처 url 또는 '', 확정 여부, 관련 호)
EV = [
 ('2026-12-31', '', 'pol', '삼성전자·SK하이닉스 중국 공장 미국 장비 반입 승인 만료', "US equipment approval for Samsung's and SK hynix's China fabs expires", '내년분 승인 여부와 범위(27호)', 'Whether next year is approved, and how wide (Issue 27)', '', False, [27]),
 ('2027-01-01', '', 'pol', '미국 수출통제 현대화법(S.6088) 대통령 처리 시한', 'Deadline for presidential action on the US Export Control Modernization Act (S.6088)', '서명 없이 법이 되는지, 90일 안에 나올 장비 목록(27호)', 'Whether it becomes law unsigned; equipment list due within 90 days (Issue 27)', '', False, [27]),
 ('2027-01-06', '2027-01-09', 'conf', 'CES 2027 (라스베이거스)', 'CES 2027 (Las Vegas)', '차세대 메모리·AI PC 발표', 'Next-gen memory and AI PC launches', '', False, []),
 ('2027-01-08', '', 'earn', '삼성전자 4분기 잠정실적', 'Samsung Electronics Q4 preliminary results', '분기 영업이익 100조 이후 첫 연말 성적(19호)', 'First year-end print after the ₩100 trillion quarter (Issue 19)', '', False, [14, 19]),
 ('2027-01-18', '', 'pol', 'BIS 원격 접근 규칙 의견 제출 기한', 'BIS remote-access rule comment deadline', '수출통제가 메모리 기업 실적에 닿는 경로(26호)', "How export controls reach memory makers' earnings (Issue 26)", '', True, [26]),
 ('2027-01-26', '2027-01-27', 'rate', '미국 FOMC', 'US FOMC meeting', '9월 금리 인상 이후 다음 결정(13호)', 'The next step after the September hike (Issue 13)', FOMC, True, [10, 13]),
 ('2027-01-27', '', 'pol', '반도체클러스터 지정 신청 마감', 'Chip cluster designation deadline', '반도체특별법 첫 지정 공모(26호)', 'First designation round under the chip act (Issue 26)', '', True, [26]),
 ('2027-02-14', '2027-02-18', 'conf', 'ISSCC 2027 (샌프란시스코)', 'ISSCC 2027 (San Francisco)', '4F²·HBM 회로 발표, 양산까지의 거리 판정을 다시 본다', 'Memory circuit papers, a fresh check on our distance verdicts', 'https://www.isscc.org/program', True, [25, 26]),
 ('2027-02-17', '2027-02-19', 'conf', 'SEMICON Korea 2027 (코엑스)', 'SEMICON Korea 2027 (COEX)', '국내 장비·소재사 신제품', 'New tools and materials from Korean suppliers', 'https://www.coex.co.kr/en/exhibitions/%ec%84%b8%eb%af%b8%ec%bd%98-%ec%bd%94%eb%a6%ac%ec%95%84-2027/', True, []),
 ('2027-02-21', '2027-02-25', 'conf', 'SPIE Advanced Lithography + Patterning 2027 (새너제이)', 'SPIE Advanced Lithography + Patterning 2027 (San Jose)', 'High-NA 레지스트·확률적 결함', 'High-NA resists and stochastic defects', 'https://www.laserfocusworld.com/events/event/55381192/spie-the-intl-society-for-optics-photonics-spie-advanced-lithography-patterning-2027', True, [16, 25]),
 ('2027-03-16', '2027-03-17', 'rate', '미국 FOMC', 'US FOMC meeting', '', '', FOMC, True, [13]),
 ('2027-04-27', '2027-04-28', 'rate', '미국 FOMC', 'US FOMC meeting', '', '', FOMC, True, [13]),
 ('2027-06-01', '2027-06-04', 'conf', 'ECTC 2027 (콜로라도)', 'ECTC 2027 (Colorado)', '하이브리드 본딩 다이-웨이퍼 수율', 'Die-to-wafer hybrid bonding yield', 'https://www.laserfocusworld.com/events/event/55382740/ectc-2027', True, [5]),
 ('2027-06-08', '2027-06-09', 'rate', '미국 FOMC', 'US FOMC meeting', '', '', FOMC, True, [13]),
 ('2027-06-20', '', 'conf', 'VLSI Symposium 2027 (교토)', 'VLSI Symposium 2027 (Kyoto)', 'CFET·강유전체·3D D램', 'CFET, ferroelectrics, 3D DRAM', '', False, [1, 13]),
]
# 매달 되풀이 (관례, 변동 가능)
for m in range(1, 7):
    EV += [(f'2027-{m:02d}-01', '', 'data', '월간 수출입 동향 (산업부)', 'Monthly trade data (trade ministry)', '반도체가 수출의 절반을 계속 넘는지(\'수출의 절반\' 이야기)', 'Whether chips stay above half of exports', '', False, [24]),
           (f'2027-{m:02d}-10', '', 'data', 'TSMC 월 매출 공시', 'TSMC monthly revenue', 'AI 수요를 달마다 확인하는 숫자', 'A monthly read on AI demand', '', False, [21, 25]),
           (f'2027-{m:02d}-21', '', 'data', '1~20일 수출 (관세청)', 'Exports, days 1–20 (customs)', '월말 전 첫 신호', 'The first signal before month-end', '', False, [22, 27])]
EV.sort(key=lambda x: (x[0], x[2]))
# 지난 행사 요약 (2026년 하반기). (기간 KO, EN, 이름 KO, EN, 핵심 KO 리스트, EN 리스트, 출처 [(이름,url)], 관련 호)
PAST = [
 ('6.14–18', 'Jun 14–18', 'VLSI 심포지엄 2026 (호놀룰루)', 'VLSI Symposium 2026 (Honolulu)',
  ['주제: VLSI 혁신으로 AI의 최전선을 넓힌다', '기조연설: 메모리 대역폭·연결·전력·열·패키징을 함께 최적화해야 한다(OpenAI)', '2.5D 패키징의 UCIe, 실리콘 포토닉스, 3D 적층의 열 문제(TSMC)', '병목은 메모리: D램·낸드·HBM·하이브리드 본딩·CXL(마이크론)', 'AI로 팹 운영을 최적화하는 장비(TEL)'],
  ['Theme: advancing the AI frontier through VLSI innovation', 'Keynote: memory bandwidth, interconnect, power, thermal and packaging must be co-optimized (OpenAI)', 'UCIe in 2.5D packaging, silicon photonics, thermal limits of 3D stacking (TSMC)', 'Memory as the bottleneck: DRAM, NAND, HBM, hybrid bonding, CXL (Micron)', 'Using AI to optimize fab operations (TEL)'],
  [('VLSI release', 'https://www.vlsisymposium.org/wp-content/uploads/2026/06/VLSI2026_-Lead-Release_Korean.pdf')], [1]),
 ('8월', 'Aug', 'FMS 2026 (산타클라라)', 'FMS 2026 (Santa Clara)',
  ['삼성: 400단을 넘는 10세대 V낸드, 9세대보다 저장 밀도 약 58% 높음', 'SK하이닉스: 웨이퍼 본딩을 쓴 375단 낸드, 16단 HBM4'],
  ['Samsung: 10th-gen V-NAND above 400 layers, about 58% denser than the 9th gen', 'SK hynix: 375-layer NAND using wafer bonding, 16-high HBM4'],
  [('Samsung Newsroom', 'https://news.samsung.com/global/samsung-unveils-next-gen-3d-memory-vision-at-fms-2026-charting-the-future-of-ai-infrastructure'), ('StorageReview', 'https://storagereview.com/news/sk-hynix-at-fms-2026-16-high-hbm4-wafer-bonded-375-layer-nand-and-a-tiered-memory-pitch')], [12, 24]),
 ('8월', 'Aug', 'Hot Chips 2026', 'Hot Chips 2026',
  ['마이크론: 연산은 2년에 3배, HBM 대역폭은 2배. 메모리 벽이 커진다', 'GPU 패키지 안 메모리 실리콘이 GPU 실리콘의 약 8배'],
  ['Micron: compute triples every two years while HBM bandwidth doubles; the memory wall widens', 'Memory silicon in a GPU package is about 8 times the GPU silicon'],
  [('Wccftech', 'https://wccftech.com/micron-says-ai-memory-wall-worsening-compute-outruns-hbm-bandwidth-by-3x-every-two-years/')], [7, 23]),
 ('9.2–4', 'Sep 2–4', 'SEMICON Taiwan 2026 (타이베이)', 'SEMICON Taiwan 2026 (Taipei)',
  ['AI·HPC, 첨단 공정과 첨단 패키징', '스마트 팹 전시관과 양자기술 전시관을 새로 열었다'],
  ['AI and HPC, advanced nodes and advanced packaging', 'New Smart Fab and Quantum Technology zones'],
  [('SEMI release', 'https://www.semi.org/en/semi-press-release/semicon-taiwan-2026-to-serve-as-global-stage-where-the-semiconductor-industry-defines-whats-next')], []),
 ('9월', 'Sep', 'SPIE Photomask + EUV 2026', 'SPIE Photomask + EUV 2026',
  ['imec: 기존 화학증폭형 레지스트로 High-NA 한 번 노광에 22나노 피치'],
  ['imec: 22nm pitch in a single High-NA exposure with conventional chemically amplified resist'],
  [('imec', 'https://www.imec-int.com/en/press/imec-demonstrates-extension-chemically-amplified-resists-high-na-euv-lithography')], [16, 25]),
 ('10.14–16', 'Oct 14–16', '반도체대전 SEDEX 2026 (코엑스)', 'SEDEX 2026 (COEX, Seoul)',
  ['주제: 실리콘 지능의 시대로. 300개사 888부스, 역대 최대', '삼성: HBM과 차세대 3D 메모리 구조, 메모리·로직·파운드리·패키징 통합', 'SK하이닉스: HBM4E, 고대역폭 플래시(HBF)'],
  ['Theme: toward the era of silicon intelligence. 300 companies, 888 booths, the largest yet', 'Samsung: HBM and next-gen 3D memory architecture, memory-logic-foundry-packaging as one offer', 'SK hynix: HBM4E and High Bandwidth Flash (HBF)'],
  [('Digital Times', 'https://www.dt.co.kr/article/12088486')], []),
 ('11월', 'Nov', 'SEMICON Europa 2026', 'SEMICON Europa 2026',
  ['imec: TSV와 다층 배선을 갖춘 실리콘 인터포저 시제품 라인(범프 20µm), 설계 도구는 2027년 초'],
  ['imec: silicon interposer pilot line with TSVs and multilayer wiring (20µm bumps); design kit due early 2027'],
  [('imec', 'https://www.imec-int.com/en/press/imec-advances-europes-silicon-interposer-technology-capabilities-through-nanoic-pilot-line')], [4]),
 ('12.9–11', 'Dec 9–11', 'SEMICON Japan 2026 (도쿄)', 'SEMICON Japan 2026 (Tokyo)',
  ['50회째. 피지컬 AI와 첨단 패키징 등 AI 시대 기술', '일본 반도체 전략과 공급망 경제안보, 에너지 효율'],
  ['50th edition. AI-era technology including physical AI and advanced packaging', "Japan's chip strategy, supply-chain economic security, energy efficiency"],
  [('SEMI release', 'https://www.semi.org/en/semi-press-release/semicon-japan-2026-opens-tomorrow-marking-its-50th-edition')], []),
 ('12.12–16', 'Dec 12–16', 'IEDM 2026 (샌프란시스코)', 'IEDM 2026 (San Francisco)',
  ['주제: 지능 혁명의 중심에 있는 소자', 'TSMC A14 플랫폼(나노시트, 2028년 양산 목표)', 'imec: High-NA 한 번 노광으로 18나노 피치 루테늄 배선', 'D램을 세우고 쌓는 두 갈래(25·26호)'],
  ['Theme: devices at the heart of the intelligence revolution', "TSMC's A14 platform (nanosheets, volume targeted for 2028)", 'imec: 18nm-pitch ruthenium wiring in one High-NA exposure', 'Two paths to vertical and stacked DRAM (Issues 25, 26)'],
  [('IEDM', 'https://ieee-iedm.org/'), ('SemiWiki', 'https://semiwiki.com/events/376230-iedm-2026-reveals-new-paths-to-faster-more-efficient-ai/')], [25, 26]),
]

L = {'ko': dict(t='반도체 일정', lead='2027년 상반기에 「공정한 시선」이 지켜볼 일정과, 지난 하반기 행사에서 나온 주요 발표를 모았습니다. 지난 호의 질문이 언제 답을 받는지 날짜로 모았습니다. 휴대폰 달력에 넣어 두면 그날 알림이 옵니다.',
                ics='휴대폰 달력에 넣기 (.ics)', why='왜 보나', rel='관련 호', tbd='관례·보도 기준, 변동 가능', src='공지', next='다음 일정', past='지난 일정', all='전체',
                note='\'공지\' 링크가 없는 날짜는 관례나 보도 기준이라 바뀔 수 있습니다. 매호 발행 때 갱신합니다.'),
     'en': dict(t='Chip calendar', lead='Dates this weekly will watch in the first half of 2027, plus key talks from events in the second half of 2026. Add them to your phone calendar for a reminder on the day.',
                ics='Add to your phone calendar (.ics)', why='Why it matters', rel='Issues', tbd='by custom or reports; may change', src='Notice', next='Next up', past='Past', all='All',
                note='Dates without a source link follow custom or reports and may change. Updated with each issue.')}
CSS = """<style>.cv{list-style:none;margin:16px 0;padding:0}.cv li{display:grid;grid-template-columns:120px minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid var(--line)}.cv li.past{opacity:.45}.cv li.nx{background:var(--soft);outline:2px solid #ffc400;padding:12px 10px}.cv .d{font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums}.cv .k{display:inline-block;font-size:12px;font-weight:700;border:1px solid var(--ink);padding:0 6px;margin-right:6px}.cv .w{font-size:14px;color:var(--mut);margin-top:2px}.pe{border-top:1px solid var(--line);padding:10px 0}.pe summary{cursor:pointer;font-size:17px}.pe .w{font-size:14px;color:var(--mut)}.cfil{display:flex;gap:8px;flex-wrap:wrap}.cfil button{font:700 14px/1 inherit;padding:8px 12px;border:1.5px solid var(--ink);background:var(--bg);color:var(--ink);cursor:pointer}.cfil button[aria-pressed=true]{background:var(--ink);color:var(--bg)}</style>"""
JS = """<script>(function(){var t=new Date(),d=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0'),f=null;document.querySelectorAll('.cv li').forEach(function(li){var a=li.dataset.e||li.dataset.s;if(a<d)li.classList.add('past');else if(!f){f=li;li.classList.add('nx')}});
document.querySelectorAll('.cfil button').forEach(function(b){b.onclick=function(){document.querySelectorAll('.cfil button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});var k=b.dataset.k;document.querySelectorAll('.cv li').forEach(function(li){li.hidden=k&&li.dataset.k!==k})}})})();</script>"""

def ics():
    out = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//gongjeong//calendar//KO', 'CALSCALE:GREGORIAN', 'X-WR-CALNAME:공정한 시선 반도체 일정', 'X-WR-TIMEZONE:Asia/Seoul']
    for i, v in enumerate(EV):
        s = v[0].replace('-', ''); end = v[1] or v[0]
        y, m, d = map(int, end.split('-'))
        import datetime
        en = (datetime.date(y, m, d) + datetime.timedelta(days=1)).strftime('%Y%m%d')
        desc = (v[5] + (' · ' if v[5] else '') + ('' if v[8] else '관례·보도 기준, 변동 가능')).replace(',', '\\,')
        out += ['BEGIN:VEVENT', f'UID:gj-{s}-{i}@fablens.github.io', 'DTSTAMP:20261224T000000Z', f'DTSTART;VALUE=DATE:{s}', f'DTEND;VALUE=DATE:{en}',
                'SUMMARY:' + v[3].replace(',', '\\,'), 'DESCRIPTION:' + desc, 'URL:https://fablens.github.io/weekly/calendar.html', 'END:VEVENT']
    out.append('END:VCALENDAR')
    open(os.path.join(C.ROOT, 'calendar.ics'), 'w', encoding='utf-8', newline='').write('\r\n'.join(out) + '\r\n')

def build(lang):
    ko, t = lang == 'ko', L[lang]
    pre = '' if ko else '../'
    b = f'<p><a href="{pre}calendar.ics" download><b>{t["ics"]}</b></a></p>'
    b += '<div class="cfil"><button type="button" data-k="" aria-pressed="true">' + t['all'] + '</button>' + ''.join(
        f'<button type="button" data-k="{k}" aria-pressed="false">{v[0 if ko else 1]}</button>' for k, v in K.items()) + '</div><ul class="cv">'
    for v in EV:
        dd = v[0][5:].replace('-', '.') + (('–' + v[1][5:].replace('-', '.')) if v[1] else '')
        rel = ', '.join(f'<a href="gongjeong-{n:02d}.html">{C.ino(n, lang)}</a>' for n in v[9] if os.path.exists(os.path.join(C.ROOT, f'gongjeong-{n:02d}.html')))
        why = v[5 if ko else 6]
        tag = (f' · <a href="{v[7]}" target="_blank" rel="noopener">{t["src"]}</a>' if v[7] else f' · {t["tbd"]}' if not v[8] else '')
        b += (f'<li data-s="{v[0]}" data-e="{v[1] or v[0]}" data-k="{v[2]}"><div class="d">{dd}</div><div><span class="k">{K[v[2]][0 if ko else 1]}</span><b>{e(v[3 if ko else 4])}</b>'
              f'<div class="w">{e(why)}{(" · " + t["rel"] + " " + rel) if rel else ""}{tag}</div></div></li>')
    b += f'</ul><p class="refs">{e(t["note"])}</p>'
    b += '<h2>' + ('지난 행사 요약 (2026년 하반기)' if ko else 'Past events (second half of 2026)') + '</h2><p>' + ('학회와 전시회에서 나온 주요 의제와 발표를 행사마다 몇 줄로 정리했습니다. 원문 링크와 다룬 호를 함께 달았습니다.' if ko else 'Key agendas and talks from each conference and trade show, in a few lines, with source links and the issues that covered them.') + '</p>'
    for v in reversed(PAST):
        rel = ', '.join(f'<a href="gongjeong-{n:02d}.html">{C.ino(n, lang)}</a>' for n in v[7] if os.path.exists(os.path.join(C.ROOT, f'gongjeong-{n:02d}.html')))
        src = ' · '.join(f'<a href="{u}" target="_blank" rel="noopener">{e(nm)}</a>' for nm, u in v[6])
        b += (f'<details class="pe"><summary><b>{v[0 if ko else 1]}</b> {e(v[2 if ko else 3])}</summary><ul>' + ''.join(f'<li>{e(x)}</li>' for x in v[4 if ko else 5]) + '</ul>'
              f'<p class="w">{"원문" if ko else "Source"}: {src}{(" · " + t["rel"] + " " + rel) if rel else ""}</p></details>')
    b += JS
    C.write(lang, 'calendar.html', C.page(lang, 'calendar.html', t['t'], t['lead'], b, extra_head=CSS))

if __name__ == '__main__':
    ics()
    for lang in ('ko', 'en'): build(lang)
    print('calendar ok')
