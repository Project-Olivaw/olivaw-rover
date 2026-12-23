"""What this manual is about. Everything project-specific that the shared tools need lives here."""
import os

NAME = "Olivaw Rover"
SUBTITLE = "A four-wheel mapping robot with real odometry: encoders, a gyro, a lidar and a depth camera"
SUMMARY = ("A four-wheel skid-steer rover that measures its own motion (four encoders and a gyro in an EKF) and carries "
           "a lidar, a depth camera and a Jetson Nano. Designed and simulated, not built yet: this manual was written "
           "from the CAD before the first print. 21 printed parts, 26 inserts, 58 screws; the optional Vector shell "
           "adds 48 printed pieces.")
AUTHOR = "Juan Manuel Young Hoyos"
HANDLE = "@Youngermaster"
VERSION = "0.1 (written before the first build)"
PLACE_DATE = "Medellín, December 2026"
REPO = "https://github.com/Project-Olivaw/olivaw-rover"
KEYWORDS = "3D printing, robot, skid steer, odometry, lidar, ESP32, Jetson Nano"
PDF = "olivaw-rover-assembly-manual.pdf"
STEP = "hardware/cad/olivaw-rover-assembly.step"

LINKS = [
    ("This robot", REPO, "This robot: CAD, print files, bill of materials, firmware, this manual"),
    ("Project Olivaw", "https://github.com/Project-Olivaw", "Everything else in Project Olivaw"),
]
FACTS = [("Pieces", "21 printed (48 more in the optional shell), 4 motors, 6 boards, 2 batteries, lidar, camera"), ("State", "designed and simulated, not built yet")]

CONTENT_MODULES = ["content", "content_build", "content_shell"]
SHOT_MODULES = ["shots", "shots_build", "shots_shell"]

# part-name prefix -> colour, first match wins. Printed parts in the brand colours of their spools
# (white body, orange wheels as the one accent, black brackets, black TPU tyres). Bought parts from the
# CAD parts library take their real finishes; only the two plain bodies left need a colour here.
COLORS = [
    ("chassis", "print_white"), ("deck_upper", "print_white"), ("lidar_tower", "print_white"),
    ("deck_post", "print_black"), ("motor_mount", "print_black"), ("astra_base", "print_black"), ("astra_cradle", "print_black"),
    ("wheel", "print_orange"), ("tyre", "tpu_black"), ("test_fit_shaft", "print_orange"), ("test_fit_face", "print_black"),
    ("ref_switch", "plastic_black"), ("pcb_carrier", "mask_green"), ("blk_", "plastic_black"),
    ("m25_", "#2e9e4f"),
    # the Vector shell (chapter E): white hull, glacis and wings, black mechanics, orange and red accents
    ("shell_name_l_letters", "print_orange"), ("shell_name_r_letters", "print_orange"), ("shell_model_letters", "print_orange"),
    ("shell_tag_r01_letters", "print_orange"), ("shell_tag_p2_letters", "print_orange"),
    ("shell_hub_cap_lf_top", "print_orange"), ("shell_hub_cap_lb_top", "print_orange"), ("shell_hub_cap_rf_top", "print_orange"), ("shell_hub_cap_rb_top", "print_orange"),
    ("shell_hull_slash", "print_orange"), ("shell_wing_slash", "print_orange"), ("shell_glacis_slash", "print_orange"),
    ("shell_nose_bars", "print_orange"), ("shell_brow", "print_orange"), ("shell_lamp", "print_orange"),
    ("shell_wing_tip", "print_red"), ("shell_tail_light", "print_red"), ("shell_mast_tip", "print_red"),
    ("shell_hull", "print_white"), ("shell_wing", "print_white"), ("shell_glacis", "print_white"),
    ("shell_splitter", "tpu_black"), ("shell_mast", "tpu_black"), ("shell_", "print_black"),
    ("m2cs_", "plastic_black"), ("ref_voice_", "plastic_black"), ("pcb_voice_", "mask_green"),
]


def extra_parts(parts):
    """Screws, inserts, nuts and the two fit-test pieces: the STEP file does not carry them. Then the
    shell's parts (unless the assembly carries them: [shell] fitted = true) and its fasteners."""
    import hardware
    import shell_parts
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
    out = hardware.all_parts(root)
    out.update(shell_parts.all_parts(root, parts))
    return out
