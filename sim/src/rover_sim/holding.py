"""Standing on a slope with shorted motors, and wheels that turn without moving the robot.

Reference for `yaw_gap` in firmware/rover-core. Derived in docs/derivations/07-holding-and-slip.md.
"""
from __future__ import annotations

import math

import numpy as np

F = np.float32
G = 9.81


def motor_damping_nm_s(p) -> float:
    """Torque per wheel speed of a shorted motor, at the wheel: stall torque over no-load speed."""
    m = p.raw["motor"]
    return m["stall_torque_kgf_cm"] * 0.0980665 / (m["no_load_rpm"] * 2.0 * math.pi / 60.0)


def creep_mm_s(p, mass_kg: float, slope_deg: float, friction_nm: float) -> float:
    """How fast the robot creeps down a slope with its motors shorted. `friction_nm` is per wheel."""
    load = mass_kg * G * math.sin(math.radians(slope_deg)) * p.wheel_radius_m / 4.0
    return max(0.0, load - friction_nm) / motor_damping_nm_s(p) * p.wheel_radius_m * 1000.0


def friction_holds_deg(p, mass_kg: float, friction_nm: float) -> float:
    """The steepest slope that dry friction alone holds."""
    return math.degrees(math.asin(min(1.0, 4.0 * friction_nm / (p.wheel_radius_m * mass_kg * G))))


def yaw_gap(left_mm_s: float, right_mm_s: float, gyro_rad_s: float, track_m: float, factor_max: float) -> float:
    """How far the gyro is from every yaw rate these wheel speeds can mean, rad/s. Single precision."""
    wheels = (F(right_mm_s) - F(left_mm_s)) / F(1000) / F(track_m)
    least = wheels / F(factor_max)
    lo, hi, w = min(wheels, least), max(wheels, least), F(gyro_rad_s)
    return float(max(lo - w, w - hi, F(0)))
