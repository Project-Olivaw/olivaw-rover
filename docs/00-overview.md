# 00. Overview

**Designed and simulated. Not built yet.** Every claim in this guide is one of three kinds, and the
text says which: *derived* (worked out on paper in `docs/derivations/`), *simulated* (measured in
`sim/`, on a model whose slip and noise were assumed) or *compiled* (the firmware builds and its
host tests pass). Nothing has been measured on the robot, because there is no robot.

## What it is

A four-wheel skid-steer rover, about 220 mm long, 216 mm wide and 200 mm tall, 2 kg. It is the
successor of the two-motor Olivaw car, which mapped a room with a lidar but had no idea how far it
had driven. The rover adds the missing half:

| The car | The rover |
| --- | --- |
| No encoders: the map was built from scan matching alone | Four quadrature encoders and a gyro, fused in our own EKF |
| L298N driver, duty set by hand | Two BTS7960 drivers, wheel speed in a PI loop |
| One battery for everything | Two rails: motors and microcontroller on one pack, the computer on the other |
| Scans bent while turning | Scans deskewed on the robot with the estimated twist |
| Lidar only | Lidar, plus a depth camera and a Jetson Nano for what comes next |

## How the parts talk

```text
4 encoders ─┐
gyro (I2C) ─┼─▶ ESP32 ── speed PI ──▶ 2 x BTS7960 ──▶ 4 motors
lidar (UART)┘     │
                  ├─ BLE ──▶ phone (olivaw-pilot): drive, emergency stop, telemetry, odometry
                  └─ Wi-Fi / MQTT ──▶ olivaw-hub: scans, odometry, health ──▶ map (olivaw-slam)

Astra Pro ── USB ──▶ Jetson Nano ── Wi-Fi ──▶ runs olivaw-hub on board (optional)
```

The ESP32 and the Jetson share a ground and nothing else. The robot drives, estimates its pose and
publishes scans with the Jetson switched off; the hub can run on a laptop instead.

## What exists today

| Piece | State |
| --- | --- |
| Odometry model, EKF, calibration, PI loop, deskew | Derived, simulated, and implemented twice (Python reference, Rust firmware) with shared fixtures |
| Firmware for the ESP32 | Compiles for the chip; 61 host tests including the safety contract. Never flashed |
| Chassis, decks, lidar tower, camera mount, wheels | CAD in code, checks pass. Never printed |
| Wiring | Diagram and pin map generated and rule-checked. Never wired |
| Assembly manual, tutorial video | Written and drawn from the CAD, with placeholders where footage is missing |
| Depth from the Astra Pro | Not started. Plan in `jetson/README.md` |
| Odometry inside the SLAM, localisation, navigation, exploration | Not started. Path in [07](07-mapping-with-the-hub.md) |

## The roadmap's measurements, and where they will come from

| Roadmap criterion | In simulation | On the robot |
| --- | --- | --- |
| Wheel speed follows its target within 5 percent | 0 percent steady-state error, no overshoot, on a motor 20 percent weaker than modelled | [04](04-encoder-and-motor-bring-up.md) |
| Calibration halves the systematic closure error | 4.09 m to 1.65 m to 0.22 m | [05](05-odometry-calibration.md) |
| EKF closure under half of encoders only, on a closed 4 x 4 m square | 6.5 cm against 43.5 cm | [06](06-the-square-test.md) |
| The filter's covariance is honest | NEES 3.46, inside 1.68 to 4.70 | [06](06-the-square-test.md) |

## Reading order

1. [01 Parts](01-parts.md): what is owned, what to buy, what to measure when it arrives.
2. The [assembly manual](manual/README.md), with [02 Power and wiring](02-power-and-wiring.md) open.
3. [03 Flash](03-flash.md), [04 Encoder and motor bring-up](04-encoder-and-motor-bring-up.md).
4. [05 Odometry calibration](05-odometry-calibration.md), [06 The square test](06-the-square-test.md).
5. [07 Mapping with the hub](07-mapping-with-the-hub.md). [08 Troubleshooting](08-troubleshooting.md) when needed.

Reference: [protocol](protocol.md), [safety](safety.md), [design notes](design.md),
[derivations](derivations/README.md), [papers](papers/README.md).
