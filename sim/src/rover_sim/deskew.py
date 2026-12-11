"""Scan deskew: move every lidar point into the robot frame at the end of the rotation.

Reference for firmware/rover-deskew, in the lidar's wire units (angle in 1/64 degree clockwise,
distance in 1/4 mm). Derived in docs/derivations/05-scan-deskew.md.
"""
from __future__ import annotations

import math

import numpy as np

F = np.float32
Q6_PER_REV = 360 * 64


def deskew_point(
    angle_q6: int, dist_q2: int, v_m_s: float, w_rad_s: float, period_s: float, start_q6: int = 0
) -> tuple[int, int]:
    """One point measured when the beam was at `angle_q6` of a clockwise rotation that started at
    `start_q6` (the angle of the first point of the frame)."""
    if dist_q2 == 0:
        return angle_q6, 0
    swept = (angle_q6 - start_q6) % Q6_PER_REV
    age = F(period_s) * (F(1) - F(swept) / F(Q6_PER_REV))          # seconds before the rotation ended
    phi = -F(angle_q6) * F(math.pi / (180.0 * 64.0))               # counter-clockwise radians
    r = F(dist_q2) * F(0.00025)
    px, py = r * F(math.cos(phi)), r * F(math.sin(phi))
    dth = F(w_rad_s) * age
    half = dth / F(2)
    tx, ty = F(v_m_s) * age * F(math.cos(half)), F(v_m_s) * age * F(math.sin(half))
    qx, qy = px - tx, py - ty
    c, s = F(math.cos(dth)), F(math.sin(dth))
    ex, ey = c * qx + s * qy, -s * qx + c * qy                      # rotate by -dth
    dist = F(math.sqrt(ex * ex + ey * ey))
    ang = -F(math.atan2(ey, ex)) * F(180.0 * 64.0 / math.pi)
    a = round(float(ang)) % Q6_PER_REV
    return a, min(65535, round(float(dist) * 4000.0))


def deskew(
    points: list[tuple[int, int]], v_m_s: float, w_rad_s: float, period_s: float, start_q6: int = 0
) -> list[tuple[int, int]]:
    return [deskew_point(a, d, v_m_s, w_rad_s, period_s, start_q6) for a, d in points]


def scan_of_room(half_m: float, pose_at, period_s: float, n: int = 360) -> list[tuple[int, int]]:
    """A square room of half-width `half_m` centred on the origin, scanned by a moving robot.
    `pose_at(t)` gives the true (x, y, theta) at time t in [0, period]."""
    pts = []
    for i in range(n):
        frac = i / n
        x, y, th = pose_at(frac * period_s)
        ray = th - frac * 2.0 * math.pi                           # clockwise sweep
        cx, cy = math.cos(ray), math.sin(ray)
        tx = (half_m - x) / cx if cx > 0 else (-half_m - x) / cx if cx < 0 else math.inf
        ty = (half_m - y) / cy if cy > 0 else (-half_m - y) / cy if cy < 0 else math.inf
        pts.append((round(frac * Q6_PER_REV) % Q6_PER_REV, round(min(tx, ty) * 4000.0)))
    return pts


def to_xy(points: list[tuple[int, int]]) -> np.ndarray:
    a = np.array([p[0] for p in points]) * math.pi / (180.0 * 64.0)
    r = np.array([p[1] for p in points]) / 4000.0
    return np.stack([r * np.cos(a), -r * np.sin(a)], axis=1)
