"""The rover's extra wire frames, mirrored from firmware/rover-proto (docs/protocol.md)."""
from __future__ import annotations

import struct

ODOM_VERSION = 1
ODOM_LEN = 20
HEALTH_VERSION = 1
HEALTH_LEN = 16

# odometry flags
FUSED, MOVING, AT_REST = 1, 2, 4
# fault bits (health frame)
STALL, OVERCURRENT, ENCODER_FAULT, IMU_FAULT, COMPUTE_BATTERY_LOW, SLIP = 1, 2, 4, 8, 16, 32


def encode_odom(flags: int, t_ms: int, x_mm: int, y_mm: int, heading_e4rad: int, v_mm_s: int, omega_mrad_s: int) -> bytes:
    return struct.pack("<BBIiihhh", ODOM_VERSION, flags, t_ms, x_mm, y_mm, heading_e4rad, v_mm_s, omega_mrad_s)


def decode_odom(b: bytes) -> dict:
    v, flags, t, x, y, h, sp, om = struct.unpack("<BBIiihhh", b[:ODOM_LEN])
    if v != ODOM_VERSION:
        raise ValueError(f"unsupported odometry frame version {v}")
    return dict(flags=flags, t_ms=t, x_mm=x, y_mm=y, heading_e4rad=h, v_mm_s=sp, omega_mrad_s=om)


def encode_health(
    faults: int, compute_battery_mv: int, current_ma: tuple[int, int], wheel_mm_s: tuple[int, int, int, int]
) -> bytes:
    return struct.pack("<BBHHH4h", HEALTH_VERSION, faults, compute_battery_mv, *current_ma, *wheel_mm_s)


def decode_health(b: bytes) -> dict:
    v, faults, mv, cl, cr, *wheels = struct.unpack("<BBHHH4h", b[:HEALTH_LEN])
    if v != HEALTH_VERSION:
        raise ValueError(f"unsupported health frame version {v}")
    return dict(faults=faults, compute_battery_mv=mv, current_ma=[cl, cr], wheel_mm_s=wheels)
