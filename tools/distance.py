#!/usr/bin/env python3
"""'양산까지의 거리' — 지난 호 기술 8개를 공정→산업 8단계 중 결함·계측·공급망·판정으로 다시 본다.
distance.html(KO·EN)을 만들고, 해당 호 페이지 아래에 <!--dist--> 카드를 넣는다. 다시 돌려도 같은 결과.
판정은 (필자 판단)이고, 수치는 해당 호에 실린 공개 자료만 쓴다.
사용: python3 tools/distance.py
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_pages as C

e = C.e
V = {'near': ('가깝다', 'Near', '#2e7d32'), 'cond': ('조건부', 'Conditional', '#b26a00'), 'far': ('멀다', 'Far', '#6b6b6b')}
# id, 호들, 판정, 영향도, (KO: 제목, 지금, 막는 것, 보는 것, 공급망, 조건, 다음 신호), (EN 같은 순서)
D = [
 ('hb', [5, 25], 'cond', 8,
  ('HBM 하이브리드 본딩', '학회에서 450nm 피치·수율 98%(2천만 개 연결) 시연이 나왔다(5호). 범프 없이 구리끼리 붙인다.',
   '표면이 전부다. 파티클 하나가 그 주변을 통째로 못 붙게 만들고, 구리가 너무 파이거나 솟으면 접합이 빈다. 장마다 수율이 곱해져 16단이면 장당 99%라도 약 85%가 남는다(필자 계산).',
   '초음파 영상으로 빈 곳(보이드)을 찾고, 정렬 계측으로 위아래 어긋남을 본다. 적층 전 좋은 다이만 고르는 테스트가 수율을 지킨다.',
   'CMP·세정·플라스마 활성화 장비와 본더 수요가 늘고, 범프·언더필 단계는 준다. 같은 전환이 기업마다 호재와 악재로 갈린다.',
   'HBM 높이 규격이 더 쌓을 여유를 주지 않을 때. 올해 1월 규격이 720→775µm로 완화돼 16단 HBM4는 기존 범프로 가고, 하이브리드 본딩은 HBM4E·HBM5(2027년~) 몫으로 넘어갔다는 분석이다(보도).',
   'HBM 차세대 높이 규격 논의, 2027년 학회(ECTC 5~6월)의 다이-웨이퍼 수율 발표'),
  ('Hybrid bonding for HBM', 'A conference demo reached 98% yield across 20 million connections at a 450nm pitch (Issue 5). Copper bonds to copper with no bumps.',
   'The surface is everything. One particle leaves its whole neighborhood unbonded, and copper that dishes or protrudes leaves gaps. Yield multiplies layer by layer: at 99% per die, 16 layers leave about 85% (author\'s calculation).',
   'Acoustic imaging finds voids and alignment metrology checks overlay between dies. Testing to pick known-good dies before stacking protects yield.',
   'Demand rises for CMP, cleaning, plasma activation and bonders, while bump and underfill steps shrink. The same shift is good news for some suppliers and bad for others.',
   'When the HBM height limit leaves no room for more layers. The limit was relaxed from 720 to 775µm in January, so 16-high HBM4 stays on microbumps and hybrid bonding moves to HBM4E and HBM5 (2027 on), per reports.',
   'Next HBM height-limit talks; die-to-wafer yield papers at ECTC 2027 (May–June)')),
 ('3dd', [20, 23], 'far', 7,
  ('3D D램 (수직 적층)', '회사 측은 1차 목표를 100층, 양산을 4~5년 뒤로 제시했다(23호). 기술보다 장비 생태계가 시간표를 정한다는 설명이다.',
   '층마다 누설이 극히 적은 트랜지스터를 만들어야 하고, 위층을 만들수록 아래층이 열을 더 받는다. 깊고 좁은 구멍을 층 수만큼 고르게 뚫는 식각이 관문이다.',
   '층별 셀 특성을 따로 재야 하는데, 묻힌 층은 광학으로 잘 안 보인다. 전기 테스트 의존이 커진다.',
   '고종횡비 식각·ALD·웨이퍼 본딩 장비 수요. 낸드 적층에서 쌓은 장비 경험이 그대로 넘어오지는 않는다.',
   '층별 트랜지스터 누설과 열 이력 문제가 함께 풀릴 때.',
   'IEDM 2027(12월) 다층 시연, 장비사의 3D D램용 식각·증착 장비 출시'),
  ('3D DRAM (vertical stacking)', 'The company named 100 layers as its first goal and volume production four to five years out (Issue 23). Its explanation: the tool ecosystem, not the device, sets the timetable.',
   'Every layer needs an ultra-low-leakage transistor, and each new layer adds heat to the ones below. Etching deep, narrow holes evenly through all layers is the gate.',
   'Cell behavior must be measured layer by layer, and buried layers are hard to see optically, so electrical test carries more of the load.',
   'Demand for high-aspect-ratio etch, ALD and wafer bonding. NAND stacking experience does not transfer one-to-one.',
   'When per-layer leakage and thermal history are solved together.',
   'Multi-layer demos at IEDM 2027 (December); toolmakers launching 3D DRAM etch and deposition tools')),
 ('hna', [16, 17, 25], 'cond', 7,
  ('High-NA EUV', '인텔은 High-NA를 쓰고, TSMC는 A14까지 기존 EUV로 간다는 입장이 보도됐다(16호). 장비사는 High-NA 양산을 2030년경으로 봤다(17호).',
   '한 번에 찍는 면적이 절반이라 큰 칩은 두 번 찍어 잇고, 그 경계 정렬이 새 수율 변수가 된다. 선이 가늘수록 빛 알갱이 수의 우연이 결함(확률적 결함)을 만든다.',
   '오버레이 계측과 전자빔 검사가 이어 붙인 경계와 확률적 결함을 잡아야 한다.',
   '스캐너는 한 회사뿐이다. 마스크·레지스트·검사 장비가 함께 바뀌어야 한다.',
   '멀티패터닝 비용과 피치 워크(25호)가 High-NA 한 번의 비용보다 커질 때.',
   '파운드리별 1.4나노급 공정의 노광 방식 공개, 2027년 SPIE(2월) 레지스트 결함 발표'),
  ('High-NA EUV', 'Intel uses it; TSMC was reported to stay on standard EUV through A14 (Issue 16). The toolmaker put High-NA volume around 2030 (Issue 17).',
   'The exposure field is half the size, so large chips are printed twice and stitched, and the seam becomes a new yield variable. At finer lines, randomness in photon count creates stochastic defects.',
   'Overlay metrology and e-beam inspection must catch the stitch seam and stochastic defects.',
   'There is one scanner maker. Masks, resists and inspection tools must change with it.',
   'When multipatterning cost and pitch walk (Issue 25) outgrow the cost of one High-NA exposure.',
   'How each foundry exposes its 1.4nm-class process; resist-defect papers at SPIE 2027 (February)')),
 ('ru', [12, 14, 25], 'cond', 6,
  ('루테늄 직접 식각 배선', 'High-NA 한 번 노광으로 18나노 피치를 찍고 루테늄을 직접 깎은 연구가 발표됐다(25호). 배선 금속을 바꾸는 흐름(12·14호)의 다음 단계다.',
   '구리는 선이 가늘어지면 저항이 급히 오르고 방지막이 자리를 먹는다. 루테늄은 직접 깎을 수 있지만 식각 부산물과 선 가장자리 거칠기가 남는다.',
   '선 저항과 단락을 전기 테스트로, 선폭과 거칠기를 전자빔으로 본다.',
   '금속 식각 장비와 루테늄 전구체·타깃 수요. 구리 도금·CMP 단계는 해당 층에서 준다.',
   '가장 가는 몇 개 층에서만 먼저 쓰이고, 수율이 확인되면 위층으로 넓어질 때.',
   'IEDM 2027 배선 세션, 파운드리의 1.4나노급 배선 소재 공개'),
  ('Directly etched ruthenium lines', 'Research printed an 18nm pitch in one High-NA exposure and etched ruthenium directly (Issue 25). It is the next step in the shift to new interconnect metals (Issues 12, 14).',
   'Copper resistance climbs fast as lines thin, and barrier layers take up room. Ruthenium can be etched directly, but etch residue and line-edge roughness remain.',
   'Electrical test checks line resistance and shorts; e-beam checks width and roughness.',
   'Demand for metal etch tools and ruthenium precursors and targets; copper plating and CMP shrink on those layers.',
   'When it enters only the thinnest few layers first, then widens once yield is proven.',
   'Interconnect sessions at IEDM 2027; foundries disclosing 1.4nm-class metals')),
 ('cfet', [1], 'far', 5,
  ('CFET', 'n형 위에 p형을 쌓은 동작 회로와 SRAM이 학회에 나왔다(1호). 업계는 2030년 전후 1나노급 양산을 거론한다.',
   '위아래 트랜지스터를 따로 맞춰야 하고, 웨이퍼 뒷면 공정과 본딩이 겹치며 단계 수가 크게 는다.',
   '위아래 층을 따로 보는 계측이 아직 부족하다. 단면 분석(TEM) 의존이 크다.',
   '웨이퍼 본딩·캐리어 웨이퍼·정밀 CMP·새 배선 소재 수요가 5년 시계로 열린다.',
   '후면 전력 공급이 먼저 양산에 자리 잡을 때.',
   'VLSI 2027(6월) CFET 집적 발표, 파운드리 로드맵의 CFET 노드 표기'),
  ('CFET', 'Working circuits and SRAM with p-type stacked on n-type appeared at a conference (Issue 1). The industry talks of 1nm-class volume around 2030.',
   'Top and bottom transistors must be tuned separately, and backside processing and bonding pile on steps.',
   'Metrology that sees top and bottom layers separately is still thin; cross-section TEM carries much of it.',
   'A five-year market for wafer bonding, carrier wafers, precision CMP and new interconnect metals.',
   'When backside power delivery settles into volume first.',
   'CFET integration papers at VLSI 2027 (June); a CFET node on a foundry roadmap')),
 ('2t0c', [3], 'far', 5,
  ('커패시터 없는 D램 (IGZO 2T0C)', '산화물 트랜지스터 두 개로 만든 셀이 8×8 어레이와 셀당 3비트 시연에 왔다(3호).',
   '유지시간이 초 단위로 길지만, 큰 어레이에서 셀마다 고르게 나오는지가 아직 안 보인다. 산화물은 수소와 열에 특성이 흔들린다.',
   '셀 산포를 보려면 대용량 어레이 테스트가 필요하다.',
   '저온 ALD로 로직 위에 쌓을 수 있어, 성공하면 메모리를 칩 위에 올리는 다른 구조가 열린다.',
   '기가비트급 어레이의 산포와 신뢰성 데이터가 나올 때.',
   'IEDM·VLSI의 대용량 어레이 발표'),
  ('Capacitorless DRAM (IGZO 2T0C)', 'A two-oxide-transistor cell reached an 8×8 array and three bits per cell (Issue 3).',
   'Retention runs to seconds, but uniformity across a large array is not yet shown. Oxide channels shift with hydrogen and heat.',
   'Seeing cell spread needs large-array testing.',
   'Low-temperature ALD lets it sit on top of logic; if it works, it opens a different architecture with memory on the chip.',
   'When gigabit-class arrays show spread and reliability data.',
   'Large-array papers at IEDM and VLSI')),
 ('fe', [2, 13], 'far', 4,
  ('강유전체 메모리', '1.3V 동작, 내구성 10¹³회, 5단 수직 적층 FeFET가 발표됐다(13호).',
   'D램 자리를 노리려면 읽고 쓰는 횟수를 훨씬 더 견뎌야 한다. 쓰고 지울수록 분극이 약해지는 피로가 관문이다.',
   '반복 사이클 시험이 오래 걸려, 신뢰성 확인 자체가 시간표를 늦춘다.',
   '하프늄 계열 유전막 ALD와 전구체 수요.',
   '내구성이 D램 쓰임새를 견딜 수준으로 확인될 때.',
   'VLSI 2027 강유전체 세션'),
  ('Ferroelectric memory', 'A 1.3V capacitor with 10¹³-cycle endurance and a five-layer vertical FeFET were presented (Issue 13).',
   'To take DRAM\'s place it must survive far more read and write cycles. Fatigue, as polarization weakens with cycling, is the gate.',
   'Cycling tests take a long time, so proving reliability itself slows the timetable.',
   'Demand for hafnium-based dielectric ALD and precursors.',
   'When endurance is proven for DRAM-style use.',
   'Ferroelectric sessions at VLSI 2027')),
 ('4f2', [25, 26], 'cond', 6,
  ('4F² 커패시터 없는 셀 (플로팅 바디)', '셀 면적을 기존 6F² 대비 약 3분의 1 줄이고 85℃ 170초 리텐션을 냈다는 발표가 확인됐다(26호). 일반 D램은 64밀리초마다 다시 써 준다.',
   '물통(커패시터) 없이 트랜지스터 몸체에 전하를 담는 방식이라, 누설과 몸체 효과가 셀마다 다르게 나온다. 발표는 수치보다 설계 과제 중심이었다(26호).',
   '셀마다 리텐션이 어떻게 퍼지는지가 핵심이라 대용량 어레이 테스트가 필요하다.',
   '수직 채널 트랜지스터를 위한 식각·증착, 셀 위에 주변 회로를 붙이는 접합 수요.',
   '4F² 수직 채널 셀이 먼저 양산되고, 그 위에 커패시터를 빼는 단계가 올 때.',
   'ISSCC 2027(2월) 메모리 세션, 회사의 4F² 양산 일정 공개'),
  ('4F² capacitorless cell (floating body)', 'Reported results: about a third less cell area than 6F² and 170-second retention at 85°C (Issue 26). Conventional DRAM is rewritten every 64 milliseconds.',
   'With no capacitor, charge sits in the transistor body, so leakage and body effects vary cell to cell. The presentation leaned on design challenges more than figures (Issue 26).',
   'The spread of retention across cells is the key, which needs large-array testing.',
   'Etch and deposition for vertical-channel transistors, and bonding to put peripheral circuits on top of the cells.',
   'When 4F² vertical-channel cells reach volume first, and removing the capacitor comes after.',
   'Memory sessions at ISSCC 2027 (February); a company 4F² production schedule')),
]
# 27호 발행(gongjeong-27.html 생성) 때 자동으로 붙는 판정. 발행 전 문장 검수 대상.
if os.path.exists(os.path.join(C.ROOT, 'gongjeong-27.html')):
    D.append(('conv', [13, 14, 26, 27], 'cond', 6,
  ('HBM 라인 전환 (범용 D램 → HBM용 D램)', '새 팹 외에 기존 D램 라인 일부를 HBM용으로 바꾼다는 보도가 나왔다(27호, 회사 미확인). 클린룸을 새로 짓지 않아 빠르다.',
   '레시피를 바꾸면 고객 재검증(13호)과 수율이 다시 올라오는 기간이 든다. 적층하는 HBM은 장마다 수율이 곱해져 이 기간이 길다. 다이가 커 웨이퍼당 비트도 준다.',
   '적층 전 다이 테스트(KGD)와 적층 후 X선·전기 검사가 전환 속도를 정한다.',
   'TSV 식각·도금, TC 본더, 테스트 장비 수요가 늘고, 바꾼 만큼 범용 D램 웨이퍼 투입이 준다.',
   '재검증이 끝나고 적층 수율이 기존 라인 수준에 오를 때.',
   '1분기 실적 콜의 HBM 비트 출하 가이던스, 국내 본더 수주 공시'),
  ('HBM line conversion (commodity DRAM → HBM DRAM)', 'Reports say part of an existing DRAM line will switch to HBM, on top of new fabs (Issue 27; not confirmed by the company). No new cleanroom, so it is fast.',
   'Changing recipes means customer requalification (Issue 13) and a yield-recovery period, longer for stacked HBM where yield multiplies by layer. Larger dies also mean fewer bits per wafer.',
   'Known-good-die testing before stacking and X-ray and electrical tests after it set the pace.',
   'Demand rises for TSV etch and plating, TC bonders and test tools; commodity DRAM wafer starts fall by as much as is converted.',
   'When requalification ends and stack yield reaches the old line\'s level.',
   'HBM bit shipment guidance on Q1 earnings calls; Korean bonder order filings')))

L = {'ko': dict(t='양산까지의 거리', lead='지난 호에서 다룬 기술 8개를 다시 봅니다. 무엇이 깨지는지, 무엇으로 보는지, 누가 만드는지를 따라가 언제 어떤 조건이면 양산되는지 판정합니다.',
                k=['지금', '막는 것', '보는 것', '공급망', '이러면 넘어간다', '다음에 볼 신호'], v='판정', imp='공정 영향도', ref='관련 호',
                note='판정과 영향도는 필자 판단이고, 수치는 각 호에 실린 공개 자료입니다. 판정은 예측 성적표처럼 나중에 다시 채점합니다. 특정 기업의 현행 공정과 다를 수 있고, 투자 권유가 아닙니다.',
                card='이 호의 기술, 양산까지 얼마나 남았나', more='판정 보기'),
     'en': dict(t='Distance to volume production', lead='Eight technologies from past issues, revisited. We follow what breaks, how it is seen and who makes the tools, then judge when and under what conditions each reaches volume.',
                k=['Now', 'What blocks it', 'How it is seen', 'Supply chain', 'It crosses over when', 'Next signal'], v='Verdict', imp='Process impact', ref='Issues',
                note="Verdicts and impact scores are the author's judgment; figures are the public sources cited in each issue. Verdicts will be graded later, like the scorecard. May differ from any company's current process. Not investment advice.",
                card='How far is this issue\'s technology from volume production?', more='See the verdict')}
CSS = """<style>.ds{border:1px solid var(--line);padding:18px 20px;margin:0 0 22px}.ds h3{margin:0 0 8px;font-size:20px;color:var(--ink)}.ds .vd{display:inline-block;font-weight:700;font-size:14px;color:#fff;padding:2px 10px;margin-right:8px}.ds .im{font-size:14px;color:var(--mut)}.ds dl{display:grid;grid-template-columns:120px minmax(0,1fr);gap:8px 14px;margin:12px 0 0}.ds dt{color:var(--mut);font-size:14px}.ds dd{margin:0}@media(max-width:600px){.ds dl{grid-template-columns:minmax(0,1fr)}.ds dt{margin-top:6px}}</style>"""

def build(lang):
    ko, t = lang == 'ko', L[lang]
    b = ''
    for d in D:
        x = d[4] if ko else d[5]
        v = V[d[2]]
        refs = ', '.join(f'<a href="gongjeong-{n:02d}.html">{C.ino(n, lang)}</a>' for n in d[1])
        b += (f'<section class="ds" id="d-{d[0]}"><h3>{e(x[0])}</h3><span class="vd" style="background:{v[2]}">{t["v"]}: {v[0 if ko else 1]}</span>'
              f'<span class="im">{t["imp"]} {d[3]}/10 · {t["ref"]} {refs}</span><dl>'
              + ''.join(f'<dt>{k}</dt><dd>{e(val)}</dd>' for k, val in zip(t['k'], x[1:])) + '</dl></section>')
    b += f'<p class="refs">{e(t["note"])}</p>'
    C.write(lang, 'distance.html', C.page(lang, 'distance.html', t['t'], t['lead'].replace('기술 8개', f'기술 {len(D)}개').replace('Eight technologies', 'Nine technologies' if len(D) == 9 else 'Eight technologies'), b, extra_head=CSS))

def inject():
    by = {}
    for d in D:
        for n in d[1]: by.setdefault(n, []).append(d)
    for lang in ('ko', 'en'):
        t = L[lang]
        for n in range(1, 40):
            p = os.path.join(C.ROOT, ('' if lang == 'ko' else 'en/') + f'gongjeong-{n:02d}.html')
            if not os.path.exists(p): continue
            s = open(p, encoding='utf-8').read()
            s2 = re.sub(r'<!--dist-->[\s\S]*?<!--/dist-->', '', s)
            if n in by and '<!--stories-->' in s2:
                items = ' · '.join(f'<a href="distance.html#d-{d[0]}">{e((d[4] if lang == "ko" else d[5])[0])} — {V[d[2]][0 if lang == "ko" else 1]}</a>' for d in by[n])
                card = (f'<!--dist--><div class="wrap" style="margin-top:28px"><div style="border-left:6px solid #ffc400;background:var(--soft,#fff8d6);padding:14px 18px">'
                        f'<b>{e(t["card"])}</b><br>{items}</div></div><!--/dist-->')
                s2 = s2.replace('<!--stories-->', card + '<!--stories-->', 1)
            if s2 != s: open(p, 'w', encoding='utf-8').write(s2)

if __name__ == '__main__':
    for lang in ('ko', 'en'): build(lang)
    inject()
    print('distance ok')
