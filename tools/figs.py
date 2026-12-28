#!/usr/bin/env python3
"""호별 '숫자로 보기' 그림(막대·범위·비중·표)을 한국어판과 영어판에 넣는다.

- 숫자는 그 호 본문에 나온 값만 쓴다(tools/check.py가 대조).
- 그림은 HTML/CSS 막대라 다크 모드·인쇄·화면 낭독기에서 그대로 읽힌다.
- 다시 돌려도 같은 결과(<!--figs--> 표지 사이를 갈아 끼운다).
사용: python3 tools/figs.py
"""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def issue_count():  # 저장소에 있는 가장 큰 호 번호
    return max(int(f[10:12]) for f in os.listdir(ROOT) if re.fullmatch(r'gongjeong-\d\d\.html', f))

def B(ko, en, v, dko=None, den=None, hl=False):
    return dict(ko=ko, en=en, v=v, dko=dko if dko is not None else str(v),
                den=den if den is not None else (dko if dko is not None else str(v)), hl=hl)

def R(ko, en, lo, hi, dko, den=None, hl=False):
    return dict(ko=ko, en=en, lo=lo, hi=hi, dko=dko, den=den or dko, hl=hl)

# 호 번호 → 그림 목록. kind: bar | range | share | table
SPEC = {
 1: [dict(kind='bar', ko='2분기, 얼마나 올랐나', en='How much Q2 rose',
          unit_ko='%', rows=[B('필라델피아 반도체지수(2분기)', 'Philadelphia Semiconductor Index (Q2)', 87.8, '+87.8%', hl=True),
                              B('D램 계약가(2분기 전망)', 'DRAM contract price (Q2 outlook)', 63, '+63%'),
                              B('낸드 계약가(2분기 전망, 최대)', 'NAND contract price (Q2 outlook, max)', 75, '최대 +75%', 'up to +75%')],
          note_ko='Axios(7.1)·트렌드포스', note_en='Axios (7.1), TrendForce')],
 2: [dict(kind='range', ko='3분기 D램 계약가, 전망과 목표', en='Q3 DRAM contract price: outlook vs target',
          rows=[R('트렌드포스 전망', 'TrendForce outlook', 13, 18, '+13~18%', '+13–18%'),
                R('삼성 인상 목표(보도)', 'Samsung target (reported)', 0, 20, '최대 +20%', 'up to +20%', hl=True)],
          note_ko='트렌드포스·제일재경 보도', note_en='TrendForce, Yicai report')],
 3: [dict(kind='bar', ko='미국 상장 외국 기업 IPO 조달액', en='Largest US IPOs by foreign companies',
          rows=[B('알리바바(2014)', 'Alibaba (2014)', 250, '250억 달러', '$25.0B'),
                B('SK하이닉스 ADR(2026)', 'SK hynix ADR (2026)', 260, '260억 달러 이상', '$26.0B+', hl=True)],
          note_ko='보도 기준', note_en='As reported'),
     dict(kind='bar', ko='SK하이닉스 ADR 첫날', en='SK hynix ADR, day one',
          rows=[B('공모가', 'IPO price', 149, '149달러', '$149'), B('첫 거래', 'First trade', 170, '170달러', '$170', hl=True)],
          note_ko='7.10, 보도', note_en='7.10, reported')],
 4: [dict(kind='bar', ko='필라델피아 반도체지수, 한 주 사이', en='Philadelphia Semiconductor Index, one week apart',
          rows=[B('7/10 종가', '7/10 close', 12967, '12,967'), B('7/17 종가', '7/17 close', 11674, '11,674 (▼10.0%)', hl=True)],
          note_ko='6월 고점 대비 -20%로 약세장 진입', note_en='Down 20% from the June high — bear market territory'),
     dict(kind='bar', ko='TSMC 연간 성장 전망(달러 매출)', en='TSMC annual growth outlook (USD revenue)',
          rows=[B('기존', 'Previous', 30, '30%+'), B('7.16 실적 콜', '7.16 earnings call', 40, '40%+', hl=True)],
          note_ko='TSMC 실적 콜', note_en='TSMC earnings call')],
 5: [dict(kind='table', ko='용인 첫 팹 가동 시점', en='When the first Yongin fabs start',
          head_ko=['기업', '당초', '이번 보도'], head_en=['Company', 'Original', 'This report'],
          rows_ko=[['삼성전자(국가산단)', '2030~31년', '2029년'], ['SK하이닉스(일반산단)', '—', '2027년']],
          rows_en=[['Samsung (national complex)', '2030–31', '2029'], ['SK hynix', '—', '2027']],
          note_ko='보도 기준', note_en='As reported')],
 6: [dict(kind='bar', ko='2분기 영업이익, 한 회사 안의 양면', en='Q2 operating profit: two sides inside one company',
          unit_ko='조 원', rows=[B('삼성 반도체(DS)', 'Samsung chips (DS)', 89.2, '89.2조 원', '₩89.2T', hl=True),
                                B('삼성 완제품(DX)', 'Samsung devices (DX)', -0.8, '-0.8조 원', '−₩0.8T'),
                                B('SK하이닉스', 'SK hynix', 60.5, '60.5조 원', '₩60.5T'),
                                B('SK하이닉스 컨센서스', 'SK hynix consensus', 64, '64조 원', '₩64T')],
          note_ko='회사 확정실적·보도', note_en='Company results, reports')],
 7: [dict(kind='share', ko='총수출에서 반도체가 차지한 몫', en="Chips' share of total exports",
          rows=[B('2026년 7월', 'July 2026', 40.3, '40.3%', hl=True)],
          note_ko='산업부(8.1) · 점선은 절반(50%)', note_en='Trade ministry (8.1) · dashed line = half (50%)')],
 8: [dict(kind='range', ko='계약가 상승률, 기울기가 꺾였다', en='Contract price growth: the slope bent',
          rows=[R('D램 2분기', 'DRAM Q2', 58, 63, '+58~63%', '+58–63%'),
                R('D램 3분기', 'DRAM Q3', 13, 18, '+13~18%', '+13–18%', hl=True),
                R('낸드 3분기', 'NAND Q3', 10, 15, '+10~15%', '+10–15%')],
          note_ko='트렌드포스', note_en='TrendForce')],
 9: [dict(kind='bar', ko='엔비디아 분기 매출과 다음 분기 가이던스', en="Nvidia's quarter and next-quarter guidance",
          rows=[B('분기 매출', 'Quarterly revenue', 962, '962억 달러', '$96.2B'),
                B('데이터센터 매출', 'Data center revenue', 890, '890억 달러', '$89.0B'),
                B('다음 분기 가이던스', 'Next-quarter guidance', 1080, '1,080억 달러', '$108.0B', hl=True)],
          note_ko='엔비디아 실적 발표', note_en='Nvidia earnings release'),
     dict(kind='table', ko='용인 첫 청약 성적표', en='First Yongin housing lottery',
          head_ko=['구분', '공급', '신청'], head_en=['Category', 'Units', 'Applicants'],
          rows_ko=[['일반 1순위', '288가구', '616명 (2.13대 1)'], ['특별공급', '460가구', '393명 (미달)']],
          rows_en=[['General, 1st priority', '288', '616 (2.13:1)'], ['Special supply', '460', '393 (undersubscribed)']],
          note_ko='보도 기준', note_en='As reported')],
 10: [dict(kind='bar', ko='같은 이틀, 다른 방향', en='Same two days, opposite directions',
           unit_ko='%', rows=[B('엔비디아(8/27)', 'Nvidia (8/27)', 8.7, '+8.7%', hl=True),
                              B('코스피(8/28)', 'KOSPI (8/28)', -1.79, '-1.79%'),
                              B('삼성전자(8/28)', 'Samsung (8/28)', -3.38, '-3.38%'),
                              B('SK하이닉스(8/28)', 'SK hynix (8/28)', -4.45, '-4.45%')],
           note_ko='보도 기준', note_en='As reported')],
 11: [dict(kind='share', ko='총수출에서 반도체가 차지한 몫', en="Chips' share of total exports",
           rows=[B('7월', 'July', 40.3, '40.3%'), B('8월', 'August', 47.5, '47.5%', hl=True)],
           note_ko='산업부 · 점선은 절반(50%)', note_en='Trade ministry · dashed line = half (50%)'),
      dict(kind='bar', ko='월 반도체 수출액', en='Monthly chip exports',
           rows=[B('7월(7호)', 'July (Issue 7)', 410, '410억 달러', '$41.0B'), B('8월(11호)', 'August (Issue 11)', 466.5, '466.5억 달러', '$46.65B', hl=True)],
           note_ko='산업부(9.1)', note_en='Trade ministry (9.1)')],
 12: [dict(kind='table', ko='IEDM 예습 — 바뀌는 소재', en='IEDM preview — materials that change',
           head_ko=['어디', '지금', '다음'], head_en=['Where', 'Now', 'Next'],
           rows_ko=[['배선·접촉 금속', '텅스텐', '몰리브덴'], ['배선 금속', '구리', '루테늄'], ['낸드 셀', '—', '5비트 셀'], ['낸드 적층', '—', '321단 (웨이퍼당 비트 +44%)']],
           rows_en=[['Contact/interconnect metal', 'Tungsten', 'Molybdenum'], ['Interconnect metal', 'Copper', 'Ruthenium'], ['NAND cell', '—', '5-bit cell'], ['NAND stacking', '—', '321 layers (+44% bits per wafer)']],
           note_ko='IEDM 2025 라운드업 기준', note_en='Based on the IEDM 2025 roundup')],
 13: [dict(kind='bar', ko='HBM 점유율, 한 분기 만에 좁혀진 격차', en='HBM share: a gap that narrowed in one quarter',
           unit_ko='%', rows=[B('SK하이닉스 1분기', 'SK hynix Q1', 58, '58%'), B('SK하이닉스 2분기', 'SK hynix Q2', 50, '50%', hl=True),
                              B('삼성전자 1분기', 'Samsung Q1', 21, '21%'), B('삼성전자 2분기', 'Samsung Q2', 33, '33%', hl=True)],
           note_ko='카운터포인트리서치, 매출 기준(보도)', note_en='Counterpoint Research, revenue basis (reported)')],
 14: [dict(kind='bar', ko='텅스텐 APT 가격(톤당)', en='Tungsten APT price (per ton)',
           rows=[B('2025년 2월', 'Feb 2025', 342.5, '342.50달러', '$342.50'), B('2026년 9월 18일', 'Sep 18, 2026', 2950, '2,950달러', '$2,950', hl=True)],
           note_ko='패스트마켓츠', note_en='Fastmarkets'),
      dict(kind='bar', ko='서버 DDR5 리드타임', en='Server DDR5 lead time',
           rows=[B('정상', 'Normal', 6, '6주', '6 weeks'), B('9월 기준', 'As of September', 52, '최대 52주', 'up to 52 weeks', hl=True)],
           note_ko='KB증권(보도)', note_en='KB Securities (reported)')],
 15: [dict(kind='share', ko='총수출에서 반도체가 차지한 몫', en="Chips' share of total exports",
           rows=[B('7월', 'July', 40.3, '40.3%'), B('8월', 'August', 47.5, '47.5%'), B('9월', 'September', 49.86, '49.86%', hl=True)],
           note_ko='산업부 · 점선은 절반(50%), 9월은 0.14%p 모자랐다', note_en='Trade ministry · dashed line = half (50%); September fell 0.14pp short'),
      dict(kind='bar', ko='월 반도체 수출액', en='Monthly chip exports',
           rows=[B('7월(7호)', 'July (Issue 7)', 410, '410억 달러', '$41.0B'), B('8월(11호)', 'August (Issue 11)', 466.5, '466.5억 달러', '$46.65B'), B('9월', 'September', 603, '603억 달러', '$60.3B', hl=True)],
           note_ko='산업부(10.1)', note_en='Trade ministry (10.1)')],
 16: [dict(kind='bar', ko='삼성전자 분기 영업이익(잠정)', en='Samsung quarterly operating profit (preliminary)',
           rows=[B('2분기(3호)', 'Q2 (Issue 3)', 89.4, '89.4조 원', '₩89.4T'), B('3분기 컨센서스(14호)', 'Q3 consensus (Issue 14)', 111.4, '111.4조 원', '₩111.4T'),
                 B('3분기 잠정', 'Q3 preliminary', 107.4, '107.4조 원', '₩107.4T', hl=True)],
           note_ko='삼성전자 잠정실적·와이즈리포트', note_en='Samsung preliminary results, WISEreport')],
 17: [dict(kind='bar', ko='TSMC 3분기 매출과 가이던스', en='TSMC Q3 revenue vs guidance',
           rows=[B('가이던스 상단', 'Top of guidance', 458, '458억 달러', '$45.8B'), B('3분기 실적', 'Q3 actual', 467.2, '467.2억 달러', '$46.72B', hl=True)],
           note_ko='TSMC 실적(보도)', note_en='TSMC results (reported)'),
      dict(kind='range', ko='TSMC 매출총이익률', en='TSMC gross margin',
           rows=[R('3분기 실적', 'Q3 actual', 66.4, 66.4, '66.4%', hl=True), R('4분기 가이던스', 'Q4 guidance', 65, 67, '65~67%', '65–67%')],
           note_ko='TSMC 실적 콜', note_en='TSMC earnings call', lo=60, hi=70)],
 18: [dict(kind='bar', ko='글로벌 메모리 시장(전망)', en='Global memory market (outlook)',
           rows=[B('올해', 'This year', 9496, '9,496억 달러', '$949.6B'), B('내년 전망', 'Next year (outlook)', 15188, '1조5,188억 달러', '$1.5188T', hl=True),
                 B('내년 HBM 시장', 'Next year HBM market', 1639, '1,639억 달러', '$163.9B')],
           note_ko='대신증권 전망(10.26) · 확정치 아님', note_en='Daishin Securities outlook (10.26) · not final')],
 19: [dict(kind='bar', ko='SK하이닉스 3분기, 매출에서 순이익까지', en='SK hynix Q3, from revenue to net profit',
           rows=[B('매출', 'Revenue', 104.6, '104.6조 원', '₩104.6T'), B('영업이익', 'Operating profit', 83.3, '83.3조 원', '₩83.3T', hl=True),
                 B('순이익', 'Net profit', 39.8, '39.8조 원', '₩39.8T')],
           note_ko='회사 실적 · 순영업외비용 32.6조 원', note_en='Company results · net non-operating expense ₩32.6T'),
      dict(kind='bar', ko='삼성전자 3분기 부문별 영업이익', en='Samsung Q3 operating profit by division',
           rows=[B('반도체(DS)', 'Chips (DS)', 106.5, '106.5조 원', '₩106.5T', hl=True), B('완제품(DX)', 'Devices (DX)', -0.8, '-0.8조 원', '−₩0.8T')],
           note_ko='회사 확정실적(10.29)', note_en='Company results (10.29)')],
 20: [dict(kind='bar', ko='TSMC ADR, 3D D램 보도 전후 이틀', en='TSMC ADR, two days around the 3D DRAM report',
           unit_ko='%', rows=[B('보도 전날', 'Day before', -10.78, '-10.78%'), B('보도 당일(11/6)', 'Day of report (11/6)', 6.26, '+6.26%', hl=True)],
           note_ko='보도 기준', note_en='As reported'),
      dict(kind='share', ko='IEDM 2026 논문 중 한국', en='Korea among IEDM 2026 papers',
           rows=[B('한국 59편 / 전체 280편', 'Korea 59 / total 280', 21, '21%', hl=True)],
           note_ko='단일 2차 출처 집계 · 공식 확인 필요', note_en='Single secondary-source tally · needs official confirmation', half=False)],
 21: [dict(kind='bar', ko='TSMC 월 매출(억 대만달러)', en='TSMC monthly revenue (NT$ 100M)',
           rows=[B('8월', 'August', 5148.1, '5,148.1억', 'NT$514.81B'), B('9월', 'September', 5118.6, '5,118.6억', 'NT$511.86B'),
                 B('10월', 'October', 5868.9, '5,868.9억', 'NT$586.89B', hl=True)],
           note_ko='TSMC 공시(보도)', note_en='TSMC disclosures (reported)'),
      dict(kind='range', ko='4분기 D램 계약가 전망', en='Q4 DRAM contract price outlook',
           rows=[R('범용 D램 3분기', 'Commodity DRAM Q3', 13, 18, '+13~18%', '+13–18%'),
                 R('범용 D램 4분기', 'Commodity DRAM Q4', 10, 15, '+10~15%', '+10–15%'),
                 R('HBM 포함 전체 4분기', 'All DRAM incl. HBM Q4', 15, 20, '+15~20%', '+15–20%', hl=True)],
           note_ko='트렌드포스', note_en='TrendForce')],
 22: [dict(kind='share', ko='반도체 비중, 네 번 멈춘 절반 문턱', en="Chips' share: stopping at the halfway line",
           rows=[B('7월', 'July', 40.3, '40.3%'), B('9월', 'September', 49.86, '49.86%'), B('10월', 'October', 49.0, '49.0%'),
                 B('11월 1~10일', 'Nov 1–10', 49.7, '49.7%'), B('11월 1~20일', 'Nov 1–20', 49.7, '49.7%', hl=True)],
           note_ko='산업부·관세청 잠정 · 점선은 절반(50%)', note_en='Trade ministry, Korea Customs Service (preliminary) · dashed line = half (50%)'),
      dict(kind='table', ko='수출 순위, 반도체를 빼면', en='Export rank, excluding chips',
           head_ko=['기준', '한국 순위'], head_en=['Basis', "Korea's rank"],
           rows_ko=[['전체 수출', '5위'], ['비반도체 수출(1~7월)', '8위']], rows_en=[['Total exports', '5th'], ['Non-chip exports (Jan–Jul)', '8th']],
           note_ko='WTO·UN Comtrade', note_en='WTO, UN Comtrade')],
 23: [dict(kind='table', ko='USTR 과잉생산 조사 — 한국에 대한 안', en='USTR overproduction probe — the proposal for Korea',
           head_ko=['항목', '내용'], head_en=['Item', 'Detail'],
           rows_ko=[['관세안', '최대 15% (협상 결렬 시 25%)'], ['근거로 든 점유율', 'D램 70%+ · 낸드 51%'], ['적용 제외', 'D램·낸드·HBM·장비 (232조 적용)'], ['명시한 계획', '호남 클러스터 (15년 30조 원)']],
           rows_en=[['Tariff proposal', 'Up to 15% (25% if talks fail)'], ['Share cited', 'DRAM 70%+ · NAND 51%'], ['Excluded', 'DRAM, NAND, HBM, equipment (Section 232 applies)'], ['Plan named', 'Honam cluster (₩30T over 15 years)']],
           note_ko='2차 보도 기준', note_en='Based on secondary reports'),
      dict(kind='table', ko='3D D램, SK하이닉스가 제시한 숫자', en='3D DRAM: the numbers SK hynix gave',
           head_ko=['항목', '제시'], head_en=['Item', 'Stated'],
           rows_ko=[['1차 적층 목표', '100층'], ['양산까지', '4~5년'], ['확장 가능', '최대 1000층']],
           rows_en=[['First stacking target', '100 layers'], ['To mass production', '4–5 years'], ['Possible extension', 'up to 1,000 layers']],
           note_ko='11.25 서울대 AI 반도체 포럼', note_en='11.25 SNU AI semiconductor forum')],
 24: [dict(kind='share', ko='반도체 비중, 다섯 번째에 넘은 절반', en="Chips' share: half, passed on the fifth try",
           rows=[B('7호(7월)', 'Issue 7 (Jul)', 40.3, '40.3%'), B('15호(9월)', 'Issue 15 (Sep)', 49.86, '49.86%'), B('19호(10월)', 'Issue 19 (Oct)', 49.0, '49.0%'),
                 B('21호(11월 1~10일)', 'Issue 21 (Nov 1–10)', 49.7, '49.7%'), B('22호(11월 1~20일)', 'Issue 22 (Nov 1–20)', 49.7, '49.7%'),
                 B('24호(11월)', 'Issue 24 (Nov)', 51.8, '51.8%', hl=True)],
           note_ko='산업부·관세청 잠정 · 점선은 절반(50%)', note_en='Trade ministry, Korea Customs Service (preliminary) · dashed line = half (50%)'),
      dict(kind='bar', ko='같은 공장, 다른 방향의 가격', en='Same fabs, prices heading different ways',
           unit_ko='%', rows=[B('128Gb MLC 낸드 고정가(11월)', '128Gb MLC NAND contract (Nov)', -8.0, '-8.0%'),
                              B('내년 HBM 평균판매가(전망)', 'Next-year HBM ASP (outlook)', 122, '+122%', hl=True)],
           note_ko='보도·트렌드포스 전망', note_en='Reports, TrendForce outlook')],
 25: [dict(kind='bar', ko='반도체 수출 일평균(달력일 기준)', en='Daily average chip exports (calendar days)',
           rows=[B('10월', 'October', 18.2, '18.2억 달러', '$1.82B'), B('11월', 'November', 21.0, '21.0억 달러', '$2.10B'),
                 B('12월 1~10일', 'Dec 1–10', 18.1, '18.1억 달러', '$1.81B', hl=True)],
           note_ko='필자 계산(발표 금액 ÷ 달력일)', note_en="Author's calculation (announced value ÷ calendar days)"),
      dict(kind='bar', ko='TSMC 월 매출(억 대만달러)', en='TSMC monthly revenue (NT$ 100M)',
           rows=[B('10월', 'October', 5868.9, '5,868.9억', 'NT$586.89B'), B('11월', 'November', 5619, '5,619억 (▼4.3%)', 'NT$561.9B (▼4.3%)', hl=True)],
           note_ko='TSMC 공시', note_en='TSMC disclosure')],
 26: [dict(kind='bar', ko='D램 현물이 고정가 위에 얹은 웃돈', en='The premium DRAM spot held over contract prices',
           rows=[B('10월 말', 'End of October', 11.5, '11.50달러', '$11.50'), B('12월 16일', 'December 16', 1.5, '1.50달러', '$1.50', hl=True)],
           note_ko='16Gb 기준, 보도 집계 · 11월 고정가 51달러', note_en='16Gb basis, reported tallies · November contract price $51'),
      dict(kind='bar', ko='마이크론 매출, 전분기 대비 증가율', en="Micron revenue growth, quarter on quarter",
           unit_ko='%', rows=[B('이번 분기 전사 매출(542.3억→636.1억 달러)', 'This quarter, total revenue ($54.23B→$63.61B)', 17, '+17%'), B('다음 분기 가이던스(전사)', 'Next-quarter guidance (total)', 7, '약 +7%', 'about +7%', hl=True)],
           note_ko='마이크론 발표 · 증가율은 필자 계산(직전 분기 매출은 15호)', note_en="Micron release · growth rates are author's calculation (prior-quarter revenue from Issue 15)")],
 27: [dict(kind='bar', ko='D램 현물 − 고정거래가 차이', en='DRAM spot price minus contract price',
           rows=[B('10월 말', 'End of October', 11.5, '+11.50달러', '+$11.50'), B('12월 16일', 'December 16', 1.5, '+1.50달러', '+$1.50'),
                 B('12월 24일', 'December 24', -1.83, '-1.83달러', '−$1.83', hl=True)],
           note_ko='트렌드포스 현물가, 고정거래가는 보도 집계 · 12월 값은 11월 고정가 51달러와 비교', note_en='TrendForce spot prices, contract prices as reported · December values are against the November contract price of $51'),
      dict(kind='table', ko='같은 D램 다이 24장으로 만들면', en='What 24 of the same DRAM dies make',
           head_ko=['쌓는 방식', 'HBM 개수', '하나의 용량', '적층 수율(장당 99% 가정)'], head_en=['Stack', 'HBMs', 'Capacity each', 'Stack yield (99% per layer)'],
           rows_ko=[['12단', '2개', '48GB', '약 89%'], ['8단', '3개', '32GB', '약 92%']],
           rows_en=[['12 layers', '2', '48GB', 'about 89%'], ['8 layers', '3', '32GB', 'about 92%']],
           note_ko='필자 계산 · 32Gb 다이 기준, 검사로 걸러 내는 효과는 뺐다', note_en="Author's calculation · 32Gb dies, leaving out the effect of screening by test"),
      dict(kind='bar', ko='HBM 매출 점유율, 올해와 내년 전망', en='HBM revenue share: this year and next (forecast)',
           rows=[B('삼성전자 올해', 'Samsung this year', 34, '34%'), B('삼성전자 내년', 'Samsung next year', 40, '40%', hl=True),
                 B('SK하이닉스 올해', 'SK hynix this year', 45, '45%'), B('SK하이닉스 내년', 'SK hynix next year', 32, '32%', hl=True)],
           note_ko='트렌드포스(12.24)', note_en='TrendForce (12.24)'),
      dict(kind='bar', ko='반도체 수출 일평균', en='Chip exports, daily average',
           rows=[B('11월', 'November', 21.0, '21.0억 달러', '$2.10B'), B('12월 1~10일', 'December 1–10', 18.1, '18.1억 달러', '$1.81B'),
                 B('12월 1~20일', 'December 1–20', 19.6, '19.6억 달러', '$1.96B', hl=True)],
           note_ko='관세청 잠정 · 일평균은 필자 계산(달력일)', note_en="Korea Customs Service, preliminary · daily average is author's calculation (calendar days)")],
}

