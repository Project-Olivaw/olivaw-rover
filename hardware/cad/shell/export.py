"""Writes the shell: one STEP per part (in place on the robot), one STL per part lying as it prints, print.json for
the print files' check (../../print/check.py), the shell's assembly STEP (two-colour prints split, so the manual can draw them)
and shell-fasteners.json for the manual."""
import json
import shutil

import cadquery as cq

from shell import fasteners as fa
from shell import voice
from shell.dims import SWAP
from shell.hull import TAIL_X1
from shell.parts import drawn, extras, parts


def export_parts(here):
    for kind in ("step", "stl"):
        shutil.rmtree(here / kind / "shell", ignore_errors=True)
        (here / kind / "shell").mkdir(parents=True)
    rows = []
    for name, p in parts().items():
        cq.exporters.export(cq.Workplane().add(p.solid), str(here / "step" / "shell" / f"{name}.step"))
        cq.exporters.export(cq.Workplane().add(p.flat), str(here / "stl" / "shell" / f"{name}.stl"), tolerance=0.03, angularTolerance=0.15)
        rows.append(dict(part=name, qty=len(p.copies), spool=p.spool, material=p.material, grams=round(p.grams, 2), how=p.how,
                         swap_mm=SWAP if p.colour == "swap" else None, option=p.option, counted=p.counted))
    (here / "stl" / "shell" / "print.json").write_text(json.dumps(rows, indent=1) + "\n")


def add_to(asm):
    """Every placed piece into an assembly, named shell_*; the second colour of a print ends in _letters or _top."""
    for inst, s, _ in drawn():
        asm.add(cq.Workplane().add(s), name=inst)
    return asm


def write(here, slug):
    export_parts(here)
    asm = add_to(cq.Assembly(name=f"{slug}-shell"))
    e = extras()["eye"]
    for name, s in {**voice.references(TAIL_X1), "ref_eye_oled": e["module"], "ref_eye_screen": e["screen"]}.items():
        asm.add(cq.Workplane().add(s), name=name)
    asm.export(str(here / f"{slug}-shell.step"))
    (here / "shell-fasteners.json").write_text(json.dumps(fa.fasteners(), indent=1) + "\n")
