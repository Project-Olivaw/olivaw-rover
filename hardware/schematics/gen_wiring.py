"""Draw the rover's wiring (SVG + PNG) from ../params.toml: one picture for power, one for signals.

    cd sim && uv run python ../hardware/schematics/gen_wiring.py

Pin numbers are the GPIO numbers printed on the DevKit V1 (D18 = GPIO18). The robot is not built:
these are the plan, and docs/02-power-and-wiring.md says what to measure before connecting.
"""
import pathlib
import tomllib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
P = tomllib.loads((HERE.parent / "params.toml").read_text())
PINS = P["pins"]
C = {"bat": "#b23a48", "5v": "#d1495b", "gnd": "#222222", "3v3": "#7b2cbf", "sig": "#257de0", "ana": "#00a383",
     "board": "#1d3557", "driver": "#5c4d7d", "sensor": "#2a6f97", "power": "#8a5a00", "text": "#111111", "muted": "#5f6770"}


def box(ax, x, y, w, h, color, title, sub=""):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1", fc=color, ec="none", zorder=2))
    ax.text(x + w / 2, y + h - 0.16, title, ha="center", va="top", color="white", fontsize=10.5, weight="bold", zorder=4)
    if sub:
        ax.text(x + w / 2, y + 0.12, sub, ha="center", va="bottom", color="white", fontsize=7.8, zorder=4)


def wire(ax, pts, color, label=None, lw=2.6, at=0.5, dy=0.1):
    xs, ys = zip(*pts, strict=True)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=3)
    if label:
        (x0, y0), (x1, y1) = pts[0], pts[1]
        ax.text(x0 + (x1 - x0) * at, y0 + (y1 - y0) * at + dy, label, ha="center", fontsize=7.8, color=color, weight="bold", zorder=5)


