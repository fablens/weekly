#!/usr/bin/env python3
"""지표 대시보드·사이클 계기판(시범)·예측 성적표 (KO·EN).
숫자는 모두 지난 호 본문에 실린 공개 수치이고, 표마다 그 수치가 실린 호를 단다. 내부 지표 파일은 읽지 않는다.
사용: python3 tools/dash_pages.py
"""
import html, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collect_pages import page, write, e, ilink, ROOT

# 시계열: (라벨 ko, 라벨 en, 값, 실린 호)
SERIES = [
 dict(key='share', ko='반도체 수출 비중', en="Chips' share of exports", unit='%', half=50,
      note_ko='산업부 월간 잠정치 · 점선은 절반', note_en='Trade ministry monthly preliminary · dashed line = half',
      pts=[('7월', 'Jul', 40.3, 7), ('8월', 'Aug', 47.5, 11), ('9월', 'Sep', 49.86, 15), ('10월', 'Oct', 49.0, 19), ('11월', 'Nov', 51.8, 24)]),
 dict(key='exports', ko='월 반도체 수출액', en='Monthly chip exports', unit_ko='억 달러', unit_en='$100M',
      note_ko='산업부 월간 잠정치', note_en='Trade ministry monthly preliminary',
      pts=[('7월', 'Jul', 410, 7), ('8월', 'Aug', 466.5, 11), ('9월', 'Sep', 603, 15), ('10월', 'Oct', 564.4, 19), ('11월', 'Nov', 629.8, 24)]),
 dict(key='tsmc', ko='TSMC 월 매출', en='TSMC monthly revenue', unit_ko='억 대만달러', unit_en='NT$100M',
      note_ko='TSMC 월간 공시', note_en='TSMC monthly disclosures',
      pts=[('8월', 'Aug', 5148.1, 21), ('9월', 'Sep', 5118.6, 21), ('10월', 'Oct', 5868.9, 21), ('11월', 'Nov', 5619, 25)]),
 dict(key='gap', ko='현물 − 고정거래가 차이', en='Spot − contract gap', unit_ko='달러', unit_en='$',
      note_ko='DDR5 16Gb 현물가에서 같은 시점 고정거래가를 뺀 값 · 보도 집계', note_en='DDR5 16Gb spot minus the contract price at the time · reported tallies',
      pts=[('10월 말', 'end-Oct', 11.5, 26), ('12/16', '12/16', 1.5, 26), ('12/24', '12/24', -1.83, 27)]),
 dict(key='spot', ko='DDR5 16Gb 현물가', en='DDR5 16Gb spot price', unit_ko='달러', unit_en='$',
      note_ko='보도 집계 · 집계기관별 차이 있음', note_en='Reported tallies · vary by tracker',
      pts=[('10/13', '10/13', 59.9, 17), ('11월 말', 'end-Nov', 60, 26), ('12/11', '12/11', 55.0, 25), ('12/16', '12/16', 52.5, 26), ('12/24', '12/24', 49.17, 27)]),
]
CONTRACT = [  # 분기 D램 계약가 상승률 범위
 ('2분기 D램', 'DRAM Q2', 58, 63, 8), ('3분기 D램', 'DRAM Q3', 13, 18, 8), ('4분기 범용 D램', 'Commodity DRAM Q4', 10, 15, 21), ('4분기 HBM 포함', 'All DRAM incl. HBM Q4', 15, 20, 21), ('내년 1분기 범용 D램', 'Commodity DRAM Q1 2027', 3, 8, 27)]

def fmt(v):
    return f'{v:,.2f}'.rstrip('0').rstrip('.') if isinstance(v, float) else f'{v:,}'

