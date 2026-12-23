#!/usr/bin/env bash
# Rebuilds every CAD output from params.toml: the assembly STEP, one STEP and one STL per printed
# part, the shell's parts and assembly, CAD_REPORT.md and the print plates (../print). Needs uv. `./cad.sh --check` runs the checks and writes nothing.
set -euo pipefail
cd "$(dirname "$0")"
uv run --python 3.12 --with cadquery --with fonttools --with shapely python build.py "$@"
[[ "${1:-}" == "--check" ]] || python3 ../print/make.py
