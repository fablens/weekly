"""영어 시범판 빌더.
  python3 tools/en_build.py extract NN   → en/src/NN.ko.txt  (번역할 조각 목록)
  python3 tools/en_build.py build NN     → en/gongjeong-NN.html (en/src/NN.en.txt 사용)
조각 파일 형식: '@@ 번호' 줄 다음에 그 조각의 HTML. 번역 파일도 같은 번호를 쓴다.
"""
import sys, re, os
from bs4 import BeautifulSoup, NavigableString, Tag, Comment
ROOT = os.path.dirname(os.path.abspath(__file__)) + "/.."
INLINE = {"b","strong","i","em","a","br","span","sup","sub","small","code","u","mark","abbr","time","s"}
SKIP = {"script","style","svg","noscript"}
HAN = re.compile(r"[가-힣]")

def segments(soup):
    out = []
    def walk(el):
        if not isinstance(el, Tag) or el.name in SKIP: return
        kids = [c for c in el.children if isinstance(c, Tag)]
        leaf = all(k.name in INLINE for k in kids) and not any(
            d.name not in INLINE for d in el.find_all(True) if d.name not in SKIP)
        if el.name not in INLINE and leaf:
            if HAN.search(el.get_text()):
                out.append(el)
            return
        for c in list(el.children):
            if isinstance(c, NavigableString) and not isinstance(c, Comment) and HAN.search(c) and el.name not in INLINE:
                # 블록 안에 섞인 맨 텍스트: span으로 감싸 조각으로
                sp = soup.new_tag("span"); c.replace_with(sp); sp.append(NavigableString(str(c))); out.append(sp)
            elif isinstance(c, Tag):
                if c.name in INLINE and HAN.search(c.get_text()) and el.name not in INLINE and not leaf:
                    out.append(c)
                else:
                    walk(c)
    walk(soup.body)
    return out

def heads(soup):
    h = [("title", soup.title)]
    for m in soup.find_all("meta"):
        if m.get("content") and HAN.search(m["content"]) and (m.get("name") in ("description","twitter:title","twitter:description") or m.get("property") in ("og:title","og:description")):
            h.append(("meta", m))
    for im in soup.find_all("img"):
        if im.get("alt") and HAN.search(im["alt"]): h.append(("alt", im))
    for a in soup.find_all(attrs={"aria-label": True}):
        if HAN.search(a["aria-label"]): h.append(("aria", a))
    return h

def load(n):
    html = open(f"{ROOT}/gongjeong-{n}.html", encoding="utf8").read()
    html = re.sub(r'<script id="langsw-js">.*?</script>|<style id="langsw-css">.*?</style>|<a class="langsw"[^>]*>.*?</a>|<link rel="alternate" hreflang="en"[^>]*>', '', html, flags=re.S)
    return BeautifulSoup(html, "html.parser")

def items(soup):
    res = []
    for kind, el in heads(soup):
        val = el.string if kind == "title" else el["content"] if kind == "meta" else el["alt"] if kind == "alt" else el["aria-label"]
        res.append((kind, el, val))
    for el in segments(soup):
        res.append(("html", el, el.decode_contents()))
    # SVG 안 글자(차트 라벨)는 맨 뒤에 붙인다 — 앞 번호가 밀리지 않게
    for sv in soup.find_all("svg"):
        for t in sv.find_all(["text", "tspan", "title", "desc"]):
            if not t.find(["tspan"]) and HAN.search(t.get_text()):
                res.append(("html", t, t.decode_contents()))
    return res

def parse(path):
    d = {}; cur = None
    for line in open(path, encoding="utf8").read().split("\n"):
        m = re.match(r"^@@ (\d+)\s*$", line)
        if m: cur = int(m.group(1)); d[cur] = []; continue
        if cur is not None: d[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in d.items()}

def norm(v): return re.sub(r"\s+", " ", v).strip()

def memory():
    """이미 번역한 호들의 (한국어 조각 → 영어) 대응. 같은 문구는 다시 번역하지 않는다."""
    import glob
    tm = {}
    for enp in sorted(glob.glob(f"{ROOT}/en/src/[0-9][0-9].en.txt")):
        n = os.path.basename(enp)[:2]
        ko = parse(f"{ROOT}/en/src/{n}.ko.txt") if os.path.exists(f"{ROOT}/en/src/{n}.ko.txt") else {}
        full = enp.replace(".en.txt", ".en.full.txt")
        en = parse(full if os.path.exists(full) else enp)
        for i, t in en.items():
            if i in ko: tm[norm(ko[i])] = t
    return tm

