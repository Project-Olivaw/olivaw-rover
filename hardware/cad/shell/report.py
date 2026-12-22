"""The shell's part of CAD_REPORT.md: the balance with the shell on, the drive margins, the parts,
the fasteners and the checks."""
import math

from layout import AXLE_X, DENSITY_G_CM3, P, SCAN_Z, WHEEL_Y

from shell import fasteners as fa
from shell.checks import BAT_BACK, BAT_LIFT_Z, BAT_OUT
from shell.geom import SH
from shell.parts import parts

G, MU_TURN, V_NOMINAL = 9.81, 0.8, 11.1     # TPU sideways on tiles [measure]; a 3S pack at its nominal voltage


def drive_margins(mass_g):
    """JGA25-370 at 11.1 V (seller table [measure]), as docs/design/concepts/concept_checks.py."""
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
    """Mass, centre of mass and tip-over with the shell fitted (both options on)."""
    items = [(s.Center(), m) for _, s, m in balance["items"]]
    P_ = parts()
    for inst, name, s in res["shell"]:
        p = P_[name]
        if inst.startswith("shell_letters_"):
            continue
        whole = p.shape.Volume() / 1000 * DENSITY_G_CM3[p.material] * p.fill
        items.append((s.Center(), whole))
    for f in res["fast"]:
        x, y, z = f["seat"]
        items.append((type(items[0][0])(x, y, z), fa.MASS_G[f["kind"]](f["length"])))
    total = sum(m for _, m in items) + balance["wiring_g"]
    cx = sum(c.x * m for c, m in items) / total
    cy = sum(c.y * m for c, m in items) / total
    cz = (sum(c.z * m for c, m in items) + balance["wiring_g"] * balance["wiring_z"]) / total
    tip = (math.degrees(math.atan2(WHEEL_Y - abs(cy), cz)), math.degrees(math.atan2(AXLE_X - abs(cx), cz)))
    return dict(total=total, com=(cx, cy, cz), tip=tip)


