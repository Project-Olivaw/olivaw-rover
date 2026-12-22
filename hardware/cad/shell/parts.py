"""Every printed part of the Pathfinder shell: its solid, where it goes, how it prints, its spool.

`parts()` returns {name: ShellPart}. A part's `shape` is drawn once, in its own frame; `places`
puts each copy on the robot; `bed` is the plane, in the shape's frame, that lies on the printer's bed
(its normal points up, away from the bed), so the STL is the shape seen from that plane."""
from dataclasses import dataclass, field
from functools import cache

import cadquery as cq
from layout import AXLE_X

from shell import front, livery, marks, rear, sides, top, voice, wheel
from shell.front import GB
from shell.geom import BLADE_Y, MAST_XY, SHOULDER, SPINE, STEP_TOP, C, T, shifted

IDENT = cq.Location()

# Share of solid a print weighs, for the mass estimate. Basis: 0.2 mm layers, 2 walls, 4 top and
# 4 bottom layers, 15 % infill. A plate t thick printed flat is 1.6 mm of solid skin plus (t - 1.6)
# at 15 %; 0.08 more for the walls round its edges, holes and bosses. Small parts print solid.
FILL_SOLID = 0.9
FILL_RAIL = 0.75                # the blade is 4 mm; the end shoulders print as walls
FILL_TPU = 0.45                 # the hollowed nose: 3 walls, 10 % gyroid in the tongue


def plate_fill(t):
    return min(1.0, (1.6 + 0.15 * (t - 1.6)) / t + 0.08)
HALF_TURN = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180)


@dataclass
class ShellPart:
    shape: cq.Shape
    material: str                   # density key in layout.DENSITY_G_CM3
    spool: str
    fill: float                     # share of solid the print weighs
    places: list                    # [(instance name, cq.Location)]
    bed: cq.Plane
    orient: str
    supports: str
    role: str
    letters: cq.Shape = None        # raised letters, drawn orange (already fused into `shape`)
    body: cq.Shape = None           # the plate without its letters
    optional: bool = False
    option: str = ""                # which option an optional part belongs to: "light bar" or "voice"
    extra: dict = field(default_factory=dict)


def _plane(origin, normal, xdir=(1, 0, 0)):
    return cq.Plane(origin=origin, xDir=xdir, normal=normal)


def _corners(loc):
    """The four wheels' copies of a part drawn on the front left one (as build.corners)."""
    back, fwd = cq.Location(cq.Vector(-2 * AXLE_X, 0, 0)), cq.Location(cq.Vector(2 * AXLE_X, 0, 0))
    return [("fl", loc), ("rl", back * loc), ("rr", HALF_TURN * loc), ("fr", fwd * HALF_TURN * loc)]


def _neg(v):
    return (-v.x, -v.y, -v.z)


def _mirror_plane(pl):
    o, n, x = pl.origin, pl.zDir, pl.xDir
    return _plane((o.x, -o.y, o.z), (n.x, -n.y, n.z), xdir=(x.x, -x.y, x.z))


