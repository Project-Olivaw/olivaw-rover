"""The sides: a side rail per side (white PETG) and a battery hatch per side (white PLA+).

Side rail: the name blade over the wheels (the fender line), the front and rear end shoulders in
the shoulder plane, a ledge on the blade for the hatch, a front boss on the front post (its top
screw clamps boss, glacis flange and deck) and a rear block with an insert for the bulkhead screw
and, on the left, the mast's socket. It prints on the blade's outer face: end shoulders and boss
rise from it at 18 degrees off vertical.

Hatch: a 2 mm plate whose face sits 2.4 mm under the shoulder plane (a recessed panel between the
end shoulders). Its rear tongue slides under the rear end shoulder; at the front a leaf spring in
the plate's own plane carries a nose that snaps under the front end shoulder. Push the leaf back with
a fingertip in the notch in front of it, lift by the same notch. The right hatch is the left one
mirrored. No magnets, no tools. The opening runs from x = -70 to 80 so a battery, lifted, slid 15 mm back and
9.5 mm out, comes out through it (checked in shell/checks.py)."""
import cadquery as cq
from layout import UP_Z1

from shell import livery, voice
from shell.front import FLANGE_T, POST
from shell.geom import (BLADE_Y, BLADE_Z, BULK_X1, END, FRONT_X, HATCH, MAST_XY,
                        SH_LEN, SHOULDER, C, T, box, cut, fuse, insert_hole, mirror, poly, prism_yz, shifted, shoulder_v,
                        shoulder_z)
from shell.marks import NAME_ZC, name_plate

ARM_Y = 29.5                    # inner end of the front arm, clear of the camera base's ears (|y| 28)
BOSS_X = (POST[0] - 4.5, POST[0] + 4.5)
SEAT_Z = 124.5                  # flat seat of the screw head in the front boss
REAR_BLOCK = (BULK_X1, -81.5, 64.0, BLADE_Y[0], 100.0)   # 3 mm round the mast socket
RAIL_SCREW = (BULK_X1, 70.0, 106.0)     # bulkhead -> rail insert, along +x
LEDGE = 2.0
LATCH_V = (3.0, 26.0, 32.0)     # notch from, arm from, arm to: across the hatch from its inner edge
LEAF_U, NOSE_OUT = 14.0, 1.5    # leaf front face behind the hatch's front edge; how far the nose reaches under the shoulder


def _uv(u, y):
    return (u, shoulder_v(y))


def _beyond_shoulder():
    return cq.Workplane(SHOULDER).rect(1000, 1000).extrude(200).val()


def side_rail_left():
    L = SH_LEN
    va = shoulder_v(ARM_Y)
    front = poly(SHOULDER, [(END[1], 0), (BOSS_X[0], 0), (BOSS_X[0], va), (BOSS_X[1], va), (BOSS_X[1], 0),
                            (FRONT_X, 0), (FRONT_X, L), (END[1], L)], T)
    rear = poly(SHOULDER, [(BULK_X1, 0), (END[0], 0), (END[0], L), (BULK_X1, L)], T)
    y0, y1 = BLADE_Y
    z0, z1 = BLADE_Z
    blade = prism_yz([(y0, z0), (y1 - 1.5, z0), (y1, z0 + 1.5), (y1, z1), (y0, shoulder_z(y0))], BULK_X1, FRONT_X)
    h0, h1 = HATCH
    ledge = poly(SHOULDER, [_uv(h0, y0 - 1.5), _uv(h1, y0 - 1.5), _uv(h1, y0 + 3.0), _uv(h0, y0 + 3.0)],
                 LEDGE, offset=-(T + C))
    px, py = POST
    boss = prism_yz([(ARM_Y, UP_Z1 + FLANGE_T), (py + 4.5, UP_Z1 + FLANGE_T), (py + 9.5, UP_Z1 + FLANGE_T + 5.0),
                     (py + 9.5, 132.0), (ARM_Y, 132.0)], *BOSS_X)
    xa, xb, ya, yb, za = REAR_BLOCK
    block = box(xa, xb, ya, yb, za, 120.0)
    body = fuse([front, rear, blade, ledge, boss.cut(_beyond_shoulder()), block.cut(_beyond_shoulder())])
    _, _, info = name_plate()
    sx = info["length"] / 2 - 4.5
    cuts = [cq.Solid.makeCylinder(1.7, 30.0, cq.Vector(px, py, UP_Z1)),
            cq.Solid.makeCylinder(3.5, 10.0, cq.Vector(px, py, SEAT_Z)),
            insert_hole(RAIL_SCREW, (1, 0, 0))]
    for x in (-sx, sx):                                       # name plate: M2 x 6 pilots through the blade
        cuts.append(cq.Solid.makeCylinder(0.8, y1 - y0 + 0.02, cq.Vector(x, y1 + 0.01, NAME_ZC), cq.Vector(0, -1, 0)))
    return cut(body, cuts)


