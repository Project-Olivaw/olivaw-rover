"""What this manual is about. Everything project-specific that the shared tools need lives here."""
import os

NAME = "Olivaw Rover"
SUBTITLE = "A four-wheel mapping robot with real odometry: encoders, a gyro, a lidar and a depth camera"
SUMMARY = ("A four-wheel skid-steer rover that measures its own motion (four encoders and a gyro in an EKF) and carries "
           "a lidar, a depth camera and a Jetson Nano. Designed and simulated, not built yet: this manual was written "
           "from the CAD before the first print. 21 printed parts, 26 inserts, 58 screws.")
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
FACTS = [("Pieces", "21 printed, 4 motors, 6 boards, 2 batteries, lidar, camera"), ("State", "designed and simulated, not built yet")]

CONTENT_MODULES = ["content", "content_build"]
SHOT_MODULES = ["shots", "shots_build"]

# part-name prefix -> colour, first match wins. Printed PETG is drawn grey so edges stay visible.
COLORS = [
    ("chassis", "#5b6673"), ("deck_upper", "#6d7885"), ("deck_post", "#3b4652"), ("motor_mount", "#3b4652"),
    ("lidar_tower", "#4a5560"), ("astra_base", "#3b4652"), ("astra_cradle", "#4a5560"),
    ("wheel", "#f28c28"), ("tyre", "#2b3340"), ("test_", "#f28c28"),
    ("ref_motor", "#aab3bb"), ("ref_lidar", "#4a8fe0"), ("ref_astra", "#8d99a6"), ("ref_switch", "#d7263d"),
    ("pcb_bts", "#7a52c7"), ("pcb_carrier", "#c9a66b"), ("pcb_esp32", "#2b3340"), ("pcb_mp1584", "#3a7ca5"),
    ("pcb_imu", "#7a52c7"), ("pcb_buck5a", "#2e9e4f"), ("pcb_jetson", "#2e9e4f"), ("bat_", "#e9cf6a"),
    ("m25_", "#2e9e4f"),
]


def extra_parts(parts):
    """Screws, inserts, nuts and the two fit-test pieces: the STEP file does not carry them."""
    import hardware
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
    return hardware.all_parts(root)
