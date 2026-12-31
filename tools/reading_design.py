"""Apply shared reading design after the existing generators.

The pass is idempotent, preserves article paragraphs and source links, and adds
only concept summaries based on each Fab Note. It runs last in build_all.sh.
"""
from pathlib import Path
import re
from bs4 import BeautifulSoup
from bs4.formatter import HTMLFormatter
from reading_diagrams import SPECS

ROOT=Path(__file__).resolve().parent.parent
class StableFormatter(HTMLFormatter):
    def attributes(self,tag):
        return list(tag.attrs.items())
FMT=StableFormatter(entity_substitution=None,void_element_close_prefix='')

def tag(s,name,text=None,**attrs):
    t=s.new_tag(name,attrs=attrs)
    if text is not None:t.string=text
    return t

def cover_for(n,lang):
    raw=(ROOT/f'gongjeong-{n:02d}.html').read_text()
    m=re.search(r'background-image:url\(img/(p-[0-9a-f]+)\.jpg\)',raw)
    if not m:return None
    return ('../' if lang=='en' else '')+'img/'+m.group(1)+'.webp'

def restore(s):
    for key in ['wl-reading-css','wl-reading-js']:
        x=s.find(id=key)
        if x:x.decompose()
    for x in list(s.select('.wl-skip,.wl-diagram,.wl-deck-summary,.wl-inline-photo,img.wl-issue-cover,img.wl-story-cover')):x.decompose()
    mast=s.select_one('.wl-masthead')
    if mast:
        for x in reversed(list(mast.select('.langsw,.printbtn'))):s.body.insert(0,x.extract())
        mast.decompose()
    bar=s.select_one('.wl-local-nav')
    if bar:
        nav=bar.select_one('nav.scroll')
        if nav:bar.insert_before(nav.extract())
        bar.decompose()
    for selector in ['.wl-intro','.wl-fab-details','.wl-site-menu','.wl-advanced','.wl-stories-fold']:
        for x in list(s.select(selector)):
            summary=x.find('summary',recursive=False)
            if summary:summary.decompose()
            x.unwrap()
    for x in list(s.select('.wl-table-scroll')):x.unwrap()

def masthead(s,lang):
    en=lang=='en';m=tag(s,'div',**{'class':'wl-masthead'});inner=tag(s,'div',**{'class':'wrap'})
    inner.append(tag(s,'a','Lee Changwon' if en else '공정한 시선',href='index.html',**{'class':'wl-brand'}))
    inner.append(tag(s,'a','Semiconductor Weekly' if en else '반도체 위클리 홈',href='https://fablens.github.io/',**{'class':'wl-home'}))
    for x in list(s.select('.printbtn,.langsw')):inner.append(x.extract())
    m.append(inner);s.body.insert(0,m)

def issue(s,n,lang):
    en=lang=='en';masthead(s,lang)
    nav=s.select_one('nav.scroll')
    if nav:
        bar=tag(s,'div',**{'class':'wl-local-nav'});wrap=tag(s,'div',**{'class':'wrap'});quick=tag(s,'div',**{'class':'wl-shortcuts'})
        for target,label in [('s-1','Top 3' if en else '핵심 3줄'),('s-5','Fab Note' if en else '공정 한 컷'),('s-fig','Figures' if en else '숫자로 보기')]:
            if s.find(id=target):quick.append(tag(s,'a',label,href='#'+target))
        menu=tag(s,'details',**{'class':'wl-contents'});menu.append(tag(s,'summary','Contents' if en else '전체 목차'))
        nav.insert_before(bar);menu.append(nav.extract());wrap.append(quick);wrap.append(menu);bar.append(wrap)
    deck=s.select_one('.hero .deck')
    if deck and len(deck.get_text())>180:
        full=deck.get_text(' ',strip=True)
        first=re.split(r'(?<=[.!?])\s+(?=[가-힣A-Z0-9])',full)[0]
        d=tag(s,'details',**{'class':'wl-intro'});d.append(tag(s,'summary','Read the full introduction' if en else '이 호 소개 전체 읽기'))
        deck.insert_before(tag(s,'p',first,**{'class':'wl-deck-summary'}));deck.insert_before(d);d.append(deck.extract())
    fab=s.select_one('.fabnote')
    if fab and n in SPECS:
        kind,ko,title,rows=SPECS[n];caption=title if en else ko
        f=tag(s,'figure',**{'class':'wl-diagram'})
        column=1 if en else 0
        if kind=='compare':
            labels=f'{rows[0][column]}: {rows[1][column]}; {rows[2][column]}: {rows[3][column]}'
        elif kind in ('factors','levels'):
            labels='; '.join(r[column] for r in rows)
        else:
            labels=' → '.join(r[column] for r in rows)
        f.append(tag(s,'img',src=('../' if en else '')+f'img/reading/concept-{n:02d}-{lang}.svg',alt=caption+'. '+labels,width='720',height='470',loading='lazy',decoding='async'))
        cap=tag(s,'figcaption');cap.append(tag(s,'span','CONCEPT DIAGRAM' if en else '한눈에 보는 원리',**{'class':'wl-figure-label'}))
        cap.append(caption+('. Qualitative summary of this Fab Note; not to scale and not a company process specification.' if en else '. 이 호의 개념 해설을 요약한 그림이며, 실제 치수나 특정 기업의 공정 사양을 나타내지 않습니다.'))
        f.append(cap)
        p=fab.find('p',recursive=False)
        if p:
            p.insert_before(f)
            d=tag(s,'details',**{'class':'wl-fab-details'});d.append(tag(s,'summary','Read the analogy and full explanation' if en else '현장 비유와 자세한 설명 읽기'))
            p.insert_before(d);d.append(p.extract())

