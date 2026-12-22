"""Stage C shells for the rover, the common ground: paths, colours, the real frame (hardware/cad, read
only), the envelope every concept must respect, part specs, screws, lettered plates, stencils,
hazard inlays, the voice parts and the OLED eye. Nothing in hardware/ is written.

The envelope (robot frame: x forward, y left, z up, mm; the numbers come from layout.py and the
bought-part models, printed by assemble.py's report):
- the lidar scan plane is at SCAN_Z (188.8): every shell part stays under SCAN_TOP (4 mm below it);
- the Jetson's column (JET box, top 149) keeps JET_HEADROOM (15 mm) free above it;
- a spinning tyre is a cylinder R 40 round each axle (x +-72, z 40), y 80 to 108: 4 mm from it;
- the camera's view starts at the Astra's front face (x 108): parts in front of it are checked;
- a battery leaves by lifting to z 86, sliding 15 mm back and then sideways out over the wheels;
  every part on that path must be a door (spec(door=True)).
"""
import math
import pathlib
import sys
from functools import cache

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
CAD = REPO / "hardware" / "cad"
for p in (str(CAD), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import cadquery as cq  # noqa: E402
from layout import (AXLE_X, BAT_Y, BULK_BLOCK_X0, BULK_BLOCKS, NOSE_SCREWS, POSTS, SCAN_Z, SPINE_BOSSES,  # noqa: E402,F401
                    UP_Z0, UP_Z1, WHEEL_R, WHEEL_W, WHEEL_Y, P)

import kit  # noqa: E402

FONT = str(REPO / "docs" / "manual" / "latex" / "fonts" / "SairaExpanded-ExtraBold.ttf")
CAP_PER_EM = 0.696
SCAN_TOP = SCAN_Z - 4.0
JET = (-93.0, 7.0, -45.5, 36.2, 149.0)              # x0, x1, y0, y1, top of today's Jetson model
JET_HEADROOM = P["shell"]["jetson_headroom_mm"]
TYRE_GAP = P["shell"]["tyre_gap_min_mm"]
BUDGET_SHARE = P["shell"]["mass_budget_share"]
LIDAR = (41.0, 0.0)                                  # lidar centre (x, y); body +-27.8, z 159 to 200
CAM_FACE_X = 108.0                                   # the Astra's front face at 0 degrees

COLORS = {"white": "#F3F1EC", "orange": "#F95B16", "black": "#2B2A28", "tpu": "#1E1D1C", "ice": "#78C4E0",
          "yellow": "#FDC507", "red": "#DE2329", "steel": "#8C949C", "grey": "#6F6A62", "screen": "#9FE3FF",
          "dark": "#3A3936"}
SPOOL = {"white": "white PLA+", "white_petg": "white PETG", "orange": "orange PLA+", "black": "black PETG",
         "tpu": "black TPU 95A", "ice": "ice blue PLA", "yellow": "yellow matte PLA", "red": "red PETG",
         "dark": "black PLA+"}
DENS = {"PLA": 1.24, "PETG": 1.27, "TPU": 1.21}


def plate_fill(t):
    """Share of solid a plate t mm thick weighs: 4 walls of 0.4 mm, 15 % infill, edges (stage B rule)."""
    return min(1.0, (1.6 + 0.15 * max(t - 1.6, 0.0)) / t + 0.08)


# ---------------------------------------------------------------- the frame (read only)
@cache
def frame():
    """(solids [(name, shape, part)], bought {name: Bought}, balance, cradle): what build.py builds."""
    import build
    import checks as fchecks
    import refs
    solids = [(inst, build.PRINTED[part][0].val().located(loc), part) for part, inst, loc in build.placed()]
    bought = refs.bought()
    _, problems, balance = fchecks.run(build.PRINTED, build.COUNT, solids, bought)
    assert not problems, problems
    return solids, bought, balance, build.PRINTED["astra_cradle"][0].val()


# ---------------------------------------------------------------- part specs
def spec(solid, color, material="PLA", how="", flat=None, qty=1, t=1.6, fill=None, mirror=False, door=False,
         option=None, spool=None, show=None, inst=None, copies=None):
    """One printed design. solid: placed on the robot (the left one when mirror). flat: as it lies on the
    bed. t: wall thickness (sets the fill). door: comes off to take a battery out. option: "voice" or
    "eye" for the reserved, optional parts. show: [(suffix, solid, colour)] for two-colour prints.
    copies: [(suffix, function solid -> solid)], one instance each (the four hub caps)."""
    if mirror:
        copies = [("_L", lambda s: s), ("_R", kit.mirror_y)]
    return dict(solid=solid, color=color, material=material, how=how, flat=flat if flat is not None else solid,
                qty=len(copies) if copies else qty, copies=copies, fill=fill if fill is not None else plate_fill(t), mirror=mirror, door=door,
                option=option, spool=spool or SPOOL.get(color, color), show=show, inst=inst)


def on_bed(solid, down):
    """The solid turned so that the direction `down` (robot frame) points at the bed, resting on z = 0."""
    d = cq.Vector(*down).normalized()
    t = cq.Vector(0, 0, -1)
    axis = d.cross(t)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, d.dot(t)))))
    s = solid
    if axis.Length > 1e-9:
        s = s.rotate(cq.Vector(0, 0, 0), axis.normalized(), ang)
    elif ang > 90:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    bb = s.BoundingBox()
    return s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))