def line_svg(s, lang):
    pts = s['pts']; vals = [p[2] for p in pts]
    lo = min(vals + ([s['half']] if s.get('half') else [])); hi = max(vals + ([s['half']] if s.get('half') else []))
    pad = (hi - lo) * 0.25 or 1; lo -= pad; hi += pad
    W, H, L, R, T, B = 320, 150, 8, 8, 18, 26
    X = lambda i: L + (W - L - R) * (i / (len(pts) - 1))
    Y = lambda v: T + (H - T - B) * (1 - (v - lo) / (hi - lo))
    path = ' '.join(f'{"M" if i == 0 else "L"}{X(i):.1f},{Y(p[2]):.1f}' for i, p in enumerate(pts))
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(s[lang])}" style="width:100%;height:auto">']
    if s.get('half'):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(s["half"]):.1f}" y2="{Y(s["half"]):.1f}" stroke="var(--ink)" stroke-dasharray="3 3" stroke-opacity=".5"/>')
    out.append(f'<path d="{path}" fill="none" stroke="var(--ink)" stroke-width="2"/>')
    for i, p in enumerate(pts):
        last = i == len(pts) - 1
        tip = (f'{p[0]} {fmt(p[2])} · {p[3]}호에 실림 (눌러서 보기)' if lang == 'ko' else f'{p[1]} {fmt(p[2])} · from Issue {p[3]} (tap to open)')
        out.append(f'<a href="gongjeong-{p[3]:02d}.html" class="pt"><title>{e(tip)}</title><circle cx="{X(i):.1f}" cy="{Y(p[2]):.1f}" r="13" fill="transparent"/>'
                   f'<circle class="dot" cx="{X(i):.1f}" cy="{Y(p[2]):.1f}" r="{4.5 if last else 3}" fill="{"#ffc400" if last else "var(--bg)"}" stroke="var(--ink)" stroke-width="1.5"/></a>')
        anc = 'end' if last else ('start' if i == 0 else 'middle')
        out.append(f'<text x="{X(i):.1f}" y="{Y(p[2]) - 8:.1f}" text-anchor="{anc}" font-size="11" font-weight="700" fill="var(--ink)">{fmt(p[2])}</text>')
        out.append(f'<text x="{X(i):.1f}" y="{H - 8}" text-anchor="{anc}" font-size="10.5" fill="var(--mut)">{e(p[0] if lang == "ko" else p[1])}</text>')
    out.append('</svg>')
    return ''.join(out)