def main():
    cmd, n = sys.argv[1], sys.argv[2].zfill(2)
    soup = load(n); its = items(soup)
    tm = memory()
    if cmd == "extract":
        if os.path.exists(f"{ROOT}/en/src/{n}.en.txt"): print("already translated"); return
        todo = 0
        with open(f"{ROOT}/en/src/{n}.ko.txt", "w", encoding="utf8") as f:
            for i, (k, el, v) in enumerate(its):
                if norm(v) in tm: continue
                f.write(f"@@ {i}\n{v}\n"); todo += 1
        # 읽기용 축약본: <a ...> 여는 태그를 {A숫자}로 바꿔 둔다 (번역문에도 같은 표기를 쓰면 빌드 때 복원)
        txt = open(f"{ROOT}/en/src/{n}.ko.txt", encoding="utf8").read()
        tags = []
        def rep(m):
            tags.append(m.group(0)); return "<a {A%d}>" % (len(tags) - 1)
        short = re.sub(r"<a [^>]*>", rep, txt)
        open(f"{ROOT}/en/src/{n}.ko.short.txt", "w", encoding="utf8").write(short)
        import json; json.dump(tags, open(f"{ROOT}/en/src/{n}.atags.json", "w"))
        print(len(its), "segments,", todo, "to translate")
        return
    tr = {i: tm[norm(v)] for i, (k, el, v) in enumerate(its) if norm(v) in tm}
    raw = open(f"{ROOT}/en/src/{n}.en.txt", encoding="utf8").read()
    if os.path.exists(f"{ROOT}/en/src/{n}.atags.json"):
        import json; tags = json.load(open(f"{ROOT}/en/src/{n}.atags.json"))
        raw = re.sub(r"<a \{A(\d+)\}>", lambda m: tags[int(m.group(1))], raw)
    open(f"{ROOT}/en/src/{n}.en.full.txt", "w", encoding="utf8").write(raw)
    tr.update(parse(f"{ROOT}/en/src/{n}.en.full.txt"))
    miss = [i for i in range(len(its)) if i not in tr]
    if miss: print("MISSING", miss); sys.exit(2)
    for i, (k, el, v) in enumerate(its):
        t = tr[i]
        if k == "title": el.string = t
        elif k == "meta": el["content"] = t
        elif k == "alt": el["alt"] = t
        elif k == "aria": el["aria-label"] = t
        else:
            el.clear()
            for c in list(BeautifulSoup(t, "html.parser").contents): el.append(c)
    soup.html["lang"] = "en"
    css = soup.new_tag("style"); css["id"] = "en-css"
    css.string = (".hero h1{font-size:clamp(34px,4.6vw,64px)!important;line-height:1.08!important;letter-spacing:-.015em!important}"
                  "body{word-break:normal;overflow-wrap:anywhere}.langsw{position:fixed;top:12px;right:12px;z-index:50;background:#111;color:#ffc400!important;"
                  "font:700 13px/1 'Inter Tight','IBM Plex Sans KR',sans-serif;padding:9px 12px;text-decoration:none;border:1px solid #ffc400}")
    soup.head.append(css)
    sw = BeautifulSoup(f'<a class="langsw" href="../gongjeong-{n}.html" lang="ko" hreflang="ko">한국어</a>', "html.parser")
    soup.body.insert(0, sw)
    js = BeautifulSoup('<script>addEventListener("DOMContentLoaded",()=>{const a=document.querySelector(".langsw");const base=a.getAttribute("href").split("#")[0];const secs=[...document.querySelectorAll("section[id]")];const upd=()=>{let cur="";for(const s of secs){if(s.getBoundingClientRect().top<120)cur=s.id;}a.setAttribute("href",base+(cur?"#"+cur:""));};addEventListener("scroll",upd,{passive:true});upd();});</script>', "html.parser")
    soup.body.append(js)
    lk = BeautifulSoup(f'<link rel="alternate" hreflang="ko" href="https://fablens.github.io/weekly/gongjeong-{n}.html">', "html.parser")
    soup.head.append(lk)
    html = str(soup)
    # 경로 보정: en/ 아래로 내려가므로 상대 경로 앞에 ../
    html = re.sub(r'(src|href)="(?!https?:|data:|#|mailto:|\.\./|/)([^"]+)"', lambda m: f'{m.group(1)}="../{m.group(2)}"', html)
    html = html.replace('url(img/', 'url(../img/')
    html = html.replace('content="https://fablens.github.io/weekly/gongjeong-', 'content="https://fablens.github.io/weekly/en/gongjeong-')
    left = HAN.findall(re.sub(r"<(script|style)[^>]*>.*?</\1>|<!--.*?-->|<a class=\"langsw\".*?</a>", "", html, flags=re.S))
    open(f"{ROOT}/en/gongjeong-{n}.html", "w", encoding="utf8").write(html)
    print("built", n, "hangul left:", len(left))

if __name__ == "__main__": main()