CSS = """<style id="figs-css">
.figs .fig{margin:0 0 26px;padding:18px 20px;border:1px solid var(--line);background:var(--bg)}
.figs .fig h4{font-size:17px;font-weight:700;color:var(--ink);margin:0 0 12px}
.figs .fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:18px}
.figs .frow{display:grid;grid-template-columns:minmax(110px,38%) 1fr;gap:10px;align-items:center;margin:7px 0;font-size:14px;color:var(--body)}
.figs .track{position:relative;height:22px;background:var(--panel)}
.figs .bar{position:absolute;top:0;bottom:0;background:var(--line)}
.figs .bar.hl{background:#ffc400}
.figs .val{position:absolute;top:1px;font:600 13px/20px 'Inter Tight',sans-serif;color:var(--ink);white-space:nowrap;padding:0 6px}
.figs .zero{position:absolute;top:-3px;bottom:-3px;width:1px;background:var(--mut)}
.figs .half{position:absolute;top:-4px;bottom:-4px;left:50%;border-left:2px dashed var(--ink);opacity:.55}
.figs table{width:100%;border-collapse:collapse;font-size:14px;color:var(--body)}
.figs th{text-align:left;font-weight:700;color:var(--ink);border-bottom:2px solid var(--ink);padding:6px 8px}
.figs td{border-bottom:1px solid var(--line);padding:7px 8px}
.figs .fnote{font-size:12px;color:var(--mut);margin-top:10px}
@media print{.figs .bar.hl{background:#ffc400!important;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
</style>"""

