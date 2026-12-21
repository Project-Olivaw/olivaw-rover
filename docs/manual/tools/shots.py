"""The manual's overview pictures: cover, map, one thumbnail per catalogue entry, the wiring diagrams.
shots_build.py draws one picture per step."""
import os
import shutil

from scene import shot

VIEW = (1, -1.3, 0.8)        # from the front right, a little above
BELOW = (1, -1.2, -0.7)      # from the front right, from below

DRIVE = "motor_mount_* ref_motor_* wheel_* tyre_* scr6_motor_* scr8_wheel_* nut_wheel_* ins_mount_*"
LOWER = ("chassis_1 scr8_mount_* pcb_bts* pcb_carrier_1 pcb_esp32_1/* pcb_mp1584_1/* pcb_imu_1/* blk_imu_header_1 pcb_buck5a_1/* bat_* "
         "scr8_bts_* scr8_carrier_* deck_post_* scr8_post_b_* ins_post_* ref_switch_*")
UPPER = ("deck_upper_1 pcb_jetson_1/* m25_* lidar_tower_1 ref_lidar_1/* scr8_tower_* ins_tower_* astra_* ref_astra_1/* "
         "scr8_abase_* ins_abase_* scr8_cradle_* ins_cradle_*")
ROBOT = " ".join((DRIVE, LOWER, UPPER, "scr8_post_t_*"))

THUMBS = [   # picture name, patterns, view
    ("part-chassis", "chassis_1", VIEW), ("part-mount", "motor_mount_fl", (-1, -1.3, 0.8)), ("part-post", "deck_post_1", VIEW),
    ("part-upper", "deck_upper_1", VIEW), ("part-tower", "lidar_tower_1", VIEW), ("part-abase", "astra_base_1", (-1, -1.3, 0.8)),
    ("part-cradle", "astra_cradle_1", (-1, -1.3, 0.8)), ("part-wheel", "wheel_fl", (0.6, 1.3, 0.5)), ("part-tyre", "tyre_fl", (0.6, 1.3, 0.5)),
    ("part-fit-shaft", "test_fit_shaft", (0.8, -1, 0.9)), ("part-fit-face", "test_fit_face", (0.8, -1, 0.9)),
    ("part-motor", "ref_motor_fl/*", (-1, 1.3, 0.6)), ("part-bts", "pcb_bts7960_1/*", VIEW),
    ("part-carrier", "pcb_carrier_1 pcb_esp32_1/* pcb_mp1584_1/* pcb_imu_1/* blk_imu_header_1", VIEW), ("part-battery", "bat_motor_1/*", VIEW),
    ("part-buck", "pcb_buck5a_1/*", VIEW), ("part-jetson", "pcb_jetson_1/*", VIEW), ("part-lidar", "ref_lidar_1/*", VIEW),
    ("part-astra", "ref_astra_1/*", VIEW), ("part-switch", "ref_switch_1", (-1, -1.3, 0.6)), ("part-m25", "m25_jetson_1", (1, -1, 0.3)),
    ("part-nut", "nut_wheel_fl", VIEW), ("insert", "ins_post_b_1", (1, -1, 0.5)),
]


def render(P, out, root):
    o = lambda n: os.path.join(out, n + ".png")
    shot(P, o("hero"), old=ROBOT, pale=False, view=VIEW, size=(1700, 1250))
    shot(P, o("hero-back"), old=ROBOT, pale=False, view=(-1, -1.3, 0.7), size=(1700, 1250))
    shot(P, o("hero-side"), old=ROBOT, pale=False, view=(0, -1, 0.02), size=(1700, 1000),
         labels=[("lidar scan plane", (41, -30, 188.8), (-330, -40)), ("camera tilts 0, 10 or 20 degrees", (93, -80, 150), (250, -130)),
                 ("two batteries, one per side", (0, -76, 70), (-80, 250))],
         arrows=[((-125, -100, 188.8), (125, -100, 188.8))])
    shot(P, o("map"), new=[(DRIVE, (0, 0, -70), (0, 0, 0), "none"), (LOWER, (0, 0, 0), (0, 0, 0), "none"),
                           (UPPER + " scr8_post_t_*", (0, 0, 95), (0, 0, 0), "none")], view=VIEW, size=(1700, 1700), lsize=58,
         labels=[("A  four drive units", (72, -94, -30), (330, 60)), ("B  lower deck", (98, -76, 56), (380, 20)),
                 ("C  upper deck", (98, -40, 207), (380, -40)), ("D  join and wire", (-92, -34, 110), (-400, -90))])
    for name, pats, view in THUMBS:
        shot(P, o(name), old=pats, pale=False, view=view, size=(700, 600))
    for src, dst in (("01-power", "wiring-power"), ("02-signals", "wiring-signals")):
        shutil.copyfile(os.path.join(root, "hardware", "schematics", src + ".png"), o(dst))
    for src in ("square-test", "umbmark"):
        shutil.copyfile(os.path.join(root, "docs", "images", src + ".png"), o("sim-" + src))
