"""The real mechanism, imported from hardware/cad (never copied): the printed parts and the
library's bought parts, placed exactly as the CAD places them. A concept adds its shell around it.

`mechanism(lift_mm, keep_lidar)` returns the placed parts (Item) in the robot frame.
With a lift (bigger wheels), everything the wheels carry rises by the lift, except the lidar when
`keep_lidar`: its tower is redrawn shorter so the scan plane stays where params.toml puts it."""
import pathlib
import sys
from dataclasses import dataclass

CAD = pathlib.Path(__file__).resolve().parents[3] / "hardware" / "cad"
sys.path.insert(0, str(CAD))

import cadquery as cq  # noqa: E402
import build  # noqa: E402  (builds the printed parts from params.toml)
import refs  # noqa: E402
from layout import (C, DENSITY_G_CM3, LIDAR_X, LIDAR_Z, P, PLATFORM_T, PLATFORM_Z0, SCAN_Z,  # noqa: E402,F401
                    TOWER_HALF, TOWER_LEG, TOWER_LEGS, UP_Z1, AXLE_X, WHEEL_Y, WHEEL_W, WHEEL_R, ASTRA_X, ASTRA_PIVOT_Z)
from shapes import box, cut, cyl, union  # noqa: E402

FONT_DIR = pathlib.Path(__file__).resolve().parents[2] / "manual" / "latex" / "fonts"
SAIRA = str(FONT_DIR / "SairaExpanded-ExtraBold.ttf")
SANS = str(FONT_DIR / "SourceSansPro-Bold.otf")


def printed_mass(shape, material):
    fill = 1.0 if material == "TPU" else C["infill"]
    return shape.Volume() / 1000 * DENSITY_G_CM3[material] * fill


def short_tower(drop_mm):
    """The lidar tower with legs shorter by drop_mm, standing on a deck raised by drop_mm: the
    platform stays at PLATFORM_Z0, so the lidar and its scan plane do not move."""
    z0 = UP_Z1 + drop_mm
    top = box(LIDAR_X - TOWER_HALF, LIDAR_X + TOWER_HALF, -TOWER_HALF, TOWER_HALF, PLATFORM_Z0, LIDAR_Z)
    top = top.edges("|Z").fillet(4)
    legs = [box(x - TOWER_LEG / 2, x + TOWER_LEG / 2, y - TOWER_LEG / 2, y + TOWER_LEG / 2, z0, PLATFORM_Z0)
            for x, y in TOWER_LEGS]
    hole = cyl(30.0, PLATFORM_T + 2, (LIDAR_X, 0, PLATFORM_Z0 - 1))
    return cut(union([top, *legs]), [hole])


@dataclass
class Item:
    """One placed part of the mechanism. `part`/`at` are set for library parts (their colours)."""
    name: str
    shape: cq.Shape
    mass: float
    part: object = None
    at: cq.Location = None

    def add_to(self, asm):
        if self.part is None:
            asm.add(cq.Workplane().add(self.shape), name=self.name)
        else:
            asm.add(self.part.assembly(self.name, self.at))


WIRING_G = P["cad"]["size"]["wiring_mass_g"]


def _up(lift_mm):
    return cq.Location(cq.Vector(0, 0, lift_mm))


def mechanism(lift_mm=0.0, keep_lidar=True, wheels=True, tilt_deg=0.0):
    """Every placed part of the current robot. wheels=False leaves the wheels and tyres out (a
    concept with other wheels draws its own). tilt_deg swings the camera and its cradle."""
    up = _up(lift_mm)
    out = []
    for part, inst, loc in build.placed():
        if not wheels and part in ("wheel", "tyre"):
            continue
        solid, material, _ = build.PRINTED[part]
        shape = solid.val().located(loc)
        if part == "lidar_tower" and lift_mm and keep_lidar:
            shape = short_tower(lift_mm).val()
        elif part == "astra_cradle":
            shape = shape.moved(up * _turn(tilt_deg))
        elif part not in ("wheel", "tyre"):
            shape = shape.moved(up)
        out.append(Item(inst, shape, printed_mass(solid.val(), material)))
    for inst, b in refs.bought().items():
        if inst == "ref_astra_1":
            b = refs.astra(tilt_deg)
        loc = cq.Location() if (inst == "ref_lidar_1" and keep_lidar) else up
        if b.part is None:
            out.append(Item(inst, b.shape.moved(loc), b.mass_g))
        else:
            at = loc * b.at
            out.append(Item(inst, b.part.compound(at), b.mass_g, b.part, at))
    return out


def _turn(tilt_deg):
    pivot = cq.Location(cq.Vector(ASTRA_X, 0, ASTRA_PIVOT_Z))
    return pivot * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), tilt_deg) * pivot.inverse


def camera_pose(tilt_deg, lift_mm=0.0):
    """The camera and its cradle at a tilt: [(name, shape)]."""
    up = _up(lift_mm)
    cradle = build.PRINTED["astra_cradle"][0].val().moved(up * _turn(tilt_deg))
    return [("ref_astra_1", refs.astra(tilt_deg).shape.moved(up)), ("astra_cradle_1", cradle)]


def astra_optics(tilt_deg, lift_mm=0.0):
    """Optical origin and the camera's forward, left and up unit vectors at a tilt (nose down)."""
    b = refs.astra(tilt_deg)
    at = _up(lift_mm) * b.at
    o = b.part.point("optical", at)
    t = at.wrapped.Transformation()

    def axis(x, y, z):
        v = cq.Vector(x, y, z).wrapped.Transformed(t)       # rotation only for a direction (gp_Vec)
        return cq.Vector(v.X(), v.Y(), v.Z())
    return o, axis(1, 0, 0), axis(0, 1, 0), axis(0, 0, 1)


def corners():
    """(name, axle x, side) of the four wheels."""
    return [("fl", AXLE_X, 1), ("rl", -AXLE_X, 1), ("fr", AXLE_X, -1), ("rr", -AXLE_X, -1)]


def tyre_envelope(x, side, wheel_d, lift_mm=0.0):
    """What a spinning wheel sweeps: a cylinder of the tyre's diameter across the full wheel width."""
    y0 = side * WHEEL_Y - WHEEL_W / 2
    return cq.Solid.makeCylinder(wheel_d / 2, WHEEL_W, cq.Vector(x, y0, wheel_d / 2), cq.Vector(0, 1, 0))


if __name__ == "__main__":
    for it in mechanism():
        bb = it.shape.BoundingBox()
        print(f"{it.name:22s} x {bb.xmin:7.1f} {bb.xmax:7.1f}  y {bb.ymin:7.1f} {bb.ymax:7.1f}  z {bb.zmin:6.1f} {bb.zmax:6.1f}  {it.mass:6.0f} g")
    for t in (0, 10, 20):
        print("astra", t, *astra_optics(t))
