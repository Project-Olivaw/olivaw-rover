# CLAUDE.md: olivaw-rover

Project Olivaw P2: the four-wheel mapping rover. **Designed and simulated, not built.** Keep that
sentence true everywhere: do not write "measured", "works" or "tested on the robot" until it is.

## Rules of this repository

- `hardware/params.toml` is the only place a number is typed. After changing it:
  `cd sim && uv run rover codegen && uv run rover fixtures`, then `hardware/cad/cad.sh`, then
  `scripts/verify.sh`.
- `firmware/rover-params/src/lib.rs`, `fixtures/*.json`, `hardware/schematics/pin-map.md`,
  `hardware/cad/CAD_REPORT.md`, `hardware/cad/shell-fasteners.json`, `docs/manual/README.md` and
  `docs/manual/steps.json` are generated, and so are the `.3mf` files, `PRINT.md` and `*.json` in `hardware/print/`. Do not edit them. What to print,
  with which care, is `hardware/print/print.toml`.
- The Vector shell (`hardware/cad/shell/`) is a variant: `[shell] fitted` in `params.toml`,
  false by default. The bare frame must stay buildable without it.
- Derive before coding: a change to the odometry, the EKF, the calibration, the PI loop or the
  deskew starts in `docs/derivations/`, with a worked number that a test then asserts.
- Python (`sim/`) is the reference; the Rust crates must reproduce its fixtures.
- Firmware: unsafe code is forbidden in library crates by the workspace lints, no `unwrap` outside tests, units in names,
  files around 300 lines. Every safety rule in `docs/safety.md` has a test in
  `firmware/rover-core/tests/` (`safety.rs`, `holding.rs`, `slip.rs`); add the test with the rule.
- Never edit `olivaw-fw`, `lazaro` or any other repository from here. Their crates are path
  dependencies.
- Files whose first line says "Olivaw makerkit file" belong to `olivaw-makerkit`; change them there.
- Anything about a bought part that was not measured carries `[measure]`.
- No emojis. English. pnpm and TypeScript strict in `video/`. Commits as Youngermaster, no AI
  attribution, branch `master`.

## Commands

```sh
scripts/verify.sh                         # everything; --quick skips the ESP32 build and the CAD
cd sim && uv run pytest                   # derivation numbers and roadmap criteria
cd firmware && cargo test --workspace     # host tests
cd firmware/rover-fw && . ~/export-esp.sh && cargo build --release
hardware/cad/cad.sh                       # rebuild STEP, STL, report; says if the print files are out of date
hardware/print/print.sh                   # the ready OrcaSlicer files and PRINT.md, from print.toml (slices every bed)
python3 hardware/print/check.py           # print.toml and the beds against the CAD
docs/design/work/shell-d/run.sh           # Blender: hero, exploded view, chapter E's step pictures
cd docs/manual && LATEX_IMAGE=cv-latex-es ./build.sh    # needs Docker
cd video && pnpm verify
```

## Things that will bite

- The ESP32 build needs `firmware/rover-fw/ld/rom-bt-esp32.x` (three ROM symbols). Remove it when
  the esp crates are bumped past esp-rom-sys 0.1.6.
- The esp crate versions are pinned as a set. Bump all of them together or none.
- The encoder yaw rate is deliberately not fused while moving (derivation 02). Do not "fix" it.
- The drive command is a speed on this robot, a duty on the car.
