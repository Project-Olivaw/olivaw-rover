"""Skid-steer dead reckoning from wheel travel. The reference for firmware/rover-odometry.

The model and every symbol are derived in docs/derivations/01-skid-steer-odometry.md.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

F = np.float32


def wrap(angle):
    """Angle in (-pi, pi], in the type it came in."""
    two_pi = type(angle)(2.0 * math.pi)
    pi = type(angle)(math.pi)
    while angle > pi:
        angle -= two_pi
    while angle <= -pi:
        angle += two_pi
    return angle


@dataclass(frozen=True)
class Calibration:
    """What the calibration procedure estimates (docs/derivations/03)."""

    m_per_count_left: float
    m_per_count_right: float
    track_eff_m: float
    gyro_scale: float = 1.0

    @staticmethod
    def nominal(p) -> Calibration:
        return Calibration(p.m_per_count, p.m_per_count, p.track_eff_nominal_m, 1.0)


class Odometry:
    """Pose from the travel of the two sides, single precision like the firmware."""

    def __init__(self, cal: Calibration):
        self.cal = cal
        self.x, self.y, self.theta = F(0), F(0), F(0)

    def twist(self, d_left_counts: float, d_right_counts: float, dt: float) -> tuple[np.float32, np.float32]:
        """(v, omega) the encoders report for one tick. Counts are the mean of the two wheels of a side."""
        dl = F(d_left_counts) * F(self.cal.m_per_count_left)
        dr = F(d_right_counts) * F(self.cal.m_per_count_right)
        return (dr + dl) / F(2) / F(dt), (dr - dl) / F(self.cal.track_eff_m) / F(dt)

    def step(self, d_left_counts: float, d_right_counts: float) -> None:
        """Advance by one tick of wheel travel (midpoint rule: exact for a circular arc to second order)."""
        dl = F(d_left_counts) * F(self.cal.m_per_count_left)
        dr = F(d_right_counts) * F(self.cal.m_per_count_right)
        ds = (dr + dl) / F(2)
        dth = (dr - dl) / F(self.cal.track_eff_m)
        mid = self.theta + dth / F(2)
        self.x = self.x + ds * F(math.cos(mid))
        self.y = self.y + ds * F(math.sin(mid))
        self.theta = wrap(self.theta + dth)

    @property
    def pose(self) -> tuple[float, float, float]:
        return float(self.x), float(self.y), float(self.theta)
