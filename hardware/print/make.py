"""Lays every printed part of the rover on build plates, one folder per spool, from the STLs the CAD writes
(../cad/stl/*.stl for the frame, ../cad/stl/shell/*.stl for the Vector shell, already in print orientation).

    python3 hardware/print/make.py             # run by hardware/cad/cad.sh after the CAD
    python3 hardware/print/slicecheck.py       # then slice them (OrcaSlicer's command line)

Writes frame/<spool>/plate-<n>.stl and shell/<spool>/plate-<n>.stl, and PLATES.md (what is on each plate, the
settings, the grams, the colour swap). Plain Python: no CadQuery. The two-colour prints get plates of their own,
because the pause stops the whole plate."""
import json
import pathlib
import shutil
import struct
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent / "cad"
PARAMS = tomllib.loads((HERE.parent / "params.toml").read_text())
BED = 200.0                                 # layout.py BED_MM: inside the Ender-3 V3 KE's 220 x 220
MARGIN, GAP = 2.5, 5.0

# The bare frame's spools (bom.md, "To print"); the shell's come from stl/shell/print.json.
FRAME = {"fit_shaft": ("orange PLA+", 1), "fit_face": ("black PETG", 1), "chassis": ("white PETG", 1), "deck_upper": ("white PETG", 1),
         "lidar_tower": ("white PETG", 1), "motor_mount": ("black PETG", 4), "deck_post": ("black PETG", 4), "astra_base": ("black PETG", 1),
         "astra_cradle": ("black PETG", 1), "wheel": ("orange PLA+", 4), "tyre": ("black TPU 95A", 4)}
FOLDER = {"white PETG": "white-petg", "black PETG": "black-petg", "orange PLA+": "orange-pla", "red PETG": "red-petg",
          "black TPU 95A": "black-tpu", "black PLA+, then orange PLA+": "swap-black-orange"}


def read_stl(path):
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    return [struct.unpack_from("<12f", data, 84 + 50 * i) for i in range(n)]


def write_stl(path, tris, name):
    with open(path, "wb") as f:
        f.write(name.encode()[:80].ljust(80, b" ") + struct.pack("<I", len(tris)))
        for t in tris:
            f.write(struct.pack("<12fH", *t, 0))


def bounds(tris):
    return [f(t[k + a] for t in tris for k in (3, 6, 9)) for a in range(3) for f in (min, max)]


def moved(tris, dx, dy, dz, turn=False):
    """Shifted, and turned 90 degrees about z first if turn."""
    out = []
    for t in tris:
        p = list(t)
        if turn:
            for k in (0, 3, 6, 9):
                p[k], p[k + 1] = -p[k + 1], p[k]
        for k in (3, 6, 9):
            p[k] += dx
            p[k + 1] += dy
            p[k + 2] += dz
        out.append(tuple(p))
    return out


def frame_grams():
    """Mass each, from CAD_REPORT.md's table of the bare frame."""
    out = {}
    for line in (CAD / "CAD_REPORT.md").read_text().split("## Shell")[0].splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if len(c) == 6 and c[0] in FRAME:
            out[c[0]] = float(c[4])
    return out


def pieces():
    """[(group, spool, label, stl path, grams, how)] for every copy to print."""
    g, out = frame_grams(), []
    for name, (spool, qty) in FRAME.items():
        out += [("frame", spool, name, CAD / "stl" / f"{name}.stl", g[name], "as the STL lies")] * qty
    for r in json.loads((CAD / "stl" / "shell" / "print.json").read_text()):
        tag = f" ({r['option']} option)" if r["option"] else "" if r["counted"] else " (only without the eye)"
        out += [("shell", r["spool"], r["part"] + tag, CAD / "stl" / "shell" / f"{r['part']}.stl", r["grams"], r["how"])] * r["qty"]
    return out


def pack(items):
    """Best-fit on a skyline: [[(key, x, y, turn)]] per plate. items: [(key, w, d)], biggest first."""
    use = BED - 2 * MARGIN + GAP
    plates = []
    for key, w, d in sorted(items, key=lambda i: -max(i[1], i[2]) * 1000 - min(i[1], i[2])):
        placed = False
        for sky, cur in plates:
            best = None
            for turn, (a, b) in ((False, (w + GAP, d + GAP)), (True, (d + GAP, w + GAP))):
                for i, (sx, _) in enumerate(sky):
                    if sx + a > use + 0.01:
                        continue
                    y = max(h for j, (x, h) in enumerate(sky) if x < sx + a - 0.01 and (sky[j + 1][0] if j + 1 < len(sky) else use) > sx + 0.01)
                    if y + b <= use + 0.01 and (best is None or (y + b, sx) < best[0]):
                        best = ((y + b, sx), sx, y, a, b, turn)
            if best:
                _, x, y, a, b, turn = best
                cur.append((key, MARGIN + x, MARGIN + y, turn))
                _raise(sky, x, a, y + b, use)
                placed = True
                break
        if not placed:
            sky, cur = [(0.0, 0.0)], [(key, MARGIN, MARGIN, False)]
            _raise(sky, 0.0, w + GAP, d + GAP, use)
            plates.append((sky, cur))
    return [cur for _, cur in plates]


