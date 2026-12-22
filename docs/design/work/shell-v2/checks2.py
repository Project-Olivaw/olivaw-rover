"""The stage B checks, redone for any stage C concept on the real frame (hardware/cad, read only):

- no part intersects the frame, a bought part (the voice and eye parts included) or another part,
  with the camera at 0, 10 and 20 degrees;
- at least tyre_gap_min_mm from the cylinder a spinning tyre sweeps (the hub caps ride on the wheel);
- every part under the lidar scan plane less 4 mm; nothing in the camera's view at 0, 10, 20 degrees;
- every part one piece, on a 200 x 200 bed as it prints, no face steeper than 44 degrees looking down
  over 60 mm2 (bridged screw seats);
- jetson_headroom_mm free over today's Jetson model; intake and exhaust each over a 40 mm fan's area;
- both batteries come out (lift, slide back, sideways over the wheels) with only the doors off;
- lettering strokes of 0.8 mm or more; the mass against the budget; the speaker box 15 to 20 cm3.
"""
import math

import cadquery as cq

import base
import kit

TOUCH = 1.0
FAN_MM2 = math.pi * 20 ** 2
BRIDGE_MM2 = 60.0
BAT_LIFT_Z, BAT_BACK = 86.0, 15.0


def hit(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin > bb.xmax or bb.xmin > ba.xmax or ba.ymin > bb.ymax or bb.ymin > ba.ymax or ba.zmin > bb.zmax or bb.zmin > ba.zmax:
        return 0.0
    return a.intersect(b).Volume()


def instances(P):
    return [(n, i, s) for n, i, s, _ in base.instances(P)]


def tyres():
    from layout import AXLE_X
    out = []
    for n, x, side in (("fl", AXLE_X, 1), ("rl", -AXLE_X, 1), ("fr", AXLE_X, -1), ("rr", -AXLE_X, -1)):
        y0 = side * base.WHEEL_Y - base.WHEEL_W / 2
        out.append((n, cq.Solid.makeCylinder(base.WHEEL_R, base.WHEEL_W, cq.Vector(x, y0, base.WHEEL_R), cq.Vector(0, 1, 0))))
    return out


def overhangs(shape):
    """(total area, biggest face, its centre) of the faces looking down steeper than 44 degrees, off the bed."""
    total, big, where = 0.0, 0.0, None
    for f in shape.Faces():
        if f.Center().z < 0.05:
            continue
        try:
            n = f.normalAt()
        except Exception:  # noqa: BLE001 - a degenerate face has no normal
            continue
        if n.z < -0.72:
            total = total + f.Area()
            if f.Area() > big:
                big, where = f.Area(), tuple(round(v, 1) for v in f.Center().toTuple())
    return total, big, where


def battery_path(bb):
    side = 1 if bb.ymin > 0 else -1
    zt = bb.zmax + BAT_LIFT_Z - bb.zmin
    y0, y1 = bb.ymin, bb.ymax
    far = (y0, 260.0) if side > 0 else (-260.0, y1)
    return [kit.box(bb.xmin, bb.xmax, y0, y1, bb.zmax, zt),
            kit.box(bb.xmin - BAT_BACK, bb.xmax, y0, y1, BAT_LIFT_Z, zt),
            kit.box(bb.xmin - BAT_BACK, bb.xmax - BAT_BACK, far[0], far[1], BAT_LIFT_Z, zt)]


def thin_strokes(text, cap):
    from shell.glyphs import outline
    g = outline(text, cap / base.CAP_PER_EM, base.FONT)
    bad = []
    for p in list(getattr(g, "geoms", [g])):
        q = p.buffer(-0.4)
        if q.is_empty or len(getattr(q, "geoms", [q])) > 1:
            bad.append(round(p.bounds[0], 1))
    return bad


def run(concept, P, hw, ex):
    """P: {name: spec}; hw: [(name, head or None, grams)]; ex: the concept's extras() dict."""
    from shell import checks as sb
    from shell import marks
    solids, bought, balance, cradle = base.frame()
    problems, res = [], {}
    insts = instances(P)
    refs_ = dict(ex.get("refs", {}))
    mech = [(n, s) for n, s, _ in solids] + [(n, b.shape) for n, b in bought.items()] + list(refs_.items())
    allowed = tuple(ex.get("allowed", ()))

    def ok_pair(a, b):
        return any((a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)) for p, q in allowed)
    hits = []
    for rn, rs in refs_.items():
        for n, m in mech:
            if n != rn and not ok_pair(rn, n) and hit(rs, m) > TOUCH:
                hits.append(f"{rn} and {n}")
    for _, inst, s in insts:
        for n, m in mech:
            if not ok_pair(inst, n) and hit(s, m) > TOUCH:
                hits.append(f"{inst} and {n}: {hit(s, m):.0f} mm3")
        for deg in (10.0, 20.0):
            for n, m in sb.camera_at(deg, cradle):
                if hit(s, m) > TOUCH:
                    hits.append(f"{inst} and {n} at {deg:.0f} deg")
    for i, (_, a, sa) in enumerate(insts):
        for _, b, sb_ in insts[i + 1:]:
            if not ok_pair(a, b):
                v = hit(sa, sb_)
                if v > TOUCH:
                    hits.append(f"{a} and {b}: {v:.0f} mm3")
    problems += [f"intersect: {h}" for h in hits]

    gaps = []
    for name, inst, s in insts:
        if name.startswith("hub_cap"):
            continue
        bs = s.BoundingBox()
        for n, env in tyres():
            be = env.BoundingBox()
            if bs.xmin > be.xmax + 20 or be.xmin > bs.xmax + 20 or bs.ymin > be.ymax + 20 or be.ymin > bs.ymax + 20 or bs.zmin > be.zmax + 20:
                continue
            gaps.append((round(s.distance(env), 2), inst, n))
    res["tyre"] = min(gaps) if gaps else (999.0, "none", "")
    if res["tyre"][0] < base.TYRE_GAP - 0.05:
        problems.append(f"{res['tyre'][1]} is {res['tyre'][0]:.1f} mm from the {res['tyre'][2]} tyre")

    res["highest"] = max((round(s.BoundingBox().zmax, 2), inst) for _, inst, s in insts)
    if res["highest"][0] > base.SCAN_TOP:
        problems.append(f"{res['highest'][1]} reaches z = {res['highest'][0]:.1f}, within 4 mm of the scan plane")
    res["scan_margin"] = round(base.SCAN_Z - res["highest"][0], 1)

    for deg in (0.0, 10.0, 20.0):
        f = sb.frustum(deg)
        for _, inst, s in insts:
            if hit(s, f) > TOUCH:
                problems.append(f"{inst} is in the camera's view at {deg:.0f} deg")

    beds, hang = {}, {}
    for name, sp in P.items():
        flat = sp["flat"]
        if len(flat.Solids()) != 1:
            problems.append(f"{name} is {len(flat.Solids())} pieces, not one")
        bb = flat.BoundingBox()
        beds[name] = (round(bb.xlen), round(bb.ylen), round(bb.zlen, 1))
        hang[name] = overhangs(flat)
        if hang[name][1] > BRIDGE_MM2:
            problems.append(f"{name} has a {hang[name][1]:.0f} mm2 overhang as it prints (bed frame {hang[name][2]})")
        if max(bb.xlen, bb.ylen) > 200.05 or bb.zlen > 240:
            problems.append(f"{name} does not fit the bed: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}")
    res["beds"], res["hang_max"] = beds, max(h[1] for h in hang.values())

    x0, x1, y0, y1, top = base.JET
    room = kit.box(x0, x1, y0, y1, top, top + base.JET_HEADROOM)
    col = kit.box(x0, x1, y0, y1, top, top + 200)
    over = [inst for _, inst, s in insts if hit(s, room) > 0.01]
    problems += [f"{n} is within {base.JET_HEADROOM:.0f} mm over the Jetson" for n in over]
    above = [(round(s.intersect(col).BoundingBox().zmin - top, 1), inst) for _, inst, s in insts if hit(s, col) > 0.01]
    res["jetson"] = min(above) if above else (None, "open")

    v = ex["vents"]
    res["vents"] = {k: round(sum(a for _, a in v[k])) for k in ("intake", "exhaust")}
    res["vent_list"] = v
    for k, a in res["vents"].items():
        if a < FAN_MM2:
            problems.append(f"Jetson {k} {a} mm2 is under a 40 mm fan's {FAN_MM2:.0f} mm2")

    fixed = [(inst, s) for name, inst, s in insts if not P[name]["door"]] + [(n, m) for n, m in mech if not n.startswith("bat_")]
    bat = []
    for n, b in bought.items():
        if n.startswith("bat_"):
            for k, sweep in enumerate(battery_path(b.shape.BoundingBox()), 1):
                bat += [f"{n}, move {k}, meets {o}" for o, s in fixed if hit(sweep, s) > TOUCH]
    problems += bat
    res["doors"] = sorted({inst for name, inst, _ in insts if P[name]["door"]})

    texts = [(marks.NAME, marks.NAME_CAP), (marks.MODEL, marks.MODEL_CAP), (marks.MODEL_ID, marks.MODEL_CAP)] + base.TEXTS
    thin = {f"{t} ({c} mm)": thin_strokes(t, c) for t, c in texts}
    problems += [f"'{t}' has strokes under 0.8 mm" for t, b in thin.items() if b]
    res["texts"] = sorted(thin)

    voice = ex.get("voice")
    if voice:
        res["cavity"] = round(voice["cavity"], 1)
        if not 15.0 <= voice["cavity"] <= 20.0:
            problems.append(f"speaker box {voice['cavity']:.1f} cm3, not 15 to 20")
        if not 5.0 <= voice["port"] <= 6.0:
            problems.append(f"speaker port {voice['port']} mm, not 5 to 6")
    mass(P, hw, balance, insts, res, problems)
    return res, problems


