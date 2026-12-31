#!/usr/bin/env python3
"""대문 개편: 이번 주 한마디, 검색, 물어보기 상자(근거 없으면 답 보류), 주제·기간 필터, 북마크.
한국어 대문(index.html)을 고치고, 같은 틀로 영어 대문(en/index.html)을 만든다. 다시 돌려도 같은 결과.
사용: python3 tools/site_data.py && python3 tools/index_build.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = lambda s: html.escape(str(s), quote=True)
PAGES = [  # 검색에 함께 뜨는 사이트 도구 페이지 (slug, KO 제목, EN 제목, 찾는 말)
 ('process-map.html', '공정 지도', 'Process map', '공정 지도 노광 식각 증착 cmp 세정 이온주입 계측 수율 패키징 hbm 하이브리드 본딩 장비 소재 결함 process map litho etch deposition metrology packaging equipment materials defect'),
 ('distance.html', '양산까지의 거리', 'Distance to volume', '양산 판정 하이브리드 본딩 3d d램 high-na 루테늄 cfet igzo 강유전체 4f2 4f² distance volume verdict'),
 ('signals.html', '쉬는 동안 나온 공정 신호', 'Signals from the gap weeks', '공정 신호 학회 논문 fms hot chips spie imec semicon signals paper conference'),
 ('calendar.html', '반도체 일정', 'Chip calendar', '일정 캘린더 달력 학회 실적 fomc isscc semicon spie ectc vlsi iedm 수출 calendar schedule earnings'),
 ('yield-calc.html', '다이 수율 계산기', 'Die yield calculator', '수율 계산기 다이 결함 밀도 웨이퍼 레티클 hbm 적층 yield calculator die defect density wafer reticle stack'),
 ('dashboard.html', '지표 대시보드', 'Metrics dashboard', '지표 대시보드 수출 비중 tsmc 현물가 고정거래가 계약가 dashboard metrics exports spot contract price'),
 ('scorecard.html', '예측 성적표', 'Prediction scorecard', '예측 성적표 적중 전망 컨센서스 scorecard forecast hit consensus'),
 ('yearend-2026.html', '2026 결산 특별호', '2026 in review', '결산 특별호 2026 연말 올해 year review annual'),
]
D = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))
MONTHS_EN = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

L = {
 'ko': dict(quote='이번 주 한마디', search='검색', search_ph='예: HBM, 용인, 고정거래가, 마이크론', ask='물어보기 상자',
            ask_ph='예: 현물가란?', ask_btn='묻기',
            ask_note='지난 호에 실린 예상 질문과 용어 풀이에서 답을 찾아 보여 줍니다. 근거가 없으면 답하지 않습니다.',
            hold='이 브리핑에서 근거를 찾지 못해 답을 보류합니다. 아래 검색 결과에서 직접 확인해 주세요.',
            basis='근거', topic='주제', period='기간', all='전체', bm_only='북마크만', bm='북마크', reset='필터 초기화',
            more='모아보기', count='{n}개 호', none='조건에 맞는 호가 없습니다.',
            links=[('about.html', '처음 오신 분께'), ('yearend-2026.html', '2026 결산 특별호'), ('stories.html', '이야기로 읽기'), ('process-map.html', '공정 지도'), ('distance.html', '양산까지의 거리'), ('signals.html', '쉬는 동안 나온 공정 신호'), ('calendar.html', '반도체 일정'), ('yield-calc.html', '다이 수율 계산기'), ('glossary.html', '용어 사전'), ('topics.html', '주제별 모아보기'), ('companies.html', '기업별 타임라인'),
                   ('map.html', 'K-클러스터 지도'), ('graph.html', '주제 관계도'), ('sources.html', '원문 자료실'),
                   ('dashboard.html', '지표 대시보드'), ('scorecard.html', '예측 성적표')]),
 'en': dict(quote='Line of the week', search='Search', search_ph='e.g. HBM, Yongin, contract price, Micron', ask='Ask box',
            ask_ph='e.g. What is a spot price?', ask_btn='Ask',
            ask_note='It looks up answers in past issues\' likely questions and glossary. With no support, it gives no answer.',
            hold='No support found in this brief, so we withhold an answer. Please check the search results below.',
            basis='Source', topic='Topic', period='Period', all='All', bm_only='Bookmarks only', bm='Bookmark', reset='Reset filters',
            more='Collections', count='{n} issues', none='No issues match.',
            links=[('about.html', 'New here?'), ('yearend-2026.html', '2026 in review'), ('stories.html', 'Read by story'), ('process-map.html', 'Process map'), ('distance.html', 'Distance to volume'), ('signals.html', 'Signals from the gap weeks'), ('calendar.html', 'Chip calendar'), ('yield-calc.html', 'Die yield calculator'), ('glossary.html', 'Glossary'), ('topics.html', 'By topic'), ('companies.html', 'Company timelines'),
                   ('map.html', 'K-cluster map'), ('graph.html', 'Topic graph'), ('sources.html', 'Source library'),
                   ('dashboard.html', 'Metrics dashboard'), ('scorecard.html', 'Prediction scorecard')]),
}

CSS = """<style id="tools-css">
.tools{padding:clamp(32px,5vw,56px) 0 0}
.tools .qline{border-left:6px solid var(--y);padding:6px 0 6px 18px;margin:0 0 28px}
.tools .qline small{display:block;font-size:13px;font-weight:700;color:var(--mut);margin-bottom:4px}
.tools .qline q{font-size:clamp(20px,2.6vw,26px);font-weight:700;color:var(--ink);quotes:none}
.tools .qline a{font-size:13px;color:var(--mut);margin-left:8px}
.tools .tgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.tools .tbox{border:1px solid var(--line);padding:18px 20px}
.tools label{display:block;font-weight:700;color:var(--ink);font-size:15px;margin-bottom:8px}
.tools input[type=search],.tools input[type=text]{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:11px 12px;border:2px solid var(--ink);background:var(--bg);color:var(--ink)}
.tools .askrow{display:flex;gap:8px}.tools .askrow button{font:inherit;font-weight:700;background:var(--y);color:#111;border:0;padding:0 18px;cursor:pointer}
.tools .note{font-size:12.5px;color:var(--mut);margin:8px 0 0}
.tools .out{margin-top:12px;font-size:14.5px;color:var(--body);line-height:1.65}
.tools .out .hit{display:block;padding:8px 0;border-top:1px solid var(--line);text-decoration:none;color:var(--body)}
.tools .out .hit b{color:var(--ink)}.tools .out mark{background:var(--y);color:#111}
.tools .out .ans{background:var(--soft,#fff6d6);padding:12px 14px;margin-bottom:8px;color:var(--ink)}
.tools .out .hold{border:2px dashed var(--mut);padding:10px 12px;color:var(--ink)}
.tools .chips{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 12px}
.tools .chips button{font:inherit;font-size:13.5px;padding:5px 12px;border:1px solid var(--ink);background:transparent;color:var(--ink);border-radius:99px;cursor:pointer}
.tools .chips button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.tools .flabel{font-size:13px;font-weight:700;color:var(--mut);margin-top:14px}
.tools .coll{display:flex;flex-wrap:wrap;gap:8px 18px;margin:22px 0 0;font-size:14.5px}
.tools .coll a{color:var(--ink);font-weight:700;text-decoration:none;border-bottom:3px solid var(--y)}
.tools .cnt{font-size:13px;color:var(--mut);margin:10px 0 0}
.issue{position:relative}.issue .bmk{position:absolute;right:0;top:20px;font-size:20px;line-height:1;color:var(--mut);cursor:pointer;padding:4px}
.issue .bmk[aria-pressed=true]{color:#e0a800}
.issue[hidden],.morebtn[hidden]{display:none}
.morebtn{display:block;margin:24px auto 0;padding:12px 22px;border:1.5px solid var(--ink);background:var(--bg);color:var(--ink);font:700 15px/1 inherit;cursor:pointer}
.morebtn:hover{background:#ffc400;color:#111}
@media(max-width:820px){.tools .tgrid{grid-template-columns:minmax(0,1fr)}}
</style>"""

JS = r"""<script id="tools-js">
(function(){
var D=JSON.parse(document.getElementById('site-data').textContent),LANG=document.documentElement.lang==='en'?'en':'ko',T=JSON.parse(document.getElementById('tools-l').textContent);
var K='fablens-bm';function bms(){try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(e){return[]}}
function setb(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}}
var cards=[].slice.call(document.querySelectorAll('.issue[data-n]'));
cards.forEach(function(c){var s=c.querySelector('.bmk');var n=+c.dataset.n;s.setAttribute('aria-pressed',bms().indexOf(n)>=0);
 function tog(ev){ev.preventDefault();ev.stopPropagation();var a=bms(),i=a.indexOf(n);if(i>=0)a.splice(i,1);else a.push(n);setb(a);s.setAttribute('aria-pressed',i<0);apply();}
 s.addEventListener('click',tog);s.addEventListener('keydown',function(ev){if(ev.key==='Enter'||ev.key===' ')tog(ev)});});
var st={topic:'',month:'',bm:false};
function chip(group,val,label){var b=document.createElement('button');b.type='button';b.textContent=label;b.setAttribute('aria-pressed',st[group]===val);b.dataset.g=group;b.dataset.v=val;
 b.onclick=function(){if(group==='bm'){st.bm=!st.bm;b.setAttribute('aria-pressed',st.bm)}else{st[group]=val;[].forEach.call(b.parentNode.children,function(x){x.setAttribute('aria-pressed',x===b)})}apply()};return b}
var tc=document.getElementById('f-topic'),mc=document.getElementById('f-month');
tc.appendChild(chip('topic','',T.all));D.topics.forEach(function(t){tc.appendChild(chip('topic',t.key,t[LANG]))});
mc.appendChild(chip('month','',T.all));var ms={};D.issues.forEach(function(i){ms[i.date.slice(0,7)]=1});
Object.keys(ms).sort().forEach(function(m){var mm=+m.slice(5);mc.appendChild(chip('month',m,LANG==='ko'?mm+'월':T.months[mm]))});
var bb=chip('bm',true,'★ '+T.bm_only);bb.setAttribute('aria-pressed','false');mc.appendChild(bb);
var cnt=document.getElementById('f-count');
var more=false,LIM=9,mb=document.createElement('button');mb.type='button';mb.className='morebtn';mb.onclick=function(){more=true;apply()};
cards.length&&cards[cards.length-1].parentNode.after(mb);
function apply(){var a=bms(),k=0,f=st.topic||st.month||st.bm;cards.forEach(function(c){var ok=(!st.topic||c.dataset.topics.split(' ').indexOf(st.topic)>=0)&&(!st.month||c.dataset.month===st.month)&&(!st.bm||a.indexOf(+c.dataset.n)>=0);if(ok)k++;c.hidden=!ok||(!f&&!more&&k>LIM)});
 cnt.textContent=k?T.count.replace('{n}',k):T.none;var rest=cards.length-LIM;mb.hidden=f||more||rest<=0;mb.textContent=(LANG==='ko'?'지난 호 '+rest+'편 더 보기':'Show '+rest+' more issues')}
apply();
function norm(s){return (s||'').toLowerCase().replace(/[^0-9a-z가-힣²]+/g,' ').trim()}
var STOP=/(은|는|이|가|을|를|의|에|에서|으로|로|와|과|도|만|까지|이란|란|이야|야|인가|일까|나요|니|냐|뭐|무엇|왜|어떻게|얼마|언제|the|a|an|of|is|are|what|why|how|does|do|mean|in|to|and)$/;
function toks(s){return norm(s).split(/\s+/).map(function(w){var p=w;for(var i=0;i<2;i++)p=p.replace(STOP,'');return p||w}).filter(function(w){return w.length>1||/[a-z0-9]/.test(w)})}
function bigr(s){s=norm(s).replace(/\s+/g,'');var o={};for(var i=0;i<s.length-1;i++)o[s.substr(i,2)]=1;return o}
function sim(q,t){var a=bigr(q),b=bigr(t),n=0,m=0;for(var k in a){m++;if(b[k])n++}return m?n/m:0}
function issueText(i){var x=i[LANG]||{};return [x.title,(x.heads||[]).join(' '),(x.three||[]).join(' '),i['summary_'+LANG],x.quote,x.fab].join(' ')}
function esc(s){return String(s).replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}
function hl(s,ts){s=esc(s);ts.forEach(function(t){if(t.length<2)return;s=s.split(t).join('<mark>'+t+'</mark>')});return s}
function link(n){return (LANG==='en'?'':'')+'gongjeong-'+(n<10?'0':'')+n+'.html'}
function search(q){var ts=toks(q);if(!ts.length)return[];var r=[];D.issues.forEach(function(i){var t=norm(issueText(i)),sc=0;ts.forEach(function(w){if(t.indexOf(w)>=0)sc+=1});
 D.glossary.forEach(function(g){if(g.issues.indexOf(i.n)>=0&&ts.some(function(w){return norm(g.ko+' '+g.en).indexOf(w)>=0}))sc+=.5});if(sc>0)r.push([sc,i])});
 r.sort(function(a,b){return b[0]-a[0]||b[1].n-a[1].n});return r.slice(0,8).map(function(x){return x[1]})}
var PG=JSON.parse((document.getElementById('pages-l')||{}).textContent||'[]');
function pageHits(ts){return PG.filter(function(p){var t=norm(p[1]+' '+p[2]);return ts.some(function(w){return w.length>1&&t.indexOf(w)>=0})}).slice(0,3)}
function renderHits(el,q){var ts=toks(q),h=search(q),ph=pageHits(ts);if(!h.length&&!ph.length){el.innerHTML='';return 0}
 el.innerHTML=ph.map(function(p){return '<a class="hit" href="'+p[0]+'"><b>'+esc(p[1])+'</b><br>'+(LANG==='ko'?'사이트 도구 페이지':'Site tool page')+'</a>'}).join('')+h.map(function(i){var x=i[LANG]||{};var hd=(x.heads||[]).filter(function(s){return ts.some(function(w){return norm(s).indexOf(w)>=0})})[0]||i['summary_'+LANG]||'';
 return '<a class="hit" href="'+link(i.n)+'"><b>'+(LANG==='ko'?i.n+'호 · ':'Issue '+i.n+' · ')+esc(x.title||'')+'</b><br>'+hl(hd.slice(0,140),ts)+'</a>'}).join('');return h.length+ph.length}
var sIn=document.getElementById('q-search'),sOut=document.getElementById('q-search-out');
sIn.addEventListener('input',function(){renderHits(sOut,sIn.value)});
var aIn=document.getElementById('q-ask'),aOut=document.getElementById('q-ask-out');
function ask(){var q=aIn.value.trim();if(!q){aOut.innerHTML='';return}var best=null,bs=0;
 D.issues.forEach(function(i){i.faq.forEach(function(f){var s=sim(q,f['q_'+LANG])*.7+sim(q,f['q_'+LANG]+' '+f['a_'+LANG])*.3;if(s>bs){bs=s;best={t:'faq',i:i,f:f}}})});
 D.glossary.forEach(function(g){var name=LANG==='ko'?g.ko:g.en;var hit=toks(q).some(function(w){return norm(name).indexOf(w)>=0||g.alias.some(function(a){return norm(a)===w})});var s=hit?.62:0;if(s>bs){bs=s;best={t:'gl',g:g}}});
 var h='';if(best&&bs>=.42){if(best.t==='faq'){h='<div class="ans"><b>'+esc(best.f['q_'+LANG])+'</b><br>'+esc(best.f['a_'+LANG])+'<br><small>'+T.basis+': <a href="'+link(best.i.n)+'#s-help">'+(LANG==='ko'?best.i.n+'호 예상 질문':'Issue '+best.i.n+' likely questions')+'</a></small></div>'}
 else{var g=best.g;h='<div class="ans"><b>'+esc(LANG==='ko'?g.ko:g.en)+'</b><br>'+esc(LANG==='ko'?g.d_ko:g.d_en)+'<br><small>'+T.basis+': <a href="glossary.html#'+encodeURIComponent(g.en)+'">'+(LANG==='ko'?'용어 사전':'Glossary')+'</a>'+(g.issues.length?' · '+g.issues.slice(-3).map(function(n){return '<a href="'+link(n)+'">'+(LANG==='ko'?n+'호':'Issue '+n)+'</a>'}).join(' '):'')+'</small></div>'}}
 else h='<div class="hold">'+T.hold+'</div>';
 var tmp=document.createElement('div');renderHits(tmp,q);aOut.innerHTML=h+tmp.innerHTML;
 if(window.gtag)gtag('event','ask_box',{answered:!!(best&&bs>=.42)})}
document.getElementById('q-ask-btn').onclick=ask;aIn.addEventListener('keydown',function(ev){if(ev.key==='Enter')ask()});
})();
</script>"""

def compact(lang):
    iss = []
    for i in D['issues']:
        iss.append(dict(n=i['n'], date=i['date'], summary_ko=i['summary_ko'] if lang == 'ko' else '', summary_en=i['summary_en'] if lang == 'en' else '',
                        topics=i['topics'], faq=[{k: v for k, v in f.items() if k.endswith(lang)} for f in i['faq']],
                        **{lang: {k: i[lang].get(k) for k in ('title', 'heads', 'three', 'quote', 'fab')}}))
    gl = [dict(ko=g['ko'], en=g['en'], alias=g['alias'], d_ko=g['d_ko'] if lang == 'ko' else '', d_en=g['d_en'] if lang == 'en' else '', issues=g['issues']) for g in D['glossary']]
    return json.dumps(dict(topics=D['topics'], issues=iss, glossary=gl), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def tools_section(lang):
    t = L[lang]; last = D['issues'][-1]
    q = last[lang].get('quote', '')
    lab = f'{last["n"]}호' if lang == 'ko' else f'Issue {last["n"]}'
    coll = ''.join(f'<a href="{h}">{e(x)}</a>' for h, x in t['links'])
    tl = dict(t); tl.pop('links'); tl['months'] = MONTHS_EN
    return (f'<!--tools--><section class="tools" id="tools"><div class="wrap">'
            f'<div class="qline"><small>{t["quote"]} · {lab}</small><q>{e(q)}</q><a href="gongjeong-{last["n"]:02d}.html">→</a></div>'
            f'<div class="tgrid"><div class="tbox"><label for="q-search">{t["search"]}</label><input type="search" id="q-search" placeholder="{e(t["search_ph"])}" autocomplete="off"><div class="out" id="q-search-out" aria-live="polite"></div></div>'
            f'<div class="tbox"><label for="q-ask">{t["ask"]}</label><div class="askrow"><input type="text" id="q-ask" placeholder="{e(t["ask_ph"])}" autocomplete="off"><button type="button" id="q-ask-btn">{t["ask_btn"]}</button></div>'
            f'<p class="note">{e(t["ask_note"])}</p><div class="out" id="q-ask-out" aria-live="polite"></div></div></div>'
            f'<div class="flabel">{t["topic"]}</div><div class="chips" id="f-topic" role="group" aria-label="{t["topic"]}"></div>'
            f'<div class="flabel">{t["period"]}</div><div class="chips" id="f-month" role="group" aria-label="{t["period"]}"></div>'
            f'<div class="cnt" id="f-count"></div>'
            f'<div class="coll"><span style="color:var(--mut);font-weight:700">{t["more"]}</span>{coll}</div>'
            f'</div></section>'
            f'<script type="application/json" id="site-data">{compact(lang)}</script>'
            f'<script type="application/json" id="tools-l">{json.dumps(tl, ensure_ascii=False)}</script>'
            f'<script type="application/json" id="pages-l">{json.dumps([[a, (b if lang == "ko" else c), d] for a, b, c, d in PAGES], ensure_ascii=False)}</script><!--/tools-->')

def card_attrs(s, lang):
    by = {i['n']: i for i in D['issues']}
    def rep(m):
        n = int(m.group(1)); i = by[n]
        star = f'<span class="bmk" role="button" tabindex="0" aria-label="{L[lang]["bm"]}" aria-pressed="false">★</span>'
        return (f'<a class="issue" href="gongjeong-{n:02d}.html" data-n="{n}" data-topics="{" ".join(i["topics"])}" data-month="{i["date"][:7]}">{star}')
    s = re.sub(r'<span class="bmk"[^>]*>★</span>', '', s)
    return re.sub(r'<a class="issue" href="gongjeong-(\d\d)\.html"[^>]*>', rep, s)

def clean_old(s):
    s = re.sub(r'\n?<!--tools-->[\s\S]*?<!--/tools-->', '', s)
    s = re.sub(r'<style id="tools-css">[\s\S]*?</style>\n?', '', s)
    s = re.sub(r'<script id="tools-js">[\s\S]*?</script>\n?', '', s)
    return s

def inject(s, lang):
    s = clean_old(s)
    s = re.sub(r'\n{3,}(<header class="hero">)', r'\n\n\1', s)
    s = s.replace('</head>', CSS + '\n</head>', 1)
    i = s.find('</header>') + len('</header>')
    s = s[:i] + '\n' + tools_section(lang) + s[i:]
    s = card_attrs(s, lang)
    s = s.replace('</body>', JS + '\n</body>', 1)
    return s

def en_index(ko):
    s = clean_old(ko)
    s = s.replace('<html lang="ko">', '<html lang="en">')
    rep = [
     ('<title>공정한 시선 — 工程의 눈으로 읽는 반도체 위클리</title>', '<title>Lee Changwon — Korea\'s chip week through a process lens</title>'),
     ('<div class="brand">공정한 시선<span class="hanja">.</span></div>', '<div class="brand">Lee Changwon<span class="hanja">.</span></div>'),
     ('<h1 class="brand">공정한 시선<span class="hanja">.</span></h1>', '<h1 class="brand">Lee Changwon<span class="hanja">.</span></h1>'),
     ('<b style="color:#fff">工程</b>의 눈으로 뉴스의 \'왜\'를 해설하고, 기업과 정책 양쪽에 <b style="color:#fff">公正</b>하게 번역합니다.<br>전직 팹 엔지니어가 쓰는 반도체 위클리 — 뉴스보다 깊게, 논문보다 빠르게.',
      'We explain the "why" behind chip news through the eyes of process (<b style="color:#fff">工程</b>) and translate it fairly (<b style="color:#fff">公正</b>) for business and policy.<br>A weekly by a former fab engineer — deeper than the news, faster than the papers.'),
     ('So what? 해설', 'So what?'), ('K-클러스터 레이더', 'K-Radar'), ('논문에서 온 신호', 'Signals from papers'), ('공정 한 컷', 'Fab Note'),
     ('매주 발행 · 읽는 시간 10분 · 본 발행물은 투자 권유가 아닙니다', 'Weekly · about 10 min · not investment advice'),
     ('<div class="sec-title">지난 호 보기</div>', '<div class="sec-title">All issues</div>'),
     ('<div class="sec-title" style="padding-top:32px">이 브리핑은</div>', '<div class="sec-title" style="padding-top:32px">About</div>'),
     ('<span>공정한 시선 © 2026</span>', '<span>Lee Changwon © 2026</span>'), ('<span>발행인: 이창원</span>', '<span>Publisher: Lee Changwon</span>'),
     ('<h3>매주 받아보기</h3>', '<h3>Get it weekly</h3>'), ('<p>새 호가 나오면 이메일로 보내드립니다. 매주 월요일 발간.</p>', '<p>New issues by email, every Monday. The newsletter is in Korean; the English edition lives here.</p>'),
     ('>무료로 구독하기<', '>Subscribe free<'),
    ]
    for a, b in rep: s = s.replace(a, b)
    # 소개 문단 교체
    s = re.sub(r'(<div class="sec-title" style="padding-top:32px">About</div>)[\s\S]*?(<div class="subscribe">)',
               r'\1<p>Chip news is everywhere. What\'s missing is an answer to <b>"so why does it matter?"</b> This weekly is written by an author with hands-on experience in semiconductor process development, who picks the week\'s key issues and translates them into fab reality.</p>'
               r'<p>Four fixed lenses: the <b>So what?</b> behind global headlines, <b>K-Radar</b> reading Korean investment and clusters as business and policy takeaways, <b>Signals from papers</b> 2–3 years ahead of the news, and <b>Fab Note</b>, one process term explained with a fab-floor analogy.</p>'
               r'<p style="font-size:13px;color:var(--muted)">Every figure carries a source; (reported) marks secondary reports and (Author\'s interpretation) marks personal views.</p>\n    \2', s)
    # 상대 경로: en/ 안이므로 이미지·아이콘은 ../
    s = s.replace('href="img/', 'href="../img/').replace('src="img/', 'src="../img/')
    s = s.replace('content="https://fablens.github.io/weekly/"', 'content="https://fablens.github.io/weekly/en/"')
    # 목록 카드 다시 쓰기
    by = {i['n']: i for i in D['issues']}
    def card(m):
        n = int(m.group(1)); i = by[n]; y, mo, d = i['date'].split('-')
        latest = n == D['issues'][-1]['n']
        no = f'<span class="no latest-b">Issue {n} · Latest</span>' if latest else f'<span class="no">Issue {n}</span>'
        attrs = m.group(2); star = (m.group(3) or '').replace('aria-label="북마크"', 'aria-label="Bookmark"')
        return (f'<a class="issue" href="gongjeong-{n:02d}.html"{attrs}>{star}\n      {no}\n      <h3>{e(re.sub(r"\s+", " ", i["en"]["title"]))}</h3>\n'
                f'      <p>{e(i["summary_en"])}{"" if "Fab Note" in i["summary_en"] else " Fab Note: " + e(i["en"].get("fab","")) + "."}</p>\n'
                f'      <div class="date"><span>{MONTHS_EN[int(mo)]} {int(d)}, {y}</span><span class="read">Read →</span></div>\n    </a>')
    s = re.sub(r'<a class="issue" href="gongjeong-(\d\d)\.html"([^>]*)>(<span class="bmk"[^>]*>★</span>)?[\s\S]*?</a>', card, s)
    last = D['issues'][-1]
    s = re.sub(r'<a class="latest" href="gongjeong-\d\d.html"([^>]*)aria-label="[^"]*"><span>[\s\S]*?</span></a>',
               lambda m: f'<a class="latest" href="gongjeong-{last["n"]:02d}.html"{m.group(1).replace("url(img/", "url(../img/")}aria-label="Read the latest issue"><span>Latest · Issue {last["n"]}<strong>{e(re.sub(r"<[^>]+>|\s+", " ", last["en"]["title"]))}</strong></span></a>', s)
    # 언어 버튼
    s = re.sub(r'\n?<a class="langsw"[^>]*>[^<]*</a>', '', s)
    s = re.sub(r'(<body[^>]*>)', r'\1' + '\n<a class="langsw" href="../index.html" style="position:fixed;top:12px;right:12px;z-index:50;background:#111;color:#ffc400;font-weight:700;padding:6px 12px;text-decoration:none;font-size:14px">한국어</a>', s, count=1)
    return s

def main():
    p = os.path.join(ROOT, 'index.html')
    ko = open(p, encoding='utf-8').read()
    ko = re.sub(r'\n?<a class="langsw"[^>]*>[^<]*</a>', '', ko)
    ko = re.sub(r'(<body[^>]*>)', r'\1' + '\n<a class="langsw" href="en/index.html" style="position:fixed;top:12px;right:12px;z-index:50;background:#111;color:#ffc400;font-weight:700;padding:6px 12px;text-decoration:none;font-size:14px">EN</a>', ko, count=1)
    en = en_index(ko)
    open(p, 'w', encoding='utf-8').write(inject(ko, 'ko'))
    open(os.path.join(ROOT, 'en/index.html'), 'w', encoding='utf-8').write(inject(en, 'en'))
    print('index ok')

if __name__ == '__main__':
    main()
