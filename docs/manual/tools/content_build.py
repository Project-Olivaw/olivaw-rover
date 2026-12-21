"""The manual's text, second half: the build steps and the first run."""
BLOCKS = [
    ("h", "A  Drive units"),
    ("p", "Build this four times. The four are identical: the right-hand ones are the same parts turned around."),
    ("step", "A1", "Motor into its mount", "x 4", [(1, "mount"), (1, "motor"), (2, "M3x6")], "a1",
     "The gearbox goes between the two pads, shaft through the middle hole, until its face lies flat on the plate. "
     "Turn the motor so the encoder cable leaves **towards the pads** (up, when the robot stands). Two M3 x 6 from the outside. "
     "Right when: the screw heads are below the surface and the shaft turns as freely as before.", 6.5),
    ("step", "A2", "Tyre onto the wheel", "x 4", [(1, "wheel"), (1, "tyre")], "a2",
     "Stretch the TPU band over the rim until it sits between the two lips. The hole in the rim is for the screwdriver "
     "of step A3, so do A3 first if the tyre is hard to pull back. Right when: the tyre does not turn on the rim by hand; "
     "if it does, a drop of cyanoacrylate under it.", 6.0),
    ("step", "A3", "Wheel onto the shaft", "x 4", [(1, "M3x8"), (1, "nut")], "a3",
     "Slide the nut into the slot of the hub from the open side. Turn the shaft until its flat faces the screw hole, push the wheel on "
     "until it stops 1 mm from the mount, and tighten the M3 x 8 through the nut onto the flat. "
     "Right when: the wheel does not rub on the mount and cannot be pulled off.", 6.5),
    ("note", "The shaft sits only about 6 mm deep in the hub `[measure]`. If a wheel works loose in the first hour of driving, "
             "that is the first thing to redesign: tell the repository."),

    ("h", "B  Lower deck"),
    ("step", "B1", "Chassis onto the four drive units", "", [(1, "chassis"), (8, "M3x8")], "b1",
     "Stand the four units on the table, wheels out. Lower the chassis onto the pads: the two tabs with the big holes are the "
     "**back**. Feed each motor cable up through the nearest slot. Two M3 x 8 per mount, from above. "
     "Right when: the robot stands on four wheels without rocking, and each wheel turns by hand.", 7.5),
    ("step", "B2", "Drivers and the ESP32 board", "", [(2, "bts"), (1, "carrier"), (12, "M3x8")], "b2",
     "The two BTS7960 modules stand on the bosses at the front and at the back, power terminals towards the nearest end. "
     "The carrier board (ESP32, small 5 V converter, IMU) goes in the middle, USB socket towards the back. "
     "The screws cut their own thread in the bosses: stop when the board is held, do not strip them. "
     "The IMU must lie flat and must not move: the robot measures its turning with it. `[measure]`: a BTS7960 module stands "
     "on its heat sink, so its holes are about 30 mm above the bosses and an M3 x 8 cannot reach; use standoffs, decided with "
     "the module on the table.", 7.5),
    ("step", "B3", "Four posts", "", [(4, "post"), (4, "M3x8")], "b3",
     "One M3 x 8 from below into each post. Right when: the posts stand straight and do not turn.", 7.0),
    ("step", "B4", "Batteries, converter, switches", "", [(2, "battery"), (1, "buck"), (2, "switch")], "b4",
     "Each pack lies on its three rails between the end stops and is held by a strap through the slot beside it: "
     "**motor pack on the left, compute pack on the right**, the same sides as their switches in the two tabs at the back. "
     "The 5 V 9 A converter sticks to the deck with foam tape, next to the compute pack. Do not plug the packs in yet.", 7.5),

    ("h", "C  Upper deck"),
    ("step", "C1", "Jetson onto its standoffs", "", [(1, "upper"), (1, "jetson"), (4, "m25x8")], "c1",
     "The deck's two rails face up. The Jetson sits at the back, its connector edge facing the right side. Four M2.5 x 8 cut their own thread "
     "in the printed standoffs. `[measure]`: the hole pattern (86 x 58 mm) is from a forum drawing; check it on your carrier board before printing the deck.", 7.0),
    ("step", "C2", "Lidar onto the tower", "", [(1, "tower"), (1, "lidar"), (4, "m25x6")], "c2",
     "Four M2.5 x 6 from below, through the platform into the lidar. Not longer: the lidar's threads are 4 mm deep. "
     "Turn the lidar so its cable leaves towards the back, and lead the cable down between the legs.", 7.0),
    ("step", "C3", "Tower onto the deck", "", [(4, "M3x8")], "c3",
     "Four M3 x 8 from below the deck into the feet of the tower. The lidar cable goes down through the slot under the tower.", 7.0),
    ("step", "C4", "Camera base and cradle", "", [(1, "abase"), (1, "cradle"), (6, "M3x8")], "c4",
     "Base: two M3 x 8 from below the deck. Cradle: it hangs between the two ears on four M3 x 8, two per side. The front screw of each "
     "side is the pivot, the rear one slides in the curved slot and clamps the tilt: 0, 10 or 20 degrees nose-down. Start at 0.", 7.0),
    ("step", "C5", "Camera onto the cradle", "", [(1, "astra")], "c5",
     "The Astra Pro lies between the two lips, lens forwards, and one strap goes through the slot on each side and over the camera. "
     "Its own foot comes off first (`[measure]`: the foot's thread is not documented, so the cradle does not use it). "
     "Right when: at 20 degrees of tilt the top of the camera is still below the lidar's window.", 7.0),

    ("h", "D  Together"),
    ("step", "D1", "Upper deck onto the posts", "", [(4, "M3x8")], "d1",
     "Lower the upper deck onto the four posts, camera at the front. Four M3 x 8 from above. "
     "Right when: nothing on the lower deck touches the upper one (the drivers come close: 4 mm).", 9.0),
    ("p", "**D2  Wiring.** Follow the two diagrams. Power first, with the packs unplugged, then the signals. "
          "The full procedure with what to measure at each stage is in [02 Power and wiring](../02-power-and-wiring.md)."),
    ("p", "Power: two packs, two rails, one ground. The picture shows one rail of each kind on the bench; the small "
          "converter for the ESP32 and the lidar, the dividers and the other three motors are in the full diagram, "
          "[`hardware/schematics/01-power.png`](../../hardware/schematics/01-power.png)."),
    ("img", "fig-power", 0.95),
    ("img", "wiring-signals", 0.95),
    ("warn", "Before the first pack goes in: both switches off, the multimeter on continuity between the two terminals of each "
             "XT60 lead (it must **not** beep), and the Jetson's barrel plug measured at 5.0 to 5.2 V with the Jetson unplugged."),

    ("h", "First run"),
    ("p", "Wheels off the ground for the first three lines. Every value in the right column is what the design predicts, not what a robot has shown."),
    ("table", ["Do", "Expect"], [
        ["Motor switch on, USB console open", "`ble: advertising as OLIVAW-ROVER`; the motors are silent and turn freely by hand (drivers released)"],
        ["Roll each wheel forward by hand", "its speed in the health frame is positive; if not, see guide 04"],
        ["Drive forward at 20 percent from the app", "all four wheels turn forward at about 100 mm/s and stop within a second of letting go"],
        ["Put it on the floor, drive one metre", "the odometry frame reports about 1000 mm; guide 05 makes it exact"],
        ["Compute switch on", "the Jetson boots; the health frame shows the compute pack voltage"]]),
    ("table", ["If", "Then"], [
        ["a wheel spins up alone and the robot releases the motors", "that encoder counts backwards: flip its sign (guide 04). The firmware caught it"],
        ["the board resets when the motors start", "the 1000 uF capacitor at the drivers is missing, or the small converter is set below 5 V"],
        ["no boot messages with the rear right wheel in one position", "the rear right encoder holds GPIO15 low at reset: harmless, turn the wheel a little (see the pin map)"],
        ["the robot turns less than the app asks", "normal for skid steer before calibration: guide 05"]]),
    ("p", "With the motor switch on, the lidar (fed by the small converter on that rail) turns about ten times a second, "
          "and its returns become the map:"),
    ("img", "fig-lidar", 0.8),
    ("p", "Next: [05 Odometry calibration](../05-odometry-calibration.md) and [06 The square test](../06-the-square-test.md). "
          "What the simulator predicts for them:"),
    ("imgs", [("sim-umbmark", "Calibration, simulated"), ("sim-square-test", "Square test, simulated")], 2),
]