def _raise(sky, x, w, h, use):
    """The skyline after a part w wide at x reaches height h."""
    end = x + w
    tail = max(((sx, sh) for sx, sh in sky if sx <= end + 0.01), key=lambda s: s[0])[1]
    keep = [(sx, sh) for sx, sh in sky if sx < x - 0.01 or sx > end + 0.01]
    keep.append((x, h))
    if end < use - 0.01 and not any(abs(sx - end) < 0.02 for sx, _ in keep):
        keep.append((end, tail))
    sky[:] = sorted(keep)


def _g(g):
    return f"{g:.1f}" if g < 9.5 else f"{g:.0f}"


def _names(plate):
    count = {}
    for key, *_ in plate:
        count[key[1]] = count.get(key[1], 0) + 1
    return ", ".join(n if c == 1 else f"{c} x {n}" for n, c in count.items())


def _sliced():
    p = HERE / "slicecheck.json"
    return json.loads(p.read_text()) if p.exists() else {"plates": {}}


HEAD = """# Print plates

Generated by `make.py` from the CAD's STLs. Do not edit. Nothing here has been printed.

For an Ender-3 V3 KE (220 x 220 x 240 mm, 0.4 mm nozzle); the plates use {bed:.0f} x {bed:.0f} mm of it. Every part lies as it prints
and **no shell part needs supports**. One frame part does: `astra_cradle` has two ledges, 13 and 9 mm deep, that start in
the air; turn supports on for it alone. A 3 mm brim fits every plate; turn the skirt line off. Print the two test pieces of the frame before anything else.

| Spool | Settings |
| --- | --- |
| PETG, PLA+ | 0.2 mm layers, 4 walls, 4 top and 4 bottom layers, 15 % infill |
| TPU 95A | 0.2 mm layers, 3 walls, 10 % gyroid (the tyres: 100 %), slow |

"CAD" is the CAD's estimate; "slicer" is OrcaSlicer's filament for the plate with those settings on a plain 220 x 220 profile
(`slicecheck.py`), not the printer's tuned one. Weigh the parts.
"""


def main():
    groups = {}
    for p in pieces():
        groups.setdefault((p[0], p[1]), []).append(p)
    for d in ("frame", "shell"):
        shutil.rmtree(HERE / d, ignore_errors=True)
    sliced, lines, count = _sliced()["plates"], [HEAD.format(bed=BED)], 0
    for group, title in (("frame", "The bare frame"), ("shell", "The Vector shell (optional, after bring-up)")):
        lines += [f"## {title}", ""]
        for (g0, spool), rows in groups.items():
            if g0 != group:
                continue
            mesh, items = {}, []
            for i, (_, _, label, path, grams, _) in enumerate(rows):
                x0, x1, y0, y1, _, _ = bounds(mesh.setdefault(path, read_stl(path)))
                items.append(((i, label, path, grams), x1 - x0, y1 - y0))
            folder = HERE / group / FOLDER[spool]
            folder.mkdir(parents=True)
            lines += [f"### {spool}: `{group}/{FOLDER[spool]}/`, {_g(sum(r[4] for r in rows))} g", ""]
            if "then" in spool:
                z = PARAMS["shell"]["swap_z_mm"]
                lines += [f"**Pause at {z} mm** (after layer {round(z / 0.2)} with 0.2 mm layers), change to orange, resume.", ""]
            for n, plate in enumerate(pack(items), 1):
                tris = []
                for (_, _, path, _), x, y, turn in plate:
                    x0, _, y0, _, z0, _ = bounds(moved(mesh[path], 0, 0, 0, turn))
                    tris += moved(mesh[path], x - x0, y - y0, -z0, turn)
                write_stl(folder / f"plate-{n}.stl", tris, f"Olivaw Rover {group} {spool} plate {n}")
                count += 1
                s = sliced.get(f"{group}/{FOLDER[spool]}/plate-{n}", {})
                extra = f"; slicer {_g(s['grams'])} g, {s['time']}" if s.get("grams") else ""
                lines.append(f"- `plate-{n}.stl`: {_names(plate)} (CAD {_g(sum(k[3] for k, *_ in plate))} g{extra})")
            lines.append("")
    (HERE / "PLATES.md").write_text("\n".join(lines).rstrip() + "\n")
    print(f"print plates: {count}")


if __name__ == "__main__":
    main()
