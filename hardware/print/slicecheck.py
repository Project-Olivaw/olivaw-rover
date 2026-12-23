"""Slices every plate, and every shell part alone, with OrcaSlicer's command line, supports off, and collects what the
slicer warns about: floating regions or cantilevers (a part that needs supports), empty layers. Run after make.py:

    python3 hardware/print/slicecheck.py

The printer is described by plain settings written here (the Ender-3 V3 KE's 220 x 220 x 240 and 0.4 mm nozzle, the
walls and infill of PLATES.md), not by the owner's presets, so the result does not depend on a local setup. Writes
slicecheck.json; run make.py again to copy the grams and times into PLATES.md."""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
STL = HERE.parent / "cad" / "stl" / "shell"
ORCA = "/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer"
VER = "2.5.4.0"
MACHINE = {"type": "machine", "name": "plain KE", "from": "user", "printer_technology": "FFF", "gcode_flavor": "klipper",
           "printable_area": ["0x0", "220x0", "220x220", "0x220"], "printable_height": "240", "nozzle_diameter": ["0.4"],
           "printer_settings_id": "plain KE", "version": VER}
PROCESS = {"type": "process", "from": "user", "layer_height": "0.2", "initial_layer_print_height": "0.2", "enable_support": "0", "skirt_loops": "0", "brim_type": "outer_only", "brim_width": "3",
           "top_shell_layers": "4", "bottom_shell_layers": "4", "version": VER}
PROCESSES = {"solid": dict(PROCESS, wall_loops="4", sparse_infill_density="15%"),
             "tpu": dict(PROCESS, wall_loops="3", sparse_infill_density="10%", sparse_infill_pattern="gyroid"),
             "tyre": dict(PROCESS, wall_loops="3", sparse_infill_density="100%")}
DENSITY = {"petg": "1.27", "pla": "1.24", "tpu": "1.21"}
WATCH = ("floating regions", "floating cantilever", "empty layers", "needs support", "be printed", "outside")


# Warnings with a reason. astra_cradle (bare frame) needs supports under its two ledges. The left wing is flagged or not
# depending on where it stands on the bed; layercheck.py finds nothing in the air in it.
KNOWN = ("frame/black-petg/plate-1", "shell/white-petg/plate-1", "wing_l")


def material(key):
    return "tpu" if "tpu" in key else "petg" if "petg" in key else "pla"


def process(key):
    return "tyre" if key.startswith("frame/black-tpu") else "tpu" if material(key) == "tpu" else "solid"


def setup(work):
    os.makedirs(work / "data" / "system")
    (work / "machine.json").write_text(json.dumps(MACHINE))
    for n, p in PROCESSES.items():
        (work / f"p-{n}.json").write_text(json.dumps(dict(p, name=f"plain {n}", print_settings_id=f"plain {n}")))
    for n, d in DENSITY.items():
        (work / f"f-{n}.json").write_text(json.dumps({"type": "filament", "name": f"plain {n}", "from": "user", "filament_type": [n.upper()],
                                                      "filament_settings_id": [f"plain {n}"], "filament_diameter": ["1.75"],
                                                      "filament_density": [d], "version": VER}))


def slice_one(stl, key, work):
    out = work / "out" / key.replace("/", "_")
    out.mkdir(parents=True, exist_ok=True)
    log = out / "orca.log"
    cmd = [ORCA, "--debug", "3", "--logfile", str(log), "--datadir", str(work / "data"), "--load-settings",
           f"machine.json;p-{process(key)}.json", "--load-filaments", f"f-{material(key)}.json", "--slice", "0", "--outputdir", str(out), str(stl)]
    r = None
    for _ in range(2):                          # the command line hangs now and then under load: one retry
        try:
            r = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=400)
            break
        except subprocess.TimeoutExpired:
            continue
    if r is None:
        return dict(sliced=False, warnings=["the slicer timed out twice"])
    text = (log.read_text(errors="ignore") if log.exists() else "") + r.stdout + r.stderr
    warn = sorted({(line.split("warnings:")[-1] if "warnings:" in line else line.split("]")[-1]).strip()
                   for line in text.splitlines() if any(w in line for w in WATCH)})
    g = next(iter(out.glob("*.gcode")), None)
    res = dict(sliced=r.returncode == 0 and g is not None, warnings=warn)
    if g:
        code = g.read_text(errors="ignore")
        m = re.search(r"filament used \[g\] *= *([\d.]+)", code)
        t = re.search(r"total estimated time: *([^\n;]+)", code) or re.search(r"estimated printing time \(normal mode\) *= *([^\n]+)", code)
        res.update(grams=round(float(m.group(1)), 1) if m else None, time=re.sub(r" ?\d+s$", "", t.group(1).strip()) if t else "")
    return res


def main():
    if not os.path.exists(ORCA):
        print("not sliced: OrcaSlicer is not installed")
        return 0
    work = pathlib.Path(tempfile.mkdtemp(prefix="rover-slice-"))
    setup(work)
    res = dict(slicer="OrcaSlicer " + VER, settings="PLATES.md, supports off", plates={}, shell_parts={})
    for stl in sorted(HERE.glob("*/*/plate-*.stl")):
        key = str(stl.relative_to(HERE))[:-4]
        res["plates"][key] = slice_one(stl, key, work)
    for r in json.loads((STL / "print.json").read_text()):
        res["shell_parts"][r["part"]] = slice_one(STL / f"{r['part']}.stl", f"part/{r['material'].lower()}/{r['part']}", work)
    bad, known = [], []
    for group in ("plates", "shell_parts"):
        for k, r in res[group].items():
            if not r["sliced"] or r["warnings"]:
                (known if r["sliced"] and k in KNOWN else bad).append(k)
                print(k, "sliced" if r["sliced"] else "FAILED", r["warnings"])
    (HERE / "slicecheck.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"slicer: {len(res['plates'])} plates and {len(res['shell_parts'])} shell parts, "
          + ("no new warnings" if not bad else "warnings on " + ", ".join(bad))
          + (f"; {len(known)} known: " + ", ".join(known) if known else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
