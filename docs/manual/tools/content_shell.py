"""The manual's text, third part: chapter E, the Vector shell (optional, after bring-up).
The parts and fasteners come from hardware/cad/shell/; the design is docs/design/2026-12-redesign-d.md. The step
pictures are Blender renders (docs/design/work/shell-d/run.sh), the thumbnails come from shots_shell.py."""
CATALOG = {
    "M3x12": ("M3 x 12", 12), "M2x6": ("M2 x 6 countersunk", "part-m2"),
    "cap": ("hub cap", "part-shell-cap"), "splitter": ("splitter (TPU)", "part-shell-splitter"), "glacis": ("glacis", "part-shell-glacis"),
    "tail": ("tail bulkhead", "part-shell-tail"), "diffuser": ("diffuser", "part-shell-diffuser"), "hull": ("hull", "part-shell-hull"),
    "collar": ("lidar collar", "part-shell-collar"), "visor": ("visor", "part-shell-visor"), "wing": ("wing", "part-shell-wing"),
    "skirt": ("skirt", "part-shell-skirt"), "mast": ("whip and tip", "part-shell-mast"), "name": ("name plate", "part-shell-name"),
    "model": ("model plate", "part-shell-model"), "tag": ("tag", "part-shell-tag"), "inlay": ("orange or red inlay", "part-shell-inlay"),
    "bezel": ("eye bezel", "part-shell-bezel"), "box": ("speaker box", "part-shell-box"),
    "speaker": ("1020 speaker", "part-speaker"), "buzzer": ("passive buzzer", "part-buzzer"), "pam": ("PAM8403 board", "part-pam"),
}

