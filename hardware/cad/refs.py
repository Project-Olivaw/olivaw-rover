"""Bought parts in the robot frame, for the pictures, the interference check and the mass budget.

Detailed models come from the makerkit parts library (`olivaw_parts`, a kit copy: never edit it here),
placed where the old reference boxes were. Two parts are still plain bodies because the library has
no model of them: the perfboard carrier and the round rocker switches. Masses stay the ones in
params.toml, the single source of truth. Mismatches between a library model and the mounts the
project designed are listed in MISMATCHES and copied into CAD_REPORT.md."""
from dataclasses import dataclass, replace

import cadquery as cq
import olivaw_parts as op
from olivaw_parts.batteries import lipo_pack
from olivaw_parts.vision import AP
from layout import *  # noqa: F403
from shapes import box, cyl

IMU_XY = (39.0, 0.0)          # centre of the GY-6500, lying flat, chip up (firmware GYRO_Z_SIGN = +1)
IMU_STACK = 11.0              # female header on the carrier plus the IMU's own male header [measure]
ESP_PINS = 8.54               # the DevKit's pins below its board: they stand in the carrier's female headers


@dataclass
class Bought:
    shape: cq.Shape                # all of its geometry in the robot frame, for the checks
    mass_g: float
    part: op.Part = None           # a library part, placed at `at`; None for a plain body
    at: cq.Location = None

    def add_to(self, asm, name):
        if self.part is None:
            asm.add(cq.Workplane().add(self.shape), name=name)
        else:
            asm.add(self.part.assembly(name, self.at))


def placed(part, at, mass_g):
    return Bought(part.compound(at), mass_g, part, at)


def plain(wp, mass_g):
    return Bought(wp.val(), mass_g)


def motor_at(x, side):
    """JGA25-370 lying across the robot, gearbox face on the mount at FACE_Y, shaft pointing out to
    `side` (+1 left, -1 right), face holes along x, D flat up. Right side: the left one turned about z."""
    return op.loc(x, side * FACE_Y, AXLE_Z, rx=-90, ry=-90, rz=0 if side > 0 else 180)


def lipo_3s_2200():
    """The OVONIC pack with its power lead cut to 12 mm and the balance lead folded back to 25 mm, so
    both stay over the deck. Same model as op.get("lipo_3s_2200"); only the lead lengths differ."""
    return lipo_pack("lipo_3s_2200", "LiPo 3S 2200 mAh, XT60 (OVONIC)", 105.0, 33.0, 21.0, 3, 168.0,
                     "lipo_3s_2200", lead_mm=12.0, balance_mm=25.0)


