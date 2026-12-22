"""The structural printed parts, each drawn in the robot frame where it sits (PETG)."""
from layout import *  # noqa: F403
from shapes import box, cut, cyl, union


def chassis():
    """The lower deck: motors hang under it, batteries, drivers and the ESP32 stand on it."""
    plate = box(-CH_X / 2, CH_X / 2, -CH_Y / 2, CH_Y / 2, CH_Z0, CH_Z1).edges("|Z").fillet(6)
    adds, cuts = [], []
    for sy in (1, -1):
        for rx in (-45.0, 0.0, 45.0):                            # rails the pack lies on, above the screw heads
            adds.append(box(rx - 2.5, rx + 2.5, sy * BAT_Y - BAY_Y / 2, sy * BAT_Y + BAY_Y / 2, CH_Z1, CH_Z1 + 2.5))
        for sx in (1, -1):                                       # end stops
            x0 = sx * (BAY_X / 2 + 0.5)
            adds.append(box(min(x0, x0 + sx * 2), max(x0, x0 + sx * 2), sy * 42 - 4, sy * 42 + 4, CH_Z1, CH_Z1 + 8))
        inner = sy * (BAT_Y - BAY_Y / 2 - 1.5)                   # strap slot on the inner side of the bay
        cuts.append(box(STRAP_X[0], STRAP_X[1], min(inner, inner - sy * 2.5), max(inner, inner - sy * 2.5), CH_Z0 - 1, CH_Z1 + 1))
    for x, side, _ in WHEELS:                                    # screws into the motor mounts
        for dx in (-PAD_X, PAD_X):
            cuts.append(cyl(M3, PLATE + 2, (x + dx, side * PAD_SCREW_Y, CH_Z0 - 1)))
    for x, y in POSTS:
        cuts.append(cyl(M3, PLATE + 2, (x, y, CH_Z0 - 1)))
    for bx, by in board_bosses():
        adds.append(cyl(7.0, BOSS_H, (bx, by, CH_Z1)))
        cuts.append(cyl(M3_PILOT, BOSS_H + PLATE - 1, (bx, by, CH_Z0 + 1)))
    for wx, wy in WIRE_SLOTS:
        cuts.append(box(wx - 8, wx + 8, wy - 6, wy + 6, CH_Z0 - 1, CH_Z1 + 1))
    for x, y in NOSE_SCREWS:                                     # shell: the TPU nose
        cuts.append(cyl(M3, PLATE + 2, (x, y, CH_Z0 - 1)))
    for sy in (1, -1):                                           # a tab per power switch at the rear edge
        adds.append(box(-CH_X / 2, -CH_X / 2 + SWITCH_TAB, sy * SWITCH_Y - 13, sy * SWITCH_Y + 13, CH_Z1, SWITCH_Z + 15))
        cuts.append(cyl(S["switch_hole_mm"], SWITCH_TAB + 2, (-CH_X / 2 - 1, sy * SWITCH_Y, SWITCH_Z), "x"))
    return cut(union([plate, *adds]), cuts)


def board_bosses():
    """Where the circuit boards are screwed down: the two BTS7960 and the ESP32 carrier."""
    h = S["bts7960_holes_mm"] / 2
    pts = [(sx * BTS_X + dx, dy) for sx in (1, -1) for dx in (-h, h) for dy in (-h, h)]
    cx, cy = S["carrier_mm"][0] / 2 - 4, S["carrier_mm"][1] / 2 - 4
    return pts + [(dx, dy) for dx in (-cx, cx) for dy in (-cy, cy)]


def motor_mount():
    """Front left. The other three are the same part turned around (see build.py)."""
    x = AXLE_X
    face = box(x - MOUNT_W / 2, x + MOUNT_W / 2, FACE_Y, FACE_Y + FACE_T, MOUNT_Z0, CH_Z0)
    pads = [box(x + s * PAD_X - PAD_W / 2, x + s * PAD_X + PAD_W / 2, PAD_Y0, PAD_Y1, AXLE_Z, CH_Z0) for s in (1, -1)]
    cuts = [cyl(M["boss_diameter_mm"] + 0.6, FACE_T + 2, (x, FACE_Y - 1, AXLE_Z), "y")]
    for s in (1, -1):
        hx = x + s * M["face_hole_spacing_mm"] / 2
        cuts.append(cyl(M3, FACE_T + 2, (hx, FACE_Y - 1, AXLE_Z), "y"))
        cuts.append(cyl(HEAD_D, HEAD_H + 1, (hx, FACE_Y + FACE_T - HEAD_H, AXLE_Z), "y"))   # head below the surface
        cuts.append(cyl(INS_D, INS_L, (x + s * PAD_X, PAD_SCREW_Y, CH_Z0 - INS_L)))
    return cut(union([face, *pads]), cuts)