BLOCKS = [
    ("h", "E  The Vector shell (optional)"),
    ("img", "hero-shell-color", 0.8),
    ("p", "A white hull that falls towards the back, a black swept visor over the camera, a sharp glacis on a flexible splitter, "
          "pitched wings with black skirts, turbine hub caps. It bolts onto the finished robot; nothing of A to D is printed "
          "again. **Build and bring up the bare robot first** and identify its motors "
          "([04 Encoder and motor bring-up](../04-encoder-and-motor-bring-up.md)), then fit the shell. "
          "The design, its checks and what is still open: [`docs/design/2026-12-redesign-d.md`](../design/2026-12-redesign-d.md)."),
    ("img", "shell-exploded", 0.8),
    ("p", "**Print it** from the ready plates in [`hardware/print`](../../hardware/print/PLATES.md), one folder per spool. Every part lies "
          "as it prints, no shell part needs supports, 0.2 mm layers, 4 walls, a 3 mm brim. **White PETG**: hull, glacis, wings. **Black PETG**: visor, "
          "collar, tail, diffuser, skirts, and the two options. **Black TPU 95A**: splitter and whip (3 walls, 10 % gyroid). "
          "**Orange PLA+** and **red PETG**: the small inlays. Two options: an OLED eye in the glacis (with its bezel; without it, glue "
          "the `eye_blank` plate over the window) and a droid voice (speaker box, buzzer, amplifier)."),
    ("parts", [(4, "cap"), (1, "splitter"), (1, "glacis"), (1, "tail"), (1, "diffuser"), (1, "hull"), (1, "collar"), (1, "visor"), (2, "wing"),
               (2, "skirt"), (1, "mast"), (2, "name"), (1, "model"), (2, "tag"), (24, "inlay"), (1, "bezel"), (1, "box")]),
    ("warn", "**The hub caps, plates and tags change colour.** Slice their plate with a pause **at 1.6 mm** (after layer 8 with "
             "0.2 mm layers). Print the start in black PLA+, swap to orange PLA+ at the pause. Both must be PLA+: PETG and PLA do "
             "not bond to each other."),
    ("table", ["Hardware", "Count", "Where"], [
        ["M3 x 8", "16", "2 tail to deck, 2 diffuser, 2 + 2 hull (feet, back), 4 visor, 2 collar, 2 wings (back)"],
        ["M3 x 12", "6", "2 splitter, 2 glacis, 2 wings (front posts, in place of two M3 x 8)"],
        ["M3 nut", "4", "2 splitter, 2 diffuser"],
        ["M3 heat-set insert", "16", "4 upper deck, 6 hull roof, 2 glacis, 2 tail, 2 wings"],
        ["M2 x 6 countersunk", "26", "12 hub caps, 8 skirts, 6 plates. Which lengths the kits hold is `[measure]`"]]),
    ("p", "**Inserts first**, at about 230 °C for PETG, flush or 0.2 mm below the surface. Upper deck: one into each boss beside the lidar "
          "tower (from the top) and one into each of the two blocks at the back (from behind). Hull: six into the roof, from the "
          "top, four beside the lidar hole and two behind it. Glacis: two from below. Tail: two from behind, near the top. Wings: one in the "
          "block at the back end of each, from behind."),
    ("p", "**Glue the inlays on the bench**, before the part that carries them goes on: a drop of cyanoacrylate each. Orange: two bars on the splitter, two "
          "slashes on the glacis, two strips on the visor's brow, three lamps in the slits of each cheek, two slashes on each side of "
          "the hull, two on each wing. Red: a strip in each pocket of the tail and a tip on each wing's front corner. The R-01 tag goes on the hull's "
          "left side, P2 on its right."),
    ("step", "E1", "Hub caps", "x 4", [(1, "cap"), (3, "M2x6")], "e1",
     "Caps `l` go on the left wheels, `r` on the right: the blades sweep back on both sides. Hold the cap on the wheel's outer face with its "
     "holes over the three small holes in the rim band. The M2 cut their own thread. Right when: the cap sits flat and "
     "the wheel turns without touching anything.", 6.6),
    ("step", "E2", "Splitter", "", [(1, "splitter"), (2, "nut"), (2, "M3x12")], "e2",
     "Push an M3 nut into each hex pocket under the tongue. Slide the tongue under the front of the chassis and put two M3 x 12 "
     "down through the chassis into the nuts. Right when: it sits square and gives a little when you push it.", 6.6),
    ("step", "E3", "Glacis", "", [(1, "glacis"), (2, "M3x12"), (1, "bezel")], "e3",
     "Eye: the OLED goes behind the window on foam tape, pins down; glue the bezel on (size `[measure]`). "
     "Take out the top screws of the **two front posts**. Lower the glacis onto the splitter, its flange on the upper deck over the "
     "posts' holes. Two M3 x 12 go up through the splitter. Leave the front posts open for the wings.", 6.8),
    ("step", "E4", "Tail and diffuser", "", [(1, "tail"), (1, "diffuser"), (2, "nut"), (4, "M3x8")], "e4",
     "The tail stands against the back of the decks, the switches come through its round holes: two M3 x 8 into the deck's rear blocks. "
     "The diffuser goes on the tail's outside, two M3 x 8 through both into nuts held behind. Right when: both switches still click freely.", 6.8),
    ("step", "E5", "Voice (optional)", "", [(1, "buzzer"), (1, "pam"), (1, "box"), (1, "speaker")], "e5",
     "Only for the droid voice. Push a pin through the seven thin grille holes in the tail, from the inside, and press the buzzer into the "
     "ring behind them. Stick the PAM8403 under the upper deck, over the 5 V converter. Open the port in the **left wing** with a 5.5 mm "
     "drill turned by hand, glue the speaker over it, face to the skin, and stick the box over the speaker with foam tape on its rim; "
     "seal the wire's hole with glue. Sizes `[measure]`; the wiring comes with the voice kit.", 6.6),
    ("step", "E6", "Hull", "", [(1, "hull"), (4, "M3x8")], "e6",
     "Lower the hull over the lidar until its two feet stand on the bosses beside the lidar tower. The two feet's screws go down through the "
     "large holes in the roof, on a ball-end 2 mm key with a dab of grease to hold them (key at least 70 mm long). Then two M3 x 8 "
     "from behind into the tail. The notch on the right is for the Jetson's connectors; with the Orin Nano Super their room is `[measure]`.", 6.8),
    ("step", "E7", "Visor and collar", "", [(1, "visor"), (1, "collar"), (6, "M3x8")], "e7",
     "The collar goes round the back of the lidar: two M3 x 8. The visor's two arms lie on the roof beside the lidar and cover the "
     "access holes: four M3 x 8. Right when: the camera tilts to 20 degrees without touching the visor and the lidar's window is free all round.", 6.8),
    ("step", "E8", "Wings", "", [(2, "wing"), (2, "M3x12"), (2, "M3x8")], "e8",
     "Each wing lies over its battery: the front tab on the glacis flange, one M3 x 12 through tab, flange and deck into the post (the short arm "
     "of the key, under the camera), one M3 x 8 from behind through the tail. **The wing is the battery door**: two screws, then "
     "lift the pack about 26 mm, slide it 15 mm back and take it out sideways (pack size `[measure]`).", 6.8),
    ("step", "E9", "Skirts", "", [(2, "skirt"), (8, "M2x6")], "e9",
     "Ribs inwards, fin to the back: four M2 x 6 into the edge of each wing. The skirt comes off with its wing. Right when: a spinning "
     "tyre does not touch the arches; the drawing leaves 6.7 mm.", 6.8),
    ("step", "E10", "Whip and plates", "", [(1, "mast"), (2, "name"), (1, "model"), (6, "M2x6")], "e10",
     "Glue the red tip on the whip and press the whip into the socket on the left wing. Name plates on the skirts, model plate on the "
     "back of the hull, two M2 x 6 each.", 6.8),
    ("img", "hero-shell-color-back", 0.72),
    ("p", "**Then tell the software.** Set `fitted = true` under `[shell]` in `hardware/params.toml` and regenerate: "
          "`cd sim && uv run rover codegen && uv run rover fixtures`, then `hardware/cad/cad.sh`, then `scripts/verify.sh`. "
          "Nothing in the firmware depends on the shell; the CAD report then gives the mass and balance with it. The shell "
          "adds about 303 g with both options (15 % of the robot, an estimate): **weigh it and run the motor step test of doc 04 again** "
          "before trusting the speed loop's gains."),
]
