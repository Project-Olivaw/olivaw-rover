"""Wheels, tyres, the camera mount and the two fit-test pieces."""
import math

import cadquery as cq
from layout import *  # noqa: F403
from shapes import box, cut, cyl, union

RIM_R = WHEEL_R - TYRE_T
HUB_R = 9.0
HUB_LEN = 12.0
SCREW_Y = 3.3            # along the axle from the wheel's inner face: on the flat of the shaft
WHEEL_Y0 = WHEEL_Y - WHEEL_W / 2
WEB = 3.0                # the disc that joins hub and rim, on the motor side
CAP_SCREW_R = 33.0       # three M2 pilot holes in the outer face for the shell's hub cap (on the rim band)
CAP_SCREW_DEG = (90.0, 210.0, 330.0)   # in the cap's frame: x along the robot's x, y down (shell/wheel.py)


def d_bore(length, y0):
    """The D of the shaft plus clearance, along y, flat towards +z."""
    c = C["d_bore_clearance_mm"]
    r = (M["shaft_diameter_mm"] + c) / 2
    flat = M["shaft_flat_mm"] - M["shaft_diameter_mm"] / 2 + c / 2
    prof = cq.Workplane("XZ").circle(r).extrude(-length)
    keep = cq.Workplane("XZ").rect(4 * r, 4 * r).extrude(-length).translate((0, 0, flat - 2 * r))
    return prof.intersect(keep).translate((0, y0, 0))


def hub_cuts(y0):
    """Bore, nut trap and screw hole of a hub whose inner face is at y0, axle on the x axis line."""
    flat = M["shaft_flat_mm"] - M["shaft_diameter_mm"] / 2
    nut_z = flat + 2.4
    return [
        d_bore(HUB_LEN + 2, y0 - 1),
        box(-NUT_AF / 2, NUT_AF / 2, y0 + SCREW_Y - NUT_AF / 2, y0 + HUB_LEN + 1, nut_z, nut_z + NUT_T),
        cyl(M3, HUB_R + 1, (0, y0 + SCREW_Y, 0)),
    ]


def wheel():
    """Front left, PLA+. A cup open to the outside: the hub and its clamp screw are inside it."""
    y0 = WHEEL_Y0
    rim = cyl(2 * RIM_R, WHEEL_W, (0, y0, 0), "y").cut(cyl(2 * (RIM_R - 4), WHEEL_W, (0, y0 + WEB, 0), "y"))
    lips = [cyl(2 * (RIM_R + 1.5), 1.5, (0, y, 0), "y").cut(cyl(2 * RIM_R - 1, 3, (0, y - 1, 0), "y"))
            for y in (y0, y0 + WHEEL_W - 1.5)]
    hub = cyl(2 * HUB_R, HUB_LEN, (0, y0, 0), "y")
    body = cut(union([rim, hub, *lips]), hub_cuts(y0))
    holes = [cyl(12.0, 6, (20 * math.cos(a), y0 - 1, 20 * math.sin(a)), "y")
             for a in (math.pi / 6 + i * math.pi / 3 for i in range(6))]
    holes.append(box(-3.4, 3.4, y0 - 1, y0 + WEB + 1, HUB_R - 1, 24))        # room for the clamp screw's head in the disc
    holes.append(cyl(6.5, WHEEL_R, (0, y0 + SCREW_Y, HUB_R + 6)))   # screwdriver through the rim, under the tyre
    for a in CAP_SCREW_DEG:                                       # hub cap pilots: harmless on the bare robot
        r = math.radians(a)
        holes.append(cyl(1.6, 6.0, (CAP_SCREW_R * math.cos(r), y0 + WHEEL_W - 6.0, -CAP_SCREW_R * math.sin(r)), "y"))
    return cut(body, holes).translate((AXLE_X, 0, AXLE_Z))


def tyre():
    """Front left, TPU 95A: a band stretched over the rim between its two lips."""
    y0 = WHEEL_Y0 + 1.5
    band = cyl(2 * WHEEL_R, WHEEL_W - 3, (0, y0, 0), "y").cut(cyl(2 * RIM_R, WHEEL_W - 1, (0, y0 - 1, 0), "y"))
    return band.translate((AXLE_X, 0, AXLE_Z))


