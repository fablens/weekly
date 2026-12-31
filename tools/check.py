#!/usr/bin/env python3
"""발행 전 점검. 사용: python3 tools/check.py [--no-shots]
기준 10가지(STATUS.md):
 1 파서·태그 짝·svg 열림/닫힘   2 GA4 모든 페이지   3 전·현 직장명 없음
 4 metrics.json 미포함·미링크  5 EN 페이지 한글 없음(콜로폰·언어버튼 제외)
 6 상대 링크·이미지 존재       7 출처 링크 수 감소 없음(pre-renewal 대비)
 8 KO 본문 문장 보존(표시 블록 밖)  9 데스크톱·모바일 로드(JS 오류 0)
10 그림의 숫자가 본문에 있음
종료 코드 1 = 실패 있음. 결과는 표준출력과 check-report.txt.
"""
import glob, html, json, os, re, subprocess, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PAGES = sorted(glob.glob('*.html') + glob.glob('en/*.html'))
FAIL = []
def bad(crit, page, msg): FAIL.append((crit, page, msg))

VOID = {'area','base','br','col','embed','hr','img','input','link','meta','source','track','wbr','path','circle','rect','line','polyline','polygon','ellipse','stop','use'}
class P(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.st=[]; s.err=[]
    def handle_starttag(s,t,a):
        if t not in VOID: s.st.append(t)
    def handle_startendtag(s,t,a): pass
    def handle_endtag(s,t):
        if t in VOID: return
        if t in s.st:
            while s.st and s.st[-1]!=t:
                x=s.st.pop()
                if x not in ('p','li','td','tr','th','option','dt','dd'): s.err.append(f'unclosed <{x}> before </{t}>')
            s.st.pop()
        else: s.err.append(f'stray </{t}>')

def text_of(s):
    s = re.sub(r'<(script|style|svg)[\s\S]*?</\1>', ' ', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s))

