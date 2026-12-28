#!/usr/bin/env python3
"""'먼저 맞혀 보기' — 숫자로 보기 그림 하나를 가려 두고, 독자가 막대를 끌어 숫자를 예상한 뒤 정답을 본다.
- 정답은 그 호 그림(SPEC)의 노란 막대 값이다. 새 숫자는 없다.
- figs.py 다음에 돌린다(<!--guess--> 표지, 다시 돌려도 같은 결과).
사용: python3 tools/interact.py
"""
import html, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figs import SPEC
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def issue_count():  # 저장소에 있는 가장 큰 호 번호
    return max(int(f[10:12]) for f in os.listdir(ROOT) if re.fullmatch(r'gongjeong-\d\d\.html', f))
e = lambda s: html.escape(str(s), quote=True)

def pick(n):
    for i, f in enumerate(SPEC.get(n, [])):
        if f['kind'] in ('bar', 'share', 'range'):
            for r in f['rows']:
                if not r['hl']: continue
                if f['kind'] == 'range':
                    return i, f, r, r['lo'], r['hi']
                if r['v'] > 0:
                    return i, f, r, r['v'], r['v']
    return None

def unit(d):
    d = re.sub(r'\s*\(.*?\)', '', d)
    d = re.sub(r'\s*(이상|이하|내외)$', '', d)
    m = re.search(r'\d([^\d]*)$', d)
    u = m.group(1) if m else ''
    return u.replace('~', '').replace('–', '').strip() if not u.strip().startswith(('.', ',')) else ''

def nice(x):
    p = 10 ** math.floor(math.log10(x)); return math.ceil(x / p) * p

def data(n, lang):
    pk = pick(n)
    if not pk: return None
    i, f, r, lo, hi = pk
    vals = [hi] + [x.get('v', x.get('hi', 0)) for x in f['rows']]
    mx = 100 if f['kind'] == 'share' else nice(max(vals) * 1.5)
    dec = max(len(f'{v:g}'.split('.')[1]) if '.' in f'{v:g}' else 0 for v in (lo, hi))
    disp = r['dko' if lang == 'ko' else 'den']
    return dict(n=n, fig=i, title=f[lang], label=r[lang], lo=lo, hi=hi, max=mx, dec=min(dec, 1) if mx > 200 else dec,
                unit=unit(r['dko']) if lang == 'ko' else unit(r['den']), en_prefix=('$' if lang == 'en' and '$' in disp else ''),
                disp=disp, clue=', '.join(f"{x[lang]} {x['dko' if lang == 'ko' else 'den']}" for x in f['rows'] if x is not r)[:160])

L = dict(
    ko=dict(h='먼저 맞혀 보기', q='{label} — 얼마였을까요?', clue='실마리 — {c}', hint='막대를 끌어 예상한 뒤 ‘정답 보기’를 누르세요. 아래 그림 하나는 답을 보기 전까지 가려 둡니다.',
            btn='정답 보기', skip='맞히지 않고 보기', mine='내 예상', real='실제', again='다시 해 보기',
            exact='정확합니다. 본문과 같은 숫자예요.', close='거의 맞혔어요. 차이 {d}%.', hi='실제보다 {d}% 높게 보셨어요.', lo='실제보다 {d}% 낮게 보셨어요.'),
    en=dict(h='Guess first', q='{label} — what was it?', clue='Clue — {c}', hint='Drag the bar to make a guess, then press “Show answer”. One chart below stays hidden until you do.',
            btn='Show answer', skip='Just show me', mine='Your guess', real='Actual', again='Try again',
            exact='Spot on — same as the text.', close='Very close — {d}% off.', hi='You guessed {d}% too high.', lo='You guessed {d}% too low.'))

