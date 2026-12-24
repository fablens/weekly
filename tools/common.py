"""공통 틀: 파비콘·로고·호별 og 이미지 메타를 모든 페이지에 넣는다. 여러 번 돌려도 같은 결과."""
import re, glob, os
BASE = "https://fablens.github.io/weekly/"
ICONS = ('<!--icons--><link rel="icon" type="image/svg+xml" href="img/logo.svg">'
         '<link rel="icon" type="image/png" sizes="32x32" href="img/favicon-32.png">'
         '<link rel="apple-touch-icon" href="img/apple-touch-icon.png"><!--/icons-->')
LOGO_CSS = ('<style id="logo-css">.kicker .lg{display:inline-block;width:34px;height:34px;vertical-align:-11px;margin-right:10px;border-radius:50%}'
            '</style>')

def fix(path, og):
    s = open(path, encoding="utf8").read()
    s = re.sub(r'<!--icons-->.*?<!--/icons-->', '', s)
    s = s.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', ICONS + '\n<link rel="preconnect" href="https://fonts.googleapis.com">', 1)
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