def instances(P):
    """[(design name, instance name, solid, transform)] of every printed piece on the robot."""
    out = []
    for name, sp in P.items():
        inst = sp["inst"] or name
        for suffix, fn in (sp["copies"] or [("", lambda s: s)]):
            out.append((name, inst + suffix, fn(sp["solid"]), fn))
    return out


def wheel_copies():
    """The front left part copied to the four wheels (the right ones mirrored)."""
    back = lambda s: s.translate(cq.Vector(-2 * AXLE_X, 0, 0))  # noqa: E731
    return [("_fl", lambda s: s), ("_rl", back), ("_fr", kit.mirror_y), ("_rr", lambda s: back(kit.mirror_y(s)))]


# ---------------------------------------------------------------- fasteners (owned kits)
MASS_G = {"m3": lambda n: 0.25 + 0.0555 * n, "m2": lambda n: 0.06 + 0.0247 * n, "insert": lambda n: 0.35,
          "nut": lambda n: 0.24}
HEAD = {"m3": (5.7, 1.65), "m2": (3.8, 1.3)}         # button head: diameter, height


def screw(name, kind, length, seat, out, visible=True):
    """A screw whose head's underside sits at `seat`, `out` pointing from the shank to the head.
    (name, head solid or None, grams). Heads are drawn; shanks are not."""
    o = cq.Vector(*out).normalized()
    d, h = HEAD.get(kind, (0, 0))
    head = None
    if visible and d:
        prof = [(0, 0), (d / 2, 0), (d / 2, h * 0.45), (d * 0.3, h), (0, h)]
        head = kit.revolved(prof, cq.Plane(origin=cq.Vector(*seat), xDir=_perp(o), normal=o))
        sock = kit.cyl((cq.Vector(*seat) + o * (h * 0.4)).toTuple(), o.toTuple(), d * 0.38, h)
        head = head.cut(sock)
    return (name, head, MASS_G[kind](length))


def _perp(v):
    ref = cq.Vector(0, 0, 1) if abs(v.z) < 0.9 else cq.Vector(1, 0, 0)
    return ref.cross(v).normalized()


def screws_on(prefix, kind, length, pts, out, visible=True):
    return [screw(f"{prefix}_{i + 1}", kind, length, p, out, visible) for i, p in enumerate(pts)]


# ---------------------------------------------------------------- lettering
def plate_at(which, origin, xdir, normal):
    """Stage B's lettered plates (hardware/cad/shell/marks.py, unchanged): "OLIVAW ROVER" (which = "name")
    or "PROJECT OLIVAW | P2" ("model"), back face at `origin`, reading along xdir, face towards normal.
    Returns (body, letters, info, location): print face up, pause at 2.0 mm, orange letters."""
    from shell import marks
    body, letters, info = marks.name_plate() if which == "name" else marks.model_plate()
    x, n = cq.Vector(*xdir).normalized(), cq.Vector(*normal).normalized()
    y = n.cross(x)
    from OCP.gp import gp_Trsf
    t = gp_Trsf()
    o = cq.Vector(*origin)
    t.SetValues(x.x, y.x, n.x, o.x, x.y, y.y, n.y, o.y, x.z, y.z, n.z, o.z)
    loc = cq.Location(t)
    return body.moved(loc), letters.moved(loc), info, loc


