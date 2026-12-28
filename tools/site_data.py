#!/usr/bin/env python3
"""호별 페이지에서 목록·검색·모아보기용 데이터를 뽑아 data/site.json으로 쓴다(공개용, 지표 원본 아님).
사용: python3 tools/site_data.py
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corners_data import GLOSSARY, FAQ

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def issue_count():  # 저장소에 있는 가장 큰 호 번호
    return max(int(f[10:12]) for f in os.listdir(ROOT) if re.fullmatch(r'gongjeong-\d\d\.html', f))
clean = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()

TOPICS = [  # (키, 한국어, 영어, 본문 헤드라인에서 찾을 말)
 ('memory', '메모리', 'Memory', r'HBM|D램|낸드|메모리'),
 ('price', '가격', 'Prices', r'가격|계약가|고정거래가|현물'),
 ('foundry', '파운드리', 'Foundry', r'TSMC|파운드리|2나노|A14'),
 ('packaging', '패키징', 'Packaging', r'패키징|본딩|TSV|후공정'),
 ('export', '수출', 'Exports', r'수출'),
 ('earnings', '실적·시장', 'Earnings & markets', r'실적|영업이익|매출|주가|지수|ADR|컨센서스'),
 ('policy', '정책·통상', 'Policy & trade', r'관세|수출통제|USTR|BIS|정부|특별법|정상회담|금리'),
 ('cluster', 'K-클러스터', 'K-clusters', r'용인|평택|클러스터|호남|청주|테일러|이천'),
 ('research', '학회·논문', 'Conferences & papers', r'IEDM|논문|학회|imec|FMS'),
]

def grab(s, pat, flags=0):
    m = re.search(pat, s, flags)
    return clean(m.group(1)) if m else ''

def issue(n):
    ko = open(os.path.join(ROOT, f'gongjeong-{n:02d}.html'), encoding='utf-8').read()
    enp = os.path.join(ROOT, f'en/gongjeong-{n:02d}.html')
    en = open(enp, encoding='utf-8').read() if os.path.exists(enp) else ''
    idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    card = re.search(rf'<a class="issue" href="gongjeong-{n:02d}.html"[^>]*>([\s\S]*?)</a>', idx)
    summary = grab(card.group(1), r'<p>([\s\S]*?)</p>') if card else ''
    date = grab(card.group(1), r'<div class="date"><span>([^<]*)</span>') if card else ''
    def parts(s):
        body = re.sub(r'<!--(figs|corners)-->[\s\S]*?<!--/\1-->', '', s)
        h1 = grab(body, r'<h1>([\s\S]*?)</h1>')
        b2 = re.sub(r'<(div|section)[^>]*class="fabnote[\s\S]*?</\1>', '', body)
        b2 = b2.split('<footer')[0]
        heads = [clean(x) for x in re.findall(r'<h3>([\s\S]*?)(?:<span class="lastweek">|</h3>)', b2)]
        three = [clean(x) for x in re.findall(r'<div class="three-txt">([\s\S]*?)<small>', body)]
        pull = grab(body, r'<blockquote>([\s\S]*?)</blockquote>').strip('"“” ')
        fab = grab(body, r'class="fabnote[^"]*"[\s\S]*?<h3>([\s\S]*?)</h3>')
        return dict(title=h1, heads=heads, three=three, quote=pull, fab=fab)
    k = parts(ko); e = parts(en) if en else {}
    hl = ' '.join(k['heads'] + k['three'] + [k['title']])
    topics = [t[0] for t in TOPICS if re.search(t[3], hl)]
    bodyk = clean(re.sub(r'<(script|style|svg|head)[\s\S]*?</\1>', '', re.sub(r'<!--(figs|corners)-->[\s\S]*?<!--/\1-->', '', ko)))
    terms = [g[0] for g in GLOSSARY if any(re.search(r'(?<!\d)' + re.escape(a), bodyk) for a in g[1])]
    m = re.search(r'(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})', date)
    iso = f'{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}' if m else ''
    en_sum = ''
    if en:
        m2 = re.search(r'<meta (?=[^>]*name="description")[^>]*content="([^"]*)"', en)
        en_sum = clean(m2.group(1)) if m2 else ''
        en_sum = re.sub(r"^Lee Changwon,? Issue \d+[,.]?\s*(Korea's chip week through a process lens\.)?\s*", '', en_sum)
    return dict(n=n, date=iso, date_ko=date, file=f'gongjeong-{n:02d}.html', summary_ko=summary, summary_en=en_sum,
                ko=k, en=e, topics=topics, terms=terms,
                faq=[dict(q_ko=a, a_ko=b, q_en=c, a_en=d) for a, b, c, d in FAQ.get(n, [])])

def build():
    issues = [issue(n) for n in range(1, issue_count() + 1)]
    gl = [dict(ko=g[0], alias=g[1], en=g[2], d_ko=g[3], d_en=g[4], topic=g[5],
               issues=[i['n'] for i in issues if g[0] in i['terms']]) for g in GLOSSARY]
    data = dict(topics=[dict(key=t[0], ko=t[1], en=t[2]) for t in TOPICS], issues=issues, glossary=gl)
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    json.dump(data, open(os.path.join(ROOT, 'data/site.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return data

if __name__ == '__main__':
    d = build()
    for i in d['issues']:
        print(i['n'], i['date'], i['topics'], len(i['ko']['heads']), bool(i['ko']['quote']), i['ko']['fab'][:30], '|', i['en'].get('title','')[:30])