CSS = """<style id="guess-css">
.guess{margin:0 0 26px;padding:22px 22px 18px;background:var(--soft,#fff8d6);border-left:6px solid #ffc400}
.guess h4{font-size:15px;letter-spacing:.04em;color:var(--mut);margin:0 0 6px}
.guess .gq{font-size:20px;font-weight:700;color:var(--ink);margin:0 0 4px}.guess .gq2{font-size:17px;font-weight:600;color:var(--body);margin:0 0 8px}.guess .gc{font-size:15px;color:var(--ink);margin:0 0 6px}.guess .gt{font-size:13px;color:var(--mut);margin:0 0 16px}
.guess .gv{font:800 40px/1.1 'Inter Tight','IBM Plex Sans KR',sans-serif;color:var(--ink);margin:6px 0 10px;font-variant-numeric:tabular-nums}
.guess input[type=range]{width:100%;accent-color:#111;height:34px}
.guess .gb{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}
.guess button{font:700 15px/1 inherit;padding:12px 18px;border:1.5px solid var(--ink);background:var(--ink);color:var(--bg);cursor:pointer}
.guess button.s{background:transparent;color:var(--ink)}
.guess .gr{display:none;margin-top:14px}.guess.done .gr{display:block}.guess.done .gb .p{display:none}
.guess .gtrack{position:relative;height:26px;background:var(--panel);margin:8px 0}
.guess .gm,.guess .ga{position:absolute;top:0;bottom:0;left:0}.guess .gm{background:var(--line);opacity:.9}.guess .ga{background:#ffc400;transition:width .6s ease}
.guess .gl{display:grid;grid-template-columns:84px 1fr;gap:10px;align-items:center;font-size:14px;color:var(--body)}
.guess .gmsg{font-size:17px;font-weight:700;color:var(--ink);margin-top:8px}
.figs td.flip{cursor:pointer;position:relative}.figs td.flip:not(.open){color:transparent;background:repeating-linear-gradient(45deg,var(--panel),var(--panel) 6px,var(--soft,#fff8d6) 6px,var(--soft,#fff8d6) 12px)}
.figs td.flip:not(.open)::after{content:'?';position:absolute;left:10px;top:50%;transform:translateY(-50%);color:var(--ink);font-weight:800}
.figs td.flip.open{background:#fff3b0;color:#111;transition:background .4s}
@media print{.figs td.flip{color:inherit!important;background:none!important}.figs td.flip::after{content:none!important}}
.figs .fig.gq-hide>*:not(h4){filter:blur(7px);pointer-events:none;user-select:none}
@media print{.guess{display:none}.figs .fig.gq-hide>*{filter:none!important}}
</style>"""

JS = r"""<script id="guess-js">
(function(){var fb=document.querySelector('.flipbox');if(fb){var tb=document.querySelectorAll('.figs .fig')[+fb.dataset.fig];if(!tb)return;var cs=[].map.call(tb.querySelectorAll('tbody tr'),function(r){return r.lastElementChild});
 cs.forEach(function(c){c.classList.add('flip');c.tabIndex=0;c.setAttribute('role','button');function o(){if(!c.classList.contains('open')){c.classList.add('open');try{gtag('event','flip',{issue:+fb.dataset.n})}catch(e){}}}c.onclick=o;c.onkeydown=function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();o()}}});
 fb.querySelector('.fall').onclick=function(){cs.forEach(function(c){c.classList.add('open')})};return}
var b=document.querySelector('.guess');if(!b)return;var G=JSON.parse(b.querySelector('script').textContent),T=G.t;
var fig=document.querySelectorAll('.figs .fig')[G.fig];if(fig)fig.classList.add('gq-hide');
var r=b.querySelector('input'),v=b.querySelector('.gv');
function fmt(x){return G.pre+Number(x).toLocaleString(G.lang==='ko'?'ko-KR':'en-US',{minimumFractionDigits:G.dec,maximumFractionDigits:G.dec})+(G.unit?(G.lang==='ko'&&/^[가-힣]/.test(G.unit)?'':' ')+G.unit:'')}
function show(){v.textContent=fmt(r.value)}r.addEventListener('input',show);show();
function reveal(skip){b.classList.add('done');if(fig)fig.classList.remove('gq-hide');var g=+r.value,pc=function(x){return Math.min(100,x/G.max*100)+'%'};
 b.querySelector('.gm').style.width=skip?'0':pc(g);b.querySelector('.gmv').textContent=skip?'—':fmt(g);
 setTimeout(function(){b.querySelector('.ga').style.width=pc(G.hi)},30);
 var m='';if(!skip){var a=g<G.lo?G.lo:g>G.hi?G.hi:g,d=Math.abs(g-a)/((G.lo+G.hi)/2)*100,ds=d<10?d.toFixed(1):Math.round(d);
  m=d<0.5?T.exact:d<10?T.close.replace('{d}',ds):(g>a?T.hi:T.lo).replace('{d}',ds);
  try{gtag('event','guess',{issue:G.n,error_pct:Math.round(d)})}catch(e){}}
 b.querySelector('.gmsg').textContent=m;}
b.querySelector('.p').onclick=function(){reveal(false)};b.querySelector('.s').onclick=function(){reveal(true)};
b.querySelector('.again').onclick=function(){b.classList.remove('done');if(fig)fig.classList.add('gq-hide');b.querySelector('.ga').style.width='0'};
})();
</script>"""

