"""The Pathfinder shell for the manual's pictures: its parts from
hardware/cad/olivaw-rover-shell.step and its screws, inserts and nuts from
hardware/cad/shell-fasteners.json. cad.sh writes both from the same code that checks them.
Screws are coloured by length like the frame's; the M2 countersunk ones are black, as bought."""
import json
import os
import tempfile

import pyvista as pv
import step2mesh
from kit_hardware import box, insert, screw


def _shell(root):
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for e in step2mesh.convert(os.path.join(root, "hardware", "cad", "olivaw-rover-shell.step"), tmp):
            m = pv.read(os.path.join(tmp, e["file"]))
            if m.n_cells:
                out[e["name"]] = m
    return out


def all_parts(root, have):
    p = {} if any(n.startswith("shell_") for n in have) else _shell(root)
    for f in json.load(open(os.path.join(root, "hardware", "cad", "shell-fasteners.json"))):
        seat, out, n = f["seat"], f["out"], f["name"]
        if f["kind"] == "m3":
            p[f"scr{f['length']}_{n}"] = screw(seat, out, f["length"], washer=False)["scr"]
        elif f["kind"] == "m2cs":
            p[f"m2cs_{n}"] = screw(seat, out, f["length"], washer=False, dia=2.0, head=3.8)["scr"]
        elif f["kind"] == "insert":
            p[n] = insert(seat, out)
        else:
            x, y, z = seat
            p[n] = box(x - 2.75, x + 2.75, y - 2.75, y + 2.75, z, z + 2.4)
    return p
