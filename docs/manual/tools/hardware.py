"""Screws, inserts and nuts of the rover, placed from hardware/cad/layout.py (the same numbers the
CAD is built from). The STEP file carries the printed parts and the bought bodies; these complete it.
Colours in the pictures: pink M3 x 6, blue M3 x 8, green M2.5, yellow inserts, grey nuts."""
import os
import sys

import pyvista as pv
from kit_hardware import box, insert, screw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "hardware", "cad"))
import layout as L  # noqa: E402

UP, DOWN = (0, 0, 1), (0, 0, -1)
HUB_Y = L.WHEEL_Y - L.WHEEL_W / 2 + 3.3          # the clamp screw, as in printed_small.py


def _scr(p, name, seat, out, length, dia=3.0, head=5.7):
    p[name] = screw(seat, out, length, washer=False, dia=dia, head=head)["scr"]


def _drive(p):
    for x, side, n in L.WHEELS:
        for i, dx in enumerate((-1, 1), 1):
            hx = x + dx * L.M["face_hole_spacing_mm"] / 2
            _scr(p, f"scr6_motor_{n}_{i}", (hx, side * (L.FACE_Y + L.FACE_T - L.HEAD_H), L.AXLE_Z), (0, side, 0), 6)
            px = x + dx * L.PAD_X
            _scr(p, f"scr8_mount_{n}_{i}", (px, side * L.PAD_SCREW_Y, L.CH_Z1), UP, 8)
            p[f"ins_mount_{n}_{i}"] = insert((px, side * L.PAD_SCREW_Y, L.CH_Z0), DOWN)
        _scr(p, f"scr8_wheel_{n}", (x, side * HUB_Y, L.AXLE_Z + 9.5), UP, 8)
        p[f"nut_wheel_{n}"] = box(x - 2.75, x + 2.75, side * HUB_Y - 2.75, side * HUB_Y + 2.75, L.AXLE_Z + 4.0, L.AXLE_Z + 6.4)


def _decks(p):
    for i, (x, y) in enumerate(L.POSTS, 1):
        _scr(p, f"scr8_post_b_{i}", (x, y, L.CH_Z0), DOWN, 8)
        _scr(p, f"scr8_post_t_{i}", (x, y, L.UP_Z1), UP, 8)
        p[f"ins_post_b_{i}"] = insert((x, y, L.CH_Z1), UP)
        p[f"ins_post_t_{i}"] = insert((x, y, L.UP_Z0), DOWN)
    for i, (x, y) in enumerate(L.TOWER_LEGS, 1):
        _scr(p, f"scr8_tower_{i}", (x, y, L.UP_Z0), DOWN, 8)
        p[f"ins_tower_{i}"] = insert((x, y, L.UP_Z1), UP)
    for i, sy in enumerate((1, -1), 1):
        _scr(p, f"scr8_abase_{i}", (L.ASTRA_X - 6.5, sy * 12.0, L.UP_Z0), DOWN, 8)
        p[f"ins_abase_{i}"] = insert((L.ASTRA_X - 6.5, sy * 12.0, L.UP_Z1), UP)
        for j, dx in enumerate((0.0, -9.0), 1):
            _scr(p, f"scr8_cradle_{i}_{j}", (L.ASTRA_X + dx, sy * (L.ASTRA_EAR_Y + 4), L.ASTRA_PIVOT_Z), (0, sy, 0), 8)
            p[f"ins_cradle_{i}_{j}"] = insert((L.ASTRA_X + dx, sy * (L.ASTRA_EAR_Y - 0.5), L.ASTRA_PIVOT_Z), (0, -sy, 0))


def _boards(p):
    z = L.CH_Z1 + L.BOSS_H + 1.6
    h = L.S["bts7960_holes_mm"] / 2
    k = 0
    for sx in (1, -1):
        for dx in (-h, h):
            for dy in (-h, h):
                k += 1
                _scr(p, f"scr8_bts_{k}", (sx * L.BTS_X + dx, dy, z), UP, 8)
    cx, cy = L.S["carrier_mm"][0] / 2 - 4, L.S["carrier_mm"][1] / 2 - 4
    for k, (dx, dy) in enumerate([(a, b) for a in (-cx, cx) for b in (-cy, cy)], 1):
        _scr(p, f"scr8_carrier_{k}", (dx, dy, z), UP, 8)
    jx, jy = L.S["jetson_holes_mm"][0] / 2, L.S["jetson_holes_mm"][1] / 2
    for k, (dx, dy) in enumerate([(a, b) for a in (-jx, jx) for b in (-jy, jy)], 1):
        _scr(p, f"m25_jetson_{k}", (L.JET_X + dx, dy, L.UP_Z1 + L.JET_STANDOFF + 1.6), UP, 8, dia=2.5, head=4.5)
    m = L.P["lidar"]["mount_pattern_mm"] / 2
    for k, (dx, dy) in enumerate([(a, b) for a in (-m, m) for b in (-m, m)], 1):
        _scr(p, f"m25_lidar_{k}", (L.LIDAR_X + dx, dy, L.PLATFORM_Z0), DOWN, 6, dia=2.5, head=4.5)


def all_parts(root):
    p = {}
    _drive(p)
    _decks(p)
    _boards(p)
    for name in ("fit_shaft", "fit_face"):       # test pieces are not part of the assembly
        mesh = pv.read(os.path.join(root, "hardware", "cad", "stl", name + ".stl")).triangulate()
        p["test_" + name] = mesh.translate((0, 0, 0) if name == "fit_shaft" else (45, 0, 0), inplace=False)
    return p
