"""The shell's checks, on the real parts against the real frame. `run` returns (results, problems):

- no shell part intersects the frame, a bought part (the voice and eye parts included) or another shell part,
  with the camera at 0, 10 and 20 degrees;
- every M3 screw's shank runs free through its holes, engages its insert or nut, and a hex key reaches its head
  with the parts of its own and earlier steps in place;
- the tyre gap, the scan plane, the camera's view, the Jetson's headroom and air, the batteries' way out;
- every part one piece, on the bed, no longer than part_length_max_mm, no face that needs a support;
- letter strokes; the speaker's cavity; the mass against its budget."""
import math

from layout import BED_MM, P, SCAN_Z

from shell import fasteners as fa
from shell import marks, voice
from shell.dims import SH, VOICE
from shell.hull import TAIL_X1
from shell.parts import extras, parts, placed
from shell.proof import battery_path, box, camera_at, frustum, head, hit, key, overhangs, shank, thin_strokes, tyres

TOUCH_MM3 = 1.0
BED_Z = 240.0
FAN_MM2 = math.pi * 20 ** 2
BRIDGE_MM2 = 60.0
ENGAGE_MIN = {"insert": 4.0, "nut": 2.4}            # thread an M3 must have in its insert or nut
OWN = {("shell_voice_box", "ref_voice_speaker"), ("shell_mast", "shell_wing_l"), ("shell_mast_tip", "shell_mast")}      # pressed or glued together


def _own(a, b):
    return (a, b) in OWN or (b, a) in OWN


def _interference(shell, mech, cradle):
    hits = []
    cams = [(d, camera_at(d, cradle)) for d in P["camera"]["tilt_steps_deg"][1:]]
    for i, (a, _, sa) in enumerate(shell):
        for n, m in mech:
            v = 0.0 if _own(a, n) else hit(sa, m)
            if v > TOUCH_MM3:
                hits.append(f"{a} and {n}: {v:.0f} mm3")
        for d, cam in cams:
            hits += [f"{a} and {n} at {d:.0f} deg" for n, m in cam if hit(sa, m) > TOUCH_MM3]
        for b, _, sb in shell[i + 1:]:
            v = 0.0 if _own(a, b) else hit(sa, sb)
            if v > TOUCH_MM3:
                hits.append(f"{a} and {b}: {v:.0f} mm3")
    return hits


def _screws(F, shell, frame):
    """Shanks clear, threads engaged, heads and keys free. Returns the problems and the smallest engagement."""
    bad, least = [], (99.0, "")
    by = {f["name"]: f for f in F}
    stage = {inst: parts()[n].stage for inst, n, _ in shell}
    solids = [(n, s, 0) for n, s, _ in frame] + [(i, s, stage[i]) for i, _, s in shell]
    for f in F:
        if f["kind"] != "m3":
            continue
        for n, s, _ in solids:
            v = hit(shank(f), s)
            if v > TOUCH_MM3:
                bad.append(f"{f['name']} runs into {n}: {v:.0f} mm3")
            if hit(head(f), s) > TOUCH_MM3:
                bad.append(f"the head of {f['name']} meets {n}")
        for n, s, at in solids:
            if at <= f["stage"] and hit(key(f), s) > TOUCH_MM3:
                bad.append(f"no room for a key on {f['name']}: {n}")
        face = by[f["into"]]["seat"] if f["into"] in by else (*f["seat"][:2], fa.POST_INSERT_Z)
        kind = by[f["into"]]["kind"] if f["into"] in by else "insert"
        depth = sum((a - b) * c for a, b, c in zip(f["seat"], face, f["out"]))
        eng = f["length"] - depth
        if kind == "insert":
            least = min(least, (eng, f["name"]))
        if eng < ENGAGE_MIN[kind] - 0.05:
            bad.append(f"{f['name']} has {eng:.1f} mm in its {kind}, under {ENGAGE_MIN[kind]:.1f}")
    return bad, least


def _tyre_gap(shell):
    gaps = []
    for inst, name, s in shell:
        if name.startswith("hub_cap"):
            continue
        bs = s.BoundingBox()
        for n, env in tyres():
            be = env.BoundingBox()
            if bs.xmin < be.xmax + 20 and be.xmin < bs.xmax + 20 and bs.ymin < be.ymax + 20 and be.ymin < bs.ymax + 20 and bs.zmin < be.zmax + 20:
                gaps.append((s.distance(env), inst, n))
    return min(gaps)


