#!/usr/bin/env python3
"""다이 수율 계산기 yield-calc.html (KO·EN). 공개 교과서 공식만 쓴다(웨이퍼당 다이 수 근사, 푸아송·머피 수율 모델, 적층 수율).
입력 기본값은 예시일 뿐 특정 회사·공정의 값이 아니다. 다시 돌려도 같은 결과. 사용: python3 tools/yield_calc.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_pages as C

L = {'ko': dict(t='다이 수율 계산기', lead='칩 크기와 결함 밀도를 넣으면 웨이퍼 한 장에서 좋은 칩이 몇 개 나오는지 계산합니다. 큰 AI 칩이 왜 비싼지, HBM을 높이 쌓을수록 왜 어려운지 숫자로 볼 수 있습니다.',
                w='가로 (mm)', h='세로 (mm)', d0='결함 밀도 (개/cm²)', ex='가장자리 제외 (mm)', wafer='웨이퍼 지름', model='수율 모델',
                pre='예시', p1='작은 칩 (10×10mm)', p2='중간 칩 (15×15mm)', p3='큰 AI 칩 (26×31mm)',
                gross='웨이퍼당 다이 수', y='다이 수율', good='좋은 다이', area='다이 면적',
                st='HBM 적층 수율', layers='쌓는 층수', ly='층당 수율 (%)', sty='적층 전체 수율', stnote='층마다 수율이 같다고 둔 단순 계산입니다(0.99¹⁶ ≈ 85%).',
                how='계산 방법', f1='웨이퍼당 다이 수 ≈ π(d/2)²/S − πd/√(2S). d는 가장자리를 뺀 지름, S는 다이 면적입니다. 스크라이브 라인은 무시한 근사입니다.',
                f2='푸아송 모델: 수율 = e^(−A·D₀). 결함이 고르게 흩어진다고 봅니다. 큰 칩에 가장 불리하게 나옵니다.',
                f3='머피 모델: 수율 = ((1 − e^(−A·D₀)) / (A·D₀))². 결함이 몰려 있는 현실을 조금 반영해 푸아송보다 후하게 나옵니다.',
                note='기본값은 이해를 돕는 예시이며 특정 회사나 공정의 실제 값이 아닙니다. 레티클 한도(한 번에 찍을 수 있는 최대 면적)는 26×33mm, 약 858mm²입니다.',
                rel='함께 보기: <a href="distance.html#d-hb">양산까지의 거리 · 하이브리드 본딩</a> · <a href="process-map.html#pm-yield">공정 지도 · 수율</a>', unit='개'),
     'en': dict(t='Die yield calculator', lead='Enter a die size and a defect density to see how many good chips one wafer gives. It shows in numbers why big AI chips cost so much and why taller HBM stacks are harder.',
                w='Width (mm)', h='Height (mm)', d0='Defect density (/cm²)', ex='Edge exclusion (mm)', wafer='Wafer diameter', model='Yield model',
                pre='Examples', p1='Small die (10×10mm)', p2='Mid die (15×15mm)', p3='Large AI die (26×31mm)',
                gross='Dies per wafer', y='Die yield', good='Good dies', area='Die area',
                st='HBM stack yield', layers='Layers', ly='Yield per layer (%)', sty='Whole-stack yield', stnote='A simple model that assumes every layer has the same yield (0.99¹⁶ ≈ 85%).',
                how='How it is calculated', f1='Dies per wafer ≈ π(d/2)²/S − πd/√(2S), where d is the diameter after edge exclusion and S the die area. Scribe lines are ignored.',
                f2='Poisson model: yield = e^(−A·D₀). Assumes defects are spread evenly; the harshest on large dies.',
                f3="Murphy model: yield = ((1 − e^(−A·D₀)) / (A·D₀))². Partly reflects defect clustering and comes out kinder than Poisson.",
                note='Default values are illustrations, not real figures from any company or process. The reticle limit (largest area one exposure can print) is 26×33mm, about 858mm².',
                rel='See also: <a href="distance.html#d-hb">Distance to volume · hybrid bonding</a> · <a href="process-map.html#pm-yield">Process map · yield</a>', unit='')}
CSS = """<style>.yc{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:16px 0}.yc label{display:block;font-size:14px;font-weight:700}.yc input,.yc select{width:100%;font:16px inherit;padding:8px;border:1.5px solid var(--ink);background:var(--bg);color:var(--ink);box-sizing:border-box}
.yo{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0}.yo div{border:1.5px solid var(--ink);padding:12px}.yo b{display:block;font:700 30px/1.1 'Inter Tight',sans-serif;font-variant-numeric:tabular-nums}.yo span{font-size:14px}
.ypre{display:flex;gap:8px;flex-wrap:wrap}.ypre button{font:700 14px/1 inherit;padding:8px 12px;border:1.5px solid var(--ink);background:var(--bg);color:var(--ink);cursor:pointer}.ybar{display:block;height:12px;background:var(--line);margin-top:8px}.ybar i{display:block;height:100%;background:#ffc400}</style>"""
JS = """<script>(function(){function $(i){return document.getElementById(i)}var U=$('yc-u').value;
function f(n,d){return n.toLocaleString(undefined,{maximumFractionDigits:d||0})}
function run(){var w=+$('yc-w').value,h=+$('yc-h').value,D=+$('yc-d').value,ex=+$('yc-e').value,dw=+$('yc-wf').value,m=$('yc-m').value;
var S=w*h,d=dw-2*ex,A=S/100,g=0;if(S>0&&d>0)g=Math.max(0,Math.floor(Math.PI*d*d/4/S-Math.PI*d/Math.sqrt(2*S)));
var ad=A*D,y=ad<=0?1:(m==='p'?Math.exp(-ad):Math.pow((1-Math.exp(-ad))/ad,2));
$('yo-a').textContent=f(S,1)+' mm²';$('yo-g').textContent=f(g)+U;$('yo-y').textContent=f(y*100,1)+'%';$('yo-yb').style.width=(y*100)+'%';$('yo-n').textContent=f(Math.floor(g*y))+U;
var L=+$('ys-l').value,ly=+$('ys-y').value/100,s=Math.pow(ly,L);$('ys-o').textContent=f(s*100,1)+'%';$('ys-b').style.width=(s*100)+'%'}
document.querySelectorAll('.yc input,.yc select').forEach(function(x){x.addEventListener('input',run)});
document.querySelectorAll('.ypre button').forEach(function(b){b.onclick=function(){$('yc-w').value=b.dataset.w;$('yc-h').value=b.dataset.h;run()}});run()})();</script>"""

def build(lang):
    t = L[lang]
    num = lambda i, lab, v, st='any', mn='0': f'<div><label for="{i}">{lab}</label><input id="{i}" type="number" inputmode="decimal" min="{mn}" step="{st}" value="{v}"></div>'
    b = f'<p><b>{t["pre"]}</b></p><div class="ypre">' + ''.join(f'<button type="button" data-w="{w}" data-h="{h}">{t[k]}</button>' for k, w, h in (('p1', 10, 10), ('p2', 15, 15), ('p3', 26, 31))) + '</div>'
    b += '<div class="yc">' + num('yc-w', t['w'], 15) + num('yc-h', t['h'], 15) + num('yc-d', t['d0'], 0.1, '0.01') + num('yc-e', t['ex'], 3)
    b += (f'<div><label for="yc-wf">{t["wafer"]}</label><select id="yc-wf"><option value="300" selected>300 mm</option><option value="200">200 mm</option></select></div>'
          f'<div><label for="yc-m">{t["model"]}</label><select id="yc-m"><option value="m" selected>Murphy</option><option value="p">Poisson</option></select></div></div>')
    b += f'<input type="hidden" id="yc-u" value="{t["unit"]}">'
    b += (f'<div class="yo" aria-live="polite"><div><span>{t["area"]}</span><b id="yo-a">—</b></div><div><span>{t["gross"]}</span><b id="yo-g">—</b></div>'
          f'<div><span>{t["y"]}</span><b id="yo-y">—</b><span class="ybar"><i id="yo-yb"></i></span></div><div><span>{t["good"]}</span><b id="yo-n">—</b></div></div>')
    b += f'<h2>{t["st"]}</h2><div class="yc">' + num('ys-l', t['layers'], 16, '1', '1') + num('ys-y', t['ly'], 99, '0.1') + '</div>'
    b += f'<div class="yo" aria-live="polite"><div><span>{t["sty"]}</span><b id="ys-o">—</b><span class="ybar"><i id="ys-b"></i></span></div></div><p class="refs">{t["stnote"]}</p>'
    b += f'<h2>{t["how"]}</h2><ul><li>{t["f1"]}</li><li>{t["f2"]}</li><li>{t["f3"]}</li></ul><p class="refs">{t["note"]}</p><p>{t["rel"]}</p>{JS}'
    C.write(lang, 'yield-calc.html', C.page(lang, 'yield-calc.html', t['t'], t['lead'], b, extra_head=CSS))

if __name__ == '__main__':
    for lang in ('ko', 'en'): build(lang)
    print('yield ok')
