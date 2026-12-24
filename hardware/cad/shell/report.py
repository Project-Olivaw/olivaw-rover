"""The shell's part of CAD_REPORT.md: the parts, the balance with the shell on, the drive margins, the checks."""
import math

from layout import AXLE_X, P, SCAN_Z, WHEEL_Y

from shell import fasteners as fa
from shell.dims import SH, VOICE
from shell.parts import parts
from shell.proof import BAT_BACK, BAT_LIFT_Z

G, MU_TURN, V_NOMINAL = 9.81, 0.8, 11.1     # TPU sideways on tiles [measure]; a 3S pack at its nominal voltage


def drive_margins(mass_g):
    """JGA25-370 at 11.1 V (seller table [measure])."""
    m, d = P["motor"], P["drive"]
    r = d["wheel_diameter_mm"] / 2000
    k = V_NOMINAL / m["rated_voltage_v"]
    stall = m["stall_torque_kgf_cm"] * 0.0980665 * k
    w = mass_g / 1000 * G
    a, b = d["wheelbase_mm"] / 1000, d["track_mm"] / 1000
    t_spin = MU_TURN * w * a / (4 * b) * r
    t_ramp = (w * math.sin(math.radians(15)) / 4 + 0.03 * w / 4) * r
    v0 = m["no_load_rpm"] * k / 60 * 2 * math.pi * r * 1000
    cruise = v0 * (1 - 0.03 * w / 4 * r / stall)
    amps = m["no_load_current_a"] + (m["stall_current_a"] - m["no_load_current_a"]) * t_spin / stall
    return dict(spin=t_spin / stall, ramp=t_ramp / stall, cruise=cruise, vmax=d["max_speed_mm_s"], amps=amps)


def with_shell(balance, res):
    """Mass, centre of mass and tip-over with the shell and its options on."""
    items = [(s.Center().toTuple(), m) for _, s, m in balance["items"]]
    items += [(s.Center().toTuple(), parts()[n].grams) for _, n, s in res["shell"]]
    items += [(f["seat"], fa.MASS_G[f["kind"]](f["length"])) for f in res["fast"]]
    total = sum(m for _, m in items) + balance["wiring_g"]
    c = [sum(p[k] * m for p, m in items) / total for k in range(3)]
    c[2] += balance["wiring_g"] * balance["wiring_z"] / total
    tip = (math.degrees(math.atan2(WHEEL_Y - abs(c[1]), c[2])), math.degrees(math.atan2(AXLE_X - abs(c[0]), c[2])))
    return dict(total=total, com=c, tip=tip)


def _parts_table(res):
    out = ["| Part | Count | Spool | Print | On the bed (mm) | Mass each (g) |", "| --- | --- | --- | --- | --- | --- |"]
    for name, p in parts().items():
        bx = res["beds"][name]
        tag = f" (option: {p.option})" if p.option else "" if p.counted else " (instead of the eye)"
        out.append(f"| {name}{tag} | {len(p.copies)} | {p.spool} | {p.how} | {bx[0]:.0f} x {bx[1]:.0f} x {bx[2]:.1f} | {p.grams:.1f} |")
    out += ["", "Fasteners the shell adds (lengths in the owned kits `[measure]`):", ""]
    names = {"m3": "M3 button head x {}", "m2cs": "M2 countersunk x {}", "insert": "M3 heat-set insert", "nut": "M3 nut"}
    return out + [f"- {names[k].format(n)}: {c}" for (k, n), c in fa.counts(res["fast"]).items()]


