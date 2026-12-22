"""The robot's CAD, in code. Reads ../params.toml and writes the assembly STEP, one STEP and one
STL per printed part, the Pathfinder shell (shell/, its own STEP and STL folders and assembly) and
CAD_REPORT.md. Run ./cad.sh.

Every component gets a name the manual can select: chassis_1, wheel_fl ... Bought parts are the
makerkit library's detailed models (refs.py), named with a prefix (ref_, pcb_, bat_); each reaches the
manual as `<name>/<finish>`. Screws and inserts are not modelled: the manual draws them.
"""
import sys

import cadquery as cq
import checks
import printed as pr
import printed_small as ps
import refs
from layout import AXLE_X, HERE, POSTS, P

# name -> (solid in the robot frame, material, rotation to print orientation as (axis, degrees) or None)
PRINTED = {
    "chassis": (pr.chassis(), "PETG", None),
    "motor_mount": (pr.motor_mount(), "PETG", ((1, 0, 0), 180)),
    "deck_post": (pr.deck_post(), "PETG", None),
    "deck_upper": (pr.deck_upper(), "PETG", None),
    "lidar_tower": (pr.lidar_tower(), "PETG", ((1, 0, 0), 180)),
    "astra_base": (ps.astra_base(), "PETG", None),
    "astra_cradle": (ps.astra_cradle(), "PETG", ((0, 1, 0), 90)),
    "wheel": (ps.wheel(), "PLA", ((1, 0, 0), 90)),
    "tyre": (ps.tyre(), "TPU", ((1, 0, 0), 90)),
    "fit_shaft": (ps.fit_shaft(), "PLA", ((1, 0, 0), 90)),
    "fit_face": (ps.fit_face(), "PETG", ((1, 0, 0), 90)),
}
COUNT = {"motor_mount": 4, "deck_post": 4, "wheel": 4, "tyre": 4}
HALF_TURN = cq.Location((0, 0, 0), (0, 0, 1), 180)


def corners(part):
    """The part drawn at front left, copied to the other three corners without mirroring."""
    back = cq.Location((-2 * AXLE_X, 0, 0))
    front = cq.Location((2 * AXLE_X, 0, 0))
    return [(part, f"{part}_fl", cq.Location()), (part, f"{part}_rl", back),
            (part, f"{part}_rr", HALF_TURN), (part, f"{part}_fr", front * HALF_TURN)]


def placed():
    out = [(n, f"{n}_1", cq.Location()) for n in ("chassis", "deck_upper", "lidar_tower", "astra_base", "astra_cradle")]
    for part in ("motor_mount", "wheel", "tyre"):
        out += corners(part)
    x0, y0 = POSTS[0]
    out += [("deck_post", f"deck_post_{i}", cq.Location((x - x0, y - y0, 0))) for i, (x, y) in enumerate(POSTS, 1)]
    return out


def export_parts():
    (HERE / "step").mkdir(exist_ok=True)
    (HERE / "stl").mkdir(exist_ok=True)
    for name, (solid, _, turn) in PRINTED.items():
        cq.exporters.export(solid, str(HERE / "step" / f"{name}.step"))
        flat = solid.rotate((0, 0, 0), turn[0], turn[1]) if turn else solid
        cq.exporters.export(flat, str(HERE / "stl" / f"{name}.stl"), tolerance=0.05, angularTolerance=0.2)


def main():
    from shell import checks as shell_checks     # here, so tools that only need PRINTED skip fonttools
    from shell import export as shell_export
    from shell import report as shell_report
    check_only = "--check" in sys.argv        # run the checks, write nothing (scripts/verify.sh)
    if not check_only:
        export_parts()
    asm = cq.Assembly(name=P["robot"]["slug"])
    solids = []
    for part, inst, loc in placed():
        asm.add(PRINTED[part][0], name=inst, loc=loc)
        solids.append((inst, PRINTED[part][0].val().located(loc), part))
    bought = refs.bought()
    for inst, b in bought.items():
        b.add_to(asm, inst)
    report, problems, balance = checks.run(PRINTED, COUNT, solids, bought)
    res, shell_problems = shell_checks.run(solids, bought, balance, PRINTED["astra_cradle"][0].val())
    report += shell_report.lines(res, shell_report.with_shell(balance, res), shell_problems)
    problems += shell_problems
    if P["shell"]["fitted"]:                   # the variant switch: the assembly carries the shell
        shell_export.add_to(asm)
    text = "\n".join(report) + "\n"
    if check_only:
        if (HERE / "CAD_REPORT.md").read_text() != text:
            problems.append("CAD_REPORT.md is stale: run hardware/cad/cad.sh")
    else:
        asm.export(str(HERE / f"{P['robot']['slug']}-assembly.step"))
        shell_export.write(HERE, P["robot"]["slug"])
        (HERE / "CAD_REPORT.md").write_text(text)
    print("\n".join(report[-14:]))
    if problems:
        sys.exit("CAD checks failed:\n" + "\n".join(problems))


if __name__ == "__main__":
    main()