def dashboard(lang):
    cards = ''
    for s in SERIES:
        unit = s.get('unit') or s['unit_' + lang]
        last, prev = s['pts'][-1], s['pts'][-2]
        d = last[2] - prev[2]
        arrow = '▲' if d > 0 else '▼' if d < 0 else '–'
        dtxt = (f'{arrow}{abs(d):.2f}%p' if unit == '%' else f'{arrow}{abs(d):.2f}' if last[2] < 0 or prev[2] < 0 else f'{arrow}{abs(d) / prev[2] * 100:.1f}%')
        dtxt += ('<span style="display:block;font-size:12px;font-weight:400">' + (f'{e(last[0])} 값 · {e(prev[0])}({fmt(prev[2])}) 대비' if lang == 'ko' else f'{e(last[1])} value · vs {e(prev[1])} ({fmt(prev[2])})') + '</span>')
        refs = ' '.join(ilink(n, lang) for n in sorted({p[3] for p in s['pts']}))
        cards += (f'<div class="box"><div style="font-weight:700;color:var(--ink)">{e(s[lang])} <span style="font-weight:400;color:var(--mut);font-size:13px">({e(unit)})</span></div>'
                  f'<div style="font-size:34px;font-weight:700;color:var(--ink);line-height:1.2">{fmt(last[2])}<span style="font-size:15px;margin-left:8px;color:var(--mut)">{dtxt}</span></div>'
                  f'{line_svg(s, lang)}<div class="refs">{e(s["note_" + lang])} · {"실린 호" if lang == "ko" else "Issues"}: {refs}</div></div>')
    rows = ''
    for c in CONTRACT:
        rows += (f'<div style="display:grid;grid-template-columns:minmax(110px,34%) 1fr;gap:10px;align-items:center;margin:8px 0;font-size:14px">'
                 f'<span>{e(c[0] if lang == "ko" else c[1])} · {ilink(c[4], lang)}</span><div style="position:relative;height:22px;background:var(--panel)">'
                 f'<span style="position:absolute;top:0;bottom:0;left:{c[2] / 80 * 100:.1f}%;width:{(c[3] - c[2]) / 80 * 100:.1f}%;background:#ffc400"></span>'
                 f'<span style="position:absolute;left:{c[3] / 80 * 100 + 1:.1f}%;font-weight:700;font-size:13px;line-height:22px">+{c[2]}~{c[3]}%</span></div></div>')
    body = (f'<p class="refs">{"기준: 27호(2026. 12. 28.)까지 본문에 실린 공개 수치. 새 호가 나오면 갱신합니다." if lang == "ko" else "As of Issue 27 (Dec 28, 2026): public figures printed in past issues. Updated with each new issue."}</p>'
            f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:18px">{cards}</div>'
            f'<h2>{"분기 D램 계약가 상승률" if lang == "ko" else "Quarterly DRAM contract price growth"}</h2><div class="box">{rows}<div class="refs">{"트렌드포스 전망 범위" if lang == "ko" else "TrendForce outlook ranges"}</div></div>'
            f'<p style="margin-top:28px"><a href="cycle.html"><b>{"사이클 계기판(시범) →" if lang == "ko" else "Cycle gauge (pilot) →"}</b></a> · <a href="scorecard.html"><b>{"예측 성적표 →" if lang == "ko" else "Prediction scorecard →"}</b></a></p>')
    import csv, io
    buf = io.StringIO(); w = csv.writer(buf)
    w.writerow(['series', 'label', 'value', 'unit', 'issue', 'source_note'])
    for s_ in SERIES:
        for p_ in s_['pts']: w.writerow([s_['en'], p_[1], p_[2], s_.get('unit') or s_['unit_en'], p_[3], s_['note_en']])
    for c in CONTRACT: w.writerow(['DRAM contract price growth outlook', c[1], f'{c[2]}~{c[3]}', '%', c[4], 'TrendForce outlook range'])
    open(os.path.join(ROOT, 'data', 'dashboard-public.csv'), 'w', encoding='utf-8', newline='').write(buf.getvalue())
    body += (f'<p class="refs"><a href="{"" if lang == "ko" else "../"}data/dashboard-public.csv" download>' + ('이 화면의 숫자 내려받기 (CSV, 공개 수치만)' if lang == 'ko' else 'Download these numbers (CSV, public figures only)') + '</a></p>')
    t = ('지표 대시보드', '수출 비중, 월 반도체 수출, TSMC 월 매출, D램 현물가와 계약가 — 지난 호들이 추적해 온 숫자를 한 화면에 모았습니다.') if lang == 'ko' else \
        ('Metrics dashboard', 'Export share, monthly chip exports, TSMC monthly revenue, DRAM spot and contract prices — the numbers past issues have tracked, on one screen.')
    write(lang, 'dashboard.html', page(lang, 'dashboard.html', t[0], t[1], body))

