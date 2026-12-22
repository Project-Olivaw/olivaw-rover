"""The manual's text, third part: chapter E, the Pathfinder shell (optional, after bring-up).
The parts and fasteners come from hardware/cad/shell/; the design is docs/design/2026-12-redesign.md."""
CATALOG = {
    "M3x12": ("M3 x 12", 12), "M3x16": ("M3 x 16", 16), "M3x20": ("M3 x 20", 20), "M2x6": ("M2 x 6 countersunk", "part-m2"),
    "cap": ("hub cap", "part-shell-cap"), "snose": ("nose (TPU)", "part-shell-nose"), "glacis": ("glacis half", "part-shell-glacis"),
    "rail": ("side rail", "part-shell-rail"), "hatch": ("battery hatch", "part-shell-hatch"), "spine": ("spine", "part-shell-spine"),
    "step": ("carapace step", "part-shell-step"), "crown": ("crown", "part-shell-crown"), "bulkhead": ("bulkhead", "part-shell-bulkhead"),
    "mast": ("mast and beacon", "part-shell-mast"), "bar": ("light bar", "part-shell-bar"), "lens": ("lens", "part-shell-lens"),
    "name": ("name plate", "part-shell-name"), "model": ("model plate", "part-shell-model"), "pod": ("voice pod", "part-shell-pod"),
    "stripe": ("glacis stripe", "part-shell-stripe"), "hazard": ("hazard chevron", "part-shell-hazard"),
    "speaker": ("1020 speaker", "part-speaker"), "buzzer": ("passive buzzer", "part-buzzer"), "pam": ("PAM8403 board", "part-pam"),
}