def astra_base():
    """Bolted to the front of the upper deck: two ears carry the cradle's pivot and its clamp slot."""
    block = box(ASTRA_X - 13, ASTRA_X + 5, -ASTRA_EAR_Y - 4, ASTRA_EAR_Y + 4, UP_Z1, UP_Z1 + 7)
    ears, cuts = [], []
    for sy in (1, -1):
        y0, y1 = sorted((sy * ASTRA_EAR_Y, sy * (ASTRA_EAR_Y + 4)))
        ears.append(box(ASTRA_X - 13, ASTRA_X + 5, y0, y1, UP_Z1, ASTRA_PIVOT_Z + 6))
        cuts.append(cyl(M3, 6, (ASTRA_X, y0 - 1, ASTRA_PIVOT_Z), "y"))
        for deg in range(-2, 23, 2):                             # the arc the clamp screw slides in
            a = math.radians(deg)
            cuts.append(cyl(M3, 6, (ASTRA_X - 9 * math.cos(a), y0 - 1, ASTRA_PIVOT_Z + 9 * math.sin(a)), "y"))
    for x, y in [(ASTRA_X - 6.5, 12.0), (ASTRA_X - 6.5, -12.0)]:
        cuts.append(cyl(INS_D, INS_L, (x, y, UP_Z1)))
    return cut(union([block, *ears]), cuts)


def astra_cradle():
    """The tray the camera is strapped to, at zero tilt. It pivots on two screws under the camera."""
    depth = P["camera"]["size_mm"][1]
    x0, x1 = ASTRA_X - depth / 2 - 2, ASTRA_X + depth / 2 + 2
    w = ASTRA_EAR_Y - 0.5
    floor = box(x0, x1, -w - 12, w + 12, ASTRA_FLOOR_Z, ASTRA_FLOOR_Z + 3)
    lips = [box(x0, x0 + 2, -w - 12, w + 12, ASTRA_FLOOR_Z, ASTRA_FLOOR_Z + 9),
            box(x1 - 2, x1, -w - 12, w + 12, ASTRA_FLOOR_Z, ASTRA_FLOOR_Z + 9)]
    lugs, cuts = [], []
    for sy in (1, -1):
        y0, y1 = sorted((sy * w, sy * (w - 6.5)))
        lugs.append(box(ASTRA_X - 13, ASTRA_X + 5, y0, y1, ASTRA_PIVOT_Z - 5, ASTRA_FLOOR_Z))
        outer = sy * w
        for dx in (0.0, -9.0):                                   # pivot, clamp
            start = (ASTRA_X + dx, outer if sy < 0 else outer - INS_L, ASTRA_PIVOT_Z)
            cuts.append(cyl(INS_D, INS_L, start, "y"))
        slot_y = sy * (w + 8)                                    # strap slots outside the ears
        cuts.append(box(ASTRA_X - 10, ASTRA_X + 10, slot_y - 1.5, slot_y + 1.5, ASTRA_FLOOR_Z - 1, ASTRA_FLOOR_Z + 4))
    return cut(union([floor, *lips, *lugs]), cuts)


def fit_shaft():
    """Print this first: the hub alone. The motor shaft must slide in by hand and the nut must drop in."""
    return cut(cyl(2 * HUB_R, HUB_LEN, (0, 0, 0), "y"), hub_cuts(0.0))


def fit_face():
    """Print this first: the mount's face alone. The gearbox boss and both M3 screws must line up."""
    plate = box(-MOUNT_W / 2, MOUNT_W / 2, 0, FACE_T, -12, 12)
    cuts = [cyl(M["boss_diameter_mm"] + 0.6, FACE_T + 2, (0, -1, 0), "y")]
    for s in (1, -1):
        hx = s * M["face_hole_spacing_mm"] / 2
        cuts += [cyl(M3, FACE_T + 2, (hx, -1, 0), "y"), cyl(HEAD_D, HEAD_H + 1, (hx, FACE_T - HEAD_H, 0), "y")]
    return cut(plate, cuts)
