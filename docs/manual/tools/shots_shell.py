"""Chapter E's pictures: the robot with the Pathfinder shell, one picture per step, a thumbnail per
shell part. Coloured = added in this step, pale = already there."""
import os

from scene import shot
from shots import ROBOT, VIEW

BACK = (-1, -1.3, 0.7)        # from behind the right rear corner
RIGHT = (0.3, -1.3, 0.6)      # from the right, a little in front
STAGES = [                    # (picture, parts added), in the order of the steps
    ("e1", "shell_cap_* m2cs_m2_cap_*"),
    ("e2", "shell_nose_1 nut_nose_* scr12_m3_nose_*"),
    ("e3", "shell_glacis_* shell_stripe_*"),
    ("e4", "ref_voice_buzzer pcb_voice_pam8403"),
    ("e5", "shell_voice_pod_1 ref_voice_speaker scr20_m3_voice_* ins_voice_*"),
    ("e6", "shell_rail_* scr20_m3_post_*"),
    ("e7", "shell_spine_* scr8_m3_spine_foot_* ins_spine_foot_* ins_step_* ins_crown_*"),
    ("e8", "shell_bulkhead_1 shell_hazard_* scr8_m3_bulkhead_* ins_bulkhead_*"),
    ("e9", "shell_step_* shell_crown_1 scr8_m3_step_* scr8_m3_crown_*"),
    ("e10", "shell_light_bar_1 shell_lens_* scr16_m3_crown_*"),
    ("e11", "shell_mast_1 shell_mast_tip_1 shell_name_* shell_model_1 shell_letters_* m2cs_m2_name_* m2cs_m2_model_*"),
    ("e12", "shell_hatch_*"),
]
OUTSIDE = " ".join(p for n, p in STAGES if n != "e4").replace("ref_voice_speaker", "")
THUMBS = [
    ("part-shell-cap", "shell_cap_fl", (0.6, 1.3, 0.5)), ("part-shell-nose", "shell_nose_1", VIEW),
    ("part-shell-glacis", "shell_glacis_r", VIEW), ("part-shell-rail", "shell_rail_r", RIGHT),
    ("part-shell-hatch", "shell_hatch_r", (0.3, -1, 1)), ("part-shell-spine", "shell_spine_l", (0.3, 1.3, 0.5)),
    ("part-shell-step", "shell_step_2", VIEW), ("part-shell-crown", "shell_crown_1", VIEW),
    ("part-shell-bulkhead", "shell_bulkhead_1", BACK), ("part-shell-mast", "shell_mast_1 shell_mast_tip_1", VIEW),
    ("part-shell-bar", "shell_light_bar_1", VIEW), ("part-shell-lens", "shell_lens_1", (1, -0.6, 0.4)),
    ("part-shell-name", "shell_name_r shell_letters_name_r", (0.05, -1, 0.15)),
    ("part-shell-model", "shell_model_1 shell_letters_model_1", (-1, -0.05, 0.15)),
    ("part-shell-pod", "shell_voice_pod_1", RIGHT), ("part-speaker", "ref_voice_speaker", (0.3, 1, 0.4)),
    ("part-buzzer", "ref_voice_buzzer", (1, -0.6, 0.4)), ("part-pam", "pcb_voice_pam8403", VIEW),
    ("part-m2", "m2cs_m2_cap_fl_1", (1, 0.6, 0.3)), ("part-shell-stripe", "shell_stripe_l", (1, 0.2, 0.6)),
    ("part-shell-hazard", "shell_hazard_l1", (-1, -0.2, 0.2)),
]


