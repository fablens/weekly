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
 ('2027-01-06', '2027-01-09', 'conf', 'CES 2027 (라스베이거스)', 'CES 2027 (Las Vegas)', '차세대 메모리·AI PC 발표', 'Next-gen memory and AI PC launches', '', False, []),
 ('2027-01-08', '', 'earn', '삼성전자 4분기 잠정실적', 'Samsung Electronics Q4 preliminary results', '분기 영업이익 100조 이후 첫 연말 성적(19호)', 'First year-end print after the ₩100 trillion quarter (Issue 19)', '', False, [14, 19]),
 ('2027-01-18', '', 'pol', 'BIS 원격 접근 규칙 의견 제출 기한', 'BIS remote-access rule comment deadline', '수출통제가 메모리 기업 실적에 닿는 경로(26호)', "How export controls reach memory makers' earnings (Issue 26)", '', True, [26]),
 ('2027-01-26', '2027-01-27', 'rate', '미국 FOMC', 'US FOMC meeting', '9월 금리 인상 이후 다음 결정(13호)', 'The next step after the September hike (Issue 13)', FOMC, True, [10, 13]),
 ('2027-01-27', '', 'pol', '반도체클러스터 지정 신청 마감', 'Chip cluster designation deadline', '반도체특별법 첫 지정 공모(26호)', 'First designation round under the chip act (Issue 26)', '', True, [26]),
 ('2027-02-14', '2027-02-18', 'conf', 'ISSCC 2027 (샌프란시스코)', 'ISSCC 2027 (San Francisco)', '4F²·HBM 회로 발표, 양산까지의 거리 판정을 다시 본다', 'Memory circuit papers, a fresh check on our distance verdicts', '', False, [25, 26]),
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
L = {'ko': dict(t='반도체 일정', lead='2027년 상반기에 「공정한 시선」이 지켜볼 일정입니다. 지난 호의 질문이 언제 답을 받는지 날짜로 모았습니다. 휴대폰 달력에 넣어 두면 그날 알림이 옵니다.',
                ics='휴대폰 달력에 넣기 (.ics)', why='왜 보나', rel='관련 호', tbd='관례·보도 기준, 변동 가능', src='공지', next='다음 일정', past='지난 일정', all='전체',
                note='\'공지\' 링크가 없는 날짜는 관례나 보도 기준이라 바뀔 수 있습니다. 매호 발행 때 갱신합니다.'),
     'en': dict(t='Chip calendar', lead='Dates this weekly will watch in the first half of 2027: when past questions get their answers. Add them to your phone calendar for a reminder on the day.',
                ics='Add to your phone calendar (.ics)', why='Why it matters', rel='Issues', tbd='by custom or reports; may change', src='Notice', next='Next up', past='Past', all='All',
                note='Dates without a source link follow custom or reports and may change. Updated with each issue.')}
CSS = """<style>.cv{list-style:none;margin:16px 0;padding:0}.cv li{display:grid;grid-template-columns:120px minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid var(--line)}.cv li.past{opacity:.45}.cv li.nx{background:var(--soft);outline:2px solid #ffc400;padding:12px 10px}.cv .d{font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums}.cv .k{display:inline-block;font-size:12px;font-weight:700;border:1px solid var(--ink);padding:0 6px;margin-right:6px}.cv .w{font-size:14px;color:var(--mut);margin-top:2px}.cfil{display:flex;gap:8px;flex-wrap:wrap}.cfil button{font:700 14px/1 inherit;padding:8px 12px;border:1.5px solid var(--ink);background:var(--bg);color:var(--ink);cursor:pointer}.cfil button[aria-pressed=true]{background:var(--ink);color:var(--bg)}</style>"""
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
    b += f'</ul><p class="refs">{e(t["note"])}</p>{JS}'
    C.write(lang, 'calendar.html', C.page(lang, 'calendar.html', t['t'], t['lead'], b, extra_head=CSS))

if __name__ == '__main__':
    ics()
    for lang in ('ko', 'en'): build(lang)
    print('calendar ok')
