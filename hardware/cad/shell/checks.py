"""The shell's checks, measured on the real parts (stage A's concept checks, redone on the CAD):

- no shell part intersects the frame, a bought part or another shell part, at every camera tilt;
- at least tyre_gap_min_mm between a shell part and the cylinder a spinning tyre sweeps;
- nothing within 4 mm of the lidar scan plane; nothing in the camera's view at 0, 10 and 20 degrees;
- every part fits the bed as it prints; jetson_headroom_mm free over the Jetson; vents against a 40 mm fan;
- a battery comes out through its hatch; letters at least 6 mm tall with strokes of 0.8 mm or more;
- the shell's mass (printed parts and its screws) under mass_budget_share of the bare robot;
- the optional voice: the speaker's back cavity 15 to 20 cm3, its bought parts clear of everything."""
import math

import cadquery as cq
import refs
from layout import AXLE_X, ASTRA_PIVOT_Z, ASTRA_X, BED_MM, SCAN_Z, WHEEL_W, WHEEL_Y, WHEEL_R

from shell import fasteners as fa
from shell import marks, top, voice
from shell.geom import SH, SH_IN, STEP_TOP, STEPS_X, C, T, spine_y
from shell.glyphs import outline
from shell.parts import parts, placed, print_shape

TOUCH_MM3 = 1.0
SCAN_MARGIN = 4.0
FOV_H, FOV_V, FOV_RANGE = 66.1, 49.5, 600.0     # widest published Astra Pro fields of view [measure]
BED_Z = 240.0
FAN_MM2 = math.pi * 20 ** 2
BRIDGE_MM2 = 60.0
BAT_LIFT_Z, BAT_BACK, BAT_OUT = 86.0, 15.0, 9.5  # battery path: lift its bottom to this z, slide back, slide out


def _hit(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin > bb.xmax or bb.xmin > ba.xmax or ba.ymin > bb.ymax or bb.ymin > ba.ymax or ba.zmin > bb.zmax or bb.zmin > ba.zmax:
        return 0.0
    return a.intersect(b).Volume()


def _turn(deg):
    pivot = cq.Location(cq.Vector(ASTRA_X, 0, ASTRA_PIVOT_Z))
    return pivot * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), deg) * pivot.inverse


def camera_at(deg, cradle):
    return [("ref_astra_1", refs.astra(deg).shape), ("astra_cradle_1", cradle.moved(_turn(deg)))]


def frustum(deg):
    b = refs.astra(deg)
    o = b.part.point("optical", b.at)
    t = b.at.wrapped.Transformation()

    def axis(x, y, z):
        v = cq.Vector(x, y, z).wrapped.Transformed(t)
        return cq.Vector(v.X(), v.Y(), v.Z())
    fwd, left, up = axis(1, 0, 0), axis(0, 1, 0), axis(0, 0, 1)
    th, tv = math.tan(math.radians(FOV_H / 2)), math.tan(math.radians(FOV_V / 2))

    def rect(d):
        c = o + fwd * d
        return cq.Wire.makePolygon([c + left * (sx * th * d) + up * (sy * tv * d)
                                    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))], close=True)
    return cq.Solid.makeLoft([rect(1.0), rect(FOV_RANGE)], True)


def tyres():
    out = []
    for n, x, side in (("fl", AXLE_X, 1), ("rl", -AXLE_X, 1), ("fr", AXLE_X, -1), ("rr", -AXLE_X, -1)):
        y0 = side * WHEEL_Y - WHEEL_W / 2
        out.append((n, cq.Solid.makeCylinder(WHEEL_R, WHEEL_W, cq.Vector(x, y0, WHEEL_R), cq.Vector(0, 1, 0))))
    return out


def battery_path(bb, side):
    """Lift, slide back, slide out, lift until its bottom clears the shoulder's inner edge, take it
    out sideways: the solids the pack sweeps (hatch off)."""
    dz = BAT_LIFT_Z - bb.zmin
    zt = bb.zmax + dz
    o = side * BAT_OUT
    y0, y1 = sorted((bb.ymin, bb.ymax))
    box = lambda x0, x1, ya, yb, z0, z1: cq.Solid.makeBox(x1 - x0, yb - ya, z1 - z0, cq.Vector(x0, ya, z0))
    yo0, yo1 = sorted((y0 + o, y1 + o))
    return [box(bb.xmin, bb.xmax, y0, y1, bb.zmax, zt),
            box(bb.xmin - BAT_BACK, bb.xmax, y0, y1, BAT_LIFT_Z, zt),
            box(bb.xmin - BAT_BACK, bb.xmax - BAT_BACK, min(y0, yo0), max(y1, yo1), BAT_LIFT_Z, zt),
            box(bb.xmin - BAT_BACK, bb.xmax - BAT_BACK, yo0, yo1, BAT_LIFT_Z, SH_IN[1] + zt - BAT_LIFT_Z),
            box(bb.xmin - BAT_BACK, bb.xmax - BAT_BACK, min(yo0, yo0 + o * 8), max(yo1, yo1 + o * 8),
                SH_IN[1], SH_IN[1] + zt - BAT_LIFT_Z)]


