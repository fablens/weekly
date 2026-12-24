#!/usr/bin/env python3
"""공개 사진(출처 표기) 넣기. 기업 뉴스룸·공공누리 1유형·위키미디어 자유 라이선스만.
삼성전자 뉴스룸 안내: 뉴스룸 자체 제작 이미지는 자유 이용 가능, 변형·가공 금지 → 원본 파일 그대로, 자르지 않고 비율대로 보인다.
다시 돌려도 같은 결과(<!--photo-->…<!--/photo--> 표지). 사용: python3 tools/photos.py
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PT = 'https://news.samsung.com/kr/%ec%82%bc%ec%84%b1%ec%a0%84%ec%9e%90-%ed%8f%89%ed%83%9d-%eb%82%98%eb%85%b8%ec%8b%9c%ed%8b%b0'
SPEC = [
 dict(n=1, ko='평택캠퍼스 마지막 생산동인 P5 팹2', en='P5 Fab 2, the last production building on the Pyeongtaek campus',
      img='img/ph-samsung-pyeongtaek-02.jpg', src=PT,
      cap_ko='삼성전자 평택캠퍼스 전경', cap_en='Samsung Electronics Pyeongtaek campus',
      alt_ko='삼성전자 평택캠퍼스 생산동과 조경 연못', alt_en='Samsung Pyeongtaek campus fab buildings beside a landscaped pond'),
 dict(n=25, ko='평택 5공장(P5)과 6공장(P6)', en='Pyeongtaek', img='img/ph-samsung-pyeongtaek-01.jpg', src=PT,
      cap_ko='삼성전자 평택캠퍼스', cap_en='Samsung Electronics Pyeongtaek campus',
      alt_ko='삼성전자 평택캠퍼스 건물과 연결 통로', alt_en='Samsung Pyeongtaek campus buildings linked by skybridges'),
]
CSS = ('<style id="photo-css">.photo{margin:16px 0 12px;max-width:640px}.photo img{display:block;width:100%;height:auto}'
       '.photo figcaption{font-size:13px;color:var(--mut);margin-top:6px}.photo figcaption a{color:inherit}'
       '@media print{.photo img{max-height:70mm;width:auto}}</style>')

def fig(sp, lang):
    pre = '../' if lang == 'en' else ''
    credit = '사진 삼성전자 뉴스룸' if lang == 'ko' else 'Photo: Samsung Newsroom'
    return (f'<!--photo--><figure class="photo"><img src="{pre}{sp["img"]}" alt="{sp["alt_" + lang]}" loading="lazy">'
            f'<figcaption>{sp["cap_" + lang]} · <a href="{sp["src"]}" target="_blank" rel="noopener">{credit}</a></figcaption></figure><!--/photo-->\n      ')

def main():
    for sp in SPEC:
        for lang, p in (('ko', f'gongjeong-{sp["n"]:02d}.html'), ('en', f'en/gongjeong-{sp["n"]:02d}.html')):
            fp = os.path.join(ROOT, p); s = open(fp, encoding='utf-8').read()
            s = re.sub(r'<!--photo-->[\s\S]*?<!--/photo-->\n      ', '', s)
            s = re.sub(r'<style id="photo-css">[\s\S]*?</style>\n?', '', s)
            i = s.find(sp[lang])
            if i < 0: print('anchor missing', p); continue
            j = s.find('<div class="src"', i)
            s = s[:j] + fig(sp, lang) + s[j:]
            s = s.replace('</head>', CSS + '\n</head>', 1)
            open(fp, 'w', encoding='utf-8').write(s)
    print('photos ok')
if __name__ == '__main__': main()
