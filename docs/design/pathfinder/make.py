"""Stage B pictures, part 1: the robot with the Pathfinder shell as STEP files for render.py.

    uv run --python 3.12 --with cadquery --with fonttools --with shapely python make.py <out dir>

Writes <out>/pathfinder.step (camera level), <out>/pathfinder-pose.step (camera tilted 20 degrees,
with the camera's view and the scan plane as see-through solids) and <out>/pathfinder.json."""
import json
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "concepts"))
import base  # noqa: E402  (puts hardware/cad on the path)
from base import LIDAR_X, SCAN_Z  # noqa: E402
from concept_checks import frustum  # noqa: E402
from shell.parts import placed  # noqa: E402


def assembly(tilt, extras=()):
    asm = cq.Assembly(name="pathfinder")
    for it in base.mechanism(0.0, keep_lidar=True, tilt_deg=tilt):
        it.add_to(asm)
    for inst, _, s in placed():
        asm.add(cq.Workplane().add(s), name=inst)
    for name, s in extras:
        asm.add(cq.Workplane().add(s), name=name)
    return asm


def main():
    out = sys.argv[1]
    assembly(0.0).export(f"{out}/pathfinder.step")
    disk = cq.Solid.makeCylinder(260.0, 1.0, cq.Vector(LIDAR_X, 0, SCAN_Z - 0.5), cq.Vector(0, 0, 1))
    disk = disk.cut(cq.Solid.makeCylinder(30.0, 3.0, cq.Vector(LIDAR_X, 0, SCAN_Z - 1.5), cq.Vector(0, 0, 1)))
    o, f, l, u = base.astra_optics(20.0)
    assembly(20.0, [("zz_scan", disk), ("zz_fov", frustum(o, f, l, u, 200.0))]).export(f"{out}/pathfinder-pose.step")
    json.dump({"fov_point": (o + f * 120.0).toTuple()}, open(f"{out}/pathfinder.json", "w"))


if __name__ == "__main__":
    main()
