"""Every screw, insert and nut the shell adds, placed in the robot frame. build.py writes them to
shell-fasteners.json for the manual (which has no CadQuery) and the mass check sums them.

A screw is drawn from its seat (where the head's underside sits) with `out` pointing from the shank
to the head. Masses are estimates (steel shank plus head, brass insert), not weighed."""
import math

import cadquery as cq
from layout import NOSE_SCREWS, SPINE_BOSSES, UP_Z0

from shell import marks, rear, sides, top, voice, wheel
from shell.geom import BULK_X0, STEP_TOP, C

MASS_G = {"m3": lambda length: 0.25 + 0.0555 * length,     # button head plus shank
          "m2cs": lambda length: 0.06 + 0.0247 * length,
          "insert": lambda length: 0.35, "nut": lambda length: 0.24}
UP, DOWN, BACK = (0, 0, 1), (0, 0, -1), (-1, 0, 0)


def _f(name, kind, length, seat, out, step, optional=False):
    return dict(name=name, kind=kind, length=length, seat=[round(v, 2) for v in seat], out=list(out), step=step,
                optional=optional)


def _moved(loc, p):
    return cq.Vertex.makeVertex(*p).moved(loc).Center().toTuple()


def _plate_screws(kind_name, body_info, loc, step, normal):
    x = body_info["length"] / 2 - 4.5
    out = []
    for i, sx in enumerate((-x, x), 1):
        out.append(_f(f"{kind_name}_{i}", "m2cs", 6, _moved(loc, (sx, 0, marks.PLATE_T)), normal, step))
    return out


def fasteners(light_bar=True, voice_pod=True):
    F = []
    for i, (x, y) in enumerate(NOSE_SCREWS, 1):                                      # nose
        F.append(_f(f"m3_nose_{i}", "m3", 12, (x, y, 58.0), UP, "nose"))
        F.append(_f(f"nut_nose_{i}", "nut", 0, (x, y, 46.2), DOWN, "nose"))
    for i, s in enumerate((1, -1), 1):                                               # front posts
        px, py = sides.POST
        F.append(_f(f"m3_post_{i}", "m3", 20, (px, s * py, sides.SEAT_Z), UP, "rails"))
    for i, (x, y) in enumerate(SPINE_BOSSES, 1):                                     # spine feet
        fz = top.UP_Z1 + top.SHELL_BOSS_H
        F.append(_f(f"m3_spine_foot_{i}", "m3", 8, (x, y, fz + 3.0), UP, "spines"))
        F.append(_f(f"ins_spine_foot_{i}", "insert", 0, (x, y, fz), DOWN, "frame"))
    holes = [(y, z, "deck") for y, z in rear.DECK_SCREWS]
    holes += [(s * sides.RAIL_SCREW[1], sides.RAIL_SCREW[2], "rail") for s in (1, -1)]
    holes += [(s * top.REAR_SCREW[1], top.REAR_SCREW[2], "spine") for s in (1, -1)]
    for i, (y, z, what) in enumerate(holes, 1):                                      # bulkhead
        F.append(_f(f"m3_bulkhead_{i}", "m3", 8, (BULK_X0, y, z), BACK, "bulkhead"))
        F.append(_f(f"ins_bulkhead_{i}", "insert", 0, (BULK_X0 + 2.4, y, z), (1, 0, 0), "frame" if what == "deck" else what + "s"))
    for i, (x, zt) in enumerate(zip(top.STEP_BOSS_X, STEP_TOP), 1):                  # steps
        for j, s in enumerate((1, -1), 1):
            F.append(_f(f"m3_step_{i}_{j}", "m3", 8, (x, s * top.BOSS_Y, zt), UP, "steps"))
            F.append(_f(f"ins_step_{i}_{j}", "insert", 0, (x, s * top.BOSS_Y, zt - C), DOWN, "spines"))
    for i, x in enumerate(top.CROWN_BOSS_X, 1):                                      # crown, light bar
        for j, s in enumerate((1, -1), 1):
            long = light_bar and x == top.CROWN_BOSS_X[1]
            seat = (x, s * top.BOSS_Y, top.BAR["z"][1] - 3.0) if long else (x, s * top.BOSS_Y, top.CROWN_Z + C)
            F.append(_f(f"m3_crown_{i}_{j}", "m3", 16 if long else 8, seat, UP, "light_bar" if long else "crown"))
            F.append(_f(f"ins_crown_{i}_{j}", "insert", 0, (x, s * top.BOSS_Y, top.CROWN_Z), DOWN, "spines"))
    loc = wheel.cap_location()
    for k, a in enumerate(wheel.SCREW_DEG, 1):                                       # hub caps
        p = (wheel.SCREW_R * math.cos(math.radians(a)), wheel.SCREW_R * math.sin(math.radians(a)), wheel.BACK + 1.0)
        for n, sx, sy in (("fl", 1, 1), ("rl", -1, 1), ("fr", 1, -1), ("rr", -1, -1)):
            x, y, z = _moved(loc, p)
            # the other corners: the cap is turned half a turn on the right (as build.corners)
            cx = wheel.AXLE_X
            xx = (x - cx) * sy + sx * cx
            F.append(_f(f"m2_cap_{n}_{k}", "m2cs", 6, (xx, sy * y, z), (0, sy, 0), "caps"))
    if voice_pod:                                                                    # speaker pod, from below
        for i, (x, y) in enumerate(voice.BOSSES, 1):
            F.append(_f(f"m3_voice_{i}", "m3", voice.screw_length(y), (x, y, voice.BLOCK_Z0), DOWN, "voice", optional=True))
            F.append(_f(f"ins_voice_{i}", "insert", 0, (x, y, voice.sh(y) + voice.FOAM), UP, "voice", optional=True))
    _, _, info = marks.name_plate()
    for s, n in ((1, "l"), (-1, "r")):
        F += _plate_screws(f"m2_name_{n}", info, marks.name_location(s), "plates", (0, s, 0))
    _, _, info = marks.model_plate()
    F += _plate_screws("m2_model", info, marks.model_location(), "plates", BACK)
    return F


def mass_g(F):
    return sum(MASS_G[f["kind"]](f["length"]) for f in F)


def counts(F):
    """{(kind, length): count}, for the BOM and the report."""
    out = {}
    for f in F:
        k = (f["kind"], f["length"])
        out[k] = out.get(k, 0) + 1
    return dict(sorted(out.items()))
