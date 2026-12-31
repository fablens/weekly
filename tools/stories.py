#!/usr/bin/env python3
"""이야기 줄기: 여러 호에 걸친 이야기를 순서대로 잇는다 (KO·EN). 다시 돌려도 같은 결과.
- 호별 페이지: '이 호가 들어 있는 이야기' 띠(<!--stories-->), 이번 주 한마디 공유 버튼(<!--share-->), 읽은 호 기록(localStorage gj-read)
- 대문: 이야기 카드 6개와 읽은 호 표시
- stories.html: 이야기별 전체 목록
사용: python3 tools/stories.py
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_pages as C

e = C.e
ROOT = C.ROOT
I = {i['n']: i for i in C.ISS}
LATEST = max(I)

STORIES = [
 dict(id='half', ko='수출의 절반', en="Half of Korea's exports",
      hk='40.3%에서 51.8%까지. 다섯 번 멈춘 끝에 절반을 넘은 숫자를 따라갑니다.',
      he='From 40.3% to 51.8%: the chip export share that stopped four times before passing half.',
      ns=[7, 11, 15, 19, 21, 22, 24, 25, 27]),
 dict(id='yongin', ko='용인 클러스터의 시간표', en="Yongin's timetable",
      hk='착공 목표에서 첫 아파트 청약, 클린룸 개방까지. 산단이 도시가 되는 과정입니다.',
      he='From a groundbreaking target to the first apartments and an earlier cleanroom: a cluster becoming a town.',
      ns=[1, 3, 4, 5, 8, 9, 13, 18, 25]),
 dict(id='adr', ko='SK하이닉스 나스닥 상장', en="SK hynix's Nasdaq listing",
      hk='발행 확정부터 공모가, 첫 거래, 원주 전환까지 네 주의 기록입니다.',
      he='Four weeks from the filing to the offer price, first trade and share conversion.',
      ns=[1, 2, 3, 5]),
 dict(id='profit', ko='100조의 분기', en='The ₩100 trillion quarter',
      hk='89.4조에서 107.4조, 그리고 이익의 99%가 반도체에서 나온 분기까지.',
      he='From ₩89.4 trillion to ₩107.4 trillion, and the quarter chips made 99% of the profit.',
      ns=[3, 6, 14, 15, 16, 19]),
 dict(id='price', ko='메모리 가격의 기울기', en='The slope of memory prices',
      hk='오르기만 하던 계약가의 기울기가 꺾이고, 처음 내린 품목이 나오기까지.',
      he='How contract prices kept rising but bent, until the first item turned down.',
      ns=[2, 8, 17, 21, 24, 26, 27]),
 dict(id='stage', ko='12월의 무대, D램을 눕히는 길', en="December's stage: laying DRAM down",
      hk='석 달 전 적어 둔 네 질문이 IEDM에서 답을 받기까지.',
      he='Four questions written down in September, answered at IEDM in December.',
      ns=[8, 12, 13, 20, 23, 25, 26, 27]),
]
for s in STORIES:
    s['ns'] = [n for n in s['ns'] if n in I]

T = dict(
 ko=dict(top='이 호는 「{s}」 이야기의 {k}번째 편입니다.', topgo='처음부터 보기', topall='줄기 전체', h='이 호가 들어 있는 이야기', pos='{k}번째 / 전체 {m}편', read='{r}/{m}편 읽음', next='아직 안 읽은 다음 편', last='이 이야기의 최신 편입니다.', missed='놓친 편', parts='실린 호', all='이야기 전체 보기',
         idx='이야기로 읽기', idxlead='한 호로 끝나지 않는 이야기를 처음부터 따라 읽을 수 있습니다. 읽은 호는 이 기기에만 기록됩니다.',
         start='처음부터 읽기', cont='이어 읽기', done='다 읽었어요', n='{n}호', rd='읽음', total='전체 {t}편 중 {r}편 읽음',
         share='이번 주 한마디 공유하기', copied='링크를 복사했어요', page='이야기로 읽기',
         plead='한 호로 끝나지 않는 이야기를 줄기별로 모았습니다. 순서대로 읽으면 숫자가 어떻게 움직였는지 보입니다. 읽은 호 표시는 이 기기의 브라우저에만 남습니다.'),
 en=dict(top='This issue is part {k} of the story "{s}".', topgo='Start from part 1', topall='All parts', h='Stories this issue belongs to', pos='Part {k} of {m}', read='{r} of {m} read', next='Next unread in this story', last='This is the latest part of the story.', missed='Missed parts start at', parts='Issues in this story', all='See the whole story',
         idx='Read by story', idxlead='Some stories run across many issues. Follow one from the start. Read marks are stored on this device only.',
         start='Start from the beginning', cont='Continue', done='All read', n='Issue {n}', rd='Read', total='{r} of {t} issues read',
         share="Share this week's line", copied='Link copied', page='Read by story',
         plead='Stories that run across several issues, collected in order. Read them in sequence to see how the numbers moved. Read marks stay in this browser only.'),
)

CSS = """<style id="stories-css">
.stories .st{border-top:1px solid var(--line);padding:16px 0}.stories .st:first-of-type{border-top:0}
.stories .st h4{margin:0;font-size:18px;color:var(--ink)}.stories .st h4 a{color:inherit;text-decoration:none;border-bottom:2px solid #ffc400}
.stories .st .meta{font-size:13px;color:var(--mut);margin:2px 0 10px}
.st-dots{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:0;padding:0}
.st-dots a{display:inline-block;min-width:44px;padding:5px 8px;font-size:13px;font-weight:600;text-align:center;border:1px solid var(--line);color:var(--body);text-decoration:none;background:var(--bg)}
.st-dots a.rd{background:light-dark(#f1efe8,#26241e);color:var(--mut)}
.st-dots a.rd::after{content:' ✓'}
.st-dots a.cur{background:#ffc400;color:#111;border-color:#111}
.stories .lbl{font-size:12px;color:var(--mut);margin:0 0 4px}.st-next{margin:10px 0 0;font-size:15px}.st-next[hidden]{display:none}.st-next a{font-weight:700;color:var(--ink)}
.st-top{margin:0 0 18px;padding:10px 14px;border-left:4px solid #ffc400;background:var(--panel);font-size:15px}.st-top a{font-weight:700;color:var(--ink)}
.sharebtn{margin-top:14px;font:inherit;font-size:14px;font-weight:700;padding:8px 14px;border:1px solid currentColor;background:transparent;color:inherit;cursor:pointer}
.sharebtn .ok{font-weight:400;margin-left:6px}
@media print{.stories,.st-top{margin:0 0 18px;padding:10px 14px;border-left:4px solid #ffc400;background:var(--panel);font-size:15px}.st-top a{font-weight:700;color:var(--ink)}
.sharebtn{display:none}}
</style>"""

JS = """<script id="stories-js">(function(){var K='gj-read',r=[];try{r=JSON.parse(localStorage.getItem(K)||'[]')}catch(e){}
var N=+(document.documentElement.dataset.issue||0);
function save(){try{localStorage.setItem(K,JSON.stringify(r))}catch(e){}}
function has(n){return r.indexOf(n)>=0}
function paint(){document.querySelectorAll('[data-rd]').forEach(function(a){if(has(+a.dataset.rd))a.classList.add('rd')});
document.querySelectorAll('.st[data-ns]').forEach(function(st){var ns=JSON.parse(st.dataset.ns),rd=function(q){return has(q)||q===N},c=ns.filter(rd).length,m=st.querySelector('.cnt');
if(m){m.textContent=c?m.dataset.f.replace('{r}',c).replace('{m}',ns.length):'';var sp=m.previousSibling;if(sp&&sp.nodeType===3&&!c)sp.textContent=sp.textContent.replace(/ · $/,'')}
var nx=st.querySelector('.st-next');if(nx){var i=ns.indexOf(N),f=null,b=null;for(var k=i+1;k<ns.length;k++){if(!rd(ns[k])){f=ns[k];break}}for(var k2=0;k2<i;k2++){if(!rd(ns[k2])){b=ns[k2];break}}
var L=nx.querySelector('.lab'),a=nx.querySelector('a');if(f){L.textContent=nx.dataset.next+': ';a.href=st.querySelector('[data-rd="'+f+'"]').getAttribute('href');a.textContent=st.querySelector('[data-rd="'+f+'"]').title;nx.hidden=false}
else if(i===ns.length-1){L.textContent=nx.dataset.last+(b?' '+nx.dataset.missed+': ':'');if(b){a.href=st.querySelector('[data-rd="'+b+'"]').getAttribute('href');a.textContent=st.querySelector('[data-rd="'+b+'"]').title}else a.textContent='';nx.hidden=false}
else if(b){L.textContent=nx.dataset.missed+': ';a.href=st.querySelector('[data-rd="'+b+'"]').getAttribute('href');a.textContent=st.querySelector('[data-rd="'+b+'"]').title;nx.hidden=false}else nx.hidden=true}
var go=st.querySelector('.go');if(go){var u=ns.filter(function(q){return !has(q)})[0];if(c&&u){go.href=st.querySelector('[data-rd="'+u+'"]').getAttribute('href');go.textContent=go.dataset.cont}else if(!u){go.textContent=go.dataset.done}}});
var tot=document.querySelector('.st-total');if(tot){var ns=JSON.parse(tot.dataset.all),c=ns.filter(has).length;tot.textContent=c?tot.dataset.f.replace('{r}',c).replace('{t}',ns.length):''}}
function mark(){if(N&&!has(N)){r.push(N);save();paint();if(window.gtag)gtag('event','issue_read',{issue:N})}}
if(N){setTimeout(mark,40000);addEventListener('scroll',function(){var h=document.documentElement;if((h.scrollTop+innerHeight)/h.scrollHeight>.6)mark()},{passive:true})}
document.querySelectorAll('.sharebtn').forEach(function(b){b.addEventListener('click',function(){var u=location.href.split('#')[0].split('?')[0]+'?utm_source=share&utm_medium=web&utm_campaign=issue'+(N<10?'0':'')+N,t=b.dataset.text+' — '+document.title;
if(window.gtag)gtag('event','share',{issue:N});if(navigator.share){navigator.share({title:document.title,text:b.dataset.text,url:u}).catch(function(){})}
else if(navigator.clipboard){navigator.clipboard.writeText(t+' '+u).then(function(){b.querySelector('.ok').textContent=b.dataset.ok})}})});
paint()})();</script>"""

def title(n, lang):
    return I[n][lang]['title'] if isinstance(I[n][lang], dict) else re.search(r"'title': ['\"](.+?)['\"],", str(I[n][lang])).group(1)

def dots(st, lang, cur=None):
    t = T[lang]
    return '<ol class="st-dots">' + ''.join(
        f'<li><a href="gongjeong-{n:02d}.html" data-rd="{n}" title="{e(t["n"].format(n=n) + " · " + title(n, lang))}"' + (' class="cur" aria-current="page"' if n == cur else '') + f'>{n}</a></li>'
        for n in st['ns']) + '</ol>'

def issue_block(n, lang):
    t = T[lang]; mine = [s for s in STORIES if n in s['ns']]
    if not mine: return ''
    out = ''
    for s in mine:
        k = s['ns'].index(n) + 1; m = len(s['ns'])
        out += (f'<div class="st" data-ns="{json.dumps(s["ns"])}"><h4><a href="stories.html#{s["id"]}">{e(s[lang])}</a></h4>'
                f'<div class="meta">{t["pos"].format(k=k, m=m)} · <span class="cnt" data-f="{e(t["read"])}"></span></div>'
                f'<div class="lbl">{t["parts"]}</div>{dots(s, lang, n)}<p class="st-next" hidden data-next="{e(t["next"])}" data-last="{e(t["last"])}" data-missed="{e(t["missed"])}"><span class="lab"></span><a href="#"></a></p></div>')
    return (f'<!--stories--><section class="block stories" id="s-story"><div class="wrap"><div class="sec-title">{t["h"]}</div>{out}'
            f'<p class="refs"><a href="stories.html">{t["all"]} →</a></p></div></section><!--/stories-->\n')

def cards(lang, full=False):
    t = T[lang]; out = ''
    for s in STORIES:
        a, b = s['ns'][0], s['ns'][-1]
        span = f'{t["n"].format(n=a)} ~ {t["n"].format(n=b)} · {len(s["ns"])}' + ('편' if lang == 'ko' else ' issues')
        extra = ''
        if full:
            extra = '<ul class="tl" style="margin-top:12px">' + ''.join(
                f'<li><span class="d">{C.ino(n, lang)} · {C.dlabel(I[n], lang)}</span><br><a href="gongjeong-{n:02d}.html" data-rd="{n}"><b>{e(title(n, lang))}</b></a></li>' for n in s['ns']) + '</ul>'
        out += (f'<div class="st" id="{s["id"]}" data-ns="{json.dumps(s["ns"])}"><h4><a href="stories.html#{s["id"]}">{e(s[lang])}</a></h4>'
                f'<div class="meta">{span} · <span class="cnt" data-f="{e(t["read"])}"></span></div><p style="margin:0 0 10px">{e(s["hk" if lang == "ko" else "he"])}</p>'
                f'<p style="margin:10px 0 0"><a class="go" href="gongjeong-{a:02d}.html" data-cont="{e(t["cont"])}" data-done="{e(t["done"])}">{t["start"]}</a></p>{extra}</div>')
    return out

def patch_issue(n, lang, p):
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<!--stories-->[\s\S]*?<!--/stories-->\n', '', s)
    s = re.sub(r'<!--share-->[\s\S]*?<!--/share-->', '', s)
    s = re.sub(r'<!--sttop-->[\s\S]*?<!--/sttop-->', '', s)
    s = re.sub(r'\n?<style id="stories-css">[\s\S]*?</style>', '', s)
    s = re.sub(r'\n?<script id="stories-js">[\s\S]*?</script>', '', s)
    s = re.sub(r'<html lang="(ko|en)"( data-issue="\d+")?', lambda m: f'<html lang="{m.group(1)}" data-issue="{n}"', s, count=1)
    k = s.find('<!--related-->')
    if k < 0: print('no related anchor', p); return
    s = s[:k] + issue_block(n, lang) + s[k:]
    mine = [x for x in STORIES if n in x['ns']]
    if mine:
        x = max(mine, key=lambda x: len(x['ns'])); kk = x['ns'].index(n) + 1; t = T[lang]
        go = (f' <a href="gongjeong-{x["ns"][0]:02d}.html">{t["topgo"]}</a> ·' if kk > 1 else '')
        top = (f'<!--sttop--><p class="st-top">{e(t["top"].format(s=x[lang], k=kk))}{go} <a href="#s-story">{t["topall"]}</a></p><!--/sttop-->')
        mm = re.search(r'<section class="block three" id="s-1">\s*<div class="wrap">', s)
        if mm: s = s[:mm.end()] + top + s[mm.end():]
    m = re.search(r'(<div class="pull[^"]*">\s*<blockquote>([\s\S]*?)</blockquote>\s*<div class="who">[\s\S]*?</div>)', s)
    if m:
        q = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(2)))).strip().replace('" ', '"').replace(' "', '"')
        q = re.sub(r'\s+([,.])', r'\1', q)
        btn = f'<!--share--><button type="button" class="sharebtn" data-text="{e(q)}" data-ok="{e(T[lang]["copied"])}">{T[lang]["share"]}<span class="ok" aria-live="polite"></span></button><!--/share-->'
        s = s[:m.end()] + btn + s[m.end():]
    s = s.replace('</head>', CSS + '\n</head>', 1).replace('</body>', JS + '\n</body>', 1)
    open(p, 'w', encoding='utf-8').write(s)

def patch_index(lang):
    p = os.path.join(ROOT, 'index.html' if lang == 'ko' else 'en/index.html'); s = open(p, encoding='utf-8').read()
    t = T[lang]
    s = re.sub(r'<!--stories-->[\s\S]*?<!--/stories-->\n', '', s)
    s = re.sub(r'\n?<style id="stories-css">[\s\S]*?</style>', '', s)
    s = re.sub(r'\n?<script id="stories-js">[\s\S]*?</script>', '', s)
    s = re.sub(r'\n?<style id="stories-idx">[\s\S]*?</style>', '', s)
    s = re.sub(r'<!--herocta-->[\s\S]*?<!--/herocta-->', '', s)
    sub = 'https://manufacturinginsight.substack.com/subscribe?utm_source=site&amp;utm_medium=hero'
    cta = (f'<!--herocta--><div class="hcta"><a class="b1" href="gongjeong-{LATEST:02d}.html">' + (f'최신 {LATEST}호 읽기' if lang == 'ko' else f'Read Issue {LATEST}') + '</a>'
           + ('<a href="about.html">처음 오신 분께</a>' if lang == 'ko' else '<a href="about.html">New here?</a>')
           + ('<a href="yearend-2026.html">2026 결산</a>' if lang == 'ko' else '<a href="yearend-2026.html">2026 in review</a>')
           + (f'<a href="{sub}" target="_blank" rel="noopener">무료 구독</a>' if lang == 'ko' else '<a href="feed.xml">RSS</a>') + '</div><!--/herocta-->')
    mh = re.search(r'<div class="meta">[^<]*</div>', s)
    if mh: s = s[:mh.end()] + cta + s[mh.end():]
    lab = '지난 호 보기' if lang == 'ko' else None
    m = re.search(r'<section class="block"[^>]*>\s*<div class="wrap">\s*<div class="sec-title">[^<]*</div>\s*<div class="list">', s)
    if not m: print('no list anchor', p); return
    allns = sorted(I)
    blk = (f'<!--stories--><section class="block stories" id="stories"><div class="wrap"><div class="sec-title">{t["idx"]}</div>'
           f'<p class="lead" style="margin:0 0 6px">{e(t["idxlead"])}</p><p class="refs st-total" data-all="{json.dumps(allns)}" data-f="{e(t["total"])}"></p>'
           f'<div class="sgrid">{cards(lang)}</div></div></section><!--/stories-->\n')
    s = s[:m.start()] + blk + s[m.start():]
    idx_css = ('<style id="stories-idx">.stories .sgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:0 28px}'
               '.hcta{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}.hcta a{font-weight:700;font-size:15px;padding:10px 16px;border:1.5px solid #111;color:#111;text-decoration:none}.hcta a.b1{background:#111;color:#ffc400}'
               '.stories .sgrid .st{border-top:1px solid var(--line)}.stories .go{font-weight:700;color:var(--ink)}'
               f'.issue[data-rd].rd .no::after{{content:" · {t["rd"]}";font-weight:400}}</style>')
    s = s.replace('</head>', CSS + idx_css + '\n</head>', 1).replace('</body>', JS + '\n</body>', 1)
    s = re.sub(r'<a class="issue" href="gongjeong-(\d\d)\.html"(?![^>]*data-rd)', lambda mm: f'<a class="issue" href="gongjeong-{mm.group(1)}.html" data-rd="{int(mm.group(1))}"', s)
    open(p, 'w', encoding='utf-8').write(s)

def page(lang):
    t = T[lang]
    body = f'<p class="refs st-total" data-all="{json.dumps(sorted(I))}" data-f="{e(t["total"])}"></p><div class="stories">{cards(lang, full=True)}</div>'
    C.write(lang, 'stories.html', C.page(lang, 'stories.html', t['page'], t['plead'], body, extra_head=CSS + '<style>.stories .go{font-weight:700}</style>').replace('</body>', JS + '\n</body>', 1))

if __name__ == '__main__':
    for n in I:
        for lang, p in (('ko', f'gongjeong-{n:02d}.html'), ('en', f'en/gongjeong-{n:02d}.html')):
            patch_issue(n, lang, os.path.join(ROOT, p))
    for lang in ('ko', 'en'):
        patch_index(lang); page(lang)
    print('stories ok', {s['id']: len(s['ns']) for s in STORIES})
