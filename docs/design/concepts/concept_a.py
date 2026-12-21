"""Concept A, "Pathfinder wedge": the low wedge explorer.

Bigger wheels (96 mm instead of 80) lift everything they carry by 8 mm, except the lidar: its tower
is 8 mm shorter, so the scan plane stays at 188.8 mm and the lidar pose in params.toml does not
change. A TPU nose, a glacis under the camera, two shoulder plates over the batteries with a name
rail, a carapace of three stepped plates over the Jetson (the gaps are its air intake), a crown
around the lidar, a rear bulkhead with the switches and the model plate, and an antenna mast that
stays under the scan plane. Accent: orange (rims and hub caps)."""
from base import SANS, WHEEL_Y, AXLE_X
from geo import (Piece, box, cut, cyl_y, cyl_z, fuse, hub_cap, mast, mirror, plate, prism_xz, rear_text, rim,
                 side_text, tyre)

LIFT = 8.0
WHEEL_D = 96.0
OWN_WHEELS = True
TITLE = "A  Pathfinder wedge"

L = LIFT
DECK = 122.0 + 0.0          # upper deck top, lifted (114 + 8)
CH_TOP = 66.0               # lower deck top, lifted (58 + 8)
SHOULDER_IN = (50.0, 124.0)  # (y, z) of the shoulder's inner edge
SHOULDER_OUT = (86.0, 104.0)
LIP = (86.0, 88.4, 101.0, 116.0)   # y0, y1, z0, z1 of the name rail
STEPS = [(-24.0, 6.0, 184.0), (-58.0, -32.0, 179.0), (-88.0, -66.0, 174.0)]   # carapace plates: x0, x1, top z
STEP_Y = 48.0
SPINE_Y = (50.0, 52.4)
BULK_X = (-104.0, -101.6)
INTAKE_GAP = [(-32.0, -24.0), (-66.0, -58.0)]


def wheels():
    out = []
    for n, x, s in (("fl", AXLE_X, 1), ("rl", -AXLE_X, 1), ("fr", AXLE_X, -1), ("rr", -AXLE_X, -1)):
        yc = s * WHEEL_Y
        z = WHEEL_D / 2
        out.append(Piece(f"tp_tyre_{n}", tyre(WHEEL_D, 26.0, x, yc, z, t=6.0, lugs=22), "TPU",
                         "flat, on its side", "tyre, 96 mm, lugs across the tread", 1.0, "tyre"))
        out.append(Piece(f"or_rim_{n}", rim(WHEEL_D - 12.0, 28.0, x, yc, z, s), "PLA+",
                         "web down", "rim, same hub and D bore as today", 0.5, "rim"))
        out.append(Piece(f"or_cap_{n}", hub_cap(70.0, x, yc + s * 14.0, z, s), "PLA+",
                         "face up", "hub cap, clips to the rim's lip", 0.4, "cap"))
    return out


def shoulder(side):
    """Two hatches per side over the battery (front and rear, a panel line between them) and the
    name rail on top of the wheels. The right side is the left one mirrored."""
    yi, zi = SHOULDER_IN
    yo, zo = SHOULDER_OUT
    out = []
    for nm, (x0, x1, xi0, xi1) in (("f", (2.0, 98.0, 2.0, 88.0)), ("b", (-98.0, -2.0, -90.0, -2.0))):
        sh = plate([(xi0, yi, zi), (xi1, yi, zi), (x1, yo, zo), (x0, yo, zo)], 2.0, inward=(0, 0, 0))
        out.append(Piece(f"wh_hatch{nm}_l", sh, "PLA+", "flat, outer face up",
                         "battery hatch: lifts off two hooks and a magnet", 0.9, "hatch" + nm))
    y0, y1, z0, z1 = LIP
    rail = prism_xz([(-98, z0), (92, z0), (98, z0 + 6), (98, z1), (-92, z1), (-98, z1 - 6)], y0, y1)
    out.append(Piece("wh_rail_l", side_text(rail, ["OLIVAW ROVER"], 0.0, y1, (z0 + z1) / 2, 10.0, 1),
                     "PLA+", "on its back, letters up", "name rail over the wheels", 0.9, "rail"))
    if side < 0:
        out = [Piece(p.name[:-1] + "r", mirror(p.shape), p.material, p.orient, p.role, p.fill, p.count_as) for p in out[:2]]
        rail_r = mirror(rail)
        out.append(Piece("wh_rail_r", side_text(rail_r, ["OLIVAW ROVER"], 0.0, -y1, (z0 + z1) / 2, 10.0, -1),
                         "PLA+", "on its back, letters up", "name rail over the wheels", 0.9, "rail"))
    return out


def _spine_y(z, s):
    """The spines lean in (tumblehome): 54 mm out at the shoulder, 48 mm at the top."""
    return s * (54.0 - 6.0 * (z - SHOULDER_IN[1]) / (182.0 - SHOULDER_IN[1]))


