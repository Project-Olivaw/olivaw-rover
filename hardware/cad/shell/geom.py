"""Shared numbers and helpers of the Pathfinder shell (left side drawn; the right side is mirrored).

Every shell part is a plate or a profile in a named plane, so each prints flat on one face. The
planes the parts are built in:

- SHOULDER: the sloped shoulder line from the spine down to the name blade. The end shoulders lie
  in it; the battery hatch lies 2.4 mm under it (a recessed panel).
- the spine plane: the carapace's side wall, leaning in 4 mm over its height (tumblehome).
"""
import math

import cadquery as cq
from layout import P, SCAN_Z, WHEEL_R, WHEEL_W, WHEEL_Y, AXLE_X, AXLE_Z  # noqa: F401

SH = P["shell"]
T = SH["wall_mm"]                       # plate thickness where a part carries load
C = SH["cover_mm"]                      # covers that carry nothing: steps, crown, hatches
LETTER = SH["lettering_mm"]
STEP_TOP = SH["step_top_z_mm"]          # top faces of the three steps
SH_IN = tuple(SH["shoulder_in_mm"])     # (y, z) inner edge of the shoulder line
SH_OUT = tuple(SH["shoulder_out_mm"])   # (y, z) outer edge, on the blade
CLEAR = 0.4                             # between removable shell parts (sk-rover-explorador)

# x stations along the robot (mm)
BULK_X0, BULK_X1 = -103.4, -101.0       # rear bulkhead plate, 2.4 mm
FRONT_X = 99.0                          # front end of the side rails
HATCH = (-69.6, 79.6)                   # the battery hatch, rear and front end: a battery slides 8 mm back to come out
END = (-70.0, 80.0)                     # where the end shoulders start, rear and front
BLADE_Y = (88.0, 92.0)                  # name blade, left side
BLADE_Z = (92.0, 107.0)
SPINE_Z0 = 116.0                        # bottom of the spines
SPINE_Y0, SPINE_Y1 = 50.0, 48.0         # outer face of the left spine at z = SPINE_Z0 and z = SPINE_ZT
SPINE_ZT = 178.0
STEPS_X = [(-26.0, -2.0), (-60.0, -34.0), (-103.9, -68.0)]   # steps 1 to 3 (3 overhangs the bulkhead)
CROWN_Z = 172.0                         # crown underside = spine top at the lidar
MAST_XY = (-88.0, 70.0)                 # the antenna mast stands on the left rear shoulder

# Fasteners (owned kits: M3 button heads, M3 heat-set inserts, Taiss M2 countersunk)
M3_HOLE = 3.4
INSERT_D, INSERT_L = 4.6, 6.2
M2_PILOT = 1.6                          # M2 self-tapping into PLA+ / PETG [measure] on a test print
M2_HOLE, M2_HEAD = 2.4, 4.0             # clearance and countersink diameter


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def shoulder_frame():
    """Plane of the shoulder's outer face: origin on the inner edge line at x = 0, xDir = +x,
    normal up and out. Local v (= normal x xDir) runs down the slope, outwards."""
    (yi, zi), (yo, zo) = SH_IN, SH_OUT
    n = unit((0.0, zi - zo, yo - yi))
    return cq.Plane(origin=(0, yi, zi), xDir=(1, 0, 0), normal=n)


SHOULDER = shoulder_frame()
SH_LEN = math.hypot(SH_OUT[0] - SH_IN[0], SH_OUT[1] - SH_IN[1])
SH_SLOPE = (SH_IN[1] - SH_OUT[1]) / (SH_OUT[0] - SH_IN[0])     # dz per mm of y, downwards


def shoulder_z(y):
    """z of the shoulder's outer face at a given y (left side)."""
    return SH_IN[1] - (y - SH_IN[0]) * SH_SLOPE


def shoulder_v(y):
    """Local v of a point of the shoulder plane at a given y."""
    return (y - SH_IN[0]) * SH_LEN / (SH_OUT[0] - SH_IN[0])