# 사이클 계기판: 공개 신호 다섯 개를 규칙대로 -1/0/+1로 매긴다
SIGNALS = [
 dict(ko='계약가 기울기', en='Contract price slope', score=0, n=27,
      rule_ko='분기 계약가 상승률이 전 분기보다 크면 +1, 오르지만 작아지면 0, 내리면 -1', rule_en='+1 if quarterly contract growth accelerates, 0 if it rises but slows, −1 if it falls',
      now_ko='범용 D램 4분기 +10~15% → 내년 1분기 +3~8% 전망 (상승 둔화)', now_en='Commodity DRAM Q4 +10–15% → Q1 2027 forecast +3–8% (slowing rise)'),
 dict(ko='현물−고정 차이', en='Spot − contract gap', score=-1, n=27,
      rule_ko='현물이 고정가보다 3달러 넘게 높으면 +1, 0~3달러면 0, 고정가 아래면 -1', rule_en='+1 if spot is more than $3 above contract, 0 if $0–3, −1 if below contract',
      now_ko='12/24 현물 49.17달러 − 11월 고정가 51달러 = -1.83달러', now_en='12/24 spot $49.17 − November contract $51 = −$1.83'),
 dict(ko='낸드 고정가 방향', en='NAND contract price direction', score=-1, n=24,
      rule_ko='최근 달 고정가가 오르면 +1, 같으면 0, 내리면 -1', rule_en='+1 if the latest monthly contract price rose, 0 if flat, −1 if it fell',
      now_ko='128Gb MLC 11월 -8.0% (23개월 만의 첫 하락)', now_en='128Gb MLC November −8.0% (first drop in 23 months)'),
 dict(ko='반도체 수출 일평균', en='Daily average chip exports', score=-1, n=27,
      rule_ko='최근 집계 일평균이 직전 달보다 높으면 +1, 비슷하면(±3%) 0, 낮으면 -1', rule_en='+1 if the latest daily average beats the prior month, 0 if within ±3%, −1 if lower',
      now_ko='12월 1~20일 19.6억 달러 vs 11월 21.0억 달러', now_en='Dec 1–20 $1.96B vs November $2.10B'),
 dict(ko='수요 가시성', en='Demand visibility', score=1, n=26,
      rule_ko='다음 해 물량이 계약으로 묶였다는 회사 발표가 있으면 +1, 계약 축소 확인이면 -1, 그 밖은 0', rule_en='+1 if a company states next year\'s volume is contracted, −1 if contract cuts are confirmed, else 0',
      now_ko='마이크론 "2027년 HBM 완판", 장기계약 29건 (계약 축소 보도는 당사자 미확인)', now_en='Micron: "2027 HBM sold out," 29 long-term contracts (contract-cut reports unconfirmed)'),
]
ZONES = [(-5, -3, '하강', 'Downturn'), (-2, -1, '둔화·주의', 'Slowing — caution'), (0, 0, '중립', 'Neutral'), (1, 2, '확장', 'Expansion'), (3, 5, '과열', 'Overheating')]

def gauge_svg(total, lang):
    cx, cy, r = 150, 140, 110
    out = ['<svg viewBox="0 0 300 175" role="img" aria-label="cycle gauge" style="width:100%;max-width:420px;height:auto">']
    cols = ['#8a8a8a', '#c9c9c9', 'var(--panel)', '#ffe27a', '#ffc400']
    for k, (a, b, lk, le) in enumerate(ZONES):
        t0 = math.pi * (1 - (a + 5.5) / 11); t1 = math.pi * (1 - (b + 5.5 + 0) / 11 - 1 / 11)
        t0 = math.pi * (1 - (a + 5) / 10.0001); t1 = math.pi * (1 - (b + 6) / 11)
        x0, y0 = cx + r * math.cos(math.pi * (1 - (a + 5) / 11)), cy - r * math.sin(math.pi * (1 - (a + 5) / 11))
        x1, y1 = cx + r * math.cos(math.pi * (1 - (b + 6) / 11)), cy - r * math.sin(math.pi * (1 - (b + 6) / 11))
        out.append(f'<path d="M{cx},{cy} L{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f} Z" fill="{cols[k]}" stroke="var(--bg)" stroke-width="2"/>')
        tm = math.pi * (1 - ((a + b) / 2 + 5.5) / 11)
        out.append(f'<text x="{cx + (r + 14) * math.cos(tm):.1f}" y="{cy - (r + 14) * math.sin(tm) + 4:.1f}" text-anchor="middle" font-size="10.5" fill="var(--mut)">{e(lk if lang == "ko" else le.split(" —")[0])}</text>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="46" fill="var(--bg)"/>')
    tn = math.pi * (1 - (total + 5.5) / 11)
    out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + (r - 6) * math.cos(tn):.1f}" y2="{cy - (r - 6) * math.sin(tn):.1f}" stroke="var(--ink)" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="var(--ink)"/><text x="{cx}" y="{cy + 30}" text-anchor="middle" font-size="22" font-weight="700" fill="var(--ink)">{total:+d}</text></svg>')
    return ''.join(out)