def e(s):
    return html.escape(str(s), quote=False)

def render_fig(f, lang):
    t = f[lang]
    out = [f'<figure class="fig"><h4>{e(t)}</h4>']
    k = f['kind']
    if k == 'table':
        head = f['head_' + lang]; rows = f['rows_' + lang]
        out.append('<table><thead><tr>' + ''.join(f'<th>{e(h)}</th>' for h in head) + '</tr></thead><tbody>')
        for r in rows:
            out.append('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>')
        out.append('</tbody></table>')
    else:
        rows = f['rows']
        if k == 'share':
            lo, hi = 0, 100
        elif k == 'range':
            lo = f.get('lo', min(0, min(r['lo'] for r in rows))); hi = f.get('hi', max(r['hi'] for r in rows) * 1.15)
        else:
            vals = [r['v'] for r in rows]
            lo = min(0, min(vals)); hi = max(0, max(vals))
            span = hi - lo; hi += span * 0.28 if hi > 0 else 0; lo -= span * 0.28 if lo < 0 else 0
        span = (hi - lo) or 1
        pct = lambda x: (x - lo) / span * 100
        for r in rows:
            label = r[lang]; disp = r['dko' if lang == 'ko' else 'den']
            cls = 'bar hl' if r['hl'] else 'bar'
            if k == 'range':
                a, b = pct(r['lo']), pct(r['hi'])
                if b - a < 1.2: a, b = a - 0.6, b + 0.6
            else:
                z = pct(0); v = pct(r['v']); a, b = min(z, v), max(z, v)
            # 값 글자는 막대 끝 바깥에. 음수면 막대 왼쪽 바깥.
            neg = k == 'bar' and r['v'] < 0
            if neg:
                valpos = f'right:{100 - a:.2f}%'
            elif b > 66:  # 끝이 오른쪽에 가까우면 막대 안쪽에 쓴다
                valpos = f'right:{100 - b:.2f}%'
            else:
                valpos = f'left:{b:.2f}%'
            extra = ''
            if k == 'share' and f.get('half', True): extra = '<span class="half"></span>'
            if k == 'bar' and lo < 0: extra = f'<span class="zero" style="left:{pct(0):.2f}%"></span>'
            out.append(f'<div class="frow"><span>{e(label)}</span><div class="track">{extra}'
                       f'<span class="{cls}" style="left:{a:.2f}%;width:{b - a:.2f}%"></span>'
                       f'<span class="val" style="{valpos}">{e(disp)}</span></div></div>')
    note = f['note_' + lang]
    src = '출처' if lang == 'ko' else 'Source'
    out.append(f'<div class="fnote">{src}: {e(note)}</div></figure>')
    return ''.join(out)