def carapace():
    out = []
    for i, (x0, x1, z) in enumerate(STEPS, 1):                  # a top plate with two flaps folded down
        top = box(x0, x1, -STEP_Y, STEP_Y, z - 2.0, z)
        flaps = [plate([(x0, s * STEP_Y, z), (x1, s * STEP_Y, z), (x1, s * (STEP_Y + 8), z - 7), (x0, s * (STEP_Y + 8), z - 7)],
                       2.0, inward=(0, 0, 0)) for s in (1, -1)]
        out.append(Piece(f"wh_step_{i}", fuse([top, *flaps]), "PLA+", "upside down, flaps up (45 degree overhang)",
                         "carapace step; the gaps between steps are the Jetson's air intake", 0.9))
    prof = [(-98.0, SHOULDER_IN[1]), (6.0, SHOULDER_IN[1]), (6.0, 182.0), (-24.0, 182.0), (-24.0, 177.0),
            (-58.0, 177.0), (-58.0, 172.0), (-88.0, 172.0), (-98.0, 158.0)]
    for s, nm in ((1, "l"), (-1, "r")):                         # spines carry the steps, gills let the air out
        sp = plate([(x, _spine_y(z, s), z) for x, z in prof], 2.4, inward=(0, 0, 150))
        gills = [prism_xz([(x - 10, 136), (x + 2, 136), (x + 10, 160), (x - 2, 160)], -80, 80) for x in (-76.0, -52.0, -28.0, -4.0)]
        sp = cut(sp, gills)
        out.append(Piece(f"wh_spine_{nm}", sp, "PETG", "flat, on its side", "spine: carries the steps; four exhaust gills", 0.9, "spine"))
    return out


def crown():
    """A U around the lidar's base, 12 mm under the window: open to the front."""
    parts = [box(8.0, 72.0, 34.5, 37.0, 161.0, 172.0), box(8.0, 72.0, -37.0, -34.5, 161.0, 172.0),
             box(6.0, 10.0, -37.0, 37.0, 166.0, 172.0)]
    return [Piece("wh_crown_1", fuse(parts), "PLA+", "upside down, top face on the bed", "crown around the lidar, held by the first step", 0.9)]


def front():
    """A TPU nose and a glacis folded along a centre ridge, both under the camera's view."""
    nose = prism_xz([(98, 50), (122, 50), (130, 60), (130, 72), (124, 80), (98, 80)], -50.0, 50.0)
    a, b, c = (128.0, 0.0, 84.0), (104.0, 0.0, 126.0), (102.0, 62.0, 118.0)
    d = tuple(a[i] + c[i] - b[i] for i in range(3))
    halves = [plate([a, b, c, d], 2.4, inward=(60, 0, 60))]
    halves.append(mirror(halves[0]))
    return [Piece("tp_nose_1", nose, "TPU", "flat, underside down", "nose bumper, bolted to the chassis", 0.25),
            Piece("wh_glacis_1", fuse(halves), "PLA+", "ridge up, on its two lower edges (or split at the ridge)",
                  "glacis under the camera, folded at a centre ridge", 0.9)]


def rear():
    x0, x1 = BULK_X
    bulk = box(x0, x1, -66.0, 66.0, CH_TOP, 150.0)
    tail = plate([(-103.0, 48.0, 150.0), (-103.0, -48.0, 150.0), (-88.0, -48.0, 172.0), (-88.0, 48.0, 172.0)], 2.0, inward=(0, 0, 0))
    holes = [box(x0 - 1, x1 + 1, s * 57 - 13, s * 57 + 13, 69.0 + L - 4.0, 92.6 + L + 2.0) for s in (1, -1)]
    holes += [box(x0 - 1, x1 + 1, -30.0, 30.0, z, z + 6.0) for z in (122.0, 131.0, 140.0)]
    bulk = cut(bulk, holes)
    bulk = rear_text(bulk, ["PROJECT OLIVAW", "P2"], x0, 0.0, 100.0, 9.5, SANS)
    m = mast(-92.0, 64.0, 116.0, 178.0, 6.0, tip=None)
    tip = mast(-92.0, 64.0, 178.0, 178.1, 1.0, tip=10.0)
    return [Piece("wh_bulkhead_1", bulk, "PETG", "flat, back face up", "rear bulkhead: switches, model plate, exhaust slots", 0.9),
            Piece("wh_tail_1", tail, "PLA+", "flat", "tail plate from the bulkhead up to the last step", 0.9),
            Piece("bk_mast_1", m, "PETG", "standing", "antenna mast for the Jetson's Wi-Fi leads", 0.9),
            Piece("ye_masttip_1", tip, "PLA+", "standing", "mast tip", 0.9)]


def pylons():
    return [Piece(f"bk_pylon_{i}", cyl_z(8.0, CH_TOP, 112.0, x, y), "PETG", "standing",
                  "pylon from the lower deck: carries the top hull (magnets)", 0.6, "pylon")
            for i, (x, y) in enumerate([(-66.0, 66.0), (-66.0, -66.0), (92.0, 66.0), (92.0, -66.0)], 1)]


def pieces():
    return wheels() + shoulder(1) + shoulder(-1) + carapace() + crown() + front() + rear() + pylons()


def vents():
    """Open area in mm2: intake through the plan gaps between the steps, exhaust through the
    spine windows and the bulkhead slots."""
    width = 2 * STEP_Y
    intake = sum((b - a) * width for a, b in INTAKE_GAP)
    exhaust = 2 * 4 * 12.0 * 24.0 + 3 * 60.0 * 6.0               # gills (12 wide, 24 tall) and bulkhead slots
    return {"intake": intake, "exhaust": exhaust}
