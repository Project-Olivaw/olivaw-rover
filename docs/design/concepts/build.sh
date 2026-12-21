#!/usr/bin/env bash
# Stage A of the 2026-12 redesign: builds the three shell concepts around the real mechanism, runs
# their checks and draws the pictures into ../img. Writes nothing outside docs/design (the STEP
# files and the JSON numbers go to a temporary folder unless OUT is set). Needs uv.
#   ./build.sh            all three concepts
#   ./build.sh a          one concept (no contact sheet)
set -euo pipefail
cd "$(dirname "$0")"
OUT="${OUT:-$(mktemp -d)}"
IDS=("${@:-a b c}")
read -r -a IDS <<< "${IDS[*]}"
for id in "${IDS[@]}"; do
  uv run --python 3.12 --with cadquery --with shapely python make.py "$id" "$OUT"
done
uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy \
  python render.py "$OUT" ../img "${IDS[@]}"
uv run --python 3.12 --with cadquery --with shapely python stroke.py
echo ">> numbers in ${OUT}/<id>.json, pictures in docs/design/img"