def canvas(title, w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.text(0.3, h - 0.35, title, fontsize=15, weight="bold", color=C["text"])
    ax.text(0.3, h - 0.72, "Plan for a robot that is not built yet. Values marked [measure] are checked on the bench first.",
            fontsize=9, color=C["muted"])
    return fig, ax


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(HERE / f"{name}.{ext}", dpi=120, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def power():
    fig, ax = canvas("Olivaw Rover power: two packs, two rails, one ground", 15, 8.6)
    for y, name, fuse, key in ((5.9, "Motor pack", "10 A", "battery_motor_adc"), (1.9, "Compute pack", "5 A", "battery_compute_adc")):
        box(ax, 0.3, y, 2.0, 1.2, C["bat"], name, "3S LiPo 2200 mAh, XT60")
        box(ax, 2.9, y + 0.25, 1.2, 0.7, C["power"], "Fuse", fuse)
        box(ax, 4.6, y + 0.25, 1.3, 0.7, C["power"], "Switch", "on the deck")
        wire(ax, [(2.3, y + 0.6), (2.9, y + 0.6)], C["bat"])
        wire(ax, [(4.1, y + 0.6), (4.6, y + 0.6)], C["bat"])
        box(ax, 3.6, y - 1.05, 2.2, 0.75, C["sensor"], "Divider 100k / 22k", f"to GPIO{PINS[key]}")
        wire(ax, [(6.1, y + 0.6), (6.1, y - 0.67), (5.8, y - 0.67)], C["ana"], lw=1.8)
    # rail A
    wire(ax, [(5.9, 6.5), (9.2, 6.5)], C["bat"], "12 V motor rail (9.0 to 12.6 V)", at=0.45)
    box(ax, 9.2, 6.75, 2.3, 0.95, C["driver"], "BTS7960 left", "B+ B-  /  M+ M-")
    box(ax, 9.2, 5.35, 2.3, 0.95, C["driver"], "BTS7960 right", "B+ B-  /  M+ M-")
    wire(ax, [(8.8, 6.5), (8.8, 7.2), (9.2, 7.2)], C["bat"])
    wire(ax, [(8.8, 6.5), (8.8, 5.8), (9.2, 5.8)], C["bat"])
    box(ax, 12.3, 6.75, 2.4, 0.95, C["sensor"], "2 motors, left side", "front + rear in parallel")
    box(ax, 12.3, 5.35, 2.4, 0.95, C["sensor"], "2 motors, right side", "front + rear in parallel")
    wire(ax, [(11.5, 7.2), (12.3, 7.2)], C["bat"])
    wire(ax, [(11.5, 5.8), (12.3, 5.8)], C["bat"])
    ax.text(10.35, 7.85, "1000 uF 25 V across B+ / B- at the drivers", ha="center", fontsize=8, color=C["muted"])
    box(ax, 6.6, 3.75, 1.9, 0.95, C["power"], "MP1584EN", "set to 5.0 V, 2 A continuous")
    wire(ax, [(7.55, 6.5), (7.55, 4.7)], C["bat"])
    wire(ax, [(8.5, 4.2), (9.2, 4.2)], C["5v"], "5 V", at=0.35, dy=-0.25)
    box(ax, 9.2, 3.75, 2.3, 0.95, C["board"], "ESP32 DevKit V1", "VIN (5 V)  ->  3V3 pin")
    box(ax, 12.3, 4.3, 2.4, 0.75, C["sensor"], "RPLIDAR C1", "5 V, 0.26 A (0.8 A start)")
    box(ax, 12.3, 3.3, 2.4, 0.8, C["sensor"], "3.3 V loads", "4 encoders, IMU, BTS7960 VCC")
    wire(ax, [(8.85, 4.2), (8.85, 4.95), (11.9, 4.95), (11.9, 4.67), (12.3, 4.67)], C["5v"])
    wire(ax, [(11.5, 4.0), (11.9, 4.0), (11.9, 3.7), (12.3, 3.7)], C["3v3"], "3.3 V", at=1.0, dy=0.1)
    # rail B
    wire(ax, [(5.9, 2.5), (9.2, 2.5)], C["bat"], "12 V compute rail", at=0.45)
    box(ax, 9.2, 2.0, 2.3, 1.0, C["power"], "5 V 9 A converter", "Pololu D24V90F5 (to buy)")
    wire(ax, [(11.5, 2.5), (12.3, 2.5)], C["5v"], "5 V", at=0.5)
    box(ax, 12.3, 2.0, 2.4, 1.0, C["board"], "Jetson Nano", "barrel jack, J48 jumper on")
    box(ax, 12.3, 0.55, 2.4, 0.8, C["sensor"], "Astra Pro", "USB, under 2.4 W")
    wire(ax, [(13.5, 2.0), (13.5, 1.35)], C["5v"], lw=2)
    # ground
    wire(ax, [(1.3, 5.9), (1.3, 3.1)], C["gnd"], lw=3.2)
    ax.text(1.45, 4.5, "The two pack negatives are joined\nat one point (star ground): the ESP32\nmeasures both packs against it.",
            fontsize=8.3, color=C["gnd"], va="center")
    ax.text(0.3, 0.25, "The Jetson and the ESP32 share no cable (the scan and the odometry travel by Wi-Fi), so a motor stall cannot brown out the computer.",
            fontsize=8.6, color=C["muted"])
    save(fig, "01-power")


LEFT = [  # (pin name, label at the far end, group)
    ("left_rpwm", "RPWM", "BTS7960 left"), ("left_lpwm", "LPWM", "BTS7960 left"), ("current_left_adc", "R_IS + L_IS", "BTS7960 left"),
    ("right_rpwm", "RPWM", "BTS7960 right"), ("right_lpwm", "LPWM", "BTS7960 right"), ("current_right_adc", "R_IS + L_IS", "BTS7960 right"),
    ("driver_enable", "R_EN + L_EN, both", "Enable line"),
    ("i2c_sda", "SDA", "IMU GY-6500"), ("i2c_scl", "SCL", "IMU GY-6500"),
    ("lidar_rx", "TX (yellow)", "RPLIDAR C1"), ("lidar_tx", "RX (green)", "RPLIDAR C1"),
]
RIGHT = [
    ("enc_fl_a", "A", "Encoder front left"), ("enc_fl_b", "B", "Encoder front left"),
    ("enc_rl_a", "A", "Encoder rear left"), ("enc_rl_b", "B", "Encoder rear left"),
    ("enc_fr_a", "A", "Encoder front right"), ("enc_fr_b", "B", "Encoder front right"),
    ("enc_rr_a", "A", "Encoder rear right"), ("enc_rr_b", "B", "Encoder rear right"),
    ("battery_motor_adc", "tap", "Motor pack divider"), ("battery_compute_adc", "tap", "Compute pack divider"),
]
NOTE = {"BTS7960 left": "VCC to 3V3, GND to GND", "BTS7960 right": "VCC to 3V3, GND to GND", "Enable line": "10 kOhm to GND",
        "IMU GY-6500": "VCC 3V3, AD0 low (0x68)", "RPLIDAR C1": "red 5 V, black GND", "Motor pack divider": "100k top, 22k to GND",
        "Compute pack divider": "100k top, 22k to GND"}


def side(ax, rows, x_pin, x_box, w_box, left):
    y, ys, groups = 9.3, {}, {}
    last = None
    for name, label, group in rows:
        y -= 0.82 if group != last else 0.38
        last = group
        ys[name] = y
        groups.setdefault(group, []).append(y)
        color = C["ana"] if name.endswith("_adc") else C["sig"]
        x_far = x_box + w_box if left else x_box
        wire(ax, [(x_pin, y), (x_far, y)], color, lw=2.0)
        ax.plot([x_pin], [y], "o", color="white", ms=5, mec="#bbbbbb", zorder=5)
        ax.text(x_pin + (0.12 if left else -0.12), y, f"GPIO{PINS[name]}", ha="left" if left else "right", va="center",
                color="white", fontsize=8.5, zorder=5)
        ax.text(x_far + (-0.1 if left else 0.1), y, label, ha="right" if left else "left", va="center", color="white", fontsize=8, zorder=5)
        if name.startswith("current_"):
            ax.text((x_pin + x_far) / 2, y + 0.07, "10 kOhm in series; 1.1 kOhm from IS to GND", ha="center", fontsize=6.8, color=C["ana"])
    for group, gy in groups.items():
        top, bottom = max(gy) + 0.44, min(gy) - 0.18
        kind = C["driver"] if group.startswith(("BTS", "Enable")) else C["sensor"]
        ax.add_patch(FancyBboxPatch((x_box, bottom), w_box, top - bottom, boxstyle="round,pad=0.02,rounding_size=0.08", fc=kind, ec="none", zorder=2))
        ax.text(x_box + (0.1 if left else w_box - 0.1), top - 0.05, group, ha="left" if left else "right", va="top", color="white",
                fontsize=8.6, weight="bold", zorder=4)
        note = NOTE.get(group, "blue 3V3, black GND")
        ax.text(x_box + (0.1 if left else w_box - 0.1), top - 0.22, note, ha="left" if left else "right", va="top", color="white", fontsize=6.6, zorder=4)
    return min(ys.values())


def signals():
    fig, ax = canvas("Olivaw Rover signals: every wire that reaches the ESP32", 15, 10.6)
    ax.add_patch(FancyBboxPatch((6.2, 1.55), 2.6, 7.85, boxstyle="round,pad=0.02,rounding_size=0.1", fc=C["board"], ec="none", zorder=2))
    ax.text(7.5, 9.3, "ESP32 DevKit V1", ha="center", va="top", color="white", fontsize=10.5, weight="bold", zorder=4)
    side(ax, LEFT, 6.2, 0.4, 3.1, True)
    side(ax, RIGHT, 8.8, 11.5, 3.1, False)
    ax.text(7.5, 1.75, f"GPIO{PINS['status_led']}: on-board LED\nRX0 / TX0: USB console\nGPIO12: left free", ha="center", color="white", fontsize=8, zorder=4)
    ax.text(0.4, 0.95, "Encoders are powered from 3V3 so their outputs never exceed 3.3 V (the ESP32 is not 5 V tolerant). Motor wires (red, white) go to the BTS7960, not here.",
            fontsize=8.6, color=C["muted"])
    ax.text(0.4, 0.6, "Which encoder wire is A and which is B is not confirmed [measure]: the bring-up test in docs/04 tells, and a swap is fixed in firmware (ENCODER_SIGN) or at the plug.",
            fontsize=8.6, color=C["muted"])
    ax.text(0.4, 0.25, "IS pins: the board's own resistor is 10 kOhm or 1 kOhm [measure]. The firmware assumes 1 kOhm in total: add 1.1 kOhm in parallel if the marking is 103.",
            fontsize=8.6, color=C["muted"])
    save(fig, "02-signals")


if __name__ == "__main__":
    power()
    signals()
    print("wrote", sorted(p.name for p in HERE.glob("0*.*")))