def overhangs(shape):
    """Faces of a part as it prints that face down steeper than 44 degrees off the bed, not on it:
    (total area, biggest single face) in mm2. Faces up to BRIDGE_MM2 are short bridges (screw seats)."""
    total, big = 0.0, 0.0
    for f in shape.Faces():
        if f.Center().z < 0.05:
            continue
        try:
            n = f.normalAt()
        except Exception:                      # a degenerate face has no normal
            continue
        if n.z < -0.72:
            total, big = total + f.Area(), max(big, f.Area())
    return total, big


def thin_strokes(text, cap):
    """Glyphs that break or vanish when shrunk by 0.4 mm a side: strokes under 0.8 mm."""
    g = outline(text, cap / marks.CAP_PER_EM, marks.FONT)
    polys = list(getattr(g, "geoms", [g]))
    bad = []
    for p in polys:
        q = p.buffer(-0.4)
        if q.is_empty or len(getattr(q, "geoms", [q])) > 1:
            bad.append(round(p.bounds[0], 1))
    return bad


def vents():
    """Intake: the two gaps between the steps, open between the spines. Exhaust: the left gills,
    the right connector window and the bulkhead's three upper slots."""
    from shell import rear
    gaps = [(STEPS_X[0][0] - STEPS_X[1][1], STEP_TOP[1] - C), (STEPS_X[1][0] - STEPS_X[2][1], STEP_TOP[2] - C)]
    intake = sum(g * 2 * (spine_y(z) - T) for g, z in gaps)
    gills = len(top.GILLS_X) * 12.0 * 30.0
    wx0, wx1, wz = top.WINDOW
    window = (wx1 - wx0) * (wz - top.SPINE_Z0)
    slots = len(rear.SLOTS) * 60.0 * 6.0
    return dict(intake=intake, gills=gills, window=window, slots=slots, exhaust=gills + window + slots)


