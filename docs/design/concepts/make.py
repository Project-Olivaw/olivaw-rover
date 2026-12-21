"""Build one concept: run its checks, write its assembly STEP files and its numbers (JSON).

    uv run --python 3.12 --with cadquery python make.py a <out dir>

Writes <out>/<id>.step (camera level), <out>/<id>-pose.step (camera tilted 20 degrees, with the
field of view, the scan plane and any blocked lidar sector as see-through solids) and <out>/<id>.json."""
import importlib
import json
import math
import sys

import cadquery as cq

import base
import concept_checks
from concept_checks import frustum
from base import LIDAR_X, SCAN_Z


def sector(start, end, r=260.0):
    pts = [cq.Vector(LIDAR_X, 0, SCAN_Z - 0.6)]
    n = 12
    span = (end - start) % 360
    for i in range(n + 1):
        a = math.radians(start + span * i / n)
        pts.append(cq.Vector(LIDAR_X + r * math.cos(a), r * math.sin(a), SCAN_Z - 0.6))
    f = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.extrudeLinear(f, cq.Vector(0, 0, 1.2))


def assembly(concept, tilt, extras):
    asm = cq.Assembly(name=f"concept_{concept.__name__[-1]}")
    for it in base.mechanism(concept.LIFT, keep_lidar=True, wheels=not concept.OWN_WHEELS, tilt_deg=tilt):
        it.add_to(asm)
    for p in concept.pieces():
        asm.add(cq.Workplane().add(p.shape), name=p.name)
    for name, s in extras:
        asm.add(cq.Workplane().add(s), name=name)
    return asm


def main():
    cid, out = sys.argv[1], sys.argv[2]
    concept = importlib.import_module(f"concept_{cid}")
    res, problems = concept_checks.run(concept)
    pieces = concept.pieces()
    res["pieces"] = [dict(name=p.name, material=p.material, spool=p.spool, orient=p.orient, role=p.role,
                          mass_g=round(p.mass_g, 1), count_as=p.count_as,
                          bed=[round(v, 1) for v in concept_checks.obb_dims(p.shape)][::-1]) for p in pieces]
    res["problems"] = problems
    res["title"] = concept.TITLE
    res["black_rims"] = getattr(concept, "BLACK_RIMS", False)
    json.dump(res, open(f"{out}/{cid}.json", "w"), indent=1, default=str)
    assembly(concept, 0.0, []).export(f"{out}/{cid}.step")
    disk = cq.Solid.makeCylinder(260.0, 1.0, cq.Vector(LIDAR_X, 0, SCAN_Z - 0.5), cq.Vector(0, 0, 1))
    disk = disk.cut(cq.Solid.makeCylinder(30.0, 3.0, cq.Vector(LIDAR_X, 0, SCAN_Z - 1.5), cq.Vector(0, 0, 1)))
    o, f, l, u = base.astra_optics(20.0, concept.LIFT)
    res["fov_point"] = (o + f * 120.0).toTuple()
    json.dump(res, open(f"{out}/{cid}.json", "w"), indent=1, default=str)
    view = frustum(o, f, l, u, 200.0)          # for the picture: 200 mm, where its lower edge nears the floor
    extras = [("zz_scan", disk), ("zz_fov", view)]
    for b in res["lidar_blocked"]:
        extras.append((f"zz_block_{b[0]}", sector(b[1] - 0.0, b[2])))
    assembly(concept, 20.0, extras).export(f"{out}/{cid}-pose.step")
    print(json.dumps({k: res[k] for k in ("shell_g", "shell_share", "total", "com", "tip", "clearance", "height",
                                          "tyre_gap", "lidar_blocked", "top_below_plane", "vents")}, indent=1, default=str))
    print("PROBLEMS:" if problems else "all checks pass")
    for p in problems:
        print(" -", p)


if __name__ == "__main__":
    main()
