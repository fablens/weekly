#!/usr/bin/env python3
"""히어로 배경(img/p-*.jpg, 직접 만든 이미지)을 WebP로 한 벌 더 만들고, 인라인 배경에 image-set을 덧붙인다.
JPG 선언을 먼저 두므로 image-set을 모르는 브라우저는 JPG를 쓴다. 다시 돌려도 같은 결과. 사용: python3 tools/webp.py
"""
import glob, os, re
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
saved = 0
for j in glob.glob(os.path.join(ROOT, 'img/p-*.jpg')):
    w = j[:-4] + '.webp'
    if not os.path.exists(w):
        Image.open(j).save(w, 'WEBP', quality=78, method=6)
    saved += os.path.getsize(j) - os.path.getsize(w)
old = re.compile(r';background-image:image-set\([^>]*?\)(?=")')
pat = re.compile(r'background-image:url\(((?:\.\./)?img/p-[0-9a-f]{12})\.jpg\)')
for p in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'en/*.html')):
    s = open(p, encoding='utf-8').read()
    s0 = s; s = old.sub('', s)
    # The enclosing HTML style attribute uses double quotes.
    s2 = pat.sub(lambda m: f"background-image:url({m.group(1)}.jpg);background-image:image-set(url({m.group(1)}.webp) type('image/webp'),url({m.group(1)}.jpg) type('image/jpeg'))", s)
    if s2 != s0: open(p, 'w', encoding='utf-8').write(s2)
print(f'webp saved {saved // 1024} KB total')
