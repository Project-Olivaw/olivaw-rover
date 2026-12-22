"""The optional droid voice, reserved in the shell; nothing else depends on it.

- Speaker pod (an optional part, black PETG): a sealed box on the right rear shoulder, opposite the
  mast. A 1 W 8 ohm "1020" micro speaker (about 20 x 10 x 4 mm [measure]) is glued between two rails on
  its outer wall and fires sideways through a 5.5 mm port; the box behind it is the back cavity,
  15 to 20 cm3, with 1.6 mm walls (4 perimeters). The open bottom follows the shoulder and seals on
  the side rail with 0.5 mm of foam tape [measure]. Two M3 x 16 come up from under the rail's rear
  block into inserts in two bosses in the pod's rim: fit the pod to the rail before the rail goes on
  the robot. Its wire leaves through a hole in the inner wall (glue it shut) into the
  right spine's connector window.
- Buzzer: a ring on the bulkhead's inner face, low on the right beside the power switch, holds a
  passive buzzer about 12 mm round [measure] (or the buzzer of a KY-006 board, about 18.5 x 15 mm
  [measure]) behind a grille of seven 2 mm holes.
- Amplifier: a Mini PAM8403 board (about 22 x 18 mm [measure]) on foam tape under the upper deck,
  over the 5 V converter, away from the motor drivers and the motor wire slots.

The plain shell stays valid without any of it: the grille and the rail's two insert holes are
knock-outs, closed by a skin (0.4 mm on the bulkhead's back face, the first two layers; 0.6 mm on
the rail's shoulder). Push a pin through the grille's holes; drill the rail's two holes through
with a 3.4 mm bit."""
import math

import cadquery as cq
from layout import UP_Z0

from shell.geom import BULK_X0, BULK_X1, INSERT_D, INSERT_L, box, cut, fuse, prism_xz, prism_yz, shoulder_z

X = (-100.6, -78.0)                     # pod: rear (0.4 mm off the bulkhead) and front
Y = (-87.0, -57.0)                      # outer and inner side
TOP = 151.0
K_OUT, K_IN, K_FRONT = 5.0, 2.0, 7.0    # 45 degree chamfers on the top's outer, inner and front edge
W = 1.6                                 # walls: 4 perimeters of 0.4 mm
FOAM = 0.5                              # foam tape under the pod's rim [measure]
BOSSES = [(-96.0, -76.0), (-86.0, -70.0)]       # over the rail's rear block (x up to -81.5, |y| 64 to 88),
BOSS_R, BOSS_TOP = 3.5, 10.0                      # clear of the rail screw's insert (x up to -94.8, |y| 67.7 to 72.3)
BLOCK_Z0 = 100.0                                # the rail block's underside: the screw heads sit here
SPEAKER = dict(x=-90.0, z=122.5, l=20.0, w=10.0, t=4.0)    # long side vertical [measure]
FRAME = 1.2                             # the speaker's two guide rails, this wide
PORT_D = 5.5
WIRE = (-80.5, 140.0)                   # (x, z) of the wire hole in the inner wall
BUZZER = dict(y=-54.0, z=97.0, d=12.4, ring=1.2, depth=4.0, hole=2.0, pitch=4.4)
SKIN = 0.4
PAM = dict(x=(-20.0, 2.0), y=(-38.0, -20.0), t=5.5)        # under the upper deck; t: board and parts [measure]


def sh(y):
    return shoulder_z(abs(y))


def _section(y0, y1, top, drop):
    """(y, z) profile from y0 to y1 between the shoulder (lowered by `drop`) and `top`."""
    return [(y0, sh(y0) + FOAM - drop), (y0, top), (y1, top), (y1, sh(y1) + FOAM - drop)]


def _volume(inset, drop):
    """The pod's outside (inset 0) or its cavity (inset W): two chamfered prisms intersected. A 45
    degree chamfer moves in by 0.586 x inset when the walls beside it move in by the inset."""
    (x0, x1), (y0, y1) = X, Y
    k = 2.0 - 2 ** 0.5
    ya, yb, top, xa, xb = y0 + inset, y1 - inset, TOP - inset, x0 + inset, x1 - inset
    ko, ki, kf = K_OUT - k * inset, K_IN - k * inset, K_FRONT - k * inset
    yz = [(ya, sh(ya) + FOAM - drop), (ya, top - ko), (ya + ko, top), (yb - ki, top), (yb, top - ki), (yb, sh(yb) + FOAM - drop)]
    xz = [(xa, 90.0), (xa, top), (xb - kf, top), (xb, top - kf), (xb, 90.0)]
    return prism_yz(yz, xa, xb).intersect(prism_xz(xz, y0 - 1.0, y1 + 1.0))


