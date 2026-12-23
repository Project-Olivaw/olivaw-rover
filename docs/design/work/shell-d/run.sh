#!/usr/bin/env bash
# The Vector shell's colour pictures (Blender, Cycles): the README and manual hero, the exploded view, the sheet.
#   ./run.sh               everything (about 12 minutes)
#   ./run.sh e7 main       only those jobs (e1 to e10, main: hero and panels, exploded)
# Scratch output (meshes, Blender jobs, panels) goes to OUT (default: a temporary folder). Reads the production CAD
# (hardware/cad); writes only pictures (docs/manual/img/*shell-color*.png, shell-exploded.png, e1 to e10.png, docs/design/img/d-sheet.png).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "${HERE}/../../../.." && pwd)"
OUT="${OUT:-$(mktemp -d)}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
uv run --python 3.12 --with cadquery --with fonttools --with shapely python "${HERE}/meshes.py" "${OUT}/mesh"
python3 - "${REPO}/hardware/cad/CAD_REPORT.md" "${OUT}/numbers.json" <<'PY'
import json, re, sys
t = open(sys.argv[1]).read().split("## Shell: Vector", 1)[1]
g = lambda p: re.search(p, t).group(1)
line = (f"Shell {g(r': [*][*](\d+) g[*][*]')} g with both options (budget {g(r'budget 15%, (\d+) g')})   tyre gap {g(r'spinning tyre: \S+ ([\d.]+) mm')} mm   "
        f"{g(r'z = [\d.]+ mm, ([\d.]+) mm under the scan')} mm under the scan plane   Jetson headroom {g(r'top z = [\d.]+ mm\): ([\d.]+) mm')} mm   "
        f"longest part {g(r'longest part is \S+ ([\d.]+) mm')} mm")
json.dump(dict(line=line), open(sys.argv[2], "w"))
PY
python3 "${HERE}/pictures.py" jobs "${OUT}" "${REPO}"
for job in "${OUT}"/job_*.json; do
  name="$(basename "${job}" .json)"
  [[ $# -eq 0 || " $* " == *" ${name#job_} "* ]] || continue
  echo ">> render $(basename "${job}")"
  "${BLENDER}" -b --factory-startup -P "${HERE}/../shell-v2/render_blender.py" -- "${job}" > "${OUT}/$(basename "${job}" .json).log" 2>&1
done
[[ -f "${OUT}/panels/low.png" ]] && uv run --python 3.12 --with pillow python "${HERE}/pictures.py" sheet "${OUT}" "${REPO}"
echo ">> pictures written; scratch in ${OUT}"
