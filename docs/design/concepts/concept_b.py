"""Concept B, "Ranger armour": the armoured hull.

Today's 80 mm wheels under four faceted fenders; sloped cheek plates over the batteries (they are
the battery hatches); a closed upper hull with the name band, a louvred roof over the Jetson and a
turret ring around the lidar's base; a hood over the camera on two ears; a ridged glacis and a TPU
nose; a rear plate with the switches and the model plate; and a tall antenna mast with a beacon
that crosses the scan plane on purpose (the concept's price: a fixed 3 degree lidar shadow behind
the robot and 43 mm more height). Accent: orange (fenders)."""
import math

from base import AXLE_X, SANS, WHEEL_Y
from geo import (Piece, box, cut, cyl_z, fuse, hub_cap, mast, mirror, plate, prism_xz, rear_text,
                 side_text)

LIFT = 0.0
WHEEL_D = 80.0
OWN_WHEELS = False
TITLE = "B  Ranger armour"
ALLOWED_SHADOW = ("bk_mast_1", "ib_beacon_1")

AXLE_Z = WHEEL_D / 2
FENDER = (47.0, 49.5, 77.0, 112.0)          # inner and outer radius, y from and to
CHEEK = ((86.0, 96.0), (54.0, 128.0))      # (y, z) outer-lower and inner-upper edges
BAND = (54.0, 56.4, 128.0, 166.0)
ROOF = (-98.0, 0.0, 166.0, 168.4)
ROOF_SLOTS = [-88.0, -76.0, -64.0, -52.0, -40.0, -28.0]
SLOT = (4.0, 70.0)
REAR = (-104.0, -101.6)
MAST_XY = (-108.0, 40.0)


def fenders():
    ri, ro, y0, y1 = FENDER
    angles = [math.radians(a) for a in (12, 42, 72, 108, 138, 168)]
    outer = [(ro * math.cos(a), AXLE_Z + ro * math.sin(a)) for a in angles]
    inner = [(ri * math.cos(a), AXLE_Z + ri * math.sin(a)) for a in reversed(angles)]
    out = []
    for n, x, s in (("fl", AXLE_X, 1), ("rl", -AXLE_X, 1), ("fr", AXLE_X, -1), ("rr", -AXLE_X, -1)):
        prof = [(x + px, pz) for px, pz in outer + inner]
        a, b = (y0, y1) if s > 0 else (-y1, -y0)
        out.append(Piece(f"or_fender_{n}", prism_xz(prof, a, b), "PLA+", "on its side (the arch flat on the bed)",
                         "faceted fender, 7 mm over the tyre", 0.9, "fender"))
        out.append(Piece(f"bk_cap_{n}", hub_cap(62.0, x, s * (WHEEL_Y + 14.0), AXLE_Z, s), "PETG", "face up",
                         "hub cap, clips to the rim's lip", 0.4, "cap"))
    return out


def side(s):
    (yo, zo), (yi, zi) = CHEEK
    nm = "l" if s > 0 else "r"
    cheek = plate([(-98, s * yo, zo), (98, s * yo, zo), (90, s * yi, zi), (-90, s * yi, zi)], 2.0, inward=(0, 0, 0))
    skirt = plate([(-26, s * 84, 96), (26, s * 84, 96), (26, s * 80, 36), (-26, s * 80, 36)], 2.0, inward=(0, 0, 60))
    b0, b1, z0, z1 = BAND
    a, b = (b0, b1) if s > 0 else (-b1, -b0)
    band = prism_xz([(-98, z0), (10, z0), (10, z1 - 8), (2, z1), (-98, z1)], a, b)
    band = side_text(band, ["OLIVAW ROVER"], -44.0, s * b1, 141.0, 10.0, s)
    return [Piece(f"wh_cheek_{nm}", cheek, "PLA+", "flat, outer face up", "battery hatch: hooks at the top, a magnet below", 0.9, "cheek"),
            Piece(f"wh_skirt_{nm}", skirt, "PLA+", "flat", "skirt between the wheels", 0.9, "skirt"),
            Piece(f"wh_band_{nm}", band, "PETG", "on its back, letters up", "name band; carries the roof", 0.9, "band")]