def pod():
    (x0, x1), (y0, y1) = X, Y
    body = _volume(0.0, 0.0).cut(_volume(W, 1.0))
    below = prism_yz([(y0 - 5.0, sh(y0 - 5.0) + FOAM), (y1 + 5.0, sh(y1 + 5.0) + FOAM), (y1 + 5.0, 90.0), (y0 - 5.0, 90.0)],
                     x0 - 1.0, x1 + 1.0)                                # the bosses' feet follow the shoulder
    # The bosses hang from a wall when the pod prints top down: their tops slope 45 degrees down away
    # from it, so they grow out of the wall like corbels. The rear boss leans on the rear wall, the
    # front one on a rib from the inner wall.
    (ax, ay), (bx, by) = BOSSES
    za, zb = sh(ay) + FOAM + BOSS_TOP, sh(by) + FOAM + BOSS_TOP
    above_a = prism_xz([(x0 - 5.0, za + ax - x0 + 5.0), (x1 + 5.0, za + ax - x1 - 5.0), (x1 + 5.0, 300.0), (x0 - 5.0, 300.0)],
                       y0 - 1.0, y1 + 1.0)
    above_b = prism_yz([(y0 - 5.0, zb + y0 - 5.0 - by), (y1 + 5.0, zb + y1 + 5.0 - by), (y1 + 5.0, 300.0), (y0 - 5.0, 300.0)],
                       x0 - 1.0, x1 + 1.0)
    tall = [cq.Solid.makeCylinder(BOSS_R, 60.0, cq.Vector(x, y, sh(y) + FOAM - 2.0)) for x, y in BOSSES]
    rib = box(bx - W / 2, bx + W / 2, by, y1 - W + 0.01, 100.0, 200.0)
    cols = [tall[0].cut(above_a).cut(below), tall[1].fuse(rib).cut(above_b).cut(below)]
    s = SPEAKER
    yi = y0 + W
    hw, hl = s["w"] / 2 + 0.2, s["l"] / 2 + 0.2                        # 0.2 mm round the speaker
    frame = [box(s["x"] + k * (hw + FRAME / 2) - FRAME / 2, s["x"] + k * (hw + FRAME / 2) + FRAME / 2, yi - 0.01,
                 yi + s["t"] - 1.0, s["z"] - hl, s["z"] + hl) for k in (-1, 1)]   # two rails: no ledge to overhang
    body = fuse([body, *cols, *frame])
    cuts = []
    for x, y in BOSSES:
        cuts.append(cq.Solid.makeCylinder(INSERT_D / 2, INSERT_L + 2.0, cq.Vector(x, y, sh(y) + FOAM - 2.0)))
    cuts.append(cq.Solid.makeCylinder(PORT_D / 2, W + 2.0, cq.Vector(s["x"], y0 - 1.0, s["z"]), cq.Vector(0, 1, 0)))
    cuts.append(cq.Solid.makeCylinder(1.5, W + 2.0, cq.Vector(WIRE[0], y1 + 1.0, WIRE[1]), cq.Vector(0, -1, 0)))
    return cut(body, cuts)


def cavity_cm3(shape):
    """The air the speaker's back sees: the pod's inside down to the shoulder, less what is solid."""
    (x0, x1), (y0, y1) = X, Y
    inside = _volume(W, 0.0)
    s = SPEAKER
    spk = box(s["x"] - s["w"] / 2, s["x"] + s["w"] / 2, y0 + W, y0 + W + s["t"], s["z"] - s["l"] / 2, s["z"] + s["l"] / 2)
    return (inside.Volume() - inside.intersect(shape).Volume() - spk.Volume()) / 1000


def rail_knockouts():
    """The two screw holes up through the right rail's rear block, closed by 0.6 mm at the shoulder."""
    return [cq.Solid.makeCylinder(1.7, sh(y) - 0.6 - BLOCK_Z0 + 1.0, cq.Vector(x, y, BLOCK_Z0 - 1.0)) for x, y in BOSSES]


def screw_length(y):
    """Block, foam and 4 mm or more into the insert, rounded up to a kit length."""
    need = sh(y) - BLOCK_Z0 + FOAM + 4.0
    return next(n for n in (8, 10, 12, 16, 20) if n >= need)


def buzzer_ring():
    """The ring on the bulkhead's inner face that holds the buzzer."""
    b = BUZZER
    r = b["d"] / 2
    ring = cq.Solid.makeCylinder(r + b["ring"], b["depth"], cq.Vector(BULK_X1 - 0.01, b["y"], b["z"]), cq.Vector(1, 0, 0))
    return ring.cut(cq.Solid.makeCylinder(r, b["depth"] + 1.0, cq.Vector(BULK_X1 - 0.5, b["y"], b["z"]), cq.Vector(1, 0, 0)))


def buzzer_grille():
    """Seven blind holes from the inside, stopping SKIN short of the back face."""
    b = BUZZER
    out = []
    for k in range(7):
        r = 0.0 if k == 0 else b["pitch"]
        a = math.radians(60 * k + 30)
        out.append(cq.Solid.makeCylinder(b["hole"] / 2, BULK_X1 - BULK_X0 - SKIN + 0.5,
                                         cq.Vector(BULK_X1 + 0.5, b["y"] + r * math.cos(a), b["z"] + r * math.sin(a)),
                                         cq.Vector(-1, 0, 0)))
    return out


def references():
    """The bought voice parts as blocks [measure], for the interference check and the manual's pictures
    (they go into the shell's STEP, not into the robot's assembly)."""
    s, b, p = SPEAKER, BUZZER, PAM
    yi = Y[0] + W
    return {
        "ref_voice_speaker": box(s["x"] - s["w"] / 2, s["x"] + s["w"] / 2, yi, yi + s["t"], s["z"] - s["l"] / 2, s["z"] + s["l"] / 2),
        "ref_voice_buzzer": cq.Solid.makeCylinder(6.0, 8.0, cq.Vector(BULK_X1, b["y"], b["z"]), cq.Vector(1, 0, 0)),
        "pcb_voice_pam8403": box(*p["x"], *p["y"], UP_Z0 - p["t"], UP_Z0),
    }
