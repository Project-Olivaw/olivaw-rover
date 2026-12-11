"""Bought parts as plain reference bodies (boxes and cylinders, no detail) in the robot frame.
They exist for the pictures, the interference check and the mass budget."""
from layout import *  # noqa: F403
from shapes import box, cyl, union


def motor(x, side):
    """JGA25-370 lying across the robot, shaft pointing out to `side` (+1 left, -1 right)."""
    g, c, e = M["gearbox_length_mm"], M["can_length_mm"], M["encoder_length_mm"]
    parts = [
        cyl(M["gearbox_diameter_mm"], g, (x, FACE_Y - g, AXLE_Z), "y"),
        cyl(M["can_diameter_mm"], c, (x, FACE_Y - g - c, AXLE_Z), "y"),
        cyl(M["can_diameter_mm"] - 2, e, (x, FACE_Y - g - c - e, AXLE_Z), "y"),
        cyl(M["boss_diameter_mm"], M["boss_height_mm"], (x, FACE_Y, AXLE_Z), "y"),
        # drawn 3 mm round: the real shaft is 4 mm with a flat, and the hub bore is a D
        cyl(3.0, M["shaft_length_mm"], (x, FACE_Y, AXLE_Z), "y"),
    ]
    body = union(parts)
    return body if side > 0 else body.mirror("XZ")


def board(size, x, y, z0, tall=None):
    """A circuit board centred at x, y with its underside at z0; `tall` is a block of parts on it."""
    sx, sy, t = size[0], size[1], 1.6
    out = box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z0, z0 + t)
    if tall:
        out = out.union(box(x - sx / 2 + tall[0], x + sx / 2 - tall[0], y - sy / 2 + tall[0], y + sy / 2 - tall[0], z0 + t, z0 + tall[1]))
    return out


def bought():
    """name -> (solid, mass in grams)."""
    out = {}
    for x, side, name in WHEELS:
        out[f"ref_motor_{name}"] = (motor(x, side), M["mass_g"])
    zb = CH_Z1 + BOSS_H
    for i, sx in enumerate((1, -1), 1):
        b = S["bts7960_mm"]
        out[f"pcb_bts7960_{i}"] = (board(b, sx * BTS_X, 0, zb, (6, b[2])), S["bts7960_mass_g"])
    c = S["carrier_mm"]
    out["pcb_carrier_1"] = (board(c, 0, 0, zb), 12.0)
    zc = zb + c[2]
    e = S["esp32_mm"]
    out["pcb_esp32_1"] = (box(-41, -41 + e[0], -e[1] / 2, e[1] / 2, zc, zc + e[2]), S["esp32_mass_g"])
    m, i = S["mp1584_mm"], S["imu_mm"]
    out["pcb_mp1584_1"] = (box(14, 14 + m[1], -m[0] / 2, m[0] / 2, zc, zc + m[2] + 2), 3.0)
    out["pcb_imu_1"] = (box(34, 34 + i[2] + 6, -i[0] / 2, i[0] / 2, zc, zc + i[1]), 2.0)   # stands on a pin header
    k = S["buck5a_mm"]
    out["pcb_buck5a_1"] = (box(BUCK5A_XY[0] - k[0] / 2, BUCK5A_XY[0] + k[0] / 2, BUCK5A_XY[1] - k[1] / 2, BUCK5A_XY[1] + k[1] / 2,
                               CH_Z1 + 1, CH_Z1 + 1 + k[2]), S["buck5a_mass_g"])
    b = S["battery_mm"]
    for name, sy in (("motor", 1), ("compute", -1)):
        out[f"bat_{name}_1"] = (box(-b[0] / 2, b[0] / 2, sy * BAT_Y - b[1] / 2, sy * BAT_Y + b[1] / 2, CH_Z1 + 2.5, CH_Z1 + 2.5 + b[2]),
                                S["battery_mass_g"])
    j = S["jetson_mm"]
    zj = UP_Z1 + JET_STANDOFF
    jet = box(JET_X - j[0] / 2, JET_X + j[0] / 2, -j[1] / 2, j[1] / 2, zj, zj + 1.6)
    jet = jet.union(box(JET_X - 30, JET_X + 30, -22, 22, zj + 1.6, zj + j[2]))
    out["pcb_jetson_1"] = (jet, S["jetson_mass_g"])
    L = P["lidar"]["size_mm"]
    lidar = box(LIDAR_X - L[0] / 2, LIDAR_X + L[0] / 2, -L[1] / 2, L[1] / 2, LIDAR_Z, LIDAR_Z + 20)
    lidar = lidar.union(cyl(L[0] - 4, L[2] - 20, (LIDAR_X, 0, LIDAR_Z + 20)))
    out["ref_lidar_1"] = (lidar, P["lidar"]["mass_g"])
    out["ref_astra_1"] = (astra(0.0), P["camera"]["mass_g"])
    for i, sy in enumerate((1, -1), 1):                  # motor rail left, compute rail right, like the packs
        x0 = -CH_X / 2
        sw = cyl(S["switch_hole_mm"] - 0.4, S["switch_depth_mm"], (x0, sy * SWITCH_Y, SWITCH_Z), "x")
        sw = sw.union(cyl(S["switch_hole_mm"] + 3, 2.0, (x0 - 2.0, sy * SWITCH_Y, SWITCH_Z), "x"))
        out[f"ref_switch_{i}"] = (sw, S["switch_mass_g"])
    return out


def astra(tilt_deg):
    """The camera on its cradle, tilted nose-down by tilt_deg about the pivot."""
    w, d, h = P["camera"]["size_mm"]
    z0 = ASTRA_FLOOR_Z + 3.0
    body = box(ASTRA_X - d / 2, ASTRA_X + d / 2, -w / 2, w / 2, z0, z0 + h)
    return tilt(body, tilt_deg)


def tilt(solid, tilt_deg):
    return solid.rotate((ASTRA_X, 0, ASTRA_PIVOT_Z), (ASTRA_X, 1, ASTRA_PIVOT_Z), tilt_deg)