def grams(sp):
    return sp["flat"].Volume() / 1000 * base.DENS[sp["material"]] * sp["fill"]


def mass(P, hw, balance, insts, res, problems):
    from shell.report import drive_margins
    per = {name: grams(sp) for name, sp in P.items()}
    hw_g = sum(g for _, _, g in hw)
    opt = {}
    for name, sp in P.items():
        if sp["option"]:
            opt[sp["option"]] = opt.get(sp["option"], 0.0) + per[name] * sp["qty"]
    total = sum(per[n] * P[n]["qty"] for n in P) + hw_g
    bare = balance["total"]
    budget = base.BUDGET_SHARE * bare
    res.update(printed=round(sum(per[n] * P[n]["qty"] for n in P), 1), hardware=round(hw_g, 1), shell=round(total, 1),
               without_options=round(total - sum(opt.values()), 1), options={k: round(v, 1) for k, v in opt.items()},
               bare=round(bare), budget=round(budget), per={n: round(g, 1) for n, g in per.items()},
               share=round(100 * total / bare, 1))
    if total > budget:
        problems.append(f"MASS: the shell weighs {total:.0f} g with its options, over the {budget:.0f} g budget")
    items = [(s.Center(), m) for _, s, m in balance["items"]]
    for name, inst, s in insts:
        items.append((s.Center(), per[name]))
    for _, head, g in hw:
        if head is not None:
            items.append((head.Center(), g))
    tot = sum(m for _, m in items) + balance["wiring_g"]
    cx = sum(c.x * m for c, m in items) / tot
    cy = sum(c.y * m for c, m in items) / tot
    cz = (sum(c.z * m for c, m in items) + balance["wiring_g"] * balance["wiring_z"]) / tot
    from layout import AXLE_X, WHEEL_Y
    tip = (math.degrees(math.atan2(WHEEL_Y - abs(cy), cz)), math.degrees(math.atan2(AXLE_X - abs(cx), cz)))
    d0, d1 = drive_margins(bare), drive_margins(tot)
    res.update(robot=round(tot), com=[round(c, 1) for c in (cx, cy, cz)], tip=[round(t, 1) for t in tip],
               bare_com=[round(c, 1) for c in balance["com"]],
               drive=dict(spin=[round(100 * d0["spin"]), round(100 * d1["spin"])], ramp=[round(100 * d0["ramp"]), round(100 * d1["ramp"])],
                          cruise=[round(d0["cruise"]), round(d1["cruise"])], amps=round(d1["amps"], 2)))
    if min(tip) < 30:
        problems.append(f"tip-over {min(tip):.0f} deg under 30")
