"""What a printed part of the shell is: its solid on the robot, how it lies on the bed, its spool, its share of
solid, and the pieces to draw when it prints in two colours."""
import math
from dataclasses import dataclass, field

import cadquery as cq
from layout import DENSITY_G_CM3

from shell import kit
from shell.dims import SH, SPOOL


def plate_fill(t):
    """Share of solid a wall t mm thick weighs: 4 lines of 0.4 mm are solid, the rest 15 % infill, 0.08 more for
    edges and bosses. OrcaSlicer's own grams are in hardware/print/ (slicecheck.json)."""
    return min(1.0, (1.6 + 0.15 * max(t - 1.6, 0.0)) / t + 0.08)


def on_bed(solid, down):
    """The solid turned so that `down` (robot frame) points at the bed, its longest flat extent along x or y,
    resting on z = 0 and centred."""
    d, t = cq.Vector(*down).normalized(), cq.Vector(0, 0, -1)
    axis, ang = d.cross(t), math.degrees(math.acos(max(-1.0, min(1.0, d.dot(t)))))
    s = solid
    if axis.Length > 1e-9:
        s = s.rotate(cq.Vector(0, 0, 0), axis.normalized(), ang)
    elif ang > 90:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    best, key = s, None
    for k in range(0, 90, 3):                                      # turned about z: the bed with the smallest box
        r = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), k) if k else s
        bb = r.BoundingBox()
        over = max(0.0, max(bb.xlen, bb.ylen) - SH["part_length_max_mm"])
        if key is None or (over, bb.xlen * bb.ylen) < (key[0] - 0.01, key[1] * 0.98) or (over == key[0] and bb.xlen * bb.ylen < key[1] * 0.98):
            best, key = r, (over, bb.xlen * bb.ylen)
    bb = best.BoundingBox()
    return best.translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


@dataclass
class Part:
    solid: cq.Shape                 # placed on the robot (the first copy)
    colour: str                     # white, black, tpu, orange, red or swap (black, orange from the pause)
    how: str                        # how it lies on the bed
    flat: cq.Shape                  # as it lies on the bed
    role: str
    stage: int                      # the step of manual chapter E that fits it
    fill: float = 1.0
    door: bool = False              # comes off to take a battery out
    option: str = ""                # "voice" or "eye": optional
    show: list = field(default_factory=list)        # [(suffix, solid, colour)]: the two colours of a swap print
    copies: list = field(default_factory=lambda: [("", lambda s: s)])
    counted: bool = True            # False: an alternative to another part, not in the mass or the assembly

    @property
    def spool(self):
        return SPOOL[self.colour][0]

    @property
    def material(self):
        return SPOOL[self.colour][1]

    @property
    def grams(self):
        return self.solid.Volume() / 1000 * DENSITY_G_CM3[self.material] * self.fill


def part(solid, colour, down, how, role, stage, t=None, **kw):
    return Part(solid, colour, how, on_bed(solid, down), role, stage, fill=kw.pop("fill", plate_fill(t) if t else 1.0), **kw)


def pair(name, solid, colour, down, how, role, stage, **kw):
    """The left part and its mirror: {name_l: ..., name_r: ...}."""
    dx, dy, dz = down
    r_kw = dict(kw)
    if "show" in kw:
        r_kw["show"] = [(n, kit.mirror_y(s), c) for n, s, c in kw["show"]]
    return {f"{name}_l": part(solid, colour, down, how, role, stage, **kw),
            f"{name}_r": part(kit.mirror_y(solid), colour, (dx, -dy, dz), how, role, stage, **r_kw)}
