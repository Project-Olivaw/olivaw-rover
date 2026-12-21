"""Concept C, "Expedition frame": the open frame-and-plates rover.

Today's 80 mm wheels with black beadlock caps. A red PETG roll cage of two flat-printed side hoops
wider than the camera, joined by a rear bar, a rack bar and a light bar over the camera; red bull
bars front and rear that carry the hoops' feet and bolt to the chassis; a slotted roof rack over
the Jetson; two door panels with the name; a whip antenna on the rear bar's corner. The electronics
stay in view on purpose, framed. Everything stays under the scan plane. Accent: red (cage), so the
rims are reprinted in black."""
import math

from base import AXLE_X, SANS, WHEEL_Y
from geo import Piece, box, cut, cyl_y, fuse, hub_cap, mast, prism_xz, rear_text, side_text

LIFT = 0.0
WHEEL_D = 80.0
OWN_WHEELS = False
TITLE = "C  Expedition frame"
BLACK_RIMS = True

AXLE_Z = WHEEL_D / 2
HOOP_Y = (86.0, 94.0)
BAR = 8.0
HOOP = [(-124.0, 40.0), (-114.0, 150.0), (-96.0, 179.0), (100.0, 179.0), (118.0, 150.0), (124.0, 40.0)]
RACK = (-92.0, -14.0, 175.0, 177.0)
RACK_SLOTS = [-86.0, -70.0, -54.0, -38.0, -22.0]
DOOR = (74.0, 76.4, 86.0, 130.0)


def _bar_profile(path, half):
    """A bar of width 2*half along a polyline (x, z), as a polygon (mitred corners, square ends)."""
    from shapely.geometry import LineString
    poly = LineString(path).buffer(half, cap_style=2, join_style=2)
    return list(poly.exterior.coords)[:-1]


def cage():
    out = []
    for s, nm in ((1, "l"), (-1, "r")):
        a, b = (HOOP_Y[0], HOOP_Y[1]) if s > 0 else (-HOOP_Y[1], -HOOP_Y[0])
        hoop = prism_xz(_bar_profile(HOOP, BAR / 2), a, b)
        front = hoop.intersect(box(0.0, 200.0, -200, 200, -10, 300))
        back = hoop.intersect(box(-200.0, 0.0, -200, 200, -10, 300))
        out += [Piece(f"rd_hoop_f{nm}", front, "PETG", "flat (the hoop lies on the bed, 8 mm tall)",
                      "front half of a side hoop; lap joint at x = 0", 0.6, "hoopf"),
                Piece(f"rd_hoop_b{nm}", back, "PETG", "flat", "rear half of a side hoop", 0.6, "hoopb")]
    out.append(Piece("rd_bar_rear", box(-100.0, -92.0, -94.0, 94.0, 175.0, 183.0), "PETG", "flat", "rear cross bar", 0.6))
    out.append(Piece("rd_bar_rack", box(-14.0, -6.0, -94.0, 94.0, 175.0, 183.0), "PETG", "flat", "rack bar behind the lidar", 0.6))
    light = box(98.0, 110.0, -86.0, 86.0, 174.0, 184.0)
    out.append(Piece("bk_lightbar_1", light, "PETG", "flat, lamp face up", "light bar over the camera (LED strip later)", 0.5))
    for i, y in enumerate((-60.0, -20.0, 20.0, 60.0), 1):
        out.append(Piece(f"ye_lamp_{i}", box(110.0, 111.0, y - 12, y + 12, 176.0, 182.0), "PLA+", "flat",
                         "lamp lens (matte yellow)", 0.9, "lamp"))
    for x0, x1, nm in ((120.0, 128.0, "f"), (-128.0, -120.0, "b")):
        bar = box(x0, x1, -94.0, 94.0, 34.0, 48.0)
        xa, xb = (98.0, x0) if x0 > 0 else (x1, -98.0)
        arms = [box(xa, xb, s * 26.0 - 5, s * 26.0 + 5, 42.0, 54.0) for s in (1, -1)]
        out.append(Piece(f"rd_bullbar_{nm}", fuse([bar, *arms]), "PETG", "flat, arms on the bed",
                         "bull bar: carries the hoops' feet, bolts to the chassis", 0.6, "bullbar"))
    return out


def body():
    x0, x1, z0, z1 = RACK
    rack = box(x0, x1, -82.0, 82.0, z0, z1)
    rack = cut(rack, [box(x - 4, x + 4, -70.0, 70.0, z0 - 1, z1 + 1) for x in RACK_SLOTS])
    out = [Piece("wh_rack_1", rack, "PLA+", "flat", "roof rack over the Jetson: five slots are its intake", 0.9)]
    y0, y1, z0, z1 = DOOR
    for s, nm in ((1, "l"), (-1, "r")):
        a, b = (y0, y1) if s > 0 else (-y1, -y0)
        door = prism_xz([(-96, z0), (60, z0), (68, z0 + 10), (68, z1), (-88, z1), (-96, z1 - 8)], a, b)
        door = cut(door, [box(-80 + 12 * i, -74 + 12 * i, a - 1, b + 1, 121.0, 125.0) for i in range(4)])
        door = side_text(door, ["OLIVAW ROVER"], -14.0, s * y1, 104.0, 10.0, s)
        out.append(Piece(f"wh_door_{nm}", door, "PLA+", "on its back, letters up", "door panel with the name; lifts off two hooks", 0.9, "door"))
    rear = box(-101.6, -99.6, -40.0, 40.0, 92.0, 118.0)
    rear = rear_text(rear, ["PROJECT OLIVAW", "P2"], -101.6, 0.0, 105.0, 9.5, SANS)
    out.append(Piece("wh_plate_1", rear, "PLA+", "flat, letters up", "model plate between the switches", 0.9))
    return out


def wheels():
    out = []
    for n, x, s in (("fl", AXLE_X, 1), ("rl", -AXLE_X, 1), ("fr", AXLE_X, -1), ("rr", -AXLE_X, -1)):
        y = s * (WHEEL_Y + 14.0)
        cap = hub_cap(64.0, x, y, AXLE_Z, s)
        bolts = []
        for i in range(8):                       # eight bolt heads round the rim, as on a beadlock
            a = 2 * math.pi * i / 8
            y0, y1 = (y, y + 3.0) if s > 0 else (y - 3.0, y)
            bolts.append(cyl_y(4.5, y0, y1, x + 27.0 * math.cos(a), AXLE_Z + 27.0 * math.sin(a)))
        out.append(Piece(f"bk_cap_{n}", fuse([cap, *bolts]), "PETG", "face up", "beadlock-style hub cap, clips to the rim's lip", 0.4, "cap"))
    out.append(Piece("bk_whip_1", mast(-124.0, 70.0, 48.0, 160.0, 4.0), "PETG", "lying down (or a steel whip)", "antenna whip on the rear bull bar", 0.9))
    out.append(Piece("ye_whiptip_1", mast(-124.0, 70.0, 160.0, 160.1, 1.0, tip=8.0), "PLA+", "standing", "whip tip", 0.9))
    return out


def pieces():
    return cage() + body() + wheels()


def vents():
    intake = len(RACK_SLOTS) * 8.0 * 140.0
    exhaust = 2 * 100.0 * 40.0                  # the open sides between the deck and the rack
    return {"intake": intake, "exhaust": exhaust}
