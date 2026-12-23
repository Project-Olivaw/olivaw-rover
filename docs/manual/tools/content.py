"""The manual's text, first half: how it works, parts, fit tests, preparation.
content_build.py holds the build steps. See build_docs.py for the block types."""
# key -> (label, picture name or M3 screw length in mm)
CATALOG = {
    "M3x6": ("M3 x 6", 6), "M3x8": ("M3 x 8", 8), "insert": ("M3 insert", "insert"),
    "m25x6": ("M2.5 x 6 screw", "part-m25"), "m25x8": ("M2.5 x 8 screw", "part-m25"), "nut": ("M3 nut", "part-nut"),
    "chassis": ("chassis", "part-chassis"), "mount": ("motor mount", "part-mount"), "post": ("deck post", "part-post"),
    "upper": ("upper deck", "part-upper"), "tower": ("lidar tower", "part-tower"), "abase": ("camera base", "part-abase"),
    "cradle": ("camera cradle", "part-cradle"), "wheel": ("wheel", "part-wheel"), "tyre": ("tyre (TPU)", "part-tyre"),
    "fit_shaft": ("fit_shaft", "part-fit-shaft"), "fit_face": ("fit_face", "part-fit-face"),
    "motor": ("JGA25-370 motor", "part-motor"), "bts": ("BTS7960 driver", "part-bts"), "carrier": ("ESP32 carrier board", "part-carrier"),
    "battery": ("3S LiPo 2200 mAh", "part-battery"), "buck": ("5 V 9 A converter", "part-buck"), "jetson": ("Jetson Nano", "part-jetson"),
    "lidar": ("RPLIDAR C1", "part-lidar"), "astra": ("Astra Pro", "part-astra"), "switch": ("power switch", "part-switch"),
}