def lines(res, ws, problems):
    P_ = parts()
    bare, budget = res["bare"], res["budget"]
    fitted = SH["fitted"]
    d0, d1 = drive_margins(bare), drive_margins(ws["total"])
    out = ["", "## Shell: Pathfinder (stage B)", "",
           f"`[shell] fitted = {'true' if fitted else 'false'}` in `params.toml`. "
           + ("The assembly STEP and the balance above include the shell." if fitted else
              "The assembly STEP and the balance above are the bare robot (the default); the shell is in "
              f"`{P['robot']['slug']}-shell.step`."),
           "Its parts: `step/shell/` and `stl/shell/` (the STL lies as it prints).", "",
           "| Part | Count | Spool | Print | Supports | On the bed (mm) | Mass each (g) |",
           "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, p in P_.items():
        n = len(p.places)
        bx = res["beds"][name]
        each = res["printed_g"][name] / n
        tag = " (optional)" if p.optional else ""
        out.append(f"| {name}{tag} | {n} | {p.spool} | {p.orient} | {p.supports} | "
                   f"{bx[0]:.0f} x {bx[1]:.0f} x {bx[2]:.1f} | {each:.1f} |")
    out += ["", "Fasteners the shell adds (lengths in the owned kits `[measure]`):", ""]
    names = {"m3": "M3 button head x {}", "m2cs": "M2 countersunk x {}", "insert": "M3 heat-set insert", "nut": "M3 nut"}
    for (kind, length), n in fa.counts(res["fast"]).items():
        out.append(f"- {names[kind].format(length)}: {n}")
    printed = sum(res["printed_g"].values())
    out += ["", "### Mass and balance with the shell (estimates)", "",
            "- Printed parts weigh a share of solid that depends on the part: 0.2 mm layers, 2 walls, 4 top and 4",
            "  bottom layers, 15 % infill (`shell/parts.py`); the screws are estimated from steel and brass.",
            f"- Shell: {printed:.0f} g printed and {res['fast_g']:.0f} g of screws, inserts and nuts: **{res['with_bar']:.0f} g**,"
            f" {res['with_bar'] / bare:.1%} of the bare robot ({bare:.0f} g; budget {SH['mass_budget_share']:.0%}, {budget:.0f} g).",
            "  That is with both options; without them {:.0f} g ({:.1%}), the light bar alone {:.0f} g ({:.1%}),"
            " the voice pod alone {:.0f} g ({:.1%}).".format(*[x for k in ("none", "light bar", "voice")
                                                               for x in (res["options"][k], res["options"][k] / bare)]),
            f"- With the shell: {ws['total']:.0f} g, centre of mass x = {ws['com'][0]:.1f}, y = {ws['com'][1]:.1f},"
            f" z = {ws['com'][2]:.1f} mm; tip-over {ws['tip'][0]:.0f} deg sideways, {ws['tip'][1]:.0f} deg forwards.",
            f"- Drive at 11.1 V (seller table `[measure]`), bare / with the shell: turning on the spot"
            f" {d0['spin']:.0%} / {d1['spin']:.0%} of stall ({d1['amps']:.2f} A a motor), a 15 degree ramp"
            f" {d0['ramp']:.0%} / {d1['ramp']:.0%}.",
            f"- Cruise speed on the flat {d0['cruise']:.0f} / {d1['cruise']:.0f} mm/s against the firmware's"
            f" {d1['vmax']:.0f} mm/s full scale: the 80 mm wheels top out {1 - d1['cruise'] / d1['vmax']:.1%} under it"
            " on a nominal pack (open point in `docs/design/2026-12-redesign.md`).",
            "", "### Shell checks", ""]
    v = res["vents"]
    if problems:
        out += [f"- PROBLEM: {p}" for p in problems]
    else:
        t = res["tyre"]
        out += ["- No shell part intersects the frame, a bought part or another shell part, with the camera at 0, 10 and 20 deg.",
                f"- Closest part to a spinning tyre: {t[1]}, {t[0]:.1f} mm from the {t[2]} tyre (at least {SH['tyre_gap_min_mm']:.0f}).",
                f"- Highest shell part: {res['highest'][1]} at z = {res['highest'][0]:.1f} mm, {SCAN_Z - res['highest'][0]:.1f} mm under the scan plane.",
                "- Nothing of the shell in the camera's view (66.1 x 49.5 deg `[measure]`) at 0, 10 or 20 deg of tilt.",
                f"- Every shell part fits the bed as it prints ({max(max(b[:2]) for b in res['beds'].values()):.0f} mm the longest).",
                f"- No part needs supports: the biggest face looking down steeper than 44 deg off the bed is"
                f" {max(h[1] for h in res['hang'].values()):.0f} mm2 (screw seats and hole edges, bridged). Not sliced yet.",
                f"- Over today's Jetson model (top z = {res['jet_top']:.1f} mm): {res['above_jet'][0]:.1f} mm to the nearest part"
                f" ({res['above_jet'][1]}); at least {SH['jetson_headroom_mm']:.0f} mm asked. The Orin Nano Super's height and fan are `[measure]`.",
                f"- Jetson air: intake {v['intake']:.0f} mm2 (the two gaps between the steps), exhaust {v['exhaust']:.0f} mm2"
                f" (gills {v['gills']:.0f}, connector window {v['window']:.0f}, bulkhead slots {v['slots']:.0f}); a 40 mm fan is 1257 mm2.",
                f"- Each battery comes out with its hatch off: lift it {BAT_LIFT_Z - res['bat_z0']:.0f} mm, slide it {BAT_BACK:.0f} mm back"
                f" and {BAT_OUT:.1f} mm out, lift it over the shoulder and take it out sideways (battery size `[measure]`).",
                "- Letters: capitals 7.0 and 6.0 mm, no stroke under 0.8 mm (every glyph survives 0.4 mm off each side).",
                f"- Voice (optional): the speaker's back cavity is {res['cavity']:.1f} cm3 (15 to 20 asked), walls 1.6 mm, a"
                " 5.5 mm port; speaker, buzzer and PAM8403 (sizes `[measure]`) clear of every part. Without the pod the"
                " rail's screw holes and the bulkhead's grille stay closed (knock-outs)."]
    return out