def _balance(res, ws):
    bare, d0, d1 = res["bare"], drive_margins(res["bare"]), drive_margins(ws["total"])
    printed = sum(res["grams"].values())
    return ["", "### Mass and balance with the shell (estimates)", "",
            "- Printed parts weigh a share of solid that depends on the wall (`shell/spec.py`); the screws are estimated from",
            "  steel and brass. The slicer's own grams are in `../print/PRINT.md`.",
            f"- Shell: {printed:.0f} g printed and {res['fast_g']:.0f} g of screws, inserts and nuts: **{res['full']:.0f} g**, {res['full'] / bare:.1%} of"
            f" the bare robot ({bare:.0f} g; budget {SH['mass_budget_share']:.0%}, {res['budget']:.0f} g).",
            f"  That is with both options; without them {res['plain']:.0f} g (speaker box {res['options']['voice']:.1f} g, eye bezel {res['options']['eye']:.1f} g).",
            f"- With the shell: {ws['total']:.0f} g, centre of mass x = {ws['com'][0]:.1f}, y = {ws['com'][1]:.1f}, z = {ws['com'][2]:.1f} mm;"
            f" tip-over {ws['tip'][0]:.0f} deg sideways, {ws['tip'][1]:.0f} deg forwards.",
            f"- Drive at 11.1 V (seller table `[measure]`), bare / with the shell: turning on the spot {d0['spin']:.0%} / {d1['spin']:.0%} of stall"
            f" ({d1['amps']:.2f} A a motor), a 15 degree ramp {d0['ramp']:.0%} / {d1['ramp']:.0%}.",
            f"- Cruise speed on the flat {d0['cruise']:.0f} / {d1['cruise']:.0f} mm/s against the firmware's {d1['vmax']:.0f} mm/s full scale."]


def lines(res, ws, problems):
    out = ["", "## Shell: Vector", "", f"`[shell] fitted = {'true' if SH['fitted'] else 'false'}` in `params.toml`. "
           + ("The assembly STEP includes the shell." if SH["fitted"] else
              f"The assembly STEP and the balance above are the bare robot (the default); the shell is in `{P['robot']['slug']}-shell.step`."),
           "Its parts: `step/shell/` and `stl/shell/` (the STL lies as it prints). Ready print files: `../print/PRINT.md`.", ""]
    out += _parts_table(res) + _balance(res, ws) + ["", "### Shell checks", ""]
    if problems:
        return out + [f"- PROBLEM: {p}" for p in problems]
    t, v = res["tyre"], res["vents"]
    longest = max((max(b[:2]), n) for n, b in res["beds"].items())
    over = max((h[0], n) for n, h in res["hang"].items())
    return out + [
        "- No shell part intersects the frame, a bought part or another shell part, with the camera at 0, 10 and 20 deg.",
        "- Every M3 screw runs free through its holes, a hex key reaches its head in the order of the manual, and it has at least"
        f" {res['engage'][0]:.1f} mm in its insert ({res['engage'][1]}).",
        f"- Closest part to a spinning tyre: {t[1]}, {t[0]:.1f} mm from the {t[2]} tyre (at least {SH['tyre_gap_min_mm']:.0f}).",
        f"- Highest shell part: {res['highest'][1]} at z = {res['highest'][0]:.1f} mm, {SCAN_Z - res['highest'][0]:.1f} mm under the scan plane"
        f" (at least {SH['scan_margin_mm']:.0f}).",
        "- Nothing of the shell in the camera's view (66.1 x 49.5 deg `[measure]`) at 0, 10 or 20 deg of tilt.",
        f"- The longest part is {longest[1]}, {longest[0]:.1f} mm on the bed (at most {SH['part_length_max_mm']:.0f}).",
        f"- No part needs supports: the biggest face looking down steeper than 44 deg off the bed is {over[0]:.0f} mm2 ({over[1]}).",
        f"- Over today's Jetson model (top z = {res['jet_top']:.1f} mm): {res['above_jet'][0]:.1f} mm to the nearest part ({res['above_jet'][1]});"
        f" at least {SH['jetson_headroom_mm']:.0f} asked. The Orin Nano Super's height and fan are `[measure]`.",
        f"- Jetson air: intake {v['intake']:.0f} mm2 (the roof's lattice), exhaust {v['exhaust']:.0f} mm2 (side lattice, connector notch, tail"
        " slots); a 40 mm fan is 1257 mm2.",
        f"- Each battery comes out with its wing off: lift it {BAT_LIFT_Z - res['bat_z0']:.0f} mm, slide it {BAT_BACK:.0f} mm back, take it out"
        " sideways over the wheels (battery size `[measure]`).",
        f"- Letters: capitals of 6 mm or more, no stroke under {SH['stroke_min_mm']} mm.",
        f"- Voice (optional): the speaker's back cavity is {res['cavity']:.1f} cm3 ({VOICE['cavity_cm3'][0]:.0f} to {VOICE['cavity_cm3'][1]:.0f} asked);"
        " speaker, buzzer, PAM8403 and the OLED (sizes `[measure]`) clear every part. The speaker port and the buzzer's grille are knock-outs."]
