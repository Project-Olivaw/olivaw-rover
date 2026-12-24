#!/usr/bin/env bash
# Rebuilds every CAD output from params.toml: the assembly STEP, one STEP and one STL per printed
# part, the shell's parts and assembly, CAD_REPORT.md. Needs uv. `./cad.sh --check` runs the checks and writes nothing.
# Then it says whether the ready print files still hold today's parts; ../print/print.sh makes them again (it slices: minutes, needs OrcaSlicer).
set -euo pipefail
cd "$(dirname "$0")"
uv run --python 3.12 --with cadquery --with fonttools --with shapely python build.py "$@"
[[ "${1:-}" == "--check" ]] || python3 ../print/check.py || echo "(the CAD itself is done)"
