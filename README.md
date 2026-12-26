<a href="https://github.com/Project-Olivaw"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/olivaw-lockup-project-dark.png">
  <img src="docs/brand/olivaw-lockup-project-light.png" alt="Project Olivaw" width="300">
</picture></a>

# Olivaw Rover

> A four-wheel skid-steer robot that knows how far it has driven: four encoders and a gyro fused in
> our own EKF, calibrated from data, under a lidar, a depth camera and a Jetson Nano. The successor
> of the two-motor Olivaw car, built to make mapping measurable.

![Olivaw Rover with the optional Vector shell, a render of the CAD](docs/manual/img/hero-shell-color.png)

Drawn with the optional **Vector shell** (chapter E of the manual; the bare frame below it stays the
default, `[shell] fitted = false` in `hardware/params.toml`). The bare robot:
[docs/manual/img/hero.png](docs/manual/img/hero.png).

Part of [Project Olivaw](https://github.com/Project-Olivaw) ([brand](https://github.com/Project-Olivaw/.github/blob/main/brand/README.md)), roadmap project P2.

**Status: designed and simulated. Not built yet.** The CAD passes its checks and has never been
printed. The firmware compiles for the ESP32, its 61 host tests pass, and it has never been
flashed. Every odometry result below comes from a simulator whose slip was assumed. Sizes of bought
parts are from seller pages and are marked `[measure]`.

## What the simulation says

| Question | Answer in simulation | How it will be measured |
| --- | --- | --- |
| Does calibration remove the systematic odometry error? | 4.09 m to 0.22 m on the UMBmark square | [docs/05](docs/05-odometry-calibration.md) |
| Does fusing the gyro help on a closed 4 x 4 m square? | Closure 6.5 cm against 43.5 cm with encoders alone | [docs/06](docs/06-the-square-test.md) |
| Does it stay where it stops on a slope? | Up to about 8.7 degrees. On 15 degrees with the link dead it creeps at 19 mm/s instead of rolling away | [docs/safety.md](docs/safety.md) |
| Does it notice wheels that slip? | If the gyro contradicts them, within about 450 mm of rim travel. Not when all four spin straight ahead | [docs/04](docs/04-encoder-and-motor-bring-up.md) |
| Does the wheel speed follow its target? | No overshoot, no steady-state error on a motor 20 percent weaker than modelled | [docs/04](docs/04-encoder-and-motor-bring-up.md) |

![Square test, simulation](docs/images/square-test.png)

## Building one

**[Assembly manual](docs/manual/README.md)** ([PDF](docs/manual/olivaw-rover-assembly-manual.pdf)):
every step with a picture, written before the first build. **[Tutorial video](video/README.md)**:
a draft with placeholders where footage will go. Start with the
[overview](docs/00-overview.md) and the [parts](docs/01-parts.md). Owned now: the ESP32, the
four motors, both drivers, the lidar, the depth camera and the IMU; the two 3S packs are on the way.
**Still to buy:** the Jetson itself (planned: an Orin Nano Super, whose holes and power input are
not the Nano's drawn here `[measure]`), its 5 V 9 A converter, and the small parts in
[`hardware/bom.md`](hardware/bom.md): switches, fuses, a capacitor, resistors, straps, M3 screws
and inserts, standoffs for the drivers.

**The Vector shell** is optional and comes after bring-up: 48 printed pieces (a hull that falls to the
back, a swept visor over the camera, a sharp glacis on a flexible splitter, pitched wings that are the
battery doors, turbine hub caps, raised "OLIVAW ROVER" and "PROJECT OLIVAW | P2" plates), about 303 g by the
CAD's estimate with its two options (an OLED eye, a droid voice). Ready files for each spool:
[`hardware/print/PRINT.md`](hardware/print/PRINT.md). Design, checks and open points:
[`docs/design/2026-12-redesign-d.md`](docs/design/2026-12-redesign-d.md).

![The Vector shell, exploded](docs/manual/img/shell-exploded.png)

## Print it

Open a file from [`hardware/print/`](hardware/print/PRINT.md) in OrcaSlicer, slice, upload, print. The settings are inside, for a
Creality Ender-3 V3 KE. [PRINT.md](hardware/print/PRINT.md) lists the beds in order, test pieces first. Sliced, not printed yet.

## Where things are

| Path | What |
| --- | --- |
| [`hardware/params.toml`](hardware/params.toml) | Every dimension, pin and constant: the one source of truth |
| [`hardware/bom.md`](hardware/bom.md) | Parts owned, in transit, to buy; power budget per rail |
| [`hardware/cad/`](hardware/cad/CAD_REPORT.md) | CAD in code (CadQuery): assembly STEP, STEP and STL per part, checks report; the shell in `shell/` |
| [`hardware/print/`](hardware/print/PRINT.md) | Ready OrcaSlicer files, one per bed, in the order to print |
| [`hardware/schematics/`](hardware/schematics/pin-map.md) | Generated wiring diagrams and the rule-checked pin map |
| [`firmware/`](firmware/README.md) | Rust: host-tested `no_std` crates, the safety contract, the ESP32 binary |
| [`sim/`](sim/README.md) | Python: the simulator, the reference estimators, calibration, experiments |
| [`fixtures/`](fixtures) | Numbers shared by the Python reference and the Rust tests |
| [`docs/derivations/`](docs/derivations/README.md) | Odometry, EKF, calibration, PI loop, deskew, quadrature: derived, with worked numbers |
| [`docs/`](docs/00-overview.md) | The guide, 00 to 08; [protocol](docs/protocol.md), [safety](docs/safety.md), [design notes](docs/design.md), [papers](docs/papers/README.md) |
| [`docs/manual/`](docs/manual/README.md) | Assembly manual: Markdown, PDF, pictures and the scripts that draw them |
| [`jetson/`](jetson/README.md) | Setup plan for the Jetson Nano and the camera |
| [`video/`](video/README.md) | The tutorial video as a Remotion project |
| [`scripts/verify.sh`](scripts/verify.sh) | Every check; green before anything is called done |

## Check everything

```sh
scripts/verify.sh
```

Needs `uv`, Rust, and for the ESP32 build the Espressif toolchain (`espup`). The repositories
`olivaw-fw` and `lazaro` must sit next to this one: the firmware reuses their crates by path.

## What it reuses

The car's drive protocol, telemetry, lidar pump, battery monitor and safety-tested drive controller
(`olivaw-fw`), Lázaro's IMU driver, the hub and the phone app unchanged. The rover adds an odometry
frame and a health frame next to the car's ([protocol](docs/protocol.md)).

## Licence and credit

You may build it, change it, share it and sell it, under the [CERN Open Hardware Licence v2, permissive](LICENSE). In short, the licence itself decides:

- **Keep the credit.** The [`NOTICE`](NOTICE) stays with copies and with changed versions, and you add a line that says what you changed and when.
- **Products too.** Whoever gets a product made from this must be able to find that notice: on the product's page, in its manual or on the box.

The line to copy:

> Based on Olivaw Rover by Juan Manuel Young Hoyos, Project Olivaw: https://github.com/Project-Olivaw/olivaw-rover

If you post a video or a remix, please put the line where people see it.

## Author

Juan Manuel Young Hoyos · [@Youngermaster](https://github.com/Youngermaster)