def cycle(lang):
    total = sum(s['score'] for s in SIGNALS)
    zone = next(z for z in ZONES if z[0] <= total <= z[1])
    rows = ''.join(f'<tr style="border-bottom:1px solid var(--line)"><td style="padding:8px 6px;font-weight:700;color:var(--ink)">{e(s[lang])}</td>'
                   f'<td style="padding:8px 6px">{e(s["now_" + lang])} · {ilink(s["n"], lang)}</td><td style="padding:8px 6px;text-align:center;font-weight:700">{(f"{s['score']:+d}" if s["score"] else "0")}</td>'
                   f'<td style="padding:8px 6px;font-size:13px;color:var(--mut)">{e(s["rule_" + lang])}</td></tr>' for s in SIGNALS)
    head = ('신호', '지금 값', '점수', '계산 규칙') if lang == 'ko' else ('Signal', 'Current value', 'Score', 'Rule')
    zl = '·'.join(f'{z[2] if lang == "ko" else z[3]} {z[0]:+d}~{z[1]:+d}' if z[0] != z[1] else f'{z[2] if lang == "ko" else z[3]} 0' for z in ZONES)
    body = (f'<div class="grid2"><div class="box" style="text-align:center">{gauge_svg(total, lang)}'
            f'<div style="font-size:22px;font-weight:700;color:var(--ink)">{e(zone[2] if lang == "ko" else zone[3])}</div>'
            f'<div class="refs">{"27호(2026. 12. 28.) 기준" if lang == "ko" else "As of Issue 27 (Dec 28, 2026)"}</div></div>'
            f'<div><p>{"메모리 사이클의 방향을 공개 신호 다섯 개로 읽는 시범 계기판입니다. 각 신호를 아래 규칙대로 -1·0·+1로 매겨 더합니다(합계 -5~+5)." if lang == "ko" else "A pilot gauge reading the memory cycle from five public signals. Each is scored −1, 0 or +1 by the rule below and summed (−5 to +5)."}</p>'
            f'<p class="refs">{e(zl)}</p>'
            f'<p class="refs">{"예측이 아니라 지금 신호의 요약입니다. 가중치 없이 같은 무게로 더하며, 규칙과 값은 모두 공개합니다. 투자 권유가 아닙니다." if lang == "ko" else "A summary of current signals, not a forecast. Signals are equally weighted; all rules and values are disclosed. Not investment advice."}</p></div></div>'
            f'<h2>{"계산법" if lang == "ko" else "Method"}</h2><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14.5px;min-width:640px"><thead><tr style="border-bottom:2px solid var(--ink);text-align:left">'
            + ''.join(f'<th style="padding:6px">{h}</th>' for h in head) + f'</tr></thead><tbody>{rows}</tbody></table></div>')
    t = ('사이클 계기판 (시범)', '공개 수치 다섯 개로 메모리 사이클이 지금 어디쯤인지 읽습니다. 계산법은 아래에 모두 공개합니다.') if lang == 'ko' else \
        ('Cycle gauge (pilot)', 'Reading where the memory cycle stands from five public figures. The full method is disclosed below.')
    write(lang, 'cycle.html', page(lang, 'cycle.html', t[0], t[1], body))

