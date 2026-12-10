"""A kinematic skid-steer rover with slip, encoder quantisation and a noisy gyro.

Not a dynamics simulator: it exists to produce the errors that make skid-steer odometry hard
(docs/derivations/01), so the calibration and the EKF can be designed and tested before the robot
exists. Every true value below is an assumption until the robot is measured.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .odometry import wrap


@dataclass(frozen=True)
class Truth:
    """What the real robot would be, unknown to the estimator."""

    radius_left_m: float = 0.0402        # tyres are never the nominal size, nor equal
    radius_right_m: float = 0.0398
    track_factor: float = 1.45           # effective track / geometric track on this floor
    track_factor_sigma: float = 0.05     # the floor is not uniform: slow random variation
    track_factor_corr_s: float = 1.5
    long_slip: float = 0.004             # fraction of forward travel lost
    lateral_creep: float = 0.01          # sideways travel per radian turned, in tracks, random sign
    front_rear_mismatch: float = 0.002   # the two wheels of a side do not turn exactly alike
    gyro_scale: float = 1.02
    gyro_bias_rad_s: float = math.radians(0.3)
    gyro_noise_rad_s: float = math.radians(0.08)
    gyro_bias_walk_rad_s_rt_s: float = math.radians(0.002)
    wheel_tau_s: float = 0.08


@dataclass
class Log:
    """What the firmware would publish on `odom_raw`, plus the ground truth of the simulator."""

    dt: float
    counts: list = field(default_factory=list)       # cumulative, [fl, rl, fr, rr]
    gyro: list = field(default_factory=list)         # rad/s, raw (bias and scale error included)
    truth: list = field(default_factory=list)        # (x, y, theta)
    twist: list = field(default_factory=list)        # true (v, omega)

    def arrays(self):
        return np.array(self.counts), np.array(self.gyro), np.array(self.truth), np.array(self.twist)


class Rover:
    def __init__(self, p, truth: Truth, seed: int):
        self.p, self.t, self.rng = p, truth, np.random.default_rng(seed)
        self.pose = np.zeros(3)
        self.wheel = np.zeros(2)                     # rim speed command followers, left and right (rad/s)
        self.angle = np.zeros(4)                     # wheel angles fl, rl, fr, rr (rad)
        self.chi_noise = 0.0
        self.bias = truth.gyro_bias_rad_s
        self.cpr = p.counts_per_wheel_rev

    def step(self, v_cmd: float, w_cmd: float, dt: float):
        """Advance by dt with body twist command (v, omega) as the speed loop would track it."""
        p, t, rng = self.p, self.t, self.rng
        # wheel speed commands from the nominal model (what the firmware believes)
        half = p.track_eff_nominal_m / 2.0
        target = np.array([v_cmd - w_cmd * half, v_cmd + w_cmd * half]) / p.wheel_radius_m
        self.wheel += (target - self.wheel) * (1.0 - math.exp(-dt / t.wheel_tau_s))
        # slowly varying effective track (Ornstein-Uhlenbeck)
        a = math.exp(-dt / t.track_factor_corr_s)
        self.chi_noise = a * self.chi_noise + math.sqrt(1 - a * a) * t.track_factor_sigma * rng.standard_normal()
        chi = t.track_factor * (1.0 + self.chi_noise)
        vl, vr = self.wheel[0] * t.radius_left_m, self.wheel[1] * t.radius_right_m
        v = (vl + vr) / 2.0 * (1.0 - t.long_slip)
        w = (vr - vl) / (chi * p.track_m)
        v_lat = t.lateral_creep * p.track_m * w * rng.standard_normal()
        th = self.pose[2] + w * dt / 2.0
        self.pose[0] += (v * math.cos(th) - v_lat * math.sin(th)) * dt
        self.pose[1] += (v * math.sin(th) + v_lat * math.cos(th)) * dt
        self.pose[2] = wrap(float(self.pose[2] + w * dt))
        m = t.front_rear_mismatch
        self.angle += np.array([self.wheel[0] * (1 + m), self.wheel[0] * (1 - m),
                                self.wheel[1] * (1 - m), self.wheel[1] * (1 + m)]) * dt
        self.bias += t.gyro_bias_walk_rad_s_rt_s * math.sqrt(dt) * rng.standard_normal()
        gyro = w * t.gyro_scale + self.bias + t.gyro_noise_rad_s * rng.standard_normal()
        counts = np.floor(self.angle * self.cpr / (2.0 * math.pi)).astype(int)
        return counts, gyro, (v, w)


def drive(p, truth: Truth, plan: list[tuple], seed: int, speed: float = 0.3, turn_rate: float = 1.0,
          rest_s: float = 2.0) -> Log:
    """Drive a list of ("go", metres) and ("turn", radians) moves the way a person with a phone
    follows tape on the floor: looking at where the robot really is, not at its odometry.
    The robot rests for `rest_s` first, so the gyro bias can be measured."""
    rover, log, dt = Rover(p, truth, seed), Log(p.tick_s), p.tick_s

    def record(v_cmd, w_cmd):
        counts, gyro, twist = rover.step(v_cmd, w_cmd, dt)
        log.counts.append(counts)
        log.gyro.append(gyro)
        log.truth.append(tuple(rover.pose))
        log.twist.append(twist)

    for _ in range(round(rest_s / dt)):
        record(0.0, 0.0)
    heading = 0.0
    for kind, amount in plan:
        if kind == "go":
            start = rover.pose[:2].copy()
            aim = np.array([math.cos(heading), math.sin(heading)])
            for _ in range(200000):
                along = float((rover.pose[:2] - start) @ aim)
                left = amount - along
                if left <= 0.002:
                    break
                cross = float((rover.pose[:2] - start) @ np.array([-aim[1], aim[0]]))
                steer = -2.0 * cross - 2.5 * wrap(float(rover.pose[2]) - heading)
                record(min(speed, 0.05 + 1.5 * left), float(np.clip(steer, -0.6, 0.6)))
        else:
            heading = wrap(heading + amount)
            for _ in range(200000):
                err = wrap(heading - float(rover.pose[2]))
                if abs(err) < 0.004:
                    break
                record(0.0, float(np.clip(4.0 * err, -turn_rate, turn_rate)))
        for _ in range(round(0.4 / dt)):
            record(0.0, 0.0)
    return log


def square(side_m: float, ccw: bool) -> list[tuple]:
    turn = math.pi / 2 if ccw else -math.pi / 2
    return [step for _ in range(4) for step in (("go", side_m), ("turn", turn))]