def run(frame, bought, balance, cradle):
    """frame: [(name, shape, part)]; bought: {name: Bought}; balance: from checks.run on the bare robot."""
    problems = []
    P = parts()
    shell = placed()
    mech = [(n, s) for n, s, _ in frame] + [(n, b.shape) for n, b in bought.items()]
    hits = []
    for vn, vs in voice.references().items():            # the voice's bought parts against the robot
        for n, m in mech:
            v = _hit(vs, m)
            if v > TOUCH_MM3:
                hits.append(f"{vn} and {n}: {v:.0f} mm3")
    mech += list(voice.references().items())
    for inst, _, s in shell:
        for n, m in mech:
            v = _hit(s, m)
            if v > TOUCH_MM3:
                hits.append(f"{inst} and {n}: {v:.0f} mm3")
        for deg in (10.0, 20.0):
            for n, m in camera_at(deg, cradle):
                v = _hit(s, m)
                if v > TOUCH_MM3:
                    hits.append(f"{inst} and {n} at {deg:.0f} deg: {v:.0f} mm3")
    for i, (a, _, sa) in enumerate(shell):
        for b, _, sb in shell[i + 1:]:
            if a.replace("shell_letters_", "shell_") == b.replace("shell_letters_", "shell_"):
                continue
            v = _hit(sa, sb)
            if v > TOUCH_MM3:
                hits.append(f"{a} and {b}: {v:.0f} mm3")
    problems += [f"intersect: {h}" for h in hits]

    gap_min = SH["tyre_gap_min_mm"]
    gaps = []
    for inst, name, s in shell:
        if name == "hub_cap":
            continue
        for n, env in tyres():
            bs, be = s.BoundingBox(), env.BoundingBox()
            if bs.xmin > be.xmax + 20 or be.xmin > bs.xmax + 20 or bs.ymin > be.ymax + 20 or be.ymin > bs.ymax + 20 or bs.zmin > be.zmax + 20:
                continue
            gaps.append((s.distance(env), inst, n))
    tyre = min(gaps)
    if tyre[0] < gap_min - 0.05:
        problems.append(f"{tyre[1]} is {tyre[0]:.1f} mm from the {tyre[2]} tyre (at least {gap_min:.0f})")

    highest = max((s.BoundingBox().zmax, inst) for inst, _, s in shell)
    if highest[0] > SCAN_Z - SCAN_MARGIN:
        problems.append(f"{highest[1]} reaches z = {highest[0]:.1f}, within {SCAN_MARGIN:.0f} mm of the scan plane")

    fov = []
    for deg in (0.0, 10.0, 20.0):
        f = frustum(deg)
        for inst, _, s in shell:
            v = _hit(s, f)
            if v > TOUCH_MM3:
                fov.append(f"{inst} in the camera view at {deg:.0f} deg: {v:.0f} mm3")
    problems += fov

    beds, hang = {}, {}
    for name, p in P.items():
        if len(p.shape.Solids()) != 1:
            problems.append(f"{name} is {len(p.shape.Solids())} separate pieces, not one")
        flat = print_shape(p)
        bb = flat.BoundingBox()
        beds[name] = (bb.xlen, bb.ylen, bb.zlen)
        hang[name] = overhangs(flat)
        if hang[name][1] > BRIDGE_MM2:
            problems.append(f"{name} has a {hang[name][1]:.0f} mm2 overhang as it prints: it needs supports")
        if max(bb.xlen, bb.ylen) > BED_MM or bb.zlen > BED_Z:
            problems.append(f"{name} does not fit the bed as it prints: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}")

    jet = bought["pcb_jetson_1"].shape.BoundingBox()
    head = SH["jetson_headroom_mm"]
    room = cq.Solid.makeBox(jet.xlen, jet.ylen, head, cq.Vector(jet.xmin, jet.ymin, jet.zmax))
    over = [(s.BoundingBox().zmin, inst) for inst, _, s in shell if _hit(s, room) > 0.01]
    column = cq.Solid.makeBox(jet.xlen, jet.ylen, 200.0, cq.Vector(jet.xmin, jet.ymin, jet.zmax))
    above = min((s.intersect(column).BoundingBox().zmin - jet.zmax, inst) for inst, _, s in shell if _hit(s, column) > 0.01)
    problems += [f"{n} is within {head:.0f} mm over the Jetson" for _, n in over]

    v = vents()
    for k in ("intake", "exhaust"):
        if v[k] < FAN_MM2:
            problems.append(f"Jetson {k} {v[k]:.0f} mm2 is under a 40 mm fan's {FAN_MM2:.0f} mm2")

    bat, bat_z0 = [], 0.0
    others = [(inst, s) for inst, name, s in shell if not name.startswith("hatch")] + \
             [(n, m) for n, m in mech if not n.startswith("bat_")]
    for n, b in bought.items():
        if not n.startswith("bat_"):
            continue
        bb = b.shape.BoundingBox()
        bat_z0 = bb.zmin
        side = 1 if bb.ymin > 0 else -1
        for k, sweep in enumerate(battery_path(bb, side), 1):
            for o, s in others:
                if _hit(sweep, s) > TOUCH_MM3:
                    bat.append(f"{n}, move {k}, meets {o}")
    problems += bat

    thin = {t: thin_strokes(t, c) for t, c in ((marks.NAME, marks.NAME_CAP), (marks.MODEL, marks.MODEL_CAP),
                                               (marks.MODEL_ID, marks.MODEL_CAP))}
    problems += [f"'{t}' has strokes under 0.8 mm at x = {b}" for t, b in thin.items() if b]
    if min(marks.NAME_CAP, marks.MODEL_CAP) < 6.0:
        problems.append("letters under 6 mm")

    from layout import DENSITY_G_CM3
    printed_g = {name: sum(1 for _ in p.places) * p.shape.Volume() / 1000 * DENSITY_G_CM3[p.material] * p.fill
                 for name, p in P.items()}
    F = fa.fasteners(light_bar=True, voice_pod=True)
    bare = balance["total"]
    budget = SH["mass_budget_share"] * bare

    def weigh(opts):
        printed = sum(g for n, g in printed_g.items() if not P[n].optional or P[n].option in opts)
        return printed + fa.mass_g(fa.fasteners(light_bar="light bar" in opts, voice_pod="voice" in opts))
    options = {k: weigh(o) for k, o in (("none", ()), ("light bar", ("light bar",)), ("voice", ("voice",)),
                                         ("both", ("light bar", "voice")))}
    with_bar, without = options["both"], options["none"]
    if with_bar > budget:
        problems.append(f"the shell with both options weighs {with_bar:.0f} g, over its budget of {budget:.0f} g")
    cavity = voice.cavity_cm3(P["voice_pod"].shape)
    if not 15.0 <= cavity <= 20.0:
        problems.append(f"the speaker's back cavity is {cavity:.1f} cm3, not 15 to 20")

    res = dict(hits=hits, tyre=tyre, highest=highest, fov=fov, beds=beds, hang=hang, jet_top=jet.zmax, above_jet=above, vents=v,
               battery=bat, bat_z0=bat_z0, thin=thin, printed_g=printed_g, fast=F, fast_g=fa.mass_g(F), with_bar=with_bar,
               without=without, options=options, cavity=cavity, bare=bare, budget=budget, shell=shell)
    return res, problems