def block(n, lang):
    figs = SPEC.get(n) or []
    if not figs: return ''
    title = '숫자로 보기' if lang == 'ko' else 'By the numbers'
    desc = ('이번 호 본문에 나온 숫자로만 그렸습니다. 노란 막대가 이번 호의 숫자입니다.' if lang == 'ko'
            else "Drawn only from figures in this issue's text. The yellow bar is this issue's number.")
    body = ''.join(render_fig(f, lang) for f in figs)
    return (f'<!--figs--><section class="block figs" id="s-fig"><div class="wrap">'
            f'<div class="sec-title">{title}</div><div class="sec-desc">{desc}</div>'
            f'<div class="fgrid">{body}</div></div></section><!--/figs-->')

def apply(path, n, lang):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'\n*<!--figs-->[\s\S]*?<!--/figs-->\n*', '\n', s)
    s = re.sub(r'\n*<style id="figs-css">[\s\S]*?</style>\n*', '\n', s)
    blk = block(n, lang)
    if blk:
        m = re.search(r'<section class="block three" id="s-1">[\s\S]*?</section>', s)
        if not m:
            print('NO s-1', path); return False
        s = s[:m.end()] + '\n' + blk + s[m.end():]
        s = s.replace('</head>', CSS + '\n</head>', 1)
    open(path, 'w', encoding='utf-8').write(s)
    return True

if __name__ == '__main__':
    for n in range(1, issue_count() + 1):
        for lang, p in (('ko', f'gongjeong-{n:02d}.html'), ('en', f'en/gongjeong-{n:02d}.html')):
            fp = os.path.join(ROOT, p)
            if os.path.exists(fp): apply(fp, n, lang)
    print('figs ok')