def _prints(PP, problems):
    beds, hang = {}, {}
    for name, p in PP.items():
        if len(p.solid.Solids()) != 1 or not p.solid.isValid():
            problems.append(f"{name} is not one sound solid ({len(p.solid.Solids())} pieces)")
        bb = p.flat.BoundingBox()
        beds[name] = (bb.xlen, bb.ylen, bb.zlen)
        hang[name] = overhangs(p.flat)
        if hang[name][0] > BRIDGE_MM2:
            problems.append(f"{name} has a {hang[name][0]:.0f} mm2 overhang as it prints, at {hang[name][1]}: it needs supports")
        if max(bb.xlen, bb.ylen) > min(BED_MM, SH["part_length_max_mm"]) + 0.05 or bb.zlen > BED_Z:
            problems.append(f"{name} is too long as it prints: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
    return beds, hang


def _jetson(bought, shell, problems):
    jet, room = bought["pcb_jetson_1"].shape.BoundingBox(), SH["jetson_headroom_mm"]
    col = box(jet.xmin, jet.xmax, jet.ymin, jet.ymax, jet.zmax, jet.zmax + 200.0)
    above = min((s.intersect(col).BoundingBox().zmin - jet.zmax, inst) for inst, _, s in shell if hit(s, col) > 0.01)
    if above[0] < room:
        problems.append(f"{above[1]} is {above[0]:.1f} mm over the Jetson, under {room:.0f}")
    return jet.zmax, above


def _batteries(bought, shell, mech, problems):
    PP = parts()
    fixed = [(i, s) for i, n, s in shell if not PP[n].door] + [(n, m) for n, m in mech if not n.startswith("bat_")]
    fixed = [(n, m) for n, m in fixed if n != "ref_voice_speaker"]              # rides in its box on the wing
    z0 = 0.0
    for n, b in bought.items():
        if n.startswith("bat_"):
            z0 = b.shape.BoundingBox().zmin
            for k, sweep in enumerate(battery_path(b.shape.BoundingBox()), 1):
                problems += [f"{n}, move {k}, meets {o}" for o, s in fixed if hit(sweep, s) > TOUCH_MM3]
    return z0


def _mass(balance, problems):
    PP, F = parts(), fa.fasteners()
    grams = {n: p.grams * len(p.copies) for n, p in PP.items() if p.counted}
    opt = {o: sum(g for n, g in grams.items() if PP[n].option == o) for o in ("voice", "eye")}
    fast = fa.mass_g(F)
    full, budget = sum(grams.values()) + fast, SH["mass_budget_share"] * balance["total"]
    if full > budget:
        problems.append(f"the shell weighs {full:.1f} g with its options, over its budget of {budget:.0f} g")
    return dict(grams=grams, options=opt, fast=F, fast_g=fast, full=full, plain=full - sum(opt.values()), budget=budget, bare=balance["total"])


def run(frame, bought, balance, cradle):
    """frame: [(name, shape, part)]; bought: {name: Bought}; balance: from checks.run on the bare robot."""
    problems, PP, shell, X = [], parts(), placed(), extras()
    ref = {**voice.references(TAIL_X1), "ref_eye_oled": X["eye"]["module"]}
    mech = [(n, s) for n, s, _ in frame] + [(n, b.shape) for n, b in bought.items()]
    for rn, rs in ref.items():
        problems += [f"intersect: {rn} and {n}" for n, m in mech if hit(rs, m) > TOUCH_MM3]
    mech += list(ref.items())
    problems += [f"intersect: {h}" for h in _interference(shell, mech, cradle)]
    bad, least = _screws(fa.fasteners(), shell, frame)
    problems += bad

    tyre = _tyre_gap(shell)
    if tyre[0] < SH["tyre_gap_min_mm"]:
        problems.append(f"{tyre[1]} is {tyre[0]:.1f} mm from the {tyre[2]} tyre")
    highest = max((s.BoundingBox().zmax, inst) for inst, _, s in shell)
    if highest[0] > SCAN_Z - SH["scan_margin_mm"]:
        problems.append(f"{highest[1]} reaches z = {highest[0]:.1f}, too near the scan plane")
    for deg in P["camera"]["tilt_steps_deg"]:
        f = frustum(deg)
        problems += [f"{i} is in the camera's view at {deg:.0f} deg" for i, _, s in shell if hit(s, f) > TOUCH_MM3]
    beds, hang = _prints(PP, problems)
    jet_top, above = _jetson(bought, shell, problems)
    for k in ("intake", "exhaust"):
        if X["vents"][k] < FAN_MM2:
            problems.append(f"Jetson {k} {X['vents'][k]:.0f} mm2 is under a 40 mm fan's {FAN_MM2:.0f} mm2")
    bat_z0 = _batteries(bought, shell, mech, problems)
    for t, c in marks.all_texts():
        if thin_strokes(t, c):
            problems.append(f"'{t}' has strokes under {SH['stroke_min_mm']} mm")
    lo, hi = VOICE["cavity_cm3"]
    if not lo <= X["cavity"] <= hi:
        problems.append(f"the speaker's back cavity is {X['cavity']:.1f} cm3, not {lo:.0f} to {hi:.0f}")
    m = _mass(balance, problems)
    return dict(tyre=tyre, highest=highest, beds=beds, hang=hang, jet_top=jet_top, above_jet=above, vents=X["vents"], cavity=X["cavity"],
                bat_z0=bat_z0, engage=least, shell=shell, **m), problems
