"""Writes the shell: one STEP per part (in its own frame), one STL per part lying as it prints, the
shell's assembly STEP (every copy placed on the robot, the raised letters as their own bodies so
the manual can draw them orange) and shell-fasteners.json for the manual."""
import json

import cadquery as cq

from shell import fasteners as fa
from shell import voice
from shell.parts import parts, placed, print_shape


def export_parts(here):
    (here / "step" / "shell").mkdir(parents=True, exist_ok=True)
    (here / "stl" / "shell").mkdir(parents=True, exist_ok=True)
    for name, p in parts().items():
        cq.exporters.export(cq.Workplane().add(p.shape), str(here / "step" / "shell" / f"{name}.step"))
        cq.exporters.export(cq.Workplane().add(print_shape(p)), str(here / "stl" / "shell" / f"{name}.stl"),
                            tolerance=0.03, angularTolerance=0.15)


def add_to(asm):
    """Every placed copy into an assembly, named shell_* and shell_letters_*."""
    for inst, _, s in placed():
        asm.add(cq.Workplane().add(s), name=inst)
    return asm


def write(here, slug):
    export_parts(here)
    asm = add_to(cq.Assembly(name=f"{slug}-shell"))
    for name, s in voice.references().items():
        asm.add(cq.Workplane().add(s), name=name)
    asm.export(str(here / f"{slug}-shell.step"))
    F = fa.fasteners(light_bar=True)
    (here / "shell-fasteners.json").write_text(json.dumps(F, indent=1) + "\n")