# 예측 성적표: (전망 호, 누가, 전망 ko, en, 결과 호, 결과 ko, en, 판정)
PRED = [
 (5, '시장', 'Market', 'SK하이닉스 2분기 영업이익, 컨센서스 약 64조 원', 'SK hynix Q2 operating profit, consensus about ₩64T', 6, '60.5조 원 — 하회(-5.5%)', '₩60.5T — below (−5.5%)', 'off'),
 (7, '회사', 'Company', 'SK하이닉스 "3분기 매출 첫 100조"', 'SK hynix: "Q3 revenue tops ₩100T for the first time"', 19, '104.6조 원', '₩104.6T', 'hit'),
 (8, '예측시장', 'Prediction market', '엔비디아 데이터센터 매출 800억 달러 상회', 'Nvidia data center revenue above $80B', 9, '890억 달러', '$89.0B', 'hit'),
 (10, '시장', 'Market', '9월 금리 인상 베팅 57%', '57% odds of a September hike', 13, '9/16 0.25%p 인상 — 확률이 높던 쪽', 'Hiked 0.25pp on 9/16 — the likelier side', 'hit'),
 (14, '컨센서스', 'Consensus', '삼성 3분기 영업이익 111.4조 원', 'Samsung Q3 operating profit ₩111.4T', 16, '107.4조 원 — 하회(잠정, -3.6%)', '₩107.4T — below (preliminary, −3.6%)', 'off'),
 (15, '회사', 'Company', '마이크론 다음 분기 매출 가이던스 615억 달러', 'Micron next-quarter revenue guidance $61.5B', 26, '636억 달러 — 상회(+3.4%)', '$63.6B — above (+3.4%)', 'off'),
 (15, '이 브리핑', 'This brief', '반도체 수출 비중이 절반(50%)을 넘을지', "Whether chips' export share passes half (50%)", 24, '19호 49.0%로 멈춘 뒤 11월 51.8%로 돌파', 'Stalled at 49.0% (Issue 19), then 51.8% in November', 'hit'),
 (17, '증권사', 'Broker', '번스타인 "4분기 계약가 추가 상승"', 'Bernstein: "further contract price rise in Q4"', 21, '4분기 범용 D램 +10~15%', 'Q4 commodity DRAM +10–15%', 'hit'),
 (21, '관세청·업계', 'Customs/industry', '연간 수출 1조 달러, 11월 20일 전후 달성', 'Annual exports hit $1T around November 20', 22, '11월 19일 오후 2시 9분 달성', 'Reached 2:09 p.m., November 19', 'hit'),
 (21, '회사', 'Company', 'TSMC 4분기 가이던스(11·12월 월평균 5,381억~5,699억 대만달러 필요)', 'TSMC Q4 guidance (needs NT$538.1–569.9B monthly in Nov–Dec)', 25, '11월 5,619억 — 구간 안, 12월 확인 남음', 'November NT$561.9B — in range; December pending', 'open'),
 (18, '리서치', 'Research', '내년 HBM 평균판매가 +89%', 'Next-year HBM ASP +89%', 24, '+122%로 상향 — 실제 값은 2027년에 판정', 'Raised to +122% — actual judged in 2027', 'open'),
 (25, '이 브리핑', 'This brief', 'IEDM Session 11 수치(2차 출처)가 발표와 맞을지', 'Whether Session 11 figures (secondary sources) match the talks', 26, 'SK하이닉스 수치 일치, 삼성은 수치 미공개', 'SK hynix figures matched; Samsung gave none', 'part'),
 (24, '이 브리핑', 'This brief', '기준점: D램 고정거래가가 처음 내리는 달', 'Benchmark: the first month DRAM contract prices fall', 27, '현물은 고정가 아래로 내려감. 12월 고정가 발표 뒤 28호에서 판정', 'Spot has fallen below contract; to be judged in Issue 28 once December contract prices are out', 'open'),
]
VERD = {'hit': ('적중', 'Hit', '#ffc400'), 'part': ('부분 적중', 'Partly', '#ffe58a'), 'off': ('벗어남', 'Off', '#c9c9c9'), 'open': ('진행 중', 'Open', 'transparent')}
RULE = ('판정 기준: 수치 전망(가이던스·컨센서스)은 결과가 ±3% 안이면 적중, 밖이면 벗어남으로 두고 상회·하회를 적습니다. 달성 여부를 묻는 전망은 달성하면 적중입니다. 확률 전망은 확률이 높던 쪽이 일어났는지로 봅니다. 일부만 확인되면 부분 적중입니다.',
        'Rules: numeric forecasts (guidance, consensus) are a hit within ±3% of the outcome, otherwise off, with above/below noted. Yes/no forecasts are a hit if it happened. Probability forecasts are judged by whether the likelier side happened. Partly confirmed calls are partly.')