def render(P, out, root):
    o = lambda n: os.path.join(out, n + ".png")
    S = (1500, 1050)
    shot(P, o("hero-shell"), old=ROBOT + " " + OUTSIDE, pale=False, view=VIEW, size=(1700, 1250))
    shot(P, o("hero-shell-back"), old=ROBOT + " " + OUTSIDE, pale=False, view=BACK, size=(1700, 1250))
    shot(P, o("e0"), old="shell_spine_* shell_rail_r", new=[("ins_step_* ins_crown_*", (0, 0, 22), (0, 0, 0), "none"),
         ("ins_bulkhead_5 ins_bulkhead_6 ins_bulkhead_3 ins_bulkhead_4", (-22, 0, 0), (0, 0, 0), "none")], view=BACK, size=S,
         labels=[("flush or 0.2 mm below the surface", (20, -41.5, 172), (300, -140))])
    done = ROBOT
    lifts = {"e1": [((0, 40, 0), "shell_cap_*"), ((0, 70, 0), "m2cs_m2_cap_*")],
             "e2": [((60, 0, 0), "shell_nose_1 nut_nose_*"), ((0, 0, 50), "scr12_m3_nose_*")],
             "e3": [((40, 0, 40), "shell_glacis_* shell_stripe_*")],
             "e4": [((30, 0, 0), "ref_voice_buzzer"), ((0, 0, -30), "pcb_voice_pam8403")],
             "e5": [((0, 0, 40), "shell_voice_pod_1 ref_voice_speaker"), ((0, 0, 25), "ins_voice_*"), ((0, 0, -35), "scr20_m3_voice_*")],
             "e6": [((0, 60, 0), "shell_rail_l"), ((0, -60, 0), "shell_rail_r"), ((0, 0, 50), "scr20_m3_post_*")],
             "e7": [((0, 0, 50), "shell_spine_* ins_spine_foot_* ins_step_* ins_crown_*"), ((0, 0, 90), "scr8_m3_spine_foot_*")],
             "e8": [((-60, 0, 0), "shell_bulkhead_1 ins_bulkhead_*"), ((-85, 0, 0), "shell_hazard_*"),
                    ((-100, 0, 0), "scr8_m3_bulkhead_*")],
             "e9": [((0, 0, 40), "shell_step_* shell_crown_1"), ((0, 0, 70), "scr8_m3_step_* scr8_m3_crown_*")],
             "e10": [((0, 0, 40), "shell_light_bar_1 shell_lens_*"), ((0, 0, 70), "scr16_m3_crown_*")],
             "e11": [((0, 0, 45), "shell_mast_1 shell_mast_tip_1"), ((0, 30, 0), "shell_name_l shell_letters_name_l m2cs_m2_name_l_*"),
                     ((0, -30, 0), "shell_name_r shell_letters_name_r m2cs_m2_name_r_*"),
                     ((-30, 0, 0), "shell_model_1 shell_letters_model_1 m2cs_m2_model_*")],
             "e12": [((0, 0, 40), "shell_hatch_*")]}
    views = {"e1": (0.6, 1.3, 0.5), "e4": (1, -1.6, 0.6), "e5": (0.5, -0.8, 0.9), "e6": RIGHT, "e8": BACK, "e11": BACK}
    for name, pats in STAGES:
        new = [(p, lift) for lift, p in lifts[name]]
        if name == "e4":
            shot(P, o(name), old="shell_bulkhead_1 deck_upper_1 chassis_1 pcb_buck5a_1/* ref_switch_*", new=new,
                 view=views[name], size=S, labels=[("buzzer ring behind the grille", (-101, -54, 97), (-300, 150)),
                                                   ("under the upper deck", (-9, -29, 105), (250, -180))])
        elif name == "e5":
            shot(P, o(name), old="shell_rail_r", new=new, view=views[name], size=S, zoom=1.6,
                 labels=[("drill the two holes through the skin", (-91, -73, 111), (120, 230)),
                         ("port", (-90, -87, 122.5), (-200, 120))])
        else:
            shot(P, o(name), old=done, new=new, view=views.get(name, VIEW), size=S)
        if name != "e4":
            done += " " + pats
    for name, pats, view in THUMBS:
        shot(P, o(name), old=pats, pale=False, view=view, size=(700, 600))