def bought():
    """name -> Bought."""
    out = {}
    motor = op.get("jga25_370", detail="simple")      # simple: no loose encoder wires under the deck
    for x, side, name in WHEELS:
        out[f"ref_motor_{name}"] = placed(motor, motor_at(x, side), M["mass_g"])
    zb = CH_Z1 + BOSS_H
    bts = op.get("bts7960")
    for i, sx in enumerate((1, -1), 1):               # terminals towards the nearest end, header towards the middle
        out[f"pcb_bts7960_{i}"] = placed(bts, op.loc(sx * BTS_X, 0, zb, rz=0 if sx > 0 else 180), S["bts7960_mass_g"])
    c = S["carrier_mm"]
    out["pcb_carrier_1"] = plain(box(-c[0] / 2, c[0] / 2, -c[1] / 2, c[1] / 2, zb, zb + c[2]), 12.0)
    zc = zb + c[2]
    esp = op.get("esp32_devkit_v1")                   # USB at -x: towards the back
    out["pcb_esp32_1"] = placed(esp, op.loc(-41 - esp.envelope[0], 0, zc + ESP_PINS), S["esp32_mass_g"])
    out["pcb_mp1584_1"] = placed(op.get("mp1584en"), op.loc(14 + S["mp1584_mm"][1] / 2, 0, zc, rz=90), 3.0)
    imu = op.get("gy6500")
    out["pcb_imu_1"] = placed(imu, op.loc(IMU_XY[0], IMU_XY[1], zc + IMU_STACK, rz=-90), 2.0)
    hx = IMU_XY[0] - 7.5 + 1.27                       # the header stack under the pin row (the part's -y edge)
    out["blk_imu_header_1"] = plain(box(hx - 1.27, hx + 1.27, -12.7, 12.7, zc, zc + IMU_STACK), 1.0)
    out["pcb_buck5a_1"] = placed(op.get("d24v90f5"), op.loc(BUCK5A_XY[0], BUCK5A_XY[1], CH_Z1 + 1), S["buck5a_mass_g"])
    pack = lipo_3s_2200()                             # leads to the front, the XT60 stays over the deck
    for name, sy in (("motor", 1), ("compute", -1)):
        out[f"bat_{name}_1"] = placed(pack, op.loc(0, sy * BAT_Y, CH_Z1 + 2.5), S["battery_mass_g"])
    jet = op.get("jetson_nano")                       # its holes sit 4 mm off centre in y: the standoffs decide
    hole_y = (jet.holes[0].y + jet.holes[1].y) / 2
    out["pcb_jetson_1"] = placed(jet, op.loc(JET_X, -hole_y, UP_Z1 + JET_STANDOFF), S["jetson_mass_g"])
    out["ref_lidar_1"] = placed(op.get("rplidar_c1", cable_mm=12.0), op.loc(LIDAR_X, 0, LIDAR_Z), P["lidar"]["mass_g"])
    out["ref_astra_1"] = astra(0.0)
    for i, sy in enumerate((1, -1), 1):               # motor rail left, compute rail right, like the packs
        x0 = -CH_X / 2
        sw = cyl(S["switch_hole_mm"] - 0.4, S["switch_depth_mm"], (x0, sy * SWITCH_Y, SWITCH_Z), "x")
        sw = sw.union(cyl(S["switch_hole_mm"] + 3, 2.0, (x0 - 2.0, sy * SWITCH_Y, SWITCH_Z), "x"))
        out[f"ref_switch_{i}"] = plain(sw, S["switch_mass_g"])
    return out


def astra_head():
    """The Astra Pro without its foot (the manual takes it off), resting on the cradle floor."""
    p = op.get("astra_pro", cable_mm=5.0)
    keep = [s for s in p.subs if s[0] not in ("plastic_black.stand", "plastic_black.neck")]
    p = replace(p, subs=keep, body_leaves=["plastic_black.head"])
    head_z0 = AP["total_h"] - AP["head_h"]
    return p, head_z0


def astra(tilt_deg):
    """The camera on its cradle, tilted nose-down by tilt_deg about the pivot."""
    p, head_z0 = astra_head()
    z0 = ASTRA_FLOOR_Z + 3.0
    pivot = cq.Location(cq.Vector(ASTRA_X, 0, ASTRA_PIVOT_Z))
    turn = pivot * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), tilt_deg) * pivot.inverse
    at = turn * op.loc(ASTRA_X, 0, z0 - head_z0)
    return placed(p, at, P["camera"]["mass_g"])


MISMATCHES = [
    "BTS7960: the library module stands on its heat sink with the board on top, so its four corner holes are "
    "30 mm above the deck's 5 mm bosses. The bosses and the 40 mm pattern are kept; M3 x 8 screws through the "
    "board cannot reach them. Needs 30 mm standoffs or longer bosses, decided with the module on the table `[measure]`.",
    "Jetson Nano: the library puts the 86 x 58 mm hole pattern 4 mm off the board's centre in y `[measure]`. The "
    "standoffs are kept, so the board overhangs the upper deck's right edge by about 4 mm. Its I/O edge faces the "
    "right side (a 100 x 80 board along the deck cannot point its connectors backwards).",
    "Astra Pro: the library head is 30 mm tall `[measure]`; params.toml says 40 mm for the body without the foot. "
    "The camera sits on the same cradle floor; the lidar-view check uses the library head.",
    "GY-6500: the old reference box stood the IMU upright; the firmware (GYRO_Z_SIGN = +1) and the manual say it "
    "lies flat, chip up. It is drawn flat on an 11 mm header stack at the front end of the carrier `[measure]`.",
    "MP1584EN: drawn flat on the carrier; the old box floated it 2 mm up on its pins.",
    "Power switches: the design uses round rocker switches in 20.2 mm holes; the library has only the rectangular "
    "KCD1 class, so the switches stay plain cylinders.",
]