FL = dict(ko=dict(h='먼저 맞혀 보기', q='표의 마지막 칸을 가려 두었어요. 먼저 생각해 보고, 칸을 눌러 확인하세요.', all='모두 보기'),
          en=dict(h='Guess first', q="The last column is hidden. Make a guess, then tap a cell to check.", all='Show all'))

def flip_box(n, lang):
    for i, f in enumerate(SPEC.get(n, [])):
        if f['kind'] == 'table':
            t = FL[lang]
            return (f'<!--guess--><div class="guess flipbox" data-fig="{i}" data-n="{n}"><h4>{t["h"]}</h4><p class="gq2">{t["q"]}</p>'
                    f'<div class="gb"><button type="button" class="s fall">{t["all"]}</button></div></div><!--/guess-->')
    return ''

def box(d, lang):
    t = L[lang]
    g = dict(n=d['n'], fig=d['fig'], lo=d['lo'], hi=d['hi'], max=d['max'], dec=d['dec'], unit=d['unit'], pre=d['en_prefix'], lang=lang, t=t)
    step = 10 ** -d['dec'] if d['dec'] else max(1, d['max'] // 200)
    return (f'<!--guess--><div class="guess"><h4>{t["h"]}</h4><p class="gq">{e(d["title"])}</p><p class="gq2">{e(t["q"].format(label=d["label"]))}</p>'
            + (f'<p class="gc">{e(t["clue"].format(c=d["clue"]))}</p>' if d.get('clue') else '') +
            f'<p class="gt">{t["hint"]}</p>'
            f'<div class="gv" aria-live="polite"></div><input type="range" min="0" max="{d["max"]}" step="{step}" value="0" aria-label="{e(t["mine"])}">'
            f'<div class="gb"><button type="button" class="p">{t["btn"]}</button><button type="button" class="s p">{t["skip"]}</button></div>'
            f'<div class="gr"><div class="gl"><span>{t["mine"]}</span><span class="gtrack"><span class="gm"></span></span></div><div class="gl"><span></span><span class="gmv"></span></div>'
            f'<div class="gl"><span>{t["real"]}</span><span class="gtrack"><span class="ga"></span></span></div><div class="gl"><span></span><b>{e(d["disp"])}</b></div>'
            f'<p class="gmsg"></p><div class="gb"><button type="button" class="s again">{t["again"]}</button></div></div>'
            f'<script type="application/json">{json.dumps(g, ensure_ascii=False)}</script></div><!--/guess-->')

def main():
    k = 0
    for n in range(1, issue_count() + 1):
        for lang, p in (('ko', f'gongjeong-{n:02d}.html'), ('en', f'en/gongjeong-{n:02d}.html')):
            fp = os.path.join(ROOT, p); s = open(fp, encoding='utf-8').read()
            s = re.sub(r'<!--guess-->[\s\S]*?<!--/guess-->', '', s)
            s = re.sub(r'\n?<style id="guess-css">[\s\S]*?</style>', '', s)
            s = re.sub(r'\n?<script id="guess-js">[\s\S]*?</script>', '', s)
            d = data(n, lang)
            bx = box(d, lang) if d else flip_box(n, lang)
            if bx and '<div class="fgrid">' in s:
                s = s.replace('<div class="fgrid">', bx + '<div class="fgrid">', 1)
                s = s.replace('</head>', CSS + '\n</head>', 1).replace('</body>', JS + '\n</body>', 1)
                k += 1
            open(fp, 'w', encoding='utf-8').write(s)
    print('guess boxes', k)

if __name__ == '__main__':
    main()