def top():
    x0, x1, z0, z1 = ROOF
    roof = box(x0, x1, -56.4, 56.4, z0, z1 - 0.4)
    roof = cut(roof, [box(x - SLOT[0] / 2, x + SLOT[0] / 2, -SLOT[1] / 2, SLOT[1] / 2, z0 - 1, z1 + 1) for x in ROOF_SLOTS])
    walls = [box(0.0, 73.0, 35.0, 37.4, 160.0, 171.0), box(0.0, 73.0, -37.4, -35.0, 160.0, 171.0),
             box(70.6, 73.0, -37.4, 37.4, 160.0, 171.0), box(0.0, 2.4, -37.4, 37.4, 160.0, 171.0)]
    ring = fuse(walls + [box(-2.0, 75.0, -39.4, 39.4, 171.0, 173.0)])
    ring = cut(ring, [box(41.0 - 31.0, 41.0 + 31.0, -31.0, 31.0, 159.0, 175.0), box(-3.0, 4.0, -7.0, 7.0, 159.0, 170.0)])
    hood = fuse([box(70.0, 114.0, -90.0, 90.0, 174.4, 176.4),
                 plate([(114, 90, 176.4), (114, -90, 176.4), (119, -90, 169.0), (119, 90, 169.0)], 2.0, inward=(90, 0, 150))])
    ears = []
    for s in (1, -1):
        a, b = (86.0, 88.4) if s > 0 else (-88.4, -86.0)
        e = prism_xz([(76, 96), (104, 96), (110, 174), (70, 174)], a, b)
        e = cut(e, [prism_xz([(84, 112), (98, 112), (100, 150), (82, 132)], a - 1, b + 1)])
        ears.append(Piece(f"wh_ear_{'l' if s > 0 else 'r'}", e, "PETG", "flat, on its side", "ear: carries the hood", 0.9, "ear"))
    return [Piece("wh_roof_1", roof, "PLA+", "flat", "louvred roof: six slots are the Jetson's intake", 0.9),
            Piece("wh_turret_1", ring, "PLA+", "upside down, flange on the bed", "turret ring around the lidar's base", 0.9),
            Piece("wh_hood_1", hood, "PLA+", "upside down", "hood over the camera", 0.9)] + ears


def front():
    nose = prism_xz([(98, 36), (120, 36), (128, 46), (128, 56), (122, 62), (98, 62)], -50.0, 50.0)
    a, b, c = (126.0, 0.0, 66.0), (102.0, 0.0, 114.0), (100.0, 58.0, 108.0)
    d = tuple(a[i] + c[i] - b[i] for i in range(3))
    half = plate([a, b, c, d], 2.0, inward=(60, 0, 60))
    return [Piece("tp_nose_1", nose, "TPU", "flat, underside down", "nose bumper, bolted to the chassis", 0.25),
            Piece("wh_glacis_1", fuse([half, mirror(half)]), "PLA+", "ridge up, or split at the ridge", "ridged glacis", 0.9)]


def rear():
    x0, x1 = REAR
    plate_ = box(x0, x1, -64.0, 64.0, 46.0, 166.0)
    holes = [box(x0 - 1, x1 + 1, s * 57 - 13, s * 57 + 13, 59.0, 87.0) for s in (1, -1)]
    holes += [box(x0 - 1, x1 + 1, -36.0, 26.0, z, z + 6.0) for z in (130.0, 140.0, 150.0)]
    plate_ = rear_text(cut(plate_, holes), ["PROJECT OLIVAW", "P2"], x0, 0.0, 106.0, 9.5, SANS)
    mx, my = MAST_XY
    return [Piece("wh_rear_1", plate_, "PETG", "flat, back face up", "rear plate: switches, model plate, exhaust slots", 0.9),
            Piece("bk_mast_1", mast(mx, my, 90.0, 236.0, 8.0), "PETG", "lying down (or a 6 mm carbon tube)", "antenna mast, clamped to the rear plate", 0.9),
            Piece("ib_beacon_1", cyl_z(14.0, 232.0, 242.0, mx, my).fuse(mast(mx, my, 242.0, 242.1, 1.0, tip=14.0)), "PLA+", "standing", "beacon cap (status light under it)", 0.9)]


def pieces():
    return fenders() + side(1) + side(-1) + top() + front() + rear()


def vents():
    intake = len(ROOF_SLOTS) * SLOT[0] * SLOT[1]
    exhaust = 3 * 62.0 * 6.0 + 2 * 2 * 4.0 * 60.0        # rear slots, plus the gaps under the band ends [measure]
    return {"intake": intake, "exhaust": exhaust}
