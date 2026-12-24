#!/usr/bin/env python3
"""1~26호 카드뉴스 9장 원고와 2인 팟캐스트 대본 초안을 만든다(한국어).
문장은 모두 그 호 본문(핵심 3줄·한 줄 결론·인용·공정 한 컷·예상 질문)에서 가져온다. 새 사실을 만들지 않는다.
사용: python3 tools/scripts_gen.py <출력 폴더>
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figs import SPEC
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))
clean = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()

def page_bits(n):
    s = open(os.path.join(ROOT, f'gongjeong-{n:02d}.html'), encoding='utf-8').read()
    s = re.sub(r'<!--(figs|corners)-->[\s\S]*?<!--/\1-->', '', s)
    take = [(clean(h), clean(t).lstrip('◆ ').strip()) for h, t in re.findall(r'<h3>([\s\S]*?)</h3>\s*<div class="takeaway">([\s\S]*?)</div>', s)]
    small = [clean(x) for x in re.findall(r'<div class="three-txt">[\s\S]*?<small>([\s\S]*?)</small>', s)]
    fab = re.search(r'class="fabnote[\s\S]*?<h3>([\s\S]*?)</h3>([\s\S]*?)</(?:div|section)>\s*(?:<div class="fn-note|<p class="fn-note|<div class="caveat|<p)', s)
    fabp = ''
    m = re.search(r'class="fabnote[\s\S]*?<h3>[\s\S]*?</h3>\s*<p[^>]*>([\s\S]*?)</p>', s)
    if m: fabp = clean(m.group(1))
    who = clean(re.search(r'<div class="who">([\s\S]*?)</div>', s).group(1)) if '<div class="who">' in s else ''
    return take, small, fabp, who

def bigr(t):
    t = re.sub(r'\s+', '', t); return {t[i:i + 2] for i in range(len(t) - 1)}

def match_take(line, takes, used):
    best, bs = '', 0
    for h, t in takes:
        if t in used: continue
        a, b = bigr(line), bigr(h)
        sc = len(a & b) / (len(b) or 1)
        if sc > bs: best, bs = t, sc
    if bs >= 0.3: used.add(best); return best
    return ''

def first_sents(t, k=2):
    parts = re.split(r'(?<=[다\.])\s+', t)
    return ' '.join(parts[:k])

def card_news(i):
    n = i['n']; k = i['ko']; take, small, fabp, who = page_bits(n)
    three = k['three']; title = k['title'].replace('  ', ' ')
    fig = (SPEC.get(n) or [None])[0]
    lines = [f'# {n}호 카드뉴스 원고 — {title}', '', f'발행 {i["date_ko"]} · 9장 · 1080×1350(4:5) · 노란 배경 #ffc400 / 검정 #111', '']
    lines += ['## 1장 · 표지', f'- 큰 글씨: **{title}**', f'- 작은 글씨: 공정한 시선 {n}호 · 工程의 눈으로 읽는 반도체 위클리', '']
    used = set(); tk = [match_take(t + ' ' + (small[j] if j < len(small) else ''), take, used) for j, t in enumerate(three[:3])]
    for j, t in enumerate(three[:3], 2):
        lines += [f'## {j}장 · 핵심 {j - 1}', f'- 제목: {first_sents(t, 1)}', f'- 본문: {small[j - 2] if j - 2 < len(small) else ""}',
                  (f'- 한 줄: {tk[j - 2]}' if tk[j - 2] else '- 한 줄: (본문 결론 문장 없음 — 비워 둠)'), '']
    if fig:
        rows = fig.get('rows') or []
        val = ' / '.join(f'{r["ko"]} {r["dko"]}' for r in rows) if rows else ' / '.join(' '.join(r) for r in fig.get('rows_ko', []))
        lines += ['## 5장 · 숫자로 보기', f'- 제목: {fig["ko"]}', f'- 막대 그래프 값: {val}', f'- 출처: {fig["note_ko"]}', '']
    else:
        lines += ['## 5장 · 숫자로 보기', '- (이 호는 그림 없음 — 지표 카드 3개를 그대로 옮긴다)', '']
    lines += ['## 6장 · 이번 주 한마디', f'- 인용: "{k["quote"]}"', f'- 아래 작은 글씨: {who}', '']
    lines += ['## 7장 · 공정 한 컷', f'- 제목: {k["fab"]}', f'- 본문(두 문장): {first_sents(fabp, 2)}', '- 아래 작은 글씨: 필자의 공정 경험 기반 개념 해설', '']
    if i['faq']:
        f = i['faq'][0]
        lines += ['## 8장 · 예상 질문', f'- Q. {f["q_ko"]}', f'- A. {f["a_ko"]}', '']
    lines += ['## 9장 · 마무리', '- 전문은 웹판에서: fablens.github.io/weekly', '- 매주 월요일 · 무료 구독 manufacturinginsight.substack.com', '- 본 브리핑은 투자 권유가 아닙니다', '']
    lines += ['---', '이미지 프롬프트(공통): 실사 시네마틱, 노광실 노란 조명, 로우키, 글자·로고·워터마크 없음 — 표지·7장만 사진, 나머지는 단색 배경에 글자.', '']
    return '\n'.join(lines)

def podcast(i):
    n = i['n']; k = i['ko']; take, small, fabp, who = page_bits(n)
    A, B = '진행', '엔지니어'
    L = [f'# {n}호 팟캐스트 대본(초안) — {k["title"]}', '', f'두 사람 대화 · 약 8~10분 · {A}(질문하는 쪽), {B}(전직 팹 엔지니어, 해설하는 쪽)', '',
         '## 오프닝', f'**{A}**: 공정한 시선 {n}호입니다. 이번 주 제목은 "{k["title"]}"예요. 어떤 한 주였어요?',
         f'**{B}**: 한마디로 하면 이거예요. "{k["quote"]}" {who.lstrip("— ")}', '']
    used = set(); tk = [match_take(t + ' ' + (small[j] if j < len(small) else ''), take, used) for j, t in enumerate(k['three'][:3])]
    for j, t in enumerate(k['three'][:3]):
        L += [f'## 이야기 {j + 1}', f'**{A}**: 첫 번째로 볼 숫자부터요.' if j == 0 else f'**{A}**: 다음 이야기는요?',
              f'**{B}**: {t}', f'**{A}**: 조금 더 풀어 주시면요?', f'**{B}**: {small[j] if j < len(small) else ""}',
              *([f'**{A}**: 그래서 결론은요?', f'**{B}**: {tk[j]}.'] if tk[j] else []), '']
    L += ['## 공정 한 컷', f'**{A}**: 이번 주 공정 한 컷은 "{k["fab"]}"이죠.', f'**{B}**: {first_sents(fabp, 3)}',
          f'**{A}**: 현장 비유로 들으니 확 들어오네요. 이건 필자 경험 기반의 개념 해설이라 회사마다 실제 공정은 다를 수 있다는 점도 짚어 둘게요.', '']
    for f in i['faq']:
        L += [f'**{A}**: 청취자 질문 하나. {f["q_ko"]}', f'**{B}**: {f["a_ko"]}', '']
    L += ['## 클로징', f'**{A}**: 전문과 출처는 웹판에 다 있습니다. 매주 월요일에 만나요.', f'**{B}**: 본 방송은 투자 권유가 아닙니다. 고맙습니다.', '',
          '---', '녹음 메모: 숫자는 또박또박 한 번 더 읽기(예: "636억 달러, 육백삼십육억"). (보도)·(필자 해석) 표기는 말로 "보도에 따르면", "제 해석으로는"으로 바꿔 읽는다.', '']
    return '\n'.join(L)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(os.path.join(out, 'cards'), exist_ok=True); os.makedirs(os.path.join(out, 'podcast'), exist_ok=True)
    for i in D['issues']:
        open(os.path.join(out, 'cards', f'card-{i["n"]:02d}.md'), 'w', encoding='utf-8').write(card_news(i))
        open(os.path.join(out, 'podcast', f'podcast-{i["n"]:02d}.md'), 'w', encoding='utf-8').write(podcast(i))
    print('scripts ok', len(D['issues']))