def spine_frame():
    """Plane of the left spine's outer face: origin at (0, SPINE_Y0, SPINE_Z0), xDir = +x, normal out."""
    n = unit((0.0, SPINE_ZT - SPINE_Z0, SPINE_Y0 - SPINE_Y1))
    return cq.Plane(origin=(0, SPINE_Y0, SPINE_Z0), xDir=(1, 0, 0), normal=n)


SPINE = spine_frame()
SPINE_COS = (SPINE_ZT - SPINE_Z0) / math.hypot(SPINE_ZT - SPINE_Z0, SPINE_Y0 - SPINE_Y1)


def spine_y(z):
    """y of the left spine's outer face at height z."""
    return SPINE_Y0 - (SPINE_Y0 - SPINE_Y1) * (z - SPINE_Z0) / (SPINE_ZT - SPINE_Z0)


def spine_v(z):
    """Local v of height z in the spine plane (the plane's v runs downwards: normal x xDir)."""
    return -(z - SPINE_Z0) / SPINE_COS


def shifted(plane, d):
    """The same plane moved d along its normal."""
    return cq.Plane(origin=plane.origin + plane.zDir * d, xDir=plane.xDir, normal=plane.zDir)


def poly(plane, pts, depth, offset=0.0):
    """A plate: the polygon `pts` (local u, v) in `plane`, `offset` along the normal, grown `depth`
    against the normal (into the robot)."""
    wp = cq.Workplane(shifted(plane, offset) if offset else plane)
    return wp.polyline(pts).close().extrude(-depth).val()


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl(d, p0, axis, length):
    """A cylinder of diameter d from point p0 along unit vector `axis` for `length`."""
    return cq.Solid.makeCylinder(d / 2, length, cq.Vector(*p0), cq.Vector(*axis))


def prism_yz(pts, x0, x1):
    """A front profile (y, z) extruded along x."""
    w = cq.Wire.makePolygon([cq.Vector(x0, y, z) for y, z in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(x1 - x0, 0, 0))


def prism_xz(pts, y0, y1):
    """A side profile (x, z) extruded along y."""
    w = cq.Wire.makePolygon([cq.Vector(x, y0, z) for x, z in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, y1 - y0, 0))


def prism_xy(pts, z0, z1):
    """A plan (x, y) extruded up."""
    w = cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, z1 - z0))


def fuse(shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def cut(shape, cutters):
    for c in cutters:
        shape = shape.cut(c)
    return shape.clean()


def mirror(shape):
    """The right-hand twin of a left-hand part (mirrored across the x-z plane)."""
    return shape.mirror("XZ")


def vgroove(p0, p1, out, width=1.2):
    """A panel line: a 90 degree V groove `width` wide on a face, from p0 to p1; `out` is the face's
    outward normal. Its flanks are at 45 degrees, so it prints face down without support."""
    a, b, n = cq.Vector(*p0), cq.Vector(*p1), cq.Vector(*out).normalized()
    d = (b - a).normalized()
    s = d.cross(n)
    h = width / 2 + 0.5
    tri = [a + n * 0.5 + s * h, a + n * 0.5 - s * h, a - n * (width / 2)]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(tri, close=True)), b - a)


def insert_hole(p, axis):
    """An M3 heat-set insert's hole from the face point p, going `axis` (unit) into the part."""
    return cyl(INSERT_D, p, axis, INSERT_L)


def m3_through(p, axis, length):
    return cyl(M3_HOLE, p, axis, length)


def countersink_m2(p, axis, plate):
    """Through hole and 90 degree countersink for an M2 flat head; p on the outer face, axis inwards."""
    a = cq.Vector(*axis)
    hole = cyl(M2_HOLE, (cq.Vector(*p) - a * 0.5).toTuple(), axis, plate + 1.0)
    cone = cq.Solid.makeCone(M2_HEAD / 2 + 0.5, M2_HOLE / 2, (M2_HEAD - M2_HOLE) / 2 + 0.5,
                             cq.Vector(*p) - a * 0.5, a)
    return hole.fuse(cone)
