# 03. Flash

The firmware compiles for the ESP32 and has never been flashed: the first person to run these
commands on the real board is finding out whether it boots.

## Toolchain

The ESP32 is an Xtensa chip, so it needs Espressif's Rust toolchain.

```sh
cargo install espup espflash
espup install                # writes ~/export-esp.sh
. ~/export-esp.sh            # in every new shell
```

The repository must sit next to `olivaw-fw` and `lazaro`: the firmware reuses the car's drive,
protocol, battery and lidar crates and Lázaro's IMU driver by path.

## Credentials

Wi-Fi is optional. Without it the robot drives over Bluetooth and publishes nothing.

```sh
cd firmware/rover-fw
cp secrets.example.toml secrets.toml      # ignored by git
```

Fill in the Wi-Fi name and password and the address of the machine that runs `olivaw-hub`
([07](07-mapping-with-the-hub.md)). An empty `WIFI_SSID` leaves the radio's Wi-Fi side off.

## Build and flash

Unplug the 5 V wire from VIN, plug in USB, then:

```sh
cd firmware/rover-fw
. ~/export-esp.sh
cargo run --release          # builds, flashes with espflash, opens the serial monitor
```

Expected on the console (from the log lines in the source, not from a run):

```text
rover-fw 0.1.0 starting as OLIVAW-ROVER
imu: <chip name> at 0x68
control: 50 Hz, speed cap 1000 per-mille
ble: advertising as OLIVAW-ROVER
t=5s motor 11800 mV 70% compute 0 mV duty L0 R0 ...
```

`imu: not found` means the robot will still drive, on encoders alone and capped at 30 percent
speed, with the IMU fault bit set. A compute pack that reads 0 mV is a divider that is not wired
yet; it does not stop anything.

## Drive it

In the olivaw-pilot app: Settings, device name `OLIVAW-ROVER`. The app's joystick sends the same
`left,right` per-mille frames as for the car. On the rover 1000 means 500 mm/s at the wheels, not
full duty, and the app's "max duty" slider is a speed cap. The app does not show the rover's
odometry and health frames yet; they are on the serial console and on MQTT ([protocol](protocol.md)).

## What is different from the car's firmware

- Lidar and uplink are always compiled in; there are no cargo features to choose.
- The esp-hal 1.2 crate set (the one Lázaro and Sesame use), not the car's 1.1.
- `firmware/rover-fw/ld/rom-bt-esp32.x` supplies three Bluetooth ROM addresses that this crate set's
  ROM table lacks. They are copied from Espressif's newer `esp-rom-sys` release. Without the file
  the firmware does not link. Whether Bluetooth then works on the chip is the first thing to find
  out, and `docs/08-troubleshooting.md` has the fallback.

## Checks without a board

```sh
scripts/verify.sh            # host tests, lints, the ESP32 build, CAD checks
```