def plate_screws(prefix, info, loc):
    from shell import marks
    xs = info["length"] / 2 - 4.5
    out = []
    for i, sx in enumerate((-xs, xs), 1):
        p = cq.Vertex.makeVertex(sx, 0, marks.PLATE_T).moved(loc).Center()
        n = cq.Vertex.makeVertex(sx, 0, marks.PLATE_T + 1).moved(loc).Center() - p
        out.append(screw(f"{prefix}_{i}", "m2", 6, p.toTuple(), n.toTuple()))
    return out


def stencil(text, cap, pl, depth):
    """Stencil letters `depth` deep (debossed if cut, raised if fused) on plane pl, centred on its
    origin. Returns (solid, width, height)."""
    return kit.text_on(text, cap / CAP_PER_EM, FONT, pl, depth)


TEXTS = []                                           # (text, cap height) used anywhere: the strokes check


def note_text(text, cap):
    TEXTS.append((text, cap))


# ---------------------------------------------------------------- livery inlays
def hazard(pl, w, h, t=0.8, stripe=2.4, cut=1.2):
    """A yellow inlay w x h (plane coordinates, centred) with diagonal slots `stripe` wide at 45 degrees:
    the black part under it shows through as the black stripes. Cut corners `cut`."""
    hw, hh = w / 2, h / 2
    outline = [(-hw + cut, -hh), (hw, -hh), (hw, hh - cut), (hw - cut, hh), (-hw, hh), (-hw, -hh + cut)]
    plate = kit.prism(outline, pl, t)
    keep = kit.prism(kit.chamfered_rect(hw - 1.2, hh - 1.2, 0.01), _sub(pl, (0, 0, -0.5)), t + 1)
    slots = []
    k = -w - h
    while k < w + h:
        a, b = k, k + stripe
        q = [(a - hh, -hh - 1), (b - hh, -hh - 1), (b + hh + 1, hh + 1), (a + hh + 1, hh + 1)]
        slots.append(kit.prism(q, kit.plane((pl.origin + pl.zDir * -0.5).toTuple(), pl.zDir.toTuple(), pl.xDir.toTuple()), t + 1))
        k += 2 * stripe
    for s in slots:
        plate = plate.cut(s.intersect(keep))
    return plate.clean()


# ---------------------------------------------------------------- the droid voice (optional)
SPEAKER = (20.0, 10.0, 4.0)          # "1020" micro speaker, 1 W 8 ohm [measure]
PORT_D = 5.5
VOICE_WALL = 1.6
PAM = dict(x=(-20.0, 2.0), y=(-38.0, -20.0), t=5.5)  # stage B's spot under the upper deck [measure]


def speaker_box(pl, w, h, d, ch=3.0, port_on_box=True):
    """A speaker box on a plane, open at the plane (that face seals on 0.5 mm foam tape against a wall),
    outside w (plane x) by h (plane y) by d (along the normal). port_on_box: the speaker sits against the
    far wall and fires through a PORT_D port in it; otherwise it sits on the wall the box seals on and
    fires through a port in that wall. The far wall prints on the bed, so nothing bridges. Returns
    (box solid, cavity cm3, speaker ref solid)."""
    hw, hh = w / 2, h / 2
    out = kit.prism(kit.chamfered_rect(hw, hh, ch), pl, d, ch_top=min(ch, d / 3))
    inner = kit.prism(kit.chamfered_rect(hw - VOICE_WALL, hh - VOICE_WALL, max(ch - 0.7, 0.5)), _sub(pl, (0, 0, -0.01)),
                      d - VOICE_WALL + 0.01)
    box = out.cut(inner)
    sl, sw, st = SPEAKER
    if port_on_box:
        box = box.cut(kit.cyl(pl.toWorldCoords((0, 0, d - VOICE_WALL - 0.5)).toTuple(), pl.zDir.toTuple(), PORT_D, VOICE_WALL + 2))
        spk = kit.prism(kit.chamfered_rect(sl / 2, sw / 2, 0.01), _sub(pl, (0, 0, d - VOICE_WALL - st - 0.2)), st)
    else:
        spk = kit.prism(kit.chamfered_rect(sl / 2, sw / 2, 0.01), _sub(pl, (0, 0, 0.2)), st)
    cav = (inner.Volume() - spk.Volume()) / 1000
    return box.clean(), cav, spk


