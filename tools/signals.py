#!/usr/bin/env python3
"""'쉬는 동안 나온 공정 신호' signals.html (KO·EN): 논문 코너가 빠졌던 14~24호 기간 전후(2026년 8~11월)의 학회·연구 발표.
collect_pages.page() 틀. 다시 돌려도 같은 결과. 수치는 링크한 원문 그대로, 해석은 (필자 해석).
사용: python3 tools/signals.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_pages as C

e = C.e
# 날짜, 행사, 분야(process-map id), 영향도, 관련 호, 출처(이름, url), KO(제목, 사실, 의미), EN(...)
S = [
 ('2026-08-05', 'FMS 2026', 'cell', 6, [12, 24], ('Samsung Newsroom', 'https://news.samsung.com/global/samsung-unveils-next-gen-3d-memory-vision-at-fms-2026-charting-the-future-of-ai-infrastructure'),
  ('삼성, 400단 넘는 V10 낸드', '10세대 V낸드가 400단을 넘고, 9세대보다 저장 밀도가 약 58% 높다고 밝혔다.',
   '층이 늘면 채널 구멍이 깊어지고, 위아래 지름 차이와 휘어짐이 수율을 정한다. 400단대에서는 식각 한 번에 몇 층을 뚫을 수 있는지를 두고 경쟁하게 된다(필자 해석). 24호 \'낸드가 먼저 꺾이는 이유\'와 이어진다.'),
  ('Samsung: V10 NAND past 400 layers', 'Its tenth-generation V-NAND exceeds 400 layers, with about 58% higher density than V9.',
   "More layers mean deeper channel holes, and the diameter difference top to bottom plus bending set the yield. Around 400 layers, the contest shifts to how many layers one etch can cut (author's interpretation). Connects to Issue 24.")),
 ('2026-08-09', 'FMS 2026', 'hb', 7, [5, 24], ('StorageReview', 'https://storagereview.com/news/sk-hynix-at-fms-2026-16-high-hbm4-wafer-bonded-375-layer-nand-and-a-tiered-memory-pitch'),
  ('SK하이닉스, 웨이퍼 본딩 375단 낸드', '웨이퍼 본딩을 쓴 첫 낸드 제품이다. 전력당 성능이 이전 세대의 2.5배이고, 기업용 SSD 양산은 2027년 상반기로 밝혔다.',
   '웨이퍼 본딩 낸드는 보통 셀과 주변 회로를 다른 웨이퍼에서 만들어 붙인다(필자 설명). 그러면 셀을 만드는 고온 공정이 회로를 해치지 않는다. 대신 웨이퍼 접합 정렬과 휘어짐이 새 수율 변수가 된다(필자 해석).'),
  ('SK hynix: wafer-bonded 375-layer NAND', 'Its first NAND product to use wafer bonding. Performance per watt is 2.5x the prior generation; enterprise SSD volume is slated for the first half of 2027.',
   "Wafer-bonded NAND usually builds cells and periphery on separate wafers (author's explanation). That keeps the hot cell process from damaging them, but wafer-bond alignment and warpage become new yield variables (author's interpretation).")),
 ('2026-08-23', 'Hot Chips 2026', 'hbm', 5, [7, 23], ('Wccftech', 'https://wccftech.com/micron-says-ai-memory-wall-worsening-compute-outruns-hbm-bandwidth-by-3x-every-two-years/'),
  ('마이크론, 연산은 2년에 3배, HBM 대역폭은 2배', '발표에 따르면 GPU 패키지 안 메모리 실리콘이 GPU 실리콘의 약 8배이고, HBM은 4단에서 16단까지 높아졌다.',
   '대역폭 격차를 단 수로 메우면 적층 수율 곱셈(양산까지의 거리 참조)이 더 무거워진다. 메모리 면적이 GPU의 8배라는 숫자는 HBM이 웨이퍼를 얼마나 먹는지 보여 준다(필자 해석).'),
  ('Micron: compute triples every two years, HBM bandwidth doubles', 'Memory silicon in a GPU package is about 8x the GPU silicon, and HBM grew from 4-high to 16-high.',
   "Closing the gap with more layers makes stack-yield multiplication heavier. Memory area at 8x the GPU shows how many wafers HBM consumes (author's interpretation).")),
 ('2026-09-02', ('분석 기사', 'Analysis'), 'hb', 8, [5, 25], ("Tom's Hardware", 'https://tomshardware.com/tech-industry/semiconductors/hybrid-bonding-roadmap-examined'),
  ('HBM 하이브리드 본딩이 늦어진 이유: 높이 규격', 'JEDEC이 올해 1월 HBM 패키지 높이 한도를 720µm에서 775µm로 올려, 16단 HBM4가 기존 마이크로범프로 갈 수 있게 됐다는 분석이다. 하이브리드 본딩이 HBM에 처음 쓰이는 시점은 HBM4E·HBM5(2027년~)로 넘어갔다(보도).',
   '기술이 준비돼도 규격 한 줄이 전환 시점을 2년 미룰 수 있다. 장비·소재 수혜 시점을 볼 때 학회 수율보다 규격 회의가 먼저다(필자 해석).'),
  ('Why HBM hybrid bonding slipped: the height limit', "JEDEC raised the HBM package height limit from 720µm to 775µm in January, letting 16-high HBM4 stay on microbumps; hybrid bonding's HBM debut moved to HBM4E and HBM5 (2027 on), per the analysis.",
   "One line in a standard can push a transition back two years even when the technology is ready. For tool and material timing, watch the standards meetings before the conference yields (author's interpretation).")),
 ('2026-09-07', ('VLSI 2026 후속 (imec)', 'VLSI 2026 follow-up (imec)'), 'xtor', 6, [1], ('imec', 'https://www.imec-int.com/en/articles/advancing-cfet-based-device-roadmap-novel-integration-modules-and-standard-cell'),
  ('CFET 아래층 pFET 생존 수율 45%→85%', 'imec은 아래층 pFET의 접근 저항을 1753에서 378Ωµm로 낮추고, 생존 수율을 45%에서 85%로 올린 공정 모듈을 소개했다.',
   '쌓은 구조에서는 아래층이 위층 공정을 모두 견뎌야 한다. 수율 숫자를 공개했다는 점은 연구의 무게가 소자 동작에서 공정 통합으로 옮겨 가고 있다는 신호로 읽힌다(필자 해석). 1호의 2030년 전후 전망은 그대로다.'),
  ('CFET bottom pFET survival yield 45% to 85%', 'imec described modules that cut bottom-pFET access resistance from 1753 to 378Ωµm and raised its survival yield from 45% to 85%.',
   "In a stacked device the bottom layer must survive every step above it. Publishing a yield figure signals research moving from device demos to process integration (author's interpretation). Issue 1's ~2030 outlook stands.")),
 ('2026-09-08', 'SPIE Photomask + EUV 2026', 'litho', 7, [16, 25], ('imec', 'https://www.imec-int.com/en/press/imec-demonstrates-extension-chemically-amplified-resists-high-na-euv-lithography'),
  ('기존 레지스트로 High-NA 22나노 피치', 'imec은 기존 화학증폭형 레지스트로 High-NA 한 번 노광에 22나노 피치 선을 찍었다고 발표했다.',
   '새 금속산화물 레지스트로 갈아타지 않고 기존 소재로 버틸 수 있으면 High-NA 도입 비용과 소재 공급망 변화가 작아진다. 대신 확률적 결함 관리가 더 까다로워진다(필자 해석).'),
  ('High-NA at 22nm pitch with conventional resist', 'imec printed 22nm-pitch lines in one High-NA exposure using chemically amplified resist.',
   "If existing resist chemistry holds, High-NA adoption needs less change in cost and material supply chains, but stochastic-defect control gets harder (author's interpretation).")),
 ('2026-11-10', 'SEMICON Europa 2026', 'pkg', 4, [4], ('imec', 'https://www.imec-int.com/en/press/imec-advances-europes-silicon-interposer-technology-capabilities-through-nanoic-pilot-line'),
  ('유럽 실리콘 인터포저 파일럿, 범프 20µm', 'imec이 TSV와 다층 배선을 갖춘 실리콘 인터포저 플랫폼(마이크로범프 20µm까지)을 공개했고, 설계 도구는 2027년 초에 낸다.',
   'CoWoS형 인터포저를 만들 수 있는 곳이 늘면 패키징 병목(4호)이 조금 풀린다. 다만 양산 캐파가 아니라 시제품 라인이다(필자 해석).'),
  ('European silicon interposer pilot, 20µm bumps', 'imec unveiled a silicon interposer platform with TSVs and multilayer routing, supporting microbumps down to 20µm, with a PDK due in early 2027.',
   "More places that can build CoWoS-style interposers ease the packaging bottleneck (Issue 4) slightly, but this is a pilot line, not volume capacity (author's interpretation).")),
]
L = {'ko': dict(t='쉬는 동안 나온 공정 신호', lead='논문에서 온 신호 코너가 14~24호에서 11주 빠졌습니다. 그 전후 2026년 8~11월에 학회와 연구소에서 나온 공정 신호 7건을 모아 공정 영향도 순으로 정리했습니다.',
                f='사실', m='공정으로 읽으면', src='원문', rel='관련 호', imp='공정 영향도', area='공정 지도',
                note='수치는 원문 그대로이고, 해석은 필자 해석입니다. 27호부터 이 코너는 매호 싣습니다. 투자 권유가 아닙니다.'),
     'en': dict(t='Process signals from the gap weeks', lead='The papers corner was missing for 11 weeks, Issues 14–24. Here are seven process signals from conferences and labs in August–November 2026, ordered by process impact.',
                f='What was shown', m='Read through the process', src='Source', rel='Issues', imp='Process impact', area='Process map',
                note="Figures as in the source; interpretation is the author's. From Issue 27 the corner runs every issue. Not investment advice.")}
CSS = """<style>.sg{border:1px solid var(--line);border-left:6px solid #ffc400;padding:16px 20px;margin:0 0 20px}.sg h3{margin:4px 0 8px;font-size:19px;color:var(--ink)}.sg .mt{font-size:13px;color:var(--mut)}.sg p{margin:6px 0}.sg b{color:var(--ink)}</style>"""

def build(lang):
    ko, t = lang == 'ko', L[lang]
    b = ''
    for s in sorted(S, key=lambda x: (-x[3], x[0])):
        x = s[6] if ko else s[7]
        rel = ', '.join(f'<a href="gongjeong-{n:02d}.html">{C.ino(n, lang)}</a>' for n in s[4])
        b += (f'<section class="sg"><div class="mt">{s[0]} · {e(s[1] if isinstance(s[1], str) else s[1][0 if ko else 1])} · {t["imp"]} {s[3]}/10 · <a href="process-map.html#pm-{s[2]}">{t["area"]}</a></div>'
              f'<h3>{e(x[0])}</h3><p><b>{t["f"]}</b> — {e(x[1])}</p><p><b>{t["m"]}</b> — {e(x[2])}</p>'
              f'<p class="mt">{t["src"]}: <a href="{s[5][1]}" target="_blank" rel="noopener">{e(s[5][0])}</a> · {t["rel"]} {rel}</p></section>')
    b += f'<p class="refs">{e(t["note"])}</p>'
    C.write(lang, 'signals.html', C.page(lang, 'signals.html', t['t'], t['lead'], b, extra_head=CSS))

if __name__ == '__main__':
    for lang in ('ko', 'en'): build(lang)
    print('signals ok')
