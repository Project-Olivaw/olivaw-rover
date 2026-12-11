# Jetson Nano on the rover

**Nothing on this page was run.** The Jetson has not been powered on this robot, the Astra Pro has
not arrived on the bench, and there is no code in this folder on purpose: code that was never
executed does not belong here. This is the setup plan, with the source of each step.

The rover does not need the Jetson to drive, estimate its pose or publish scans. The Jetson's jobs
are to run the hub on board (so the robot maps without a laptop) and, later, to read the camera.

## 1. System image

The original Jetson Nano developer kit ends at JetPack 4.6.x (L4T 32.7, Ubuntu 18.04). Follow
NVIDIA's guide: <https://developer.nvidia.com/embedded/learn/get-started-jetson-nano-devkit>.
A microSD card of 32 GB or more. Do the first boot on a bench supply or the barrel jack, with a
screen and keyboard, and set up Wi-Fi and SSH there.

`[measure]`: which carrier revision it is (A02 or B01) and whether it has a Wi-Fi card. The
developer kit ships without one.

## 2. Power

- Fit the **J48 jumper**: it selects the barrel jack (J25) over the micro-USB socket. Without it the
  barrel jack does nothing.
- Barrel plug 5.5 x 2.1 mm, centre positive, from the 5 V 9 A converter on the compute rail.
- Before plugging the Jetson in, measure 5.0 to 5.2 V at the plug. After, with the camera
  streaming, the 5 V pins of the 40-pin header must stay above 4.75 V.
- The compute pack has no automatic cut-off. Shut the Jetson down (`sudo shutdown -h now`) before
  switching the rail off, and before the pack reaches 10 V. The ESP32 reports that voltage in the
  health frame ([protocol](../docs/protocol.md)).

Source: Jetson Nano Developer Kit User Guide, power section (link in `hardware/bom.md`).

## 3. Connections

| Device | Connects to | Notes |
| --- | --- | --- |
| Astra Pro | A USB port of the Jetson | USB 2.0, under 2.4 W |
| Lidar | **The ESP32**, not the Jetson | As on the car: the ESP32 deskews and publishes the scans. The hub can also read an RPLIDAR on its own USB (`--lidar`), which needs a USB adapter and gives up the deskew |
| ESP32 | Nothing | They talk through the MQTT broker over Wi-Fi |

## 4. The hub on board

`olivaw-hub` is one Rust binary with an embedded MQTT broker. The plan:

```sh
# on the Jetson: install Rust with rustup, clone olivaw-hub and its sibling repositories, then
cargo run --release
```

and point the rover's `MQTT_HOST` at the Jetson's address. Not tried: whether the hub builds on
Ubuntu 18.04 for aarch64 and how much of the Nano's 4 GB the build needs are open. Until that is
known, run the hub on a laptop ([07](../docs/07-mapping-with-the-hub.md)): the rover does not care
where the broker is.

## 5. The camera

**Colour.** The Astra Pro's colour camera is a standard USB video device (UVC). It should appear as
a `/dev/video*` node with no driver from the vendor; `v4l2-ctl --list-devices` (package
`v4l-utils`) lists it. Resolution and frame rates: `[measure]`, the documents found do not agree.

**Depth.** The depth stream speaks the OpenNI 2 protocol. Orbbec's current SDK (v2) does not list
the Astra Pro; the older OpenNI-based SDK does. This project's rule is no vendor SDK on the robot,
so the plan is a small Rust driver, in this order:

1. Record raw USB traffic and depth frames from the camera once, on any machine where the OpenNI
   tools run, and store them as **fixtures**.
2. Write the decoder against the fixtures, on the host, with tests.
3. Only then talk to the device.

That is future work with no start date. Reading for it is under "Open-source projects" in
[`docs/papers/README.md`](../docs/papers/README.md).

## What to write here after the first power-on

The carrier revision, the idle and peak current of the compute rail, the voltage at the header
under load, whether the hub builds, the video modes the camera really offers.
