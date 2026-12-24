"""Are the beds still the CAD's? Reads files only, no slicer: run it after the CAD (cad.sh does) or after a change to print.toml.

    python3 hardware/print/check.py

- print.toml has every printed part, with the quantity, plastic, colour and swap height of CAD_REPORT.md and stl/shell/print.json.
- The .3mf files hold exactly those parts, and each one is today's STL (same triangles, same size).
- Every bed sliced without a warning, within max_hours.
- Each pause comes between the last layer of the base and the first layer of the second colour.
"""
import json
import pathlib
import re
import struct
import sys
import tomllib
import zipfile
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent / "cad"
# The CAD's names for spools, where print.toml is more exact (bom.md: the white PETG is Rapid PETG, the ice blue PLA is matte).
SPOOL = {"white PETG": "white Rapid PETG", "ice blue PLA": "ice blue Matte PLA", "yellow": "yellow Matte PLA"}


def cad_parts():
    """{part: (quantity, spool or plastic, swap height, second colour)}."""
    out = {}
    for line in (CAD / "CAD_REPORT.md").read_text().split("## Printed parts")[1].split("\n## ")[0].splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if len(c) >= 6 and (CAD / "stl" / (c[0] + ".stl")).exists():
            out[c[0]] = (int(c[1]) if c[1].isdigit() else 1, c[5], 0, "")
    for r in json.loads((CAD / "stl" / "shell" / "print.json").read_text()):
        first, second = (re.split(r", (?:then )?| from ", r["spool"]) + [""])[:2]
        out[r["part"]] = (r["qty"], SPOOL.get(first, first), r["swap_mm"] or 0, SPOOL.get(second, second))
    return out


def stl_shape(path):
    d = path.read_bytes()
    n = struct.unpack_from("<I", d, 80)[0]
    v = [struct.unpack_from("<9f", d, 96 + 50 * i) for i in range(n)]
    return n, [max(q[k + a] for q in v for k in (0, 3, 6)) - min(q[k + a] for q in v for k in (0, 3, 6)) for a in range(3)]


def bed(path):
    """[(part, triangles, size)], the height of the pause or None, the first layer, the other layers."""
    with zipfile.ZipFile(path) as z:
        model, conf = z.read("3D/3dmodel.model").decode(), json.loads(z.read("Metadata/project_settings.config"))
        names = re.findall(r'<object id="\d+"><metadata key="name" value="([^"]*)"', z.read("Metadata/model_settings.config").decode())
        pause = z.read("Metadata/custom_gcode_per_layer.xml").decode() if "Metadata/custom_gcode_per_layer.xml" in z.namelist() else ""
    parts = []
    for name, mesh in zip(names, re.findall(r"<mesh>(.*?)</mesh>", model, re.S), strict=True):
        v = [tuple(map(float, q)) for q in re.findall(r'<vertex x="([^"]*)" y="([^"]*)" z="([^"]*)"', mesh)]
        parts.append((re.sub(r"( \(optional\))?( \d+)?$", "", name), mesh.count("<triangle "), [max(a) - min(a) for a in zip(*v)]))
    top = re.search(r'top_z="([\d.]+)"', pause)
    return parts, float(top.group(1)) if top else None, float(conf["initial_layer_print_height"]), float(conf["layer_height"])


def main():
    bad, cad, conf = [], cad_parts(), tomllib.loads((HERE / "print.toml").read_text())
    listed = {pathlib.Path(p["stl"]).stem: p for p in conf["part"]}
    bad += ["%s: only in %s" % (n, "the CAD" if n in cad else "print.toml") for n in sorted(set(cad) ^ set(listed))]
    for n in sorted(set(cad) & set(listed)):
        p, (qty, spool, swap, second) = listed[n], cad[n]
        same = p["spool"] == spool if " " in spool else spool in p["spool"]
        if p.get("qty", 1) != qty or not same or p.get("swap_mm", 0) != swap or not p.get("swap_to", "").startswith(second):
            bad.append("%s: print.toml differs from the CAD's %s" % (n, cad[n]))
    beds, made, shape = json.loads((HERE / "beds.json").read_text()), Counter(), {}
    for b in beds:
        parts, pause, first, layer = bed(HERE / b["file"])
        if not b["ok"] or b["warnings"] or b["hours"] > conf["max_hours"]:
            bad.append("%s: %s" % (b["file"], b.get("problem") or b["warnings"] or "%.1f h" % b["hours"]))
        for n, tris, size in parts:
            made[n] += 1
            if n not in listed:
                continue
            n0, size0 = shape.setdefault(n, stl_shape(HERE.parent / listed[n]["stl"]))
            near = all(abs(x - y) < 0.02 for x, y in zip(sorted(size[:2]) + size[2:], sorted(size0[:2]) + size0[2:]))
            if tris != n0 or (not near and not listed[n].get("turn")):
                bad.append("%s: %s is not today's STL" % (b["file"], n))
            want = listed[n].get("swap_mm", 0)                  # a layer is cut at its middle: that decides its colour
            if bool(want) != (pause is not None) or (want and not pause - 1.5 * layer < want + 1e-6 < pause - 0.5 * layer):
                bad.append("%s: pause at %s, %s changes colour at %s mm (first layer %s, then %s)" % (b["file"], pause, n, want, first, layer))
    bad += ["%s: %d on the beds, %d in the CAD" % (n, made[n], q[0]) for n, q in sorted(cad.items()) if made[n] != q[0]]
    print("\n".join(dict.fromkeys(bad)) or "beds: %d, with all %d pieces of the CAD" % (len(beds), sum(made.values())))
    if bad:
        print("print.toml or the beds are out of date: correct print.toml, then run hardware/print/print.sh")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