BLOCKS = [
    ("h", "How this manual works"),
    ("warn", "This robot has **not been built yet**. The manual was written from the CAD, before the first print, to find "
             "mistakes on paper. Sizes of bought parts come from seller pages and data sheets. Print the two fit tests "
             "first, measure what the list in [`hardware/bom.md`](../../hardware/bom.md) marks `[measure]`, and expect to correct this manual while you build."),
    ("p", "Three small builds, then they go together. Do them in this order."),
    ("img", "map", 0.62),
    ("table", ["", "Build", "What you make"], [
        ["**A**", "Drive units", "four times: a motor in its mount with a wheel"],
        ["**B**", "Lower deck", "the chassis on the four drive units, with drivers, ESP32, batteries and switches"],
        ["**C**", "Upper deck", "Jetson, lidar on its tower, camera on its tilting cradle"],
        ["**D**", "Together", "upper deck onto the posts, then the wiring"]]),
    ("p", "In every picture the **coloured** parts are the ones you add in that step. **Pale** parts are already "
          "there. A blue arrow shows the way a part goes on."),
    ("screws",),
    ("note", "**Green** screws in the pictures are M2.5 (lidar and Jetson). Yellow cylinders are heat-set inserts."),
    ("img", "hero-side", 0.8),

    ("h", "Parts"),
    ("p", "Printed parts, by spool. **White PETG** (the Rapid PETG, still on its way; black PETG prints the same parts): "
          "chassis, upper deck and lidar tower. **Black PETG**: posts, motor mounts, camera base and cradle, `fit_face`. "
          "**Orange PLA+**: wheels and `fit_shaft`. **Black TPU 95A**: tyres. 0.2 mm layers, 4 walls, 30 % gyroid "
          "(tyres: 3 walls, 15 %). No part needs supports in the orientation of the files in "
          "[`hardware/cad/stl`](../../hardware/cad/stl) except the **camera cradle**: turn supports on for its two ledges. Every part fits a 200 x 200 mm bed."),
    ("parts", [(1, "chassis"), (4, "mount"), (4, "post"), (1, "upper"), (1, "tower"), (1, "abase"), (1, "cradle"), (4, "wheel"), (4, "tyre")]),
    ("p", "Bought parts. The full list, with what is owned and what is still to buy, is in [`hardware/bom.md`](../../hardware/bom.md). "
          "The Jetson is not owned yet: the plan is a Jetson Orin Nano Super, whose hole pattern and power input differ from the "
          "Nano drawn here `[measure]`."),
    ("parts", [(4, "motor"), (2, "bts"), (1, "carrier"), (2, "battery"), (1, "buck"), (1, "jetson"), (1, "lidar"), (1, "astra"), (2, "switch")]),
    ("table", ["Hardware", "Count", "Where"], [
        ["M3 x 6", "8", "motors to their mounts (the gearbox holes are 4.5 mm deep: nothing longer)"],
        ["M3 x 8", "42", "8 chassis to mounts, 4 wheel clamps, 8 posts, 4 tower, 2 camera base, 4 cradle, 12 boards"],
        ["M3 nut", "4", "one in each wheel hub"],
        ["M3 heat-set insert, 4.6 x 5.7 mm", "26", "8 mounts, 8 posts, 4 tower, 2 camera base, 4 cradle"],
        ["M2.5 x 6", "4", "lidar (its holes are 4 mm deep: nothing longer)"],
        ["M2.5 x 8", "4", "Jetson into the printed standoffs"],
        ["Hook-and-loop strap, 20 mm", "3", "two batteries, one camera"]]),
    ("p", "Tools: Fanttik T1 Max soldering iron (inserts and wiring) with lead-free Sn99.3Cu0.7 solder, 0.8 mm (it melts "
          "at 227 °C: tip at about 350 °C), AstroAI multimeter, VCELINK wire stripper, HiLetgo logic analyser (encoder "
          "channels), 2 mm and 2.5 mm hex keys, side cutters, tape measure."),

    ("h", "Fit tests"),
    ("p", "Two small prints prove the two fits everything hangs on. They take 15 minutes and save a wheel or a mount."),
    ("img", "fit", 0.62),
    ("table", ["Print", "Try", "It is right when", "If not"], [
        ["`fit_shaft` (PLA+)", "Push it onto a motor shaft, flat to flat. Drop an M3 nut into the slot and turn an M3 x 8 in from the side.",
         "it slides on by hand with no play you can feel, and the screw clamps it", "change `d_bore_clearance_mm` in `hardware/params.toml`, run `hardware/cad/cad.sh`"],
        ["`fit_face` (PETG)", "Hold it on the gearbox face and put both M3 x 6 in.",
         "the boss sits in the middle hole, both screws start by hand and their heads sink below the surface",
         "measure the hole spacing and the boss; change `face_hole_spacing_mm` or `boss_diameter_mm`"]]),

    ("h", "Before you build"),
    ("p", "**Inserts.** 26 of them, all M3. Soldering iron at 230 °C for PETG, press straight, stop flush. "
          "Mounts: two from the top. Posts: one in each end. Tower: one in the foot of each leg. Camera base: two from below. "
          "Cradle: two in the outer face of each lug."),
    ("img", "inserts", 0.6),
    ("p", "**Electronics on the bench.** Solder and test the electronics loose on the table before anything is screwed down:"),
    ("table", ["Do", "Guide", "You are ready when"], [
        ["Build the carrier board and the two dividers", "[02 Power and wiring](../02-power-and-wiring.md)", "the multimeter shows 5.0 V after the small converter and under 3.3 V on both divider taps"],
        ["Flash the firmware", "[03 Flash](../03-flash.md)", "the console prints `ble: advertising as OLIVAW-ROVER` and no `imu: not found` line"],
        ["Turn each wheel by hand, then run each side", "[04 Encoder and motor bring-up](../04-encoder-and-motor-bring-up.md)", "all four counts go up when rolling forward and each side follows a speed command"]]),
    ("p", "What turning a wheel by hand does: each motor's Hall encoder gives two channels a quarter of a cycle apart, the "
          "ESP32 counts every edge of both, and one count is 0.122 mm of tyre. The logic analyser shows the same two channels."),
    ("img", "fig-encoder", 0.72),
    ("warn", "LiPo packs. Fuse each pack within 10 cm of its plug, and never leave a pack charging alone. The firmware refuses to drive below 9.9 V on the motor pack; nothing protects the pack from the "
             "Jetson, so the health frame's compute-battery warning is the only alarm. Add a cell alarm to each balance plug."),
]