BLOCKS = [
    ("h", "E  The Pathfinder shell (optional)"),
    ("p", "A white body with a wedge nose, a carapace over the Jetson, a crown round the lidar and orange hub caps. "
          "It bolts onto the finished robot; nothing of A to D changes. **Build and bring up the bare robot first** and "
          "identify its motors ([04 Encoder and motor bring-up](../04-encoder-and-motor-bring-up.md)), then fit the shell. "
          "The design, its checks and what is still open: [`docs/design/2026-12-redesign.md`](../design/2026-12-redesign.md)."),
    ("img", "hero-shell", 0.78),
    ("p", "The printed parts are in [`hardware/cad/stl/shell`](../../hardware/cad/stl/shell): each file lies as it prints, "
          "no part needs supports, 0.2 mm layers. **White PLA+**: glacis halves, hatches, steps, crown, name and model plates. "
          "**White Rapid PETG**: side rails, spines, bulkhead. **Orange PLA+**: hub caps, glacis stripes and the letters. **Black TPU 95A**: the nose "
          "(3 walls, 10 % gyroid) and the mast, a flexible whip. **Black PETG**: light bar, voice pod. **Yellow matte PLA**: "
          "beacon, lenses and the hazard chevrons. Two options: "
          "the light bar with its lenses, and the voice pod for a droid voice."),
    ("parts", [(4, "cap"), (1, "snose"), (2, "glacis"), (2, "rail"), (2, "hatch"), (2, "spine"), (3, "step"), (1, "crown"),
               (1, "bulkhead"), (1, "mast"), (2, "name"), (1, "model"), (2, "stripe"), (4, "hazard"), (1, "bar"), (4, "lens"),
               (1, "pod")]),
    ("warn", "**The lettered plates change colour.** Slice the name and model plates with a pause **at 2.0 mm** (before layer 11 "
             "with 0.2 mm layers). Print the plate in white, swap to orange at the pause, print the last three layers: the "
             "letters stand 0.6 mm proud in orange."),
    ("table", ["Hardware", "Count", "Where"], [
        ["M3 x 8", "16", "2 spine feet, 6 bulkhead, 6 steps, 2 crown (4 without the light bar)"],
        ["M3 x 12", "2", "nose, from the top of the chassis"],
        ["M3 x 16", "2", "light bar and crown together (light bar only)"],
        ["M3 x 20", "2 + 2", "front posts: deck, glacis and side rail, in place of two M3 x 8; 2 more for the voice pod"],
        ["M3 nut", "2", "nose"],
        ["M3 heat-set insert", "18 + 2", "4 upper deck, 12 spines, 2 side rails; 2 more in the voice pod"],
        ["M2 x 6 countersunk", "18", "12 hub caps, 6 plates. Which lengths the kits hold is `[measure]`"]]),
    ("p", "**Inserts first.** Upper deck: one into each boss beside the lidar tower (from the top) and one into each of the "
          "two blocks at the back (from behind). Spines: five on the top edge of each (steps and crown) and one in the back "
          "edge. Side rails: one in each rear block, from behind. PETG takes the iron at about 230 °C."),
    ("img", "e0", 0.62),
    ("step", "E1", "Hub caps", "x 4", [(1, "cap"), (3, "M2x6")], "e1",
     "Hold the cap on the wheel's outer face with its three holes over the three small holes in the rim band. Three M2 x 6 "
     "countersunk cut their thread in the wheel. Right when: the cap sits flat and the wheel turns without touching anything.", 6.5),
    ("step", "E2", "Nose", "", [(1, "snose"), (2, "nut"), (2, "M3x12")], "e2",
     "Push an M3 nut into each hex pocket under the nose's tongue. Slide the tongue under the front of the chassis and put "
     "two M3 x 12 down through the chassis into the nuts. Right when: the nose sits square and does not move.", 7.0),
    ("step", "E3", "Glacis", "", [(2, "glacis"), (2, "stripe")], "e3",
     "Glue the orange stripes on the glacis halves first, on the bench (cyanoacrylate, the strip's long edges parallel to "
     "the half's top and seam edges; together they make a chevron pointing up). Take out the top screws of the **two front "
     "posts**. Stand each half with its bottom edge in the groove on top of the nose and its flange on the upper deck over "
     "the post's hole. The two halves meet on the centre line.", 7.0),
    ("step", "E4", "Voice: buzzer and amplifier (optional)", "", [(1, "buzzer"), (1, "pam")], "e4",
     "Only for the droid voice; skip E4 and E5 without it. Push a pin through the seven grille holes low on the right of "
     "the bulkhead, from the inside: they are closed by a skin on the back. Press the buzzer into the ring behind them, "
     "face first. Stick the PAM8403 board with foam tape under the upper deck, over the 5 V converter. Sizes `[measure]`; "
     "the wiring comes with the voice kit.", 7.0),
    ("step", "E5", "Voice: speaker pod (optional)", "", [(1, "pod"), (1, "speaker"), (2, "insert"), (2, "M3x20")], "e5",
     "Two inserts into the pod's bosses, from below. Glue the speaker between the two rails inside the pod, its face on "
     "the port. Its wire goes out through the small hole in the inner wall (in a braided sleeve, with a loop into the spine's "
     "window); glue the hole shut, the box must be sealed. "
     "A strip of foam tape on the pod's rim. Drill the right rail's two holes through the thin skin at the shoulder (3.4 mm) "
     "and put two M3 x 20 up through the rail's rear block into the pod. Do this before the rail goes on.", 7.5),
    ("step", "E6", "Side rails", "", [(2, "rail"), (2, "M3x20")], "e6",
     "Each rail comes from its side: the name blade over the wheels, the front boss on top of the glacis flange. One "
     "M3 x 20 through boss, flange and deck into the post. The back end is held by the bulkhead in E8. Right when: a "
     "spinning tyre does not touch the blade.", 7.5),
    ("step", "E7", "Spines", "", [(2, "spine"), (2, "M3x8")], "e7",
     "The spine with the four gills goes on the **left**, the one with the window on the right: the Jetson's connectors "
     "face right, and with the Orin Nano Super their room is `[measure]`. Each foot sits on its boss beside the lidar "
     "tower; one M3 x 8 from above.", 7.5),
    ("step", "E8", "Bulkhead", "", [(1, "bulkhead"), (4, "hazard"), (6, "M3x8")], "e8",
     "Press the four yellow chevrons into their pockets beside the switch holes, points up (a drop of glue). The two lips "
     "hook under the back edge of the chassis and the switches come through the round holes. Six M3 x 8 from behind: two "
     "into the upper deck, two into the spines, two into the side rails.", 7.5),
    ("step", "E9", "Steps and crown", "", [(3, "step"), (1, "crown"), (8, "M3x8")], "e9",
     "From the back: step 3, step 2, step 1, an M3 x 8 on each side of each. Then the crown round the lidar, open to the "
     "front; leave its front pair of screws out if the light bar goes on. The gaps between the steps are the Jetson's air "
     "intake: keep them open.", 7.5),
    ("step", "E10", "Light bar (optional)", "", [(1, "bar"), (4, "lens"), (2, "M3x16")], "e10",
     "Press the four yellow lenses into the pockets in the bar's front. The bar's feet stand on the crown over its front "
     "screw holes; two M3 x 16 through bar and crown into the spines. Right when: the bar is under the lidar's window and "
     "the camera tilts to 20 degrees without touching it.", 7.0),
    ("step", "E11", "Mast and plates", "", [(1, "mast"), (2, "name"), (1, "model"), (6, "M2x6")], "e11",
     "The beacon goes on the mast's top (a drop of glue), the mast into the socket on the left rear shoulder. The name "
     "plates on the two blades, the model plate on the bulkhead: two M2 x 6 countersunk each.", 7.5),
    ("step", "E12", "Battery hatches", "", [(2, "hatch")], "e12",
     "Tongue first, under the rear shoulder, then press the front down until the leaf clicks under the front shoulder. "
     "To open: a fingertip in the notch pushes the leaf back; lift. A pack comes out lifted, slid about 15 mm back and "
     "10 mm out, then over the shoulder (pack size `[measure]`).", 7.0),
    ("note", "The battery plugs stay reachable in the open well beside the camera: no need to lift a hatch to unplug a pack."),
    ("p", "**Then tell the software.** Set `fitted = true` under `[shell]` in `hardware/params.toml` and regenerate: "
          "`cd sim && uv run rover codegen && uv run rover fixtures`, then `hardware/cad/cad.sh`, then `scripts/verify.sh`. "
          "Nothing in the firmware depends on the shell; the CAD report then gives the mass and balance with it. The shell "
          "adds 278 g, or 300 g with both options (14 to 15 % of the robot): **run the motor step test of doc 04 again** "
          "before trusting the speed loop's gains."),
]