def deck_post():
    """One of four, at the first post position."""
    x, y = POSTS[0]
    post = cyl(POST_D, UP_Z0 - CH_Z1, (x, y, CH_Z1))
    return cut(post, [cyl(INS_D, INS_L, (x, y, CH_Z1)), cyl(INS_D, INS_L, (x, y, UP_Z0 - INS_L))])


def jetson_holes():
    hx, hy = S["jetson_holes_mm"][0] / 2, S["jetson_holes_mm"][1] / 2
    return [(JET_X + dx, dy) for dx in (-hx, hx) for dy in (-hy, hy)]


def deck_upper():
    """The upper deck: Jetson, lidar tower, camera."""
    plate = box(-UP_X / 2, UP_X / 2, -UP_Y / 2, UP_Y / 2, UP_Z0, UP_Z1).edges("|Z").fillet(6)
    adds = [box(-80, 80, y - 1.5, y + 1.5, UP_Z1, UP_Z1 + 4) for y in (-37.5, 37.5)]   # stiffening rails, bed side stays flat
    cuts = [cyl(M3, PLATE + 2, (x, y, UP_Z0 - 1)) for x, y in POSTS + TOWER_LEGS + astra_base_screws()]
    for x, y in jetson_holes():
        adds.append(cyl(7.0, JET_STANDOFF, (x, y, UP_Z1)))
        cuts.append(cyl(M25_PILOT, JET_STANDOFF + PLATE - 1, (x, y, UP_Z0 + 1)))
    cuts.append(box(JET_X - 12, JET_X + 12, -8, 8, UP_Z0 - 1, UP_Z1 + 1))           # cables up to the Jetson
    for x, y in SPINE_BOSSES:                                    # shell: the spines' front feet
        adds.append(cyl(SHELL_BOSS_D, SHELL_BOSS_H, (x, y, UP_Z1)))
        cuts.append(cyl(INS_D, INS_L, (x, y, UP_Z1 + SHELL_BOSS_H - INS_L)))
    for y in BULK_BLOCKS:                                        # shell: the bulkhead's two upper screws
        adds.append(box(BULK_BLOCK_X0, -92.0, y - 5, y + 5, UP_Z0, UP_Z1 + SHELL_BOSS_H))
        cuts.append(cyl(INS_D, INS_L, (BULK_BLOCK_X0, y, UP_Z0 + 4.0), "x"))
    cuts.append(box(LIDAR_X - 6, LIDAR_X + 6, -9, 9, UP_Z0 - 1, UP_Z1 + 1))            # lidar cable, under the tower
    return cut(union([plate, *adds]), cuts)


def astra_base_screws():
    return [(ASTRA_X - 6.5, 12.0), (ASTRA_X - 6.5, -12.0)]


def lidar_tower():
    """A table for the lidar: its scan plane ends up above everything else on the robot."""
    top = box(LIDAR_X - TOWER_HALF, LIDAR_X + TOWER_HALF, -TOWER_HALF, TOWER_HALF, PLATFORM_Z0, LIDAR_Z)
    top = top.edges("|Z").fillet(4)
    legs, cuts = [], [cyl(30.0, PLATFORM_T + 2, (LIDAR_X, 0, PLATFORM_Z0 - 1))]
    for x, y in TOWER_LEGS:
        legs.append(box(x - TOWER_LEG / 2, x + TOWER_LEG / 2, y - TOWER_LEG / 2, y + TOWER_LEG / 2, UP_Z1, PLATFORM_Z0))
        cuts.append(cyl(INS_D, INS_L, (x, y, UP_Z1)))
    h = P["lidar"]["mount_pattern_mm"] / 2
    for dx in (-h, h):
        for dy in (-h, h):
            cuts.append(cyl(M25, PLATFORM_T + 2, (LIDAR_X + dx, dy, PLATFORM_Z0 - 1)))
    aprons = []                                                  # stiffen the legs just under the platform
    for sy in (1, -1):
        aprons.append(box(LIDAR_X - 28.5, LIDAR_X + 28.5, sy * 28.5 - 1.5, sy * 28.5 + 1.5, PLATFORM_Z0 - 10, PLATFORM_Z0))
    for sx in (1, -1):
        aprons.append(box(LIDAR_X + sx * 28.5 - 1.5, LIDAR_X + sx * 28.5 + 1.5, -28.5, 28.5, PLATFORM_Z0 - 10, PLATFORM_Z0))
    return cut(union([top, *legs, *aprons]), cuts)