def mast_socket():
    x, y = MAST_XY
    return cq.Solid.makeCylinder(3.15, 30.0, cq.Vector(x, y, REAR_BLOCK[4] + 1.5))


def side_rail(side):
    r = side_rail_left()
    return r.cut(mast_socket()).clean() if side > 0 else cut(mirror(r), voice.rail_knockouts())


def hatch_left():
    """Plate from HATCH[0] to HATCH[1] between the spine (inner) and the blade (outer). At the front a
    3 mm leaf, freed by two slots, carries an arm whose nose snaps under the front end shoulder. In
    front of the leaf a notch open to the front edge takes a fingertip: push the leaf back, lift."""
    pl = shifted(SHOULDER, -T)
    h0, h = HATCH
    v_in, v_out = _hatch_v()
    a0, a1 = v_in + LATCH_V[1], v_in + LATCH_V[2]               # the arm, across the plate
    plate = poly(pl, [(h0, v_in), (h, v_in), (h, v_out), (h0, v_out)], C)
    tongue = poly(pl, [(h0 - 5.0, v_in + 7.0), (h0 + 1.0, v_in + 7.0), (h0 + 1.0, v_out - 7.0), (h0 - 5.0, v_out - 7.0)], C)
    nose = poly(pl, [(h - 1.0, a0), (h + NOSE_OUT, a0), (h + NOSE_OUT, a1), (h - 1.0, a1)], C)
    ribs = [poly(pl, [(h0 + 10.0, v - 0.8), (h - 26.0, v - 0.8), (h - 26.0, v + 0.8), (h0 + 10.0, v + 0.8)], 4.0, offset=-C)
            for v in (v_in + 11.0, v_in + 27.0)]
    body = fuse([plate, tongue, nose, *ribs])
    lf = h - LEAF_U                                             # the leaf's front face
    v0 = v_in + LATCH_V[0]
    cuts = [poly(pl, [(lf, v0), (h + 1.0, v0), (h + 1.0, a0), (lf, a0)], C + 2.0, offset=1.0),           # the notch
            poly(pl, [(lf - 6.0, v0), (lf - 3.0, v0), (lf - 3.0, a1), (h + 3.0, a1), (h + 3.0, a1 + 1.5),
                      (lf - 6.0, a1 + 1.5)], C + 2.0, offset=1.0),                                         # the slots
            _chamfer_wedge(pl, a0 - 0.5, a1 + 0.5)]
    return cut(body, cuts)


def _hatch_v():
    """The hatch's inner and outer edge, as local v of its outer face."""
    pl = shifted(SHOULDER, -T)

    def world_y(u, v, w):
        return pl.toWorldCoords((u, v, w)).y
    v_in = 0.0
    while world_y(0, v_in, -C) < 50.3:                         # innermost point 0.4 mm off the spine
        v_in += 0.1
    v_out = v_in
    while world_y(0, v_out + 0.1, 0) < BLADE_Y[0] - 0.4:       # outermost point 0.4 mm off the blade
        v_out += 0.1
    return v_in, v_out


def _hatch_texture():
    """Left hatch: three honeycomb panels over the rear half, between and beside the two ribs."""
    pl = shifted(SHOULDER, -T)
    v_in, v_out = _hatch_v()
    bands = [(v_in + 2.0, v_in + 9.4), (v_in + 12.6, v_in + 25.4), (v_in + 28.6, v_out - 1.8)]
    return [c for a, b in bands for c in livery.honeycomb(pl, HATCH[0] + 10.0, 8.0, a, b, livery.HEX_AF,
                                                          livery.HEX_WEB, C + 2.0)]


def _chamfer_wedge(pl, va, vb):
    """A triangular prism along v that bevels the nose's lower front edge at 45 degrees."""
    n, xd = pl.zDir, pl.xDir
    pts = []
    for v in (va, vb):
        p = pl.toWorldCoords((HATCH[1] + NOSE_OUT, v, -C))
        pts.append((p, p + xd * 0.01 + n * 1.8, p - xd * 1.8 - n * 0.01))
    (a0, a1, a2), (b0, b1, b2) = pts
    tri = cq.Face.makeFromWires(cq.Wire.makePolygon([a0 + xd * 0.6 - n * 0.6, a1 + xd * 0.6, a2 - n * 0.6], close=True))
    return cq.Solid.extrudeLinear(tri, b0 - a0)


def hatch(side):
    """The left hatch or its mirror, then 'R-01' (which must read, so it is cut after mirroring)."""
    h = cut(hatch_left(), _hatch_texture())
    h = h if side > 0 else mirror(h)
    pl = shifted(SHOULDER, -T)
    v_in, v_out = _hatch_v()
    o, n = pl.toWorldCoords((28.0, (v_in + v_out) / 2, 0.0)), pl.zDir
    if side < 0:
        o, n = cq.Vector(o.x, -o.y, o.z), cq.Vector(n.x, -n.y, n.z)
    return h.cut(livery.stencil(o, n, side)).clean()
