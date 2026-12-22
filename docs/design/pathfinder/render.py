"""Stage B pictures, part 2: draws what make.py wrote with the concepts' renderer (same views and
scale as stage A, so the pictures compare) into docs/design/img/pathfinder-*.png.

    uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy \
        python render.py <step dir> <picture dir>"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
import render as concept_render  # noqa: E402
from render import draw, load, scene  # noqa: E402

# the shell's parts by instance name, in the spools' brand colours (first match wins)
SHELL = [("shell_letters_", "print_orange"), ("shell_cap_", "print_orange"), ("shell_nose", "tpu_black"),
         ("shell_mast_tip", "print_yellow"), ("shell_lens", "print_yellow"), ("shell_mast", "print_black"),
         ("shell_light_bar", "print_black"), ("shell_voice_pod", "print_black"), ("shell_stripe", "print_orange"),
         ("shell_hazard", "print_yellow"), ("shell_", "print_white")]
scene.COLORS[:0] = SHELL
del concept_render


def main():
    src, out = sys.argv[1], sys.argv[2]
    info = json.load(open(os.path.join(src, "pathfinder.json")))
    with tempfile.TemporaryDirectory() as tmp:
        parts = load(os.path.join(src, "pathfinder.step"), tmp)
        for v in ("front", "side", "top", "rear"):
            draw(parts, os.path.join(out, f"pathfinder-{v}.png"), v)
    with tempfile.TemporaryDirectory() as tmp:
        parts = load(os.path.join(src, "pathfinder-pose.step"), tmp)
        lab = [("lidar scan plane, z = 188.8 mm", (41, -255, 188.8), (-330, 40)),
               ("camera at 20 degrees: 66 x 50 degree view", tuple(info["fov_point"]), (40, 150))]
        draw(parts, os.path.join(out, "pathfinder-pose.png"), "pose", labels=lab)


if __name__ == "__main__":
    main()
