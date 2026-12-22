#!/usr/bin/env bash
# Stage C shells of the rover: build and check the three concepts on the real frame, render them.
#   ./run.sh               everything (the renders take most of the time)
#   ./run.sh build         CAD and checks only (report.json per concept in OUT)
#   ./run.sh render a      one concept's CAD, checks and pictures (no lineup)
# Scratch output (STL meshes, reports, Blender jobs, panels) goes to OUT (default: a temporary folder);
# the pictures go to ../../img/v2-*.png. Nothing in hardware/ is written.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${OUT:-$(mktemp -d)}"
IMG="${HERE}/../../img"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
PY=(uv run --python 3.12 --with cadquery --with fonttools --with shapely --with pillow python)
MODE="${1:-all}"
WHICH=("${@:2}")
[[ ${#WHICH[@]} -eq 0 ]] && WHICH=(a b c)
for c in "${WHICH[@]}"; do
  echo ">> concept ${c}"
  "${PY[@]}" "${HERE}/assemble.py" "concept_${c}" "${OUT}/${c}" | tail -4
done
[[ "${MODE}" == "build" ]] && { echo ">> reports in ${OUT}"; exit 0; }
"${PY[@]}" "${HERE}/pictures.py" jobs "${OUT}" "${IMG}" "${WHICH[@]}"
for job in "${OUT}"/job_*.json; do
  echo ">> render $(basename "${job}")"
  "${BLENDER}" -b --factory-startup -P "${HERE}/render_blender.py" -- "${job}" > "${OUT}/$(basename "${job}" .json).log" 2>&1
done
"${PY[@]}" "${HERE}/pictures.py" sheets "${OUT}" "${IMG}" "${WHICH[@]}"
echo ">> pictures in ${IMG}, reports in ${OUT}"
