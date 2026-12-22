"""Every dimension the CAD uses, read from ../params.toml, and the derived positions.
Robot frame: x forward, y left, z up, origin on the floor under the centre of the four wheels."""
import pathlib
import tomllib

HERE = pathlib.Path(__file__).parent
P = tomllib.loads((HERE.parent / "params.toml").read_text())
D, M, C, S = P["drive"], P["motor"], P["cad"], P["cad"]["size"]
BED_MM = 200.0
DENSITY_G_CM3 = {"PETG": 1.27, "PLA": 1.24, "TPU": 1.21}

WHEEL_R = D["wheel_diameter_mm"] / 2
WHEEL_W = D["wheel_width_mm"]
AXLE_Z = WHEEL_R
AXLE_X = D["wheelbase_mm"] / 2
WHEEL_Y = D["track_mm"] / 2                       # centre of the tyre
FACE_Y = C["motor_face_y_mm"]                     # gearbox face
FACE_T = C["face_plate_mm"]
HEAD_D, HEAD_H = C["head_bore_mm"]
PLATE = C["plate_mm"]
CH_Z0 = C["chassis_z_mm"]
CH_Z1 = CH_Z0 + PLATE                             # top of the lower deck: parts stand here
CH_X, CH_Y = C["chassis_size_mm"]
UP_Z0 = CH_Z1 + C["deck_gap_mm"]
UP_Z1 = UP_Z0 + PLATE
UP_X, UP_Y = C["upper_size_mm"]
POST_X, POST_Y = C["post_xy_mm"]
POST_D = C["post_diameter_mm"]
BAY_X, BAY_Y = C["battery_bay_mm"]
BAT_Y = C["battery_y_mm"]
JET_X = C["jetson_x_mm"]
JET_STANDOFF = C["jetson_standoff_mm"]
LIDAR_X = C["lidar_x_mm"]
PLATFORM_Z0 = C["lidar_platform_z_mm"]
PLATFORM_T = 3.0                                  # M2.5 x 6 then enters the lidar 3 mm (4 at most)
LIDAR_Z = PLATFORM_Z0 + PLATFORM_T                # lidar mounting face
SCAN_Z = LIDAR_Z + P["lidar"]["scan_plane_above_base_mm"]
ASTRA_X = C["astra_x_mm"]
M3 = C["m3_clearance_mm"]
M25 = C["m25_clearance_mm"]
M25_PILOT = C["m25_pilot_mm"]
INS_D, INS_L = C["insert_hole_mm"], C["insert_depth_mm"]
NUT_AF, NUT_T = C["nut_af_mm"], C["nut_thick_mm"]
TYRE_T = C["tyre_thickness_mm"]

# motor mount: two pads beside the gearbox carry the inserts the deck screws go into
PAD_X = 18.0                                      # pad centre, plus and minus, from the motor axis
PAD_W = 10.0
PAD_Y0, PAD_Y1 = FACE_Y - 22.0, FACE_Y            # along y, inward from the face
PAD_SCREW_Y = FACE_Y - 11.0
MOUNT_W = 2 * PAD_X + PAD_W                       # width of the face plate along x
MOUNT_Z0 = AXLE_Z - 16.0                          # bottom of the face plate

WHEELS = [(+AXLE_X, +1, "fl"), (-AXLE_X, +1, "rl"), (+AXLE_X, -1, "fr"), (-AXLE_X, -1, "rr")]   # x, side, name
POSTS = [(sx * POST_X, sy * POST_Y) for sx in (1, -1) for sy in (1, -1)]
BTS_X = 72.0                                      # the two driver modules, at plus and minus
CARRIER_XY = (0.0, 0.0)
BUCK5A_XY = (-25.0, -28.0)                        # Jetson converter, on double-sided foam tape
STRAP_X = (2.0, 24.0)                             # battery strap slots, clear of the converter
WIRE_SLOTS = [(30.0, 28.0), (30.0, -28.0), (-30.0, 28.0)]   # down to the motors and encoders
SWITCH_Y = 57.0                                   # two tabs at the rear edge of the lower deck, at plus and minus
SWITCH_Z = CH_Z1 + 15.0
SWITCH_TAB = 3.0
TOWER_HALF = 33.0                                 # half the platform: legs clear the lidar's screws
TOWER_LEGS = [(LIDAR_X + sx * 28.5, sy * 28.5) for sx in (1, -1) for sy in (1, -1)]
TOWER_LEG = 9.0                                   # square leg
ASTRA_PIVOT_Z = UP_Z1 + 14.0
ASTRA_EAR_Y = 24.0                                # inner faces of the base's two ears at plus and minus
ASTRA_FLOOR_Z = UP_Z1 + 22.0                      # underside of the cradle floor at zero tilt
M3_PILOT = C["m3_pilot_mm"]
BOSS_H = 5.0                                      # printed bosses under the circuit boards

# Shell mounting points (hardware/cad/shell). Holes and bosses in the frame that do nothing on the
# bare robot; they let the Pathfinder shell bolt on without reprinting the frame.
NOSE_SCREWS = [(93.0, 47.0), (93.0, -47.0)]       # chassis: the TPU nose, M3 x 12 from the top into nuts
SPINE_BOSSES = [(45.0, 35.0), (45.0, -35.0)]      # upper deck: the spines' front feet, insert from the top
SHELL_BOSS_D, SHELL_BOSS_H = 9.4, 4.0             # boss diameter (2 x the insert), height over the deck
BULK_BLOCKS = [16.0, -16.0]                       # upper deck: y of two rear blocks, insert along +x
BULK_BLOCK_X0 = -101.0                            # their rear face, 3 mm behind the deck: the bulkhead's inner face
