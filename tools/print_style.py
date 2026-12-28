#!/usr/bin/env python3
"""호별 페이지(KO·EN)에 A4 인쇄 스타일과 '인쇄·PDF 저장' 버튼을 넣는다. 다시 돌려도 같은 결과.
사용: python3 tools/print_style.py
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def issue_count():  # 저장소에 있는 가장 큰 호 번호
    return max(int(f[10:12]) for f in os.listdir(ROOT) if re.fullmatch(r'gongjeong-\d\d\.html', f))

CSS = """<style id="print-css">
.printbtn{position:fixed;top:12px;right:64px;z-index:50;background:#fff;color:#111;font:700 13px/1 "Inter Tight","IBM Plex Sans KR",sans-serif;padding:9px 12px;border:1px solid #111;cursor:pointer}
html[lang=en] .printbtn{right:84px}
@page{size:A4;margin:16mm 15mm 18mm}
@media print{
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 html,body{background:#fff!important;color:#111!important;font-size:10.5pt}
 :root{color-scheme:light!important}
 .printbtn,.langsw,nav,.sub-cta,.tools,#s-help .hbox:first-child{display:none!important}
 .hero{min-height:0!important;grid-template-columns:1fr!important;background:#ffc400!important}
 .hero img,.hero .hero-img,.hero figure{max-height:60mm;object-fit:cover}
 .block{padding-top:8mm!important}
 .sec-title{font-size:16pt!important}
 article.card,.paper,.metric,.callout,.krow,.fig,.hbox,.three-item,.pull,.cal li{break-inside:avoid;page-break-inside:avoid}
 h2,h3,.sec-title{break-after:avoid;page-break-after:avoid}
 .card-grid{display:block!important}
 .fabnote{background:#fff!important;color:#111!important;border:2px solid #111}
 .fabnote h3,.fabnote *{color:#111!important}
 .fabnote .fn-img{max-height:70mm}
 a{color:#111!important;text-decoration:none}
 details.srcbox>*{display:block!important}
 details.srcbox a::after{content:" (" attr(href) ")";font-size:7.5pt;color:#555;word-break:break-all}
 .colophon{break-before:page}
 .reveal{opacity:1!important;transform:none!important}
 .three-item{padding:3mm 0!important}
 .figs .fgrid{display:grid!important;grid-template-columns:1fr 1fr!important;gap:4mm!important}
 .figs .fig{padding:3mm!important;margin:0!important}
 .figs .frow{grid-template-columns:38% 1fr!important;font-size:8.5pt!important}
 .hero{display:block!important}
}
</style>"""

JS = """<script id="print-js">addEventListener("beforeprint",()=>document.querySelectorAll("details").forEach(d=>{d.dataset.wasOpen=d.open;d.open=true}));addEventListener("afterprint",()=>document.querySelectorAll("details").forEach(d=>{d.open=d.dataset.wasOpen==="true"}));</script>"""

def btn(lang):
    t = '인쇄·PDF 저장' if lang == 'ko' else 'Print / PDF'
    return f'<button type="button" class="printbtn" onclick="window.print()" aria-label="{t}">{t}</button>'

def run():
    for n in range(1, issue_count() + 1):
        for lang, p in (('ko', f'gongjeong-{n:02d}.html'), ('en', f'en/gongjeong-{n:02d}.html')):
            fp = os.path.join(ROOT, p)
            if not os.path.exists(fp): continue
            s = open(fp, encoding='utf-8').read()
            s = re.sub(r'<style id="print-css">[\s\S]*?</style>\n?', '', s)
            s = re.sub(r'<script id="print-js">[\s\S]*?</script>\n?', '', s)
            s = re.sub(r'<button type="button" class="printbtn"[^>]*>[^<]*</button>\n?', '', s)
            s = s.replace('</head>', CSS + '\n' + JS + '\n</head>', 1)
            s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + '\n' + btn(lang), s, count=1)
            open(fp, 'w', encoding='utf-8').write(s)
    print('print ok')

if __name__ == '__main__':
    run()
