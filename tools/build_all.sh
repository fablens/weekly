#!/bin/bash
# 공정한 시선 전체 재생성 + 점검. 사용: bash tools/build_all.sh [새 호 번호...]
#  새 호가 있으면 먼저 영어판을 만든다(en/src/NN.en.txt 필요). 순서가 중요하다.
set -e
cd "$(dirname "$0")/.."
for n in "$@"; do python3 tools/en_build.py build "$n"; done
for s in common figs interact photos corners site_data related index_build collect_pages dash_pages about_page process_map stories distance signals calendar_page yield_calc print_style webp seo reading_design; do
  printf '%-14s' "$s"; python3 tools/$s.py | tail -1
done
python3 tools/check.py
