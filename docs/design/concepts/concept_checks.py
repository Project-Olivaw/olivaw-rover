"""The checks every concept must pass, measured on the CAD, not estimated by eye:

- no shell part intersects the mechanism, at every camera tilt (the camera and its cradle swing);
- at least 4 mm between any shell part and the envelope a spinning tyre sweeps;
- the lidar scan plane: what crosses the slab from 4 mm under to 10 mm over the plane, and the angles
  it hides from the lidar;
- the Astra Pro's field of view at 0, 10 and 20 degrees of tilt;
- every part fits the 200 x 200 mm bed lying on its largest face (oriented bounding box);
- mass, centre of mass, tip-over, ground clearance, height, motor torque and speed margins."""
import math

import cadquery as cq
from OCP.Bnd import Bnd_OBB
from OCP.BRepBndLib import BRepBndLib

import base
from base import LIDAR_X, SCAN_Z, P

TOUCH_MM3 = 1.0
SCAN_MARGIN = 4.0
TYRE_GAP = 4.0
FOV_H, FOV_V = 66.1, 49.5        # widest of the published depth and colour fields of view [measure]
FOV_RANGE = 600.0                # far enough to pass the robot's own nose and wheels
TILTS = (0.0, 10.0, 20.0)
G = 9.81
MU_TURN = 0.8                    # TPU on a tiled floor, sideways [measure]
V_NOMINAL = 11.1                 # 3S at its nominal voltage


def obb_dims(shape):
    b = Bnd_OBB()
    BRepBndLib.AddOBB_s(shape.wrapped, b, True, True, False)
    return sorted((2 * b.XHSize(), 2 * b.YHSize(), 2 * b.ZHSize()))


