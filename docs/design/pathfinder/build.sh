#!/usr/bin/env bash
# Stage B of the 2026-12 redesign: draws the Pathfinder shell on the robot into ../img
# (pathfinder-front, -side, -top, -rear, -pose). The shell itself is built and checked by
# hardware/cad/cad.sh; this only makes the pictures. Needs uv.
set -euo pipefail
cd "$(dirname "$0")"
OUT="${OUT:-$(mktemp -d)}"
uv run --python 3.12 --with cadquery --with fonttools --with shapely python make.py "$OUT"
uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy \
  python render.py "$OUT" ../img
echo ">> pictures in docs/design/img/pathfinder-*.png"
