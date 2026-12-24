#!/usr/bin/env bash
# Every check of this repository, in the order a mistake is cheapest to find. Green before anything
# is called done. Nothing here needs the robot: it does not exist yet.
#   scripts/verify.sh           everything
#   scripts/verify.sh --quick   skip the CAD rebuild check and the ESP32 build
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
QUICK=${1:-}
step() { printf '\n== %s\n' "$1"; }

step "Simulator: lint and tests (derivation numbers, roadmap criteria)"
cd "$ROOT/sim"
uv sync -q
uv run ruff check src tests
uv run pytest -q

step "Generated files are current (params -> firmware constants, fixtures, pin map)"
uv run rover codegen >/dev/null
uv run rover fixtures >/dev/null
uv run python ../hardware/schematics/pinmap.py
cd "$ROOT"
git diff --exit-code --stat -- firmware/rover-params fixtures hardware/schematics/pin-map.md

step "Firmware, host: format, lints, tests (safety contract included)"
cd "$ROOT/firmware"
cargo fmt --all --check
cargo clippy --workspace --all-targets -q -- -D warnings
cargo test --workspace -q 2>&1 | grep -E "^test result|FAILED|panicked|error" | awk '{ok+=$4; bad+=$6} /FAILED|panicked|error/ {print; fail=1} END {printf "host tests: %d passed, %d failed\n", ok, bad; exit (bad>0||fail)}'

if [ "$QUICK" = "--quick" ]; then
  step "Skipped with --quick: ESP32 build, CAD checks"
elif [ -f "$HOME/export-esp.sh" ]; then
  step "Firmware, ESP32: format, lints and release build (compiled only, never flashed)"
  cd "$ROOT/firmware/rover-fw"
  # shellcheck disable=SC1091
  . "$HOME/export-esp.sh" >/dev/null 2>&1
  cargo fmt --check
  (cd ../rover-board && cargo fmt --check)
  cargo clippy --release -q -- -D warnings
  cargo build --release -q
  ls -l ../target-xtensa/xtensa-esp32-none-elf/release/rover-fw | awk '{printf "rover-fw ELF: %d bytes\n", $5}'
else
  step "ESP32 build SKIPPED: no ~/export-esp.sh (install with espup)"
fi

if [ "$QUICK" != "--quick" ]; then
  step "CAD: interference, bed size, lidar view, mass and balance"
  "$ROOT/hardware/cad/cad.sh" --check 2>&1 | grep -v -i warn
fi

step "Print files: every part of the CAD, today's STLs, the pauses"
python3 "$ROOT/hardware/print/check.py"

step "Repository rules: file length, no placeholders, no emojis"
cd "$ROOT"
long=$(git ls-files -- '*.rs' '*.py' '*.ts' '*.tsx' '*.sh' ':!:docs/manual/tools/kit_*' | grep -v -e 'rover-params/src/lib.rs' | xargs wc -l | awk '$2 != "total" && $1 > 330 {print}')
[ -z "$long" ] || { echo "files over 330 lines:"; echo "$long"; exit 1; }
if git ls-files -- '*.md' '*.py' '*.rs' '*.toml' ':!:scripts/verify.sh' | xargs grep -n -E '\bTODO\b' ; then echo "placeholders left"; exit 1; fi
if git ls-files -- '*.md' '*.py' '*.rs' '*.toml' '*.ts' '*.tsx' | xargs perl -ne 'if (/[\x{1F300}-\x{1FAFF}\x{2600}-\x{27BF}]/) { print "$ARGV:$.: $_"; $f=1 } END { exit($f ? 1 : 0) }' -CSD; then :; else echo "emojis found"; exit 1; fi
echo "rules hold"

if [ -d "$ROOT/video/node_modules" ]; then
  step "Video: storyboard in sync, TypeScript strict, docs current"
  (cd "$ROOT/video" && pnpm -s verify)
fi

printf '\nverify: all green (designed, simulated and compiled; not built, not flashed)\n'
