"""Every screw, insert and nut the shell adds, placed in the robot frame. build.py writes them to
shell-fasteners.json for the manual (which has no CadQuery); checks.py proves that each screw's shank runs through
its holes and ends in its insert or nut; report.py sums them.

A screw sits at `seat` (where a button head's underside, or a countersunk head's top face, lies) with `out` pointing
from the shank to the head. `into` names the insert or nut it ends in. `reach` is the room a hex key needs over the
head. Masses are estimates (steel, brass), not weighed."""
from layout import BULK_BLOCK_X0, BULK_BLOCKS, CH_Z1, NOSE_SCREWS, POSTS, SPINE_BOSSES, UP_Z0

from shell import hull, marks, nose, sides, tail, trim, visor
from shell.dims import TAIL, VISOR
from shell.parts import STAGE, model_at, name_at

MASS_G = {"m3": lambda n: 0.25 + 0.0555 * n, "m2cs": lambda n: 0.06 + 0.0247 * n, "insert": lambda n: 0.35, "nut": lambda n: 0.24}
UP, DOWN, BACK = (0, 0, 1), (0, 0, -1), (-1, 0, 0)
SIDES = ((1, "l"), (-1, "r"))
KEY_SHORT = 16.0                            # the short arm of an L key, where something is above the head


def _f(name, kind, length, seat, out, stage, into="", reach=40.0, where=""):
    return dict(name=name, kind=kind, length=length, seat=[round(v, 3) for v in seat], out=[round(v, 5) for v in out],
                stage=stage, into=into, reach=reach, where=where)


def _m3(F, name, length, seat, out, target, stage, kind="insert", reach=40.0, frame=False):
    """A screw and what it ends in: `target` is the insert's face or the nut's near side."""
    t = f"{'ins' if kind == 'insert' else 'nut'}_{name}"
    F.append(_f(f"m3_{name}", "m3", length, seat, out, stage, into=t, reach=reach))
    F.append(_f(t, kind, 0, target, out, stage, where="frame" if frame else ""))


def _m2(F, name, seat, out, stage):
    F.append(_f(f"m2_{name}", "m2cs", 6, seat, out, stage))


def _nose(F):
    for i, (x, y) in enumerate(NOSE_SCREWS, 1):                                  # chassis to splitter
        _m3(F, f"splitter_{i}", 12, (x, y, CH_Z1), UP, (x, y, nose.NUT_Z + 2.4), STAGE["splitter"], kind="nut")
    for sy, s in SIDES:                                                          # up through the splitter into the glacis
        x, y = nose.SX, sy * nose.SY
        _m3(F, f"glacis_{s}", 12, (x, y, nose.SEAT_Z), DOWN, (x, y, nose.Z0), STAGE["glacis"], reach=30.0)


def _tail(F):
    x0, x1 = hull.TAIL_X0, hull.TAIL_X1
    (hy, hz), (wy, wz), (dy, dz) = TAIL["hull_screw_mm"], TAIL["wing_screw_mm"], TAIL["diffuser_screw_mm"]
    for i, y in enumerate(BULK_BLOCKS, 1):
        _m3(F, f"tail_{i}", 8, (x0, y, tail.DECK_SCREW_Z), BACK, (BULK_BLOCK_X0, y, tail.DECK_SCREW_Z), STAGE["tail"], frame=True)
    for sy, s in SIDES:
        _m3(F, f"diffuser_{s}", 8, (x0 - 1.6, sy * dy, dz), BACK, (x1, sy * dy, dz), STAGE["tail"], kind="nut")
        _m3(F, f"hull_rear_{s}", 8, (hull.REAR_X, sy * hy, hz), BACK, (x0, sy * hy, hz), STAGE["hull"])
        _m3(F, f"wing_rear_{s}", 8, (x0, sy * wy, wz), BACK, (x1, sy * wy, wz), STAGE["wings"])


def fasteners():
    F = []
    for c, dx in (("f", 0.0), ("b", -2 * trim.AXLE_X)):                          # hub caps
        for sy, s in SIDES:
            for k, (x, y, z) in enumerate(trim.cap_screws(), 1):
                _m2(F, f"cap_{c}{s}_{k}", (x + dx, sy * y, z), (0, sy, 0), STAGE["caps"])
    _nose(F)
    _tail(F)
    for i, (x, y) in enumerate(SPINE_BOSSES, 1):                                 # hull feet, through the roof
        _m3(F, f"hull_foot_{i}", 8, (x, y, hull.FOOT_Z + 3.4), UP, (x, y, hull.FOOT_Z), STAGE["hull"], frame=True, reach=70.0)
    for i, (x, y) in enumerate(hull.COLLAR_SCREWS, 1):
        _m3(F, f"collar_{i}", 8, (x, y, hull.collar_seat(x)), UP, (x, y, hull.roof_z(x)), STAGE["visor"])
    for sy, s in SIDES:
        for k, (x, y) in enumerate(VISOR["arm_screws_mm"], 1):
            _m3(F, f"visor_{s}{k}", 8, (x, sy * y, visor.seat_z()), UP, (x, sy * y, hull.roof_z(x)), STAGE["visor"])
        px, py = POSTS[0]
        F.append(_f(f"m3_wing_front_{s}", "m3", 12, (px, sy * py, sides.TAB_Z + sides.TAB_T), UP, STAGE["wings"], into="post", reach=KEY_SHORT))
        for k, (p, n) in enumerate(sides.skirt_seats(), 1):
            _m2(F, f"skirt_{s}{k}", (p[0], sy * p[1], p[2]), (0, sy, 0), STAGE["skirts"])
        for k, (p, n) in enumerate(marks.screw_seats(marks.name_plate()[2], name_at(sy)), 1):
            _m2(F, f"name_{s}{k}", p, n, STAGE["trim"])
    for k, (p, n) in enumerate(marks.screw_seats(marks.model_plate()[2], model_at()), 1):
        _m2(F, f"model_{k}", p, n, STAGE["trim"])
    return F


POST_INSERT_Z = UP_Z0                       # the front posts' own inserts: the wing's front screws end there


def mass_g(F):
    return sum(MASS_G[f["kind"]](f["length"]) for f in F)


def counts(F):
    """{(kind, length): count}, for the report and the bill of materials."""
    out = {}
    for f in F:
        out[(f["kind"], f["length"])] = out.get((f["kind"], f["length"]), 0) + 1
    return dict(sorted(out.items()))