def scorecard(lang):
    li = 0 if lang == 'ko' else 1
    done = [p for p in PRED if p[8] != 'open']; hit = sum(1 for p in done if p[8] == 'hit')
    rows = ''
    for p in PRED:
        v = VERD[p[8]]
        rows += (f'<tr data-v="{p[8]}" style="border-bottom:1px solid var(--line)"><td style="padding:8px 6px;white-space:nowrap">{ilink(p[0], lang)}</td>'
                 f'<td style="padding:8px 6px;color:var(--mut);font-size:13px">{e(p[1] if lang == "ko" else p[2])}</td>'
                 f'<td style="padding:8px 6px">{e(p[3] if lang == "ko" else p[4])}</td>'
                 f'<td style="padding:8px 6px">{e(p[6] if lang == "ko" else p[7])} · {ilink(p[5], lang)}</td>'
                 f'<td style="padding:8px 6px"><span style="display:inline-block;padding:1px 8px;font-weight:700;font-size:13px;background:{v[2]};color:#111;border:1px solid #111">{v[li]}</span></td></tr>')
    cnt = {k: sum(1 for p in PRED if p[8] == k) for k in VERD}
    lab_all = '전체' if lang == 'ko' else 'All'
    chips = (f'<div class="vchips" role="group"><button type="button" data-f="" aria-pressed="true">{lab_all} {len(PRED)}</button>'
             + ''.join(f'<button type="button" data-f="{k}" aria-pressed="false">{VERD[k][li]} {cnt[k]}</button>' for k in VERD) + '</div>')
    js = ('<style>.vchips{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}.vchips button{font:700 14px/1 inherit;padding:9px 14px;border:1.5px solid var(--ink);background:var(--bg);color:var(--ink);cursor:pointer}'
          '.vchips button[aria-pressed=true]{background:var(--ink);color:var(--bg)}tr[hidden]{display:none}</style>'
          '<script>document.querySelectorAll(".vchips button").forEach(function(b){b.onclick=function(){var f=b.dataset.f;'
          'document.querySelectorAll(".vchips button").forEach(function(x){x.setAttribute("aria-pressed",x===b)});'
          'document.querySelectorAll("tr[data-v]").forEach(function(r){r.hidden=!!f&&r.dataset.v!==f})}})</script>')
    head = ('전망 호', '누구의 전망', '전망', '결과', '판정') if lang == 'ko' else ('Issue', 'Whose', 'Forecast', 'Outcome', 'Verdict')
    own = [p for p in PRED if p[1] == '이 브리핑']; ext = [p for p in PRED if p[1] != '이 브리핑']
    def tally(ps):
        c = {k: sum(1 for p in ps if p[8] == k) for k in VERD}
        return (f"적중 {c['hit']} · 부분 {c['part']} · 벗어남 {c['off']} · 진행 중 {c['open']}" if lang == 'ko'
                else f"{c['hit']} hit · {c['part']} partly · {c['off']} off · {c['open']} open")
    summ = (f'이 브리핑의 예측 {len(own)}건: {tally(own)}<br>본문에 기록한 외부 전망 {len(ext)}건: {tally(ext)}' if lang == 'ko'
            else f"This brief's own calls ({len(own)}): {tally(own)}<br>Outside forecasts recorded ({len(ext)}): {tally(ext)}")
    body = (f'<div class="box" style="font-size:18px;font-weight:700;color:var(--ink)">{summ}</div>'
            f'<p class="refs">{e(RULE[li])}</p><p class="refs">{"이 브리핑이 직접 한 예측만이 아니라, 본문에 기록한 회사 가이던스·컨센서스·시장 전망을 나중 호의 결과와 맞춰 봅니다. 맞은 것만 고르지 않도록 기록한 전망을 모두 올립니다." if lang == "ko" else "This tracks not only this brief\'s own calls but the company guidance, consensus and market expectations it recorded, matched against later issues. Every recorded forecast is listed, not just the hits."}</p>'
            + chips + f'<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14.5px;min-width:720px"><thead><tr style="border-bottom:2px solid var(--ink);text-align:left">'
            + ''.join(f'<th style="padding:6px">{h}</th>' for h in head) + f'</tr></thead><tbody>{rows}</tbody></table></div>' + js)
    t = ('예측 성적표', '지난 호에 적어 둔 전망이 나중에 맞았는지 채점합니다.') if lang == 'ko' else ('Prediction scorecard', 'Grading the forecasts recorded in past issues against what happened.')
    write(lang, 'scorecard.html', page(lang, 'scorecard.html', t[0], t[1], body))

if __name__ == '__main__':
    for lang in ('ko', 'en'):
        dashboard(lang); cycle(lang); scorecard(lang)
    print('dash ok')