def git_show(path, ref='pre-renewal'):
    r = subprocess.run(['git','show',f'{ref}:{path}'], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

FORBID = [b.decode() for b in [b'GBSA', bytes('경기도경제과학진흥원','utf-8'), b'C4IR', bytes('글로벌산업정보팀','utf-8'), bytes('서이안','utf-8')]]

for p in PAGES:
    s = open(p, encoding='utf-8').read()
    # 1
    pr = P(); pr.feed(s); pr.close()
    if pr.err: bad(1, p, '; '.join(pr.err[:3]))
    if s.count('<svg') != s.count('</svg>'): bad(1, p, f'svg {s.count("<svg")}/{s.count("</svg>")}')
    # 2
    if 'G-CJ2MYKK22Q' not in s[:3000]: bad(2, p, 'GA4 not in head')
    # 3
    for w in FORBID:
        if w in s: bad(3, p, f'forbidden name {w}')
    # 4
    if 'metrics.json' in s: bad(4, p, 'metrics.json referenced')
    # 5
    if p.startswith('en/'):
        body = re.sub(r'<footer[\s\S]*?</footer>', ' ', s)
        body = re.sub(r'<(a|button)[^>]*class="[^"]*langsw[^"]*"[\s\S]*?</\1>', ' ', body)
        if p == 'en/glossary.html': body = re.sub(r'<small>[^<]*</small>', ' ', body)  # 용어집의 한국어 원어
        hs = re.findall(r'[\uac00-\ud7a3]+', text_of(body))
        allowed = {'한국어','공정한','시선','공정'}
        hs = [h for h in hs if h not in allowed]
        if hs: bad(5, p, f'hangul {len(hs)}: {" ".join(hs[:6])}')
    # 6
    base = os.path.dirname(p)
    for ref in re.findall(r'(?:href|src)="([^"#?]+)', s) + re.findall(r'url\(([^)]+)\)', s):
        ref = ref.strip('\'"')
        if re.match(r'(https?:|mailto:|data:|javascript:|//|tel:|#)', ref) or '+' in ref or ref.startswith('{') or not ref: continue
        if not os.path.exists(os.path.normpath(os.path.join(base, ref))): bad(6, p, f'missing {ref}')
    # 7, 8 (issue pages and index vs pre-renewal)
    old = git_show(p)
    if old:
        n_old = len(re.findall(r'<a [^>]*href="https?://', re.search(r'<footer[\s\S]*', old).group(0) if '<footer' in old else old))
        n_new = len(re.findall(r'<a [^>]*href="https?://', re.search(r'<footer[\s\S]*', s).group(0) if '<footer' in s else s))
        if n_new < n_old: bad(7, p, f'source links {n_old}->{n_new}')
        if not p.startswith('en/') and p != 'index.html':
            new_t = text_of(s)
            for blk in re.findall(r'<(p|li|h2|h3)(?:\s[^>]*)?>([\s\S]*?)</\1>', old):
                t = text_of(blk[1]).strip()
                if len(t) < 12: continue
                if re.search(r'발행인|구독 *[:·]|뉴스레터 주소', t): continue  # footer fix (exempt)
                if p == 'gongjeong-20.html' and '521억' in t: continue      # 20호 TSMC fix (exempt)
                if p == 'gongjeong-05.html' and '열 배' in t: continue      # 05호 연결 밀도 fix (user-approved 12/24)
                if p == 'gongjeong-06.html' and '약 190조' in t: continue   # 06호 합산 기준 fix (user-approved 12/24)
                if any(k in t for k in ('현상액(developer) 제조기업', '물량 전량 매진', '세계 최초로 구현해', '의 리텐션이 확인됐다')): continue  # 표기 보강 8건 (user-approved 12/24 22:17)
                if t not in new_t: bad(8, p, 'changed: ' + t[:60])

# 4b repo
if os.path.exists('data/metrics.json') or subprocess.run(['git','ls-files','*metrics.json'],capture_output=True,text=True).stdout.strip():
    bad(4, 'repo', 'metrics.json in repo')

# 10 figure numbers in body
sys.path.insert(0, 'tools')
try:
    from figs import SPEC
    for n, figs in SPEC.items():
        p = f'gongjeong-{n:02d}.html'
        s = open(p, encoding='utf-8').read()
        body = re.sub(r'<!--figs-->[\s\S]*?<!--/figs-->', ' ', s)
        body = re.sub(r'<!--corners-->[\s\S]*', ' ', body)
        bt = text_of(body).replace(',', '')
        for f in figs:
            vals = []
            for row in f.get('rows', []):
                if isinstance(row, dict):
                    vals += [row[k] for k in ('v', 'lo', 'hi') if isinstance(row.get(k), (int, float)) and row.get(k) != 0]
            for v in vals:
                a = abs(v); ip = int(a); fr = f'{a:.1f}'.split('.')[1]
                cands = {f'{v:g}', f'{a:g}', f'{a:.1f}', f'{ip}조{fr}', f'{ip}억{fr}'}
                if a >= 10000: cands.add(f'{ip // 10000}조{ip % 10000}')
                ref = re.search(r'\((\d+)호\)', next((r['ko'] for r in f['rows'] if r.get('v') == v or r.get('lo') == v or r.get('hi') == v), ''))
                if ref:
                    rt = text_of(open(f'gongjeong-{int(ref.group(1)):02d}.html', encoding='utf-8').read()).replace(',', '')
                    if any(c in rt for c in cands): continue
                if not any(c in bt for c in cands): bad(10, p, f'{f.get("ko", "fig")}: {v:g} not in body')
except Exception as e:
    bad(10, 'figs', f'could not check: {e}')

# 9 screenshots
if '--no-shots' not in sys.argv:
    js = r'''
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');(async()=>{
const root=process.cwd(),mime={'.html':'text/html','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png','.json':'application/json'};
const server=http.createServer((req,res)=>{let f;try{f=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://local').pathname))}catch{res.writeHead(400);return res.end()}
if(!f.startsWith(root+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404);return res.end()}
res.setHeader('Content-Type',mime[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(res)});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
const installed=process.env.CHROMIUM_PATH||(fs.existsSync('/usr/bin/chromium')?'/usr/bin/chromium':undefined);
const b=await chromium.launch({executablePath:installed,headless:true,args:['--no-sandbox']});const pages=JSON.parse(process.argv[1]);const out=[];
for(const vp of [{width:1280,height:900},{width:390,height:844}]){const c=await b.newContext({viewport:vp});
await c.route(/googletagmanager|fonts\.g|google-analytics/,r=>r.abort());
for(const p of pages){const pg=await c.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
try{await pg.goto(origin+'/'+p,{waitUntil:'load',timeout:20000});
const w=await pg.evaluate(()=>document.documentElement.scrollWidth);if(w>vp.width+2)errs.push('h-overflow '+w);}catch(e){errs.push(String(e))}
if(errs.length)out.push([p,vp.width,errs.slice(0,2)]);await pg.close();}await c.close();}
console.log(JSON.stringify(out));await b.close();await new Promise(r=>server.close(r));})().catch(e=>{console.error(e);process.exit(1)});'''
    node_path = os.environ.get('NODE_PATH') or subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()
    r = subprocess.run(['node', '-e', js, json.dumps(PAGES)], capture_output=True, text=True, timeout=900, env={**os.environ, 'NODE_PATH': node_path})
    try:
        for p, w, e in json.loads(r.stdout.strip().splitlines()[-1]): bad(9, p, f'{w}px: {e}')
    except Exception: bad(9, 'playwright', (r.stderr or r.stdout)[-300:])

rep = [f'pages {len(PAGES)}, failures {len(FAIL)}']
by = {}
for c, p, m in FAIL: by.setdefault(c, []).append(f'  [{c}] {p}: {m}')
for c in sorted(by): rep += by[c]
open('check-report.txt', 'w').write('\n'.join(rep) + '\n')
print('\n'.join(rep[:200]))
sys.exit(1 if FAIL else 0)
