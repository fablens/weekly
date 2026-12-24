"""공통 틀: 파비콘·로고·호별 og 이미지 메타를 모든 페이지에 넣는다. 여러 번 돌려도 같은 결과."""
import re, glob, os
BASE = "https://fablens.github.io/weekly/"
ICONS = ('<!--icons--><link rel="icon" type="image/svg+xml" href="img/logo.svg">'
         '<link rel="icon" type="image/png" sizes="32x32" href="img/favicon-32.png">'
         '<link rel="apple-touch-icon" href="img/apple-touch-icon.png"><!--/icons-->')
LOGO_CSS = ('<style id="logo-css">.kicker .lg{display:inline-block;width:34px;height:34px;vertical-align:-11px;margin-right:10px;border-radius:50%}'
            '</style>')

LANG_JS = ('<script id="langsw-js">addEventListener("DOMContentLoaded",()=>{const a=document.querySelector(".langsw");if(!a)return;'
           'const base=a.getAttribute("href").split("#")[0];const secs=[...document.querySelectorAll("section[id]")];'
           'const upd=()=>{let cur="";for(const s of secs){if(s.getBoundingClientRect().top<120)cur=s.id;}a.setAttribute("href",base+(cur?"#"+cur:""));};'
           'addEventListener("scroll",upd,{passive:true});upd();});</script>')
SW_CSS = ('<style id="langsw-css">.langsw{position:fixed;top:12px;right:12px;z-index:50;background:#111;color:#ffc400!important;'
          'font:700 13px/1 "Inter Tight","IBM Plex Sans KR",sans-serif;padding:9px 12px;text-decoration:none;border:1px solid #ffc400}'
          '@media print{.langsw{display:none}}</style>')

def fix(path, og):
    s = open(path, encoding="utf8").read()
    s = re.sub(r'<script id="langsw-js">.*?</script>|<style id="langsw-css">.*?</style>|<a class="langsw"[^>]*>.*?</a>', '', s, flags=re.S)
    m = re.match(r"gongjeong-(\d\d)\.html", os.path.basename(path))
    if m and os.path.exists(f"en/gongjeong-{m.group(1)}.html"):
        n = m.group(1)
        s = s.replace('</head>', SW_CSS + LANG_JS + f'<link rel="alternate" hreflang="en" href="{BASE}en/gongjeong-{n}.html">\n</head>', 1)
        s = re.sub(r'(<body[^>]*>)', r'\1' + f'<a class="langsw" href="en/gongjeong-{n}.html" lang="en" hreflang="en">EN</a>', s, count=1)
        s = re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\n(?=.*<link rel="alternate" hreflang="en")', '', s, flags=re.S)
    s = re.sub(r'<!--icons-->.*?<!--/icons-->', '', s)
    s = s.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', ICONS + '\n<link rel="preconnect" href="https://fonts.googleapis.com">', 1)
    s = re.sub(r'\n{2,}(<!--icons-->)', r'\n\1', s)
    s = re.sub(r'(<meta property="og:image" content=")[^"]*(")', r'\g<1>' + BASE + og + r'\2', s)
    if 'twitter:image' not in s:
        s = s.replace('<meta name="twitter:card" content="summary_large_image">',
                      '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="' + BASE + og + '">', 1)
    else:
        s = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', r'\g<1>' + BASE + og + r'\2', s)
    if 'og:image:width' not in s:
        s = re.sub(r'(<meta property="og:image" content="[^"]*">)', r'\1\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', s, count=1)
    if 'id="logo-css"' not in s:
        s = s.replace('</head>', LOGO_CSS + '\n</head>', 1)
    s = re.sub(r'(<div class="kicker">)(?!<img class="lg")', r'\1<img class="lg" src="img/logo.svg" alt="" width="34" height="34">', s, count=1)
    open(path, "w", encoding="utf8").write(s)

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
    for p in sorted(glob.glob("gongjeong-[0-9][0-9].html")):
        n = p[10:12]
        fix(p, f"img/og-{n}.png")
    fix("index.html", "img/og-site.png")
    print("ok")
