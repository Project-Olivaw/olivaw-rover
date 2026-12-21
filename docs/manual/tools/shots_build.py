"""One picture per build step. Coloured = added in this step, pale = already there."""
import os

from scene import shot
from shots import BELOW, DRIVE, LOWER, UPPER, VIEW

FL = "motor_mount_fl ref_motor_fl/* scr6_motor_fl_* ins_mount_fl_*"
IN = (-1, -1.3, 0.7)          # from behind the front left corner, looking at the inside of the mount
BOARDS = "pcb_bts* pcb_carrier_1 pcb_esp32_1/* pcb_mp1584_1/* pcb_imu_1/* blk_imu_header_1"


def render(P, out, root):
    o = lambda n: os.path.join(out, n + ".png")
    S = (1500, 1050)
    shot(P, o("fit"), new=[("test_fit_shaft test_fit_face", (0, 0, 0), (0, 0, 0), "none")], view=(0.8, -1, 0.9), size=(1300, 700),
         labels=[("fit_shaft", (0, 0, 12), (-200, -120)), ("fit_face", (45, 0, 5), (200, -150))])
    shot(P, o("inserts"), old="motor_mount_fl deck_post_1", new=[("ins_mount_fl_*", (0, 0, 22), (0, 0, 0), "each"),
         ("ins_post_t_1", (0, 0, 22)), ("ins_post_b_1", (0, 0, -22))], view=IN, size=S,
         labels=[("flush or 0.2 mm below the surface", (54, 63, 54), (-380, -160))])
    shot(P, o("a1"), old="motor_mount_fl ins_mount_fl_*", new=[("ref_motor_fl/*", (0, -45, 0)), ("scr6_motor_fl_*", (0, 28, 0), (0, 0, 0), "each")],
         view=(1, 1.3, 0.7), size=S, labels=[("screw heads sink below the face", (72, 79, 40), (330, -170))])
    shot(P, o("a2"), old="wheel_fl", new=[("tyre_fl", (0, 45, 0))], view=(1.3, 0.7, 0.4), size=S,
         labels=[("the tyre sits between the two lips", (72, 94, 80), (-280, -150))])
    shot(P, o("a3"), old=FL, new=[("wheel_fl tyre_fl", (0, 55, 0)), ("nut_wheel_fl", (0, 32, 0), (0, 55, 0)), ("scr8_wheel_fl", (0, 0, 34), (0, 55, 0))],
         view=(0.9, 1.3, 0.6), size=S, labels=[("flat of the shaft towards the screw", (72, 84, 42), (-420, 150))])
    shot(P, o("b1"), old=DRIVE, new=[("chassis_1", (0, 0, 55)), ("scr8_mount_*", (0, 0, 95), (0, 0, 0), "each")], view=VIEW, size=S,
         labels=[("front", (98, 0, 113), (260, -60))])
    shot(P, o("b2"), old=DRIVE + " chassis_1 scr8_mount_*", new=[(BOARDS, (0, 0, 40)), ("scr8_bts_* scr8_carrier_*", (0, 0, 85))],
         view=VIEW, size=S, labels=[("power terminals towards the nearest end", (72, 25, 150), (330, -110))])
    shot(P, o("b3"), old=DRIVE + " chassis_1 scr8_mount_* " + BOARDS + " scr8_bts_* scr8_carrier_*",
         new=[("deck_post_* ins_post_*", (0, 0, 45), (0, 0, 0), "none"), ("scr8_post_b_*", (0, 0, -60), (0, 0, 0), "each")], view=BELOW, size=S)
    shot(P, o("b4"), old=DRIVE + " " + LOWER.replace("bat_*", "").replace("pcb_buck5a_1/*", "").replace("ref_switch_*", ""),
         new=[("bat_*", (0, 0, 50), (0, 0, 0), "each"), ("pcb_buck5a_1/*", (0, 0, 70)), ("ref_switch_*", (-45, 0, 0), (0, 0, 0), "each")],
         view=(-0.6, -1.3, 0.8), size=S,
         labels=[("motor pack: left side", (0, 58, 133), (330, -110)), ("compute pack: right side", (0, -58, 133), (-80, 330))])
    shot(P, o("c1"), old="deck_upper_1", new=[("pcb_jetson_1/*", (0, 0, 40)), ("m25_jetson_*", (0, 0, 80))], view=VIEW, size=S)
    shot(P, o("c2"), old="lidar_tower_1 ins_tower_*", new=[("ref_lidar_1/*", (0, 0, 40)), ("m25_lidar_*", (0, 0, -45))], view=BELOW, size=S,
         labels=[("cable side towards the back", (13, 0, 170), (-330, -60))])
    shot(P, o("c3"), old="deck_upper_1 pcb_jetson_1/* m25_jetson_*", new=[("lidar_tower_1 ref_lidar_1/* m25_lidar_* ins_tower_*", (0, 0, 50)),
         ("scr8_tower_*", (0, 0, -45))], view=VIEW, size=S)
    shot(P, o("c4"), old="deck_upper_1 pcb_jetson_1/* m25_jetson_* lidar_tower_1 ref_lidar_1/*",
         new=[("astra_base_1 ins_abase_*", (0, 0, 30)), ("scr8_abase_*", (0, 0, -40)), ("astra_cradle_1 ins_cradle_*", (0, 0, 60)),
              ("scr8_cradle_1_*", (0, 45, 0)), ("scr8_cradle_2_*", (0, -45, 0))], view=(1.3, -1, 0.6), size=S)
    shot(P, o("c5"), old=UPPER.replace("ref_astra_1/*", ""), new=[("ref_astra_1/*", (0, 0, 55))], view=(1.3, -1, 0.6), size=S,
         labels=[("strap through the slot on each side", (93, -32, 138), (300, 190))])
    shot(P, o("d1"), old=DRIVE + " " + LOWER, new=[(UPPER, (0, 0, 75)), ("scr8_post_t_*", (0, 0, 135))], view=VIEW, size=(1500, 1400))