def index(s,lang):
    en=lang=='en';masthead(s,lang)
    section=s.select_one('section.tools')
    if section:
        wrap=section.select_one('.wrap');advanced=tag(s,'details',id='wl-advanced',**{'class':'wl-advanced'})
        advanced.append(tag(s,'summary','Topics, questions and site tools' if en else '주제·기간 필터, 질문과 사이트 도구'))
        ask=s.find(id='q-ask')
        if ask:
            box=ask.find_parent(class_='tbox')
            if box:advanced.append(box.extract())
        for node in list(wrap.find_all(recursive=False)):
            if set(node.get('class',[]))&{'flabel','chips','cnt','coll'}:advanced.append(node.extract())
        wrap.append(advanced)
    story=s.select_one('section.stories')
    if story:
        wrap=story.select_one('.wrap');d=tag(s,'details',**{'class':'wl-stories-fold'})
        d.append(tag(s,'summary','Explore the six ongoing stories' if en else '여섯 개 이야기 줄기 펼쳐 보기'))
        for x in list(wrap.find_all(recursive=False)):
            if not(set(x.get('class',[]))&{'sec-title','sec-desc'}):d.append(x.extract())
        wrap.append(d)
    for card in s.select('a.issue'):
        m=re.search(r'gongjeong-(\d+)\.html',card.get('href',''))
        if m and (src:=cover_for(int(m.group(1)),lang)):
            card.insert(0,tag(s,'img',src=src,alt='',width='600',height='286',loading='lazy',decoding='async',**{'class':'wl-issue-cover'}))
    archive=s.select_one('.list')
    if archive and archive.find_parent('section'):archive.find_parent('section')['id']='wl-archive'
    hero=s.select_one('.hcta')
    if hero:
        link=hero.select_one('a[href="#wl-archive"]')
        if link:link.string='Browse issues ↓' if en else '지난 호 바로 보기 ↓'
        else:hero.append(tag(s,'a','Browse issues ↓' if en else '지난 호 바로 보기 ↓',href='#wl-archive'))

def utility(s,lang,path):
    en=lang=='en';nav=s.select_one('header.top nav')
    if nav:
        d=tag(s,'details',**{'class':'wl-site-menu'});d.append(tag(s,'summary','Site menu' if en else '사이트 목차'))
        nav.insert_before(d);d.append(nav.extract())
    if path.name in ('about.html',):
        target=s.select_one('main .lead') or s.select_one('main h1')
        if target:
            f=tag(s,'figure',**{'class':'wl-inline-photo'});f.append(tag(s,'img',src=('../' if en else '')+'img/reading/process-landscape.webp',alt='A conceptual semiconductor landscape with a wafer, manufacturing tools and stacked memory.' if en else '웨이퍼와 제조 장비, 적층 메모리로 표현한 반도체 산업 개념 이미지',width='1536',height='1024',loading='lazy'))
            f.append(tag(s,'figcaption','AI-generated conceptual illustration. It does not depict a specific fab or production process.' if en else 'AI로 생성한 반도체 산업 개념 이미지. 특정 기업의 실제 공장이나 공정을 묘사한 사진이 아닙니다.'))
            target.insert_after(f)
    if path.name=='stories.html':
        for card in s.select('.st'):
            a=card.select_one('a[href*="gongjeong-"]')
            if a and (m:=re.search(r'gongjeong-(\d+)',a['href'])) and (src:=cover_for(int(m.group(1)),lang)):
                card.insert(0,tag(s,'img',src=src,alt='',width='600',height='230',loading='lazy',**{'class':'wl-story-cover'}))

def apply(path):
    raw=path.read_text();s=BeautifulSoup(raw,'html.parser')
    if not s.body:return
    # Preserve original attribute order: several existing generators consume
    # class/href openings in the published HTML.
    lang='en' if path.parent.name=='en' else 'ko';restore(s)
    m=re.fullmatch(r'gongjeong-(\d+)\.html',path.name)
    mode='issue' if m else 'index' if path.name=='index.html' else 'utility'
    s.body['data-reading-view']=mode
    if m:issue(s,int(m.group(1)),lang)
    elif mode=='index':index(s,lang)
    else:utility(s,lang,path)
    target='s-1' if m else 'wl-archive' if mode=='index' else 'wl-main'
    if mode=='utility':
        main=s.select_one('main')
        if main:
            target=main.get('id') or 'wl-main';main['id']=target
        else:target=None
    if target:s.body.insert(0,tag(s,'a','Skip to content' if lang=='en' else '본문 바로가기',href='#'+target,**{'class':'wl-skip'}))
    for table in list(s.select('table')):
        parent=table.parent
        if parent and parent.get('class') and any('scroll' in c or 'overflow' in c for c in parent.get('class',[])):continue
        div=tag(s,'div',**{'class':'wl-table-scroll','role':'region','tabindex':'0','aria-label':'Scrollable data table' if lang=='en' else '가로로 이동할 수 있는 자료 표'})
        table.insert_before(div);div.append(table.extract())
    pre='../' if lang=='en' else ''
    s.head.append(tag(s,'link',id='wl-reading-css',rel='stylesheet',href=pre+'assets/reading.css'))
    s.head.append(tag(s,'script',id='wl-reading-js',src=pre+'assets/reading.js',defer=''))
    path.write_text(s.decode(formatter=FMT))

if __name__=='__main__':
    pages=sorted(ROOT.glob('*.html'))+sorted((ROOT/'en').glob('*.html'))
    for path in pages:apply(path)
    print(f'reading design: {len(pages)} pages; {len(SPECS)*2} bilingual Fab Note diagrams')
