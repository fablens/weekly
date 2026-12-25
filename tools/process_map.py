#!/usr/bin/env python3
"""공정 지도 process-map.html (KO·EN): 공정 ↔ 장비 ↔ 소재 ↔ 결함 ↔ 계측, 그리고 다룬 호.
collect_pages.page() 틀을 쓴다. 다시 돌려도 같은 결과.
사용: python3 tools/process_map.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_pages as C
from urllib.parse import quote

e = C.e
# (id, 분야 KO, EN, 하위 KO, EN, 장비 KO, EN, 소재 KO, EN, 결함 KO, EN, 계측 KO, EN, 다룬 호)
ROWS = [
 ('litho', '노광', 'Lithography', 'EUV · High-NA · ArF 이머전 · 멀티패터닝', 'EUV · High-NA · ArF immersion · multipatterning',
  '스캐너(ASML·니콘·캐논), 코터·현상 트랙(TEL)', 'Scanners (ASML, Nikon, Canon); coater/developer tracks (TEL)',
  '포토레지스트, 현상액, 마스크·펠리클', 'Photoresist, developer, masks and pellicles',
  '오버레이 오차, 피치 워크, 확률적 결함, 선 가장자리 거칠기', 'Overlay error, pitch walk, stochastic defects, line-edge roughness',
  '오버레이 계측, CD-SEM', 'Overlay metrology, CD-SEM', [1, 2, 4, 16, 17, 25]),
 ('etch', '식각', 'Etch', '고종횡비 식각 · 원자층 식각 · 선택적 식각', 'High-aspect-ratio etch · atomic layer etch · selective etch',
  '플라스마 식각기(램리서치·TEL·AMAT)', 'Plasma etchers (Lam Research, TEL, AMAT)',
  '식각 가스, 하드마스크', 'Etch gases, hard masks',
  '보잉·트위스팅, 미식각, 패턴 밀도에 따른 차이', 'Bowing and twisting, incomplete etch, pattern-density loading',
  '단면 SEM, 광학 임계치수 계측', 'Cross-section SEM, optical CD', [24, 25]),
 ('dep', '증착', 'Deposition', 'ALD · CVD · PVD · 에피', 'ALD · CVD · PVD · epitaxy',
  'ALD·CVD(AMAT·램·TEL·원익IPS·주성)', 'ALD and CVD tools (AMAT, Lam, TEL, Wonik IPS, Jusung)',
  '전구체, 타깃, 특수가스', 'Precursors, sputter targets, specialty gases',
  '두께 산포, 단차 피복 불량, 파티클', 'Thickness variation, poor step coverage, particles',
  '두께·조성 계측', 'Film thickness and composition', [12, 14]),
 ('cmp', 'CMP', 'CMP', '산화막 · 구리 · 하이브리드 본딩용 평탄화', 'Oxide, copper and hybrid-bonding planarization',
  'CMP 장비(AMAT·케이씨텍)', 'CMP tools (AMAT, KC Tech)',
  '슬러리, 연마 패드', 'Slurry, polishing pads',
  '디싱·에로전, 스크래치', 'Dishing and erosion, scratches',
  '평탄도·표면 거칠기', 'Flatness, surface roughness', [5]),
 ('clean', '세정', 'Cleaning', '습식·매엽식 · CMP 뒤 세정', 'Wet and single-wafer clean · post-CMP clean',
  '세정 장비(SCREEN·TEL·세메스)', 'Cleaning tools (SCREEN, TEL, SEMES)',
  '고순도 약액, 초순수', 'High-purity chemicals, ultrapure water',
  '잔류 파티클, 미세 패턴 쓰러짐', 'Residual particles, pattern collapse',
  '파티클 검사', 'Particle inspection', []),
 ('implant', '확산·이온주입', 'Diffusion and implant', '열처리 · 이온주입 · 레이저 어닐', 'Thermal processing · ion implant · laser anneal',
  '이온주입기(AMAT·액셀리스), 퍼니스', 'Implanters (AMAT, Axcelis), furnaces',
  '도펀트 가스', 'Dopant gases',
  '도핑 산포, 열 예산 초과', 'Doping variation, exceeding the thermal budget',
  '면저항, SIMS', 'Sheet resistance, SIMS', []),
 ('metro', '계측·검사', 'Metrology and inspection', '광학·전자빔 검사 · X선 · 가상 계측', 'Optical and e-beam inspection · X-ray · virtual metrology',
  '검사 장비(KLA·AMAT·히타치하이테크)', 'Inspection tools (KLA, AMAT, Hitachi High-Tech)',
  '—', '—',
  '숨은 층의 결함, 표본 검사의 빈칸', 'Defects in buried layers, gaps in sampling',
  '—', '—', [11]),
 ('yield', '공정 제어·수율', 'Process control and yield', 'SPC · FDC · APC · 수율 모델', 'SPC · FDC · APC · yield models',
  '장비 센서, 생산관리 소프트웨어', 'Tool sensors, manufacturing execution software',
  '—', '—',
  '드리프트, 챔버 간 차이, 램프업 초기 수율', 'Drift, chamber-to-chamber mismatch, early ramp yield',
  '전기 테스트, 불량 지도', 'Electrical test, fail-bit maps', [13, 17]),
 ('xtor', '트랜지스터 구조', 'Transistor architecture', 'GAA 나노시트 · CFET · 후면 전력', 'GAA nanosheet · CFET · backside power',
  '에피·선택 식각·ALD 조합', 'Epitaxy, selective etch and ALD in combination',
  'SiGe 에피, 고유전막', 'SiGe epitaxy, high-k dielectrics',
  '시트 간 편차, 누설', 'Sheet-to-sheet variation, leakage',
  'TEM, 광학 계측', 'TEM, optical metrology', [1, 17, 25]),
 ('cell', '메모리 셀', 'Memory cell', '3D 낸드 적층 · 3D D램 · 4F² · 커패시터 없는 셀', '3D NAND stacking · 3D DRAM · 4F² · capacitorless cells',
  '고종횡비 식각, ALD', 'High-aspect-ratio etch, ALD',
  '커패시터 유전막, IGZO', 'Capacitor dielectrics, IGZO',
  '채널 홀 휘어짐, 리텐션 불량', 'Channel-hole bending, retention fails',
  '셀 테스트', 'Cell test', [3, 13, 20, 23, 24, 26]),
 ('pkg', '패키징', 'Packaging', 'CoWoS·인터포저 · 유리기판 · 광 패키징(CPO)', 'CoWoS and interposers · glass substrates · co-packaged optics',
  '본더·몰딩·다이싱(한미반도체·ASMPT·디스코)', 'Bonders, molding and dicing (Hanmi Semiconductor, ASMPT, Disco)',
  '언더필, 몰딩 수지, 기판', 'Underfill, mold compound, substrates',
  '휘어짐, 범프 크랙', 'Warpage, bump cracks',
  'X선, 초음파 영상', 'X-ray, scanning acoustic imaging', [2, 4, 11, 14]),
 ('hbm', 'HBM 적층', 'HBM stacking', 'MR-MUF · TC-NCF · TSV', 'MR-MUF · TC-NCF · TSV',
  'TC 본더, TSV 식각·도금', 'TC bonders, TSV etch and plating',
  'NCF, 언더필', 'NCF, underfill',
  '보이드, 열 변형', 'Voids, thermal deformation',
  'X선, 전기 테스트', 'X-ray, electrical test', [1, 15, 26]),
 ('hb', '하이브리드 본딩', 'Hybrid bonding', '웨이퍼-웨이퍼 · 다이-웨이퍼', 'Wafer-to-wafer · die-to-wafer',
  '본더(EVG·BESI·TEL), CMP, 플라스마 활성화', 'Bonders (EVG, BESI, TEL), CMP, plasma activation',
  '구리, SiCN 유전막', 'Copper, SiCN dielectric',
  '보이드, 미접합, 정렬 오차', 'Voids, non-bonds, misalignment',
  '정렬 계측, 초음파 영상', 'Alignment metrology, scanning acoustic imaging', [5, 25]),
]
L = {'ko': dict(t='공정 지도', lead='반도체 공정 13개 분야를 장비·소재·결함·계측으로 이어 놓았습니다. 뉴스 하나가 어느 칸을 건드리는지, 지난 호에서 어디까지 다뤘는지 한 쪽에서 봅니다.',
                sub='세부 기술', eq='핵심 장비 (대표 공급사)', mat='핵심 소재', dft='대표 결함·변동', met='계측·검사', iss='다룬 호', none='아직 다루지 않았습니다',
                q='분야·장비·소재·결함으로 찾기', note='기업명은 공개된 대표 공급사이고 점유율 순서가 아닙니다. 공개 자료와 일반 공정 지식으로 만든 지도이며, 특정 기업의 현행 공정과 다를 수 있습니다. 투자 권유가 아닙니다.',
                cnt='{n}개 분야 중 {k}개는 아직 본문에서 다루지 않았습니다.', how='읽는 법', how2='한 칸을 고르면 그 공정에서 무엇이 깨지고(결함), 무엇으로 보고(계측), 누가 장비와 소재를 대는지가 한 줄로 이어집니다. 「양산까지의 거리」 상자는 이 순서를 따라 씁니다.'),
     'en': dict(t='Process map', lead='Thirteen areas of chipmaking, linked to their tools, materials, defects and metrology. See which box a news story touches, and how far past issues have gone.',
                sub='Sub-technologies', eq='Key tools (typical suppliers)', mat='Key materials', dft='Typical defects', met='Metrology', iss='Covered in', none='Not covered yet',
                q='Search by area, tool, material or defect', note='Company names are well-known public suppliers, not a market-share ranking. Built from public sources and general process knowledge; it may differ from any company\'s current process. Not investment advice.',
                cnt='{k} of the {n} areas have not been covered in the body text yet.', how='How to read it', how2='Pick a box to follow one line: what breaks in that step (defects), how it is seen (metrology), and who supplies the tools and materials. The "Distance to volume production" box follows this order.')}
JS = """<script>(function(){var q=document.getElementById('pm-q');if(!q)return;q.addEventListener('input',function(){var v=q.value.trim().toLowerCase();document.querySelectorAll('.pm').forEach(function(c){c.hidden=v&&c.textContent.toLowerCase().indexOf(v)<0})})})();</script>"""
CSS = """<style>.pmg{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;margin-top:18px}.pm{border:1px solid var(--line);border-top:5px solid #ffc400;padding:16px 18px}.pm.gap{border-top-color:var(--line)}.pm h3{margin:0 0 4px;font-size:19px;color:var(--ink)}.pm .s{font-size:13px;color:var(--mut);margin:0 0 10px}.pm dl{margin:0;display:grid;grid-template-columns:88px minmax(0,1fr);gap:6px 10px;font-size:14px}.pm dt{color:var(--mut)}.pm dd{margin:0}.pm .iss{margin-top:10px;font-size:14px}.pm .iss a{display:inline-block;margin:0 6px 4px 0;padding:1px 8px;background:var(--soft);text-decoration:none;font-weight:600}#pm-q{width:100%;max-width:520px;font:inherit;padding:10px 12px;border:1.5px solid var(--ink);background:var(--bg);color:var(--ink)}</style>"""

GL = {'litho': ['EUV', 'High-NA EUV', 'Multipatterning', 'Overlay'], 'etch': ['Etch'], 'dep': ['Deposition (incl. ALD)'], 'cmp': ['CMP (chemical mechanical polishing)'],
      'metro': ['Metrology'], 'yield': ['Yield', 'Ramp-up'], 'xtor': ['Nanosheet / GAA', 'CFET', 'Backside power delivery (BSPDN)'], 'cell': ['3D DRAM', '4F² cell', 'Capacitor'],
      'pkg': ['Advanced packaging', 'SoIC'], 'hbm': ['HBM', 'TSV', 'Base die'], 'hb': ['Hybrid bonding', 'Wafer bonding']}
GLK = {g['en']: g['ko'] for g in C.D['glossary']} if hasattr(C, 'D') else {}

def build(lang):
    ko, t = lang == 'ko', L[lang]
    j = 0 if ko else 1
    gaps = sum(1 for r in ROWS if not r[13])
    b = f'<h2>{t["how"]}</h2><p>{t["how2"]}</p><p>{t["cnt"].format(n=len(ROWS), k=gaps)}</p>'
    b += f'<input id="pm-q" type="search" placeholder="{e(t["q"])}" aria-label="{e(t["q"])}"><div class="pmg">'
    for r in ROWS:
        iss = ''.join(f'<a href="gongjeong-{n:02d}.html">{C.ino(n, lang)}</a>' for n in r[13]) or f'<span style="color:var(--mut)">{t["none"]}</span>'
        b += (f'<section class="pm{"" if r[13] else " gap"}" id="pm-{r[0]}"><h3>{e(r[1 + j])}</h3><p class="s">{e(r[3 + j])}</p><dl>'
              f'<dt>{t["eq"].split(" (")[0]}</dt><dd>{e(r[5 + j])}</dd><dt>{t["mat"]}</dt><dd>{e(r[7 + j])}</dd>'
              f'<dt>{t["dft"].split("·")[0] if ko else "Defects"}</dt><dd>{e(r[9 + j])}</dd><dt>{t["met"].split("·")[0] if ko else "Metrology"}</dt><dd>{e(r[11 + j])}</dd></dl>'
              f'<div class="iss">{t["iss"]}: {iss}</div>'
              + (('<div class="iss">' + ('용어' if ko else 'Terms') + ': ' + ' '.join(f'<a href="glossary.html#{quote(g)}">{e(GLK.get(g, g) if ko else g)}</a>' for g in GL[r[0]] if g in GLK) + '</div>') if GL.get(r[0]) else '')
              + '</section>')
    b += f'</div><p class="refs">{e(t["note"])}</p>{JS}'
    C.write(lang, 'process-map.html', C.page(lang, 'process-map.html', t['t'], t['lead'], b, extra_head=CSS))

if __name__ == '__main__':
    for lang in ('ko', 'en'): build(lang)
    print('process map ok')