@cache
def parts():
    P = {}
    xy = _plane((0, 0, 0), (0, 0, 1))
    cap = wheel.cap_local()
    P["hub_cap"] = ShellPart(cap, "PLA", "orange PLA+", FILL_SOLID, [(f"shell_cap_{n}", l) for n, l in _corners(wheel.cap_location())],
                             xy, "back face down", "none", "hub cap, three M2 countersunk into the wheel")
    P["nose"] = ShellPart(front.nose(), "TPU", "black TPU 95A", FILL_TPU, [("shell_nose_1", IDENT)], _plane((0, 0, 44.0), (0, 0, 1)),
                          "underside down, 3 walls, 10 % gyroid", "none (hollow from the top)", "front bumper, two M3 x 12 into nuts")
    gn = front._facet_normal()
    gl = _plane(GB, _neg(gn), xdir=(0, 1, 0))
    P["glacis_l"] = ShellPart(front.glacis(1), "PLA", "white PLA+", plate_fill(T), [("shell_glacis_l", IDENT)], gl,
                              "outer face down", "none (flange ribs at 64 degrees)", "glacis, left half")
    P["glacis_r"] = ShellPart(front.glacis(-1), "PLA", "white PLA+", plate_fill(T), [("shell_glacis_r", IDENT)], _mirror_plane(gl),
                              "outer face down", "none", "glacis, right half")
    for s, n in ((1, "l"), (-1, "r")):
        o, nb, xb = livery.stripe_bed(s)
        P[f"stripe_{n}"] = ShellPart(livery.stripe(s), "PLA", "orange PLA+", 1.0, [(f"shell_stripe_{n}", IDENT)],
                                     _plane(o.toTuple(), nb.toTuple(), xdir=xb.toTuple()), "outer face down", "none",
                                     "livery stripe on the glacis, glued on")
    P["hazard"] = ShellPart(livery.chevron_inlay(), "PLA", "yellow matte PLA", 1.0, livery.chevron_places(),
                            _plane((rear.BULK_X0, 0, 0), (1, 0, 0), xdir=(0, 1, 0)), "back face down", "none",
                            "hazard chevron, pressed into the bulkhead")
    for s, n in ((1, "l"), (-1, "r")):
        P[f"side_rail_{n}"] = ShellPart(sides.side_rail(s), "PETG", "white Rapid PETG", FILL_RAIL, [(f"shell_rail_{n}", IDENT)],
                                        _plane((0, s * BLADE_Y[1], 100.0), (0, -s, 0)), "on the blade's outer face",
                                        "none (end shoulders lean 18 degrees)", "name blade, end shoulders, mounts")
    hp = _plane(shifted(SHOULDER, -T).origin.toTuple(), _neg(SHOULDER.zDir))
    for s, n in ((1, "l"), (-1, "r")):
        P[f"hatch_{n}"] = ShellPart(sides.hatch(s), "PLA", "white PLA+", plate_fill(C), [(f"shell_hatch_{n}", IDENT)],
                                    hp if s > 0 else _mirror_plane(hp), "outer face down", "none",
                                    "battery hatch: tongue at the back, snap at the front")
    body, letters, info = marks.name_plate()
    P["name_plate"] = ShellPart(marks.fused(body, letters), "PLA", "white PLA+, orange from the pause", 1.0,
                                [("shell_name_l", marks.name_location(1)), ("shell_name_r", marks.name_location(-1))], xy,
                                "face up", "none", "OLIVAW ROVER, two M2 countersunk", letters=letters, body=body, extra=info)
    body, letters, info = marks.model_plate()
    P["model_plate"] = ShellPart(marks.fused(body, letters), "PLA", "white PLA+, orange from the pause", 1.0,
                                 [("shell_model_1", marks.model_location())], xy, "face up", "none",
                                 "PROJECT OLIVAW | P2, two M2 countersunk", letters=letters, body=body, extra=info)
    sl = _plane(SPINE.origin.toTuple(), _neg(SPINE.zDir))
    P["spine_l"] = ShellPart(top.spine(1), "PETG", "white Rapid PETG", plate_fill(T), [("shell_spine_l", IDENT)], sl,
                             "outer face down", "none", "carapace wall with four gills")
    P["spine_r"] = ShellPart(top.spine(-1), "PETG", "white Rapid PETG", plate_fill(T), [("shell_spine_r", IDENT)], _mirror_plane(sl),
                             "outer face down", "none", "carapace wall with the connector window")
    for i in (1, 2, 3):
        P[f"step_{i}"] = ShellPart(top.step(i), "PLA", "white PLA+", plate_fill(C), [(f"shell_step_{i}", IDENT)],
                                   _plane((0, 0, STEP_TOP[i - 1]), (0, 0, -1)), "top face down", "none (flaps at 45 degrees)",
                                   f"carapace step {i}")
    P["crown"] = ShellPart(top.crown(), "PLA", "white PLA+", plate_fill(C), [("shell_crown_1", IDENT)],
                           _plane((0, 0, top.CROWN_Z + C), (0, 0, -1)), "top face down", "none", "crown round the lidar")
    P["light_bar"] = ShellPart(top.light_bar(), "PETG", "black PETG", FILL_SOLID, [("shell_light_bar_1", IDENT)],
                               _plane((0, 0, top.BAR["z"][1]), (0, 0, -1)), "top face down", "none (the screw seats bridge)",
                               "light bar over the camera (optional)", optional=True, option="light bar")
    lx = top.BAR["x"][1] + 0.6
    P["lens"] = ShellPart(top.lens(0.0), "PLA", "yellow matte PLA", 1.0,
                          [(f"shell_lens_{i}", cq.Location(cq.Vector(0, y, 0))) for i, y in enumerate(top.LENS["y"], 1)],
                          _plane((lx, 0, 0), (-1, 0, 0), xdir=(0, 1, 0)), "front face down", "none",
                          "lamp lens, pressed in (optional)", optional=True, option="light bar")
    P["bulkhead"] = ShellPart(rear.bulkhead(), "PETG", "white Rapid PETG", plate_fill(T), [("shell_bulkhead_1", IDENT)],
                              _plane((rear.BULK_X0, 0, 100.0), (1, 0, 0), xdir=(0, 1, 0)), "back face down", "none",
                              "rear bulkhead: switches, exhaust, model plate")
    P["voice_pod"] = ShellPart(voice.pod(), "PETG", "black PETG", 1.0, [("shell_voice_pod_1", IDENT)],
                               _plane((0, 0, voice.TOP), (0, 0, -1)), "top face down", "none",
                               "speaker pod: sealed back cavity, 5.5 mm port (optional)", optional=True, option="voice")
    mx, my = MAST_XY
    P["mast"] = ShellPart(rear.mast(), "TPU", "black TPU 95A", 1.0, [("shell_mast_1", IDENT)],
                          _plane((mx, my - rear.MAST_D / 2 + 0.4, 140.0), (0, 1, 0), xdir=(0, 0, 1)), "lying on its flat",
                          "none", "antenna mast: flexible TPU whip, under the scan plane")
    P["mast_tip"] = ShellPart(rear.mast_tip(), "PLA", "yellow matte PLA", FILL_SOLID, [("shell_mast_tip_1", IDENT)],
                              _plane((mx, my, rear.MAST_TOP + rear.TIP_H), (0, 0, -1)), "top down, socket up", "none",
                              "beacon on the mast")
    return P


def print_shape(p):
    """The part as it lies on the bed: bed plane at z = 0, centred on x and y."""
    s = p.bed.toLocalCoords(p.shape)
    bb = s.BoundingBox()
    return s.moved(cq.Location(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin)))


def placed(include_optional=True):
    """[(instance, part name, shape in the robot frame)]; lettered plates give body and letters.
    include_optional: True (all), False (none) or a set of option names."""
    out = []
    for name, p in parts().items():
        if p.optional and (include_optional is False or (include_optional is not True and p.option not in include_optional)):
            continue
        for inst, loc in p.places:
            if p.letters is not None:
                out.append((inst, name, p.body.moved(loc)))
                out.append((inst.replace("shell_", "shell_letters_"), name, p.letters.moved(loc)))
            else:
                out.append((inst, name, p.shape.moved(loc)))
    return out


def count(name):
    return len(parts()[name].places)


def mass_g(p, density):
    return p.shape.Volume() / 1000 * density[p.material] * p.fill