def buzzer_ref(centre, axis):
    """A passive buzzer about 12 mm round, 8 mm long [measure], from `centre` along `axis` (into the robot)."""
    return kit.cyl(centre, axis, 12.0, 8.0)


def pam_ref():
    p = PAM
    return kit.box(*p["x"], *p["y"], UP_Z0 - p["t"], UP_Z0)


# ---------------------------------------------------------------- the OLED eye (optional)
OLED_BOARD = (27.3, 27.8, 1.6)        # 0.96 inch SSD1306 module [measure]
OLED_GLASS = (26.7, 19.3, 1.4)
OLED_ACTIVE = (21.7, 10.9)
OLED_PINS = (10.4, 2.6, 8.5)          # the four-pin header behind the board, top edge [measure]


def oled(pl):
    """The module behind a window on plane pl (origin at the active area's centre, on the shell's
    outer face; z out of the robot). Returns (module ref solid, window cutter, screen solid for the
    pictures, glass solid). The glass sits 1.2 mm behind the face, the board behind it."""
    gw, gh, gt = OLED_GLASS
    bw, bh, bt = OLED_BOARD
    face = -1.2
    glass = kit.prism(kit.chamfered_rect(gw / 2, gh / 2, 0.01), _sub(pl, (0, -1.6, face - gt)), gt)
    board = kit.prism(kit.chamfered_rect(bw / 2, bh / 2, 0.01), _sub(pl, (0, 0.0, face - gt - bt)), bt)
    pw, ph, pt = OLED_PINS
    pins = kit.prism(kit.chamfered_rect(pw / 2, ph / 2, 0.01), _sub(pl, (0, bh / 2 - 2.5, face - gt - bt - pt)), pt)
    ref = kit.union(glass, board, pins)
    aw, ah = OLED_ACTIVE
    window = kit.prism(kit.chamfered_rect(aw / 2 + 0.6, ah / 2 + 0.6, 1.2), _sub(pl, (0, 0, -8.0)), 12.0)
    eye = kit.prism(kit.chamfered_rect(3.6, 3.0, 1.4, cx=0.0, cy=0.0), _sub(pl, (0, 0, face + 0.02)), 0.3)
    return ref, window, eye, glass


def oled_pocket(pl, depth=8.0):
    """The pocket behind the window that takes the module (0.4 mm round it)."""
    gw, gh, gt = OLED_GLASS
    bw, bh, bt = OLED_BOARD
    return kit.prism(kit.chamfered_rect(bw / 2 + 0.4, bh / 2 + 0.4, 0.5), _sub(pl, (0, 0, -1.2 - depth)), depth)


def _sub(pl, off):
    o = pl.toWorldCoords(off)
    return kit.plane(o.toTuple(), pl.zDir.toTuple(), pl.xDir.toTuple())


# ---------------------------------------------------------------- the hub caps' seat
CAP_SCREW_R, CAP_SCREW_DEG = 33.0, (90.0, 210.0, 330.0)     # printed_small.py: pilots in today's wheel
WHEEL_FACE_Y = WHEEL_Y + WHEEL_W / 2


def cap_plane(off=0.0):
    """The front left wheel's outer face: origin on the axle, normal out (+y), local x = robot x,
    local y = robot -z (the pilots at CAP_SCREW_R, CAP_SCREW_DEG in this frame)."""
    return kit.plane((AXLE_X, WHEEL_FACE_Y + off, WHEEL_R), (0, 1, 0), (1, 0, 0))


def cap_screws(prefix, back_t):
    pl = cap_plane(back_t)
    pts = [pl.toWorldCoords((CAP_SCREW_R * math.cos(math.radians(a)), CAP_SCREW_R * math.sin(math.radians(a)), 0)).toTuple()
           for a in CAP_SCREW_DEG]
    return screws_on(prefix, "m2", 6, pts, (0, 1, 0))
