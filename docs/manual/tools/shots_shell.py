"""Chapter E's thumbnails, one per shell part, and the voice step's picture. The hero, the exploded view and the other step pictures are
colour renders made in Blender by docs/design/work/shell-d/run.sh from the same CAD; build.sh leaves them alone."""
import os

from scene import shot
from shots import VIEW

BACK = (-1, -1.3, 0.7)        # from behind the right rear corner
LEFT = (0.5, 1.3, 0.7)
INLAYS = "shell_wing_slash_l shell_wing_slash_thin_l shell_wing_tip_l"
THUMBS = [
    ("part-shell-cap", "shell_hub_cap_lf*", (0.6, 1.3, 0.5)), ("part-shell-splitter", "shell_splitter", (1, -0.8, 1)),
    ("part-shell-glacis", "shell_glacis", VIEW), ("part-shell-tail", "shell_tail", BACK), ("part-shell-diffuser", "shell_diffuser", BACK),
    ("part-shell-hull", "shell_hull", LEFT), ("part-shell-collar", "shell_collar", (1, -0.8, 1)), ("part-shell-visor", "shell_visor", VIEW),
    ("part-shell-wing", "shell_wing_l", LEFT), ("part-shell-skirt", "shell_skirt_r", (0.4, 1, 0.5)), ("part-shell-mast", "shell_mast shell_mast_tip", LEFT),
    ("part-shell-name", "shell_name_l*", (0.05, 1, 0.15)), ("part-shell-model", "shell_model*", (-1, -0.05, 0.15)),
    ("part-shell-tag", "shell_tag_r01*", (0.1, 1, 0.3)), ("part-shell-inlay", INLAYS, LEFT), ("part-shell-bezel", "shell_eye_bezel", (1, 0.3, 0.3)),
    ("part-shell-box", "shell_voice_box", (0.5, 0.8, 1)), ("part-speaker", "ref_voice_speaker", (0.3, 1, 0.8)),
    ("part-buzzer", "ref_voice_buzzer", (1, -0.6, 0.4)), ("part-pam", "pcb_voice_pam8403", VIEW), ("part-m2", "m2cs_m2_cap_fl_1", (1, 0.6, 0.3)),
]


def render(P, out, root):
    o = lambda n: os.path.join(out, n + ".png")
    shot(P, o("e5"), old="shell_tail deck_upper_1 pcb_buck5a_1/* ref_switch_*", view=(0.75, -0.75, -0.55), size=(1500, 1050),      # from below
         new=[("ref_voice_buzzer", (30, 0, 0)), ("pcb_voice_pam8403", (0, 0, -30)), ("shell_wing_l", (0, 35, 0), (0, 0, 0), "none"),
              ("ref_voice_speaker", (0, 35, -18)), ("shell_voice_box", (0, 35, -48))],
         labels=[("buzzer, in the ring on the tail", (-68, -50, 96), (-230, 260)), ("PAM8403, under the upper deck", (-9, -29, 76), (330, -330)),
                 ("speaker, then its box, under the left wing", (-76, 114, 60), (150, 230))])
    for name, pats, view in THUMBS:
        shot(P, o(name), old=pats, pale=False, view=view, size=(700, 600))
