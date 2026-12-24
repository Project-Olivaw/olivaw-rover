"""A second opinion on "no supports", independent of the slicer: cuts every shell part into layers, as thick as print.toml's preset
prints them, and looks for material that starts in the air. OrcaSlicer's own warning depends on where a part stands on the bed (the same wing is
clean at one x and flagged at another), so it cannot settle the question alone.

    uv run --python 3.12 --with trimesh --with shapely --with scipy --with networkx --with rtree python hardware/print/layercheck.py

An island is a piece of a layer that touches nothing below it. A ledge is a piece that reaches more than REACH past the
layer below and is wider than a bridge; the roof of a screw head's pocket, held all round, may be wider (POCKET).
astra_cradle, a part of the bare frame that does need supports, is the control: it must be caught. Writes layercheck.json."""
import json
import pathlib
import sys
import tomllib

import trimesh
from shapely.affinity import affine_transform
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = pathlib.Path(__file__).resolve().parent
STL = HERE.parent / "cad" / "stl"
REACH, BRIDGE, POCKET = 0.42, 5.0, 7.0      # mm: one line's width, widest bridge, widest pocket roof
PRESET = tomllib.loads((HERE / "olivaw_print" / "presets.toml").read_text())["process"]
LAYER = {pathlib.Path(p["stl"]).stem: float(PRESET[p["use"]]["layer_height"]) for p in tomllib.loads((HERE / "print.toml").read_text())["part"]}


def section(mesh, z):
    s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None:
        return Polygon()
    p, t = s.to_2D()
    return affine_transform(unary_union(p.polygons_full), [t[0, 0], t[0, 1], t[1, 0], t[1, 1], t[0, 3], t[1, 3]])


def pieces(g):
    return [p for p in getattr(g, "geoms", [g]) if not p.is_empty]


def check(path):
    """(islands, ledges wider than a bridge, the widest bridge), each as [z, area or width]."""
    m = trimesh.load(path)
    m.apply_translation([0, 0, -m.bounds[0][2]])
    islands, ledges, widest, layer = [], [], 0.0, LAYER[path.stem]
    prev = section(m, 0.1)                                  # every preset starts with a 0.2 mm layer
    for k in range(int((m.bounds[1][2] - 0.2) / layer)):
        z = 0.2 + layer / 2 + k * layer
        g = section(m, z)
        islands += [[round(z, 1), round(p.area, 3)] for p in pieces(g) if p.area > 0.02 and p.intersection(prev).area < 0.01 * p.area]
        for p in pieces(g.difference(prev.buffer(REACH)).buffer(-0.02)):
            width = _width(p)
            held = p.exterior.intersection(prev.buffer(REACH + 0.1)).length > 0.95 * p.exterior.length
            widest = max(widest, width)
            if width > (POCKET if held else BRIDGE):
                ledges.append([round(z, 1), round(p.area, 1)])
        prev = g
    return islands, ledges, round(widest, 1)


def _width(p):
    """Short side of the smallest box round p."""
    c = list(p.minimum_rotated_rectangle.exterior.coords)
    a, b = (((c[i][0] - c[i + 1][0]) ** 2 + (c[i][1] - c[i + 1][1]) ** 2) ** 0.5 for i in (0, 1))
    return min(a, b)


def main():
    res, bad = {}, []
    for path in [STL / "astra_cradle.stl", *sorted((STL / "shell").glob("*.stl"))]:
        islands, ledges, widest = check(path)
        res[path.stem] = dict(islands=islands, ledges=ledges, widest_bridge_mm=widest)
        if islands or ledges:
            print(path.stem, "islands", islands, "ledges", ledges)
            if path.parent.name == "shell":
                bad.append(path.stem)
    (HERE / "layercheck.json").write_text(json.dumps(res, indent=1) + "\n")
    if not res["astra_cradle"]["ledges"]:
        bad.append("the control was not caught")
    w = max((r["widest_bridge_mm"], n) for n, r in res.items() if n != "astra_cradle")
    print(f"layers: {len(res) - 1} shell parts, " + (f"nothing starts in the air, widest bridge {w[0]} mm ({w[1]})" if not bad else "supports needed on " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