def frustum(o, fwd, left, up, reach=FOV_RANGE):
    """The camera's field of view as a solid, from 1 mm in front of the lens to `reach`."""
    th, tv = math.tan(math.radians(FOV_H / 2)), math.tan(math.radians(FOV_V / 2))

    def rect(d):
        c = o + fwd * d
        pts = [c + left * (sx * th * d) + up * (sy * tv * d) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        return cq.Wire.makePolygon(pts, close=True)
    return cq.Solid.makeLoft([rect(1.0), rect(reach)], True)


def scan_slab():
    return cq.Solid.makeCylinder(1500.0, SCAN_MARGIN + 10.0, cq.Vector(LIDAR_X, 0, SCAN_Z - SCAN_MARGIN), cq.Vector(0, 0, 1))


def _hit(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin > bb.xmax or bb.xmin > ba.xmax or ba.ymin > bb.ymax or bb.ymin > ba.ymax or ba.zmin > bb.zmax or bb.zmin > ba.zmax:
        return 0.0
    return a.intersect(b).Volume()


def blocked_sector(shape):
    """The lidar angles (degrees, 0 = forward, counter-clockwise) a shape hides inside the slab."""
    common = shape.intersect(scan_slab())
    if common.Volume() < TOUCH_MM3:
        return None
    verts, _ = common.tessellate(0.2, 0.1)
    ang = sorted(math.degrees(math.atan2(v.y, v.x - LIDAR_X)) % 360 for v in verts)
    gaps = [(ang[(i + 1) % len(ang)] - ang[i]) % 360 for i in range(len(ang))]
    i = max(range(len(gaps)), key=gaps.__getitem__)      # the biggest empty gap is the visible part
    start, end = ang[(i + 1) % len(ang)], ang[i]
    dist = min(math.hypot(v.x - LIDAR_X, v.y) for v in verts)
    return start, end, (end - start) % 360, dist


def drive_margins(mass_g, wheel_d_mm):
    """Torque and speed of the JGA25-370 (seller table [measure]) at the pack's nominal voltage."""
    m = P["motor"]
    r = wheel_d_mm / 2000
    k = V_NOMINAL / m["rated_voltage_v"]
    stall = m["stall_torque_kgf_cm"] * 0.0980665 * k            # N m per motor
    rpm0 = m["no_load_rpm"] * k
    w = mass_g / 1000 * G
    a, b = P["drive"]["wheelbase_mm"] / 1000, P["drive"]["track_mm"] / 1000
    f_spin = MU_TURN * w * a / (4 * b)                          # per wheel, turning on the spot
    f_ramp = w * math.sin(math.radians(15)) / 4 + 0.03 * w / 4   # per wheel, 15 degree ramp plus rolling
    t_spin, t_ramp = f_spin * r, f_ramp * r
    v0 = rpm0 / 60 * 2 * math.pi * r * 1000                     # mm/s, no load
    vmax = P["drive"]["max_speed_mm_s"]
    cruise = 0.03 * w / 4 * r / stall                          # share of stall torque on the flat
    return {
        "weight_n": w, "stall_nm": stall, "spin_share": t_spin / stall, "ramp_share": t_ramp / stall,
        "v_noload_mm_s": v0, "v_cruise_mm_s": v0 * (1 - cruise), "speed_headroom": v0 * (1 - cruise) / vmax - 1,
        "spin_current_a": m["no_load_current_a"] + (m["stall_current_a"] - m["no_load_current_a"]) * t_spin / stall,
        "m_per_count_mm": math.pi * wheel_d_mm / (m["encoder_ppr_motor"] * 4 * m["gear_ratio"]),
    }


def run(concept):
    """concept: module with LIFT, WHEEL_D, pieces(), vents(). Returns (result dict, problems)."""
    lift, wheel_d = concept.LIFT, concept.WHEEL_D
    mech = base.mechanism(lift, keep_lidar=True, wheels=not concept.OWN_WHEELS)
    pieces = concept.pieces()
    problems, res = [], {"lift": lift, "wheel_d": wheel_d}
    shells = [p for p in pieces if not p.name.startswith(("tp_tyre", "or_rim", "bk_rim"))]

    # interference with the mechanism (camera at 0 degrees), then the swinging camera
    hits = []
    for p in pieces:
        for it in mech:
            v = _hit(p.shape, it.shape)
            if v > TOUCH_MM3:
                hits.append(f"{p.name} x {it.name}: {v:.0f} mm3")
        for t in TILTS[1:]:
            for n, s in base.camera_pose(t, lift):
                v = _hit(p.shape, s)
                if v > TOUCH_MM3:
                    hits.append(f"{p.name} x {n} at {t:.0f} deg: {v:.0f} mm3")
    res["interference"] = hits
    problems += hits

    # tyre clearance: a spinning tyre sweeps a plain cylinder
    tyres = [(n, base.tyre_envelope(x, side, wheel_d, lift)) for n, x, side in base.corners()]
    gaps = []
    for p in shells:
        if p.name.startswith(("or_cap", "bk_cap", "wh_cap")):
            continue
        for n, env in tyres:
            bb, be = p.shape.BoundingBox(), env.BoundingBox()
            if bb.xmin > be.xmax + 20 or be.xmin > bb.xmax + 20 or bb.ymin > be.ymax + 20 or be.ymin > bb.ymax + 20 or bb.zmin > be.zmax + 20:
                continue
            gaps.append((p.shape.distance(env), p.name, n))
    res["tyre_gap"] = min(gaps) if gaps else (99.0, "-", "-")
    if gaps and min(gaps)[0] < TYRE_GAP - 0.05:
        problems.append(f"{min(gaps)[1]} is {min(gaps)[0]:.1f} mm from {min(gaps)[2]}'s tyre")

    # lidar: anything in the slab from 4 mm under the plane upwards
    blocked = []
    for p in pieces:
        if p.shape.BoundingBox().zmax > SCAN_Z - SCAN_MARGIN:
            s = blocked_sector(p.shape)
            if s:
                blocked.append((p.name,) + s)
    res["lidar_blocked"] = blocked
    allowed = getattr(concept, "ALLOWED_SHADOW", ())
    problems += [f"{b[0]} crosses the scan plane ({b[3]:.1f} deg)" for b in blocked if b[0] not in allowed]
    res["top_below_plane"] = max((p.shape.BoundingBox().zmax, p.name) for p in pieces if p.name not in allowed)

    # camera field of view
    fov = []
    for t in TILTS:
        f = frustum(*base.astra_optics(t, lift))
        for p in pieces:
            v = _hit(p.shape, f)
            if v > TOUCH_MM3:
                fov.append(f"{p.name} in the camera view at {t:.0f} deg: {v:.0f} mm3")
        for it in mech:
            if it.name in ("ref_astra_1", "astra_cradle_1"):
                continue
            v = _hit(it.shape, f)
            if v > TOUCH_MM3:
                fov.append(f"{it.name} in the camera view at {t:.0f} deg: {v:.0f} mm3")
    res["fov"] = fov
    problems += fov

    # bed
    beds = []
    for p in pieces:
        d = obb_dims(p.shape)
        beds.append((p.name, d))
        if d[1] > 200.0 or d[2] > 200.0 * math.sqrt(2) or d[0] > 240.0:
            problems.append(f"{p.name} does not fit the bed: {d[2]:.0f} x {d[1]:.0f} x {d[0]:.0f}")
    res["bed"] = beds

    # mass and balance
    base_mass = sum(it.mass for it in base.mechanism()) + base.WIRING_G
    items = [(it.shape, it.mass) for it in mech] + [(p.shape, p.mass_g) for p in pieces]
    total = sum(m for _, m in items) + base.WIRING_G
    mx = sum(m * s.Center().x for s, m in items) / total
    my = sum(m * s.Center().y for s, m in items) / total
    mz = (sum(m * s.Center().z for s, m in items) + base.WIRING_G * (base.C["chassis_z_mm"] + lift + 20)) / total
    shell_g = sum(p.mass_g for p in shells)
    res.update(base_mass=base_mass, total=total, shell_g=shell_g, com=(mx, my, mz),
               shell_share=shell_g / base_mass)
    half_track, half_base = P["drive"]["track_mm"] / 2, P["drive"]["wheelbase_mm"] / 2
    res["tip"] = (math.degrees(math.atan2(half_track - abs(my), mz)), math.degrees(math.atan2(half_base - abs(mx), mz)))
    rolling = ("tp_tyre", "or_rim", "bk_rim", "or_cap", "bk_cap", "wh_cap", "wheel_", "tyre_")
    body = [it.shape for it in mech if not it.name.startswith(rolling)] + [p.shape for p in pieces if not p.name.startswith(rolling)]
    res["clearance"] = min(s.BoundingBox().zmin for s in body)
    res["height"] = max(s.BoundingBox().zmax for s, _ in items)
    res["width"] = max(abs(v) for s, _ in items for v in (s.BoundingBox().ymin, s.BoundingBox().ymax)) * 2
    res["length"] = (min(s.BoundingBox().xmin for s, _ in items), max(s.BoundingBox().xmax for s, _ in items))
    res["drive"] = drive_margins(total, wheel_d)
    res["drive_base"] = drive_margins(base_mass, P["drive"]["wheel_diameter_mm"])
    if res["shell_share"] > 0.15:
        problems.append(f"the shell is {res['shell_share']:.0%} of the rover's mass (budget 15 %)")
    if min(res["tip"]) < 30:
        problems.append(f"tip-over angle {min(res['tip']):.0f} deg is under 30")
    if res["clearance"] < 20:
        problems.append(f"ground clearance {res['clearance']:.1f} mm is under 20")
    res["vents"] = concept.vents()
    fan = math.pi * 20 ** 2
    for k in ("intake", "exhaust"):
        if res["vents"][k] < fan:
            problems.append(f"{k} {res['vents'][k]:.0f} mm2 is smaller than a 40 mm fan ({fan:.0f} mm2)")
    return res, problems
