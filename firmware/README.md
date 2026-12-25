# Firmware

Rust, `no_std`. **Compiles for the ESP32 and passes its host tests. Never flashed.**

```sh
cargo test --workspace                 # here: everything that does not need the chip
cd rover-fw && . ~/export-esp.sh && cargo build --release
```

| Crate | Runs on | What |
| --- | --- | --- |
| `rover-params` | host, chip | Constants generated from `hardware/params.toml`. Do not edit |
| `rover-encoder` | host, chip | Quadrature table, counter wrap, windowed speed (derivation 06) |
| `rover-odometry` | host, chip | Skid-steer dead reckoning (derivation 01) |
| `rover-ekf` | host, chip | Six-state EKF (derivation 02) |
| `rover-control` | host, chip | Feed-forward and PI wheel-speed loop, one share for both sides on a low pack (derivation 04) |
| `rover-deskew` | host, chip | Scan deskew (derivation 05) |
| `rover-bts7960` | host, chip | The driver over `embedded-hal` traits: drive, coast, brake |
| `rover-proto` | host, chip | Odometry and health frames (docs/protocol.md) |
| `rover-core` | host, chip | One control tick: encoders, estimator, watchdog, faults, speed loops. The safety contract's tests live here |
| `rover-sitl` | host | The control tick behind stdin and stdout, one JSON line each way, for the simulation in `olivaw-twin` |
| `rover-board` | chip | Pins and peripherals of the ESP32 DevKit V1; refuses to build if it disagrees with the pin map |
| `rover-fw` | chip | The binary: tasks for control, power, telemetry, BLE, lidar, Wi-Fi and MQTT |

Reused by path, unchanged: `olivaw-drive`, `olivaw-proto`, `olivaw-battery`, `olivaw-lidar-pump`
(from `olivaw-fw`) and `lazaro-imu` (from `lazaro`). Those repositories must sit next to this one.

The host workspace is the nine library crates and `rover-sitl`. `rover-board` and `rover-fw` are outside it because
they build only for `xtensa-esp32-none-elf`, with their own target directory.

Crate set: esp-hal 1.2.2, esp-rtos 0.4.0, esp-radio 1.0.0-beta.1, trouble-host 0.7.0,
embassy-net 0.9.1, rust-mqtt 0.5.1, pinned exactly in `rover-fw/Cargo.toml`. One linker fragment,
`rover-fw/ld/rom-bt-esp32.x`, supplies three Bluetooth ROM symbols this set lacks; the file
explains where the addresses come from.

Flashing and first run: [`docs/03-flash.md`](../docs/03-flash.md).
