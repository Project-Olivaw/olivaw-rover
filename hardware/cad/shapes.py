"""Small helpers so the part files read like the drawings."""
import cadquery as cq


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(d, length, at, axis="z"):
    """A cylinder of diameter d starting at `at` and running `length` along +axis."""
    c = cq.Workplane("XY").circle(d / 2).extrude(length)
    if axis == "x":
        c = c.rotate((0, 0, 0), (0, 1, 0), 90)
    elif axis == "y":
        c = c.rotate((0, 0, 0), (1, 0, 0), -90)
    return c.translate(at)


def union(parts):
    out = parts[0]
    for p in parts[1:]:
        out = out.union(p)
    return out


def cut(body, cutters):
    for c in cutters:
        body = body.cut(c)
    return body


def mirror_y(solid):
    """The same part on the other side of the robot (rotated half a turn about z, not mirrored:
    every printed part is used unmirrored)."""
    return solid.rotate((0, 0, 0), (0, 0, 1), 180)
