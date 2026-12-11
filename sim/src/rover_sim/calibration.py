"""Odometry calibration from data: straight line, spin on the spot, then the UMBmark square.

Every formula is derived in docs/derivations/03-calibration-umbmark.md for a robot that a person
drives along tape (the true path closes; the odometry does not).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from .model import Truth, drive, square
from .odometry import Calibration, Odometry
from .replay import gyro_bias, side_deltas


def encoder_end(log, cal: Calibration) -> np.ndarray:
    """Where encoder-only odometry believes the run ended, minus where it really ended (x, y, theta)."""
    odo = Odometry(cal)
    for dl, dr in side_deltas(np.array(log.counts)):
        odo.step(dl, dr)
    end = np.array(log.truth[-1])
    return np.array(odo.pose) - end


def from_straight(log, cal: Calibration, true_distance_m: float) -> Calibration:
    """Step 1: scale both sides so the measured distance comes out right."""
    counts = np.array(log.counts)
    travelled = counts[-1] - counts[0]
    mean_counts = float(np.mean(travelled))
    scale = true_distance_m / (mean_counts * (cal.m_per_count_left + cal.m_per_count_right) / 2.0)
    return replace(cal, m_per_count_left=cal.m_per_count_left * scale, m_per_count_right=cal.m_per_count_right * scale)


def from_spin(log, cal: Calibration, true_angle_rad: float) -> Calibration:
    """Step 2: effective track from the encoders and gyro scale, against a counted number of turns."""
    counts, gyro = np.array(log.counts), np.array(log.gyro)
    d = counts[-1] - counts[0]
    left = (d[0] + d[1]) / 2.0 * cal.m_per_count_left
    right = (d[2] + d[3]) / 2.0 * cal.m_per_count_right
    track = (right - left) / true_angle_rad
    integrated = float(np.sum(gyro - gyro_bias(gyro, log.dt)) * log.dt)
    return replace(cal, track_eff_m=track, gyro_scale=integrated / true_angle_rad)


@dataclass(frozen=True)
class Umbmark:
    """Centres of gravity of the return errors, and what they say about the parameters."""

    cw: np.ndarray             # per-run (x, y) errors, clockwise
    ccw: np.ndarray
    turn_excess_rad: float     # a: odometry over-turns each corner by this
    leg_drift_rad: float       # b: odometry bends each straight leg by this
    e_max_syst_m: float        # Borenstein and Feng's measure of systematic error
    spread_m: float            # standard deviation around the centres: the non-systematic part


def umbmark(cw: np.ndarray, ccw: np.ndarray, side_m: float) -> Umbmark:
    c_cw, c_ccw = cw.mean(axis=0), ccw.mean(axis=0)
    a = ((c_cw[0] + c_ccw[0]) + (c_cw[1] - c_ccw[1])) / (8.0 * side_m)
    b = ((c_ccw[0] - c_cw[0]) - (c_cw[1] + c_ccw[1])) / (8.0 * side_m)
    spread = float(np.sqrt((np.var(cw, axis=0).sum() + np.var(ccw, axis=0).sum()) / 2.0))
    return Umbmark(cw, ccw, float(a), float(b), float(max(np.hypot(*c_cw), np.hypot(*c_ccw))), spread)


def correct(cal: Calibration, u: Umbmark, side_m: float) -> Calibration:
    """Step 3: fold the UMBmark result into the parameters."""
    k = u.leg_drift_rad * cal.track_eff_m / side_m
    ed = (1.0 - k / 2.0) / (1.0 + k / 2.0)                # right / left ratio that makes a leg straight
    return replace(
        cal,
        m_per_count_left=cal.m_per_count_left * 2.0 / (1.0 + ed),
        m_per_count_right=cal.m_per_count_right * 2.0 * ed / (1.0 + ed),
        track_eff_m=cal.track_eff_m * (1.0 + 2.0 * u.turn_excess_rad / math.pi),
    )


def return_errors(logs, cal: Calibration) -> np.ndarray:
    return np.array([encoder_end(log, cal)[:2] for log in logs])


@dataclass
class Report:
    stages: list            # (name, Calibration, Umbmark)
    logs_cw: list
    logs_ccw: list


def procedure(p, truth: Truth, seed: int = 1, side_m: float = 4.0, runs: int = 5, iterations: int = 2) -> Report:
    """The whole calibration, run in the simulator: the same steps as docs/05-odometry-calibration.md."""
    nominal = Calibration.nominal(p)
    straight = drive(p, truth, [("go", side_m)], seed)
    true_d = float(np.hypot(*np.array(straight.truth[-1])[:2]))        # the tape measure
    spin = drive(p, truth, [("turn", math.pi / 2)] * 40, seed + 1, turn_rate=1.2)   # 10 turns, counted
    cal1 = from_spin(spin, from_straight(straight, nominal, true_d), 20.0 * math.pi)
    cw = [drive(p, truth, square(side_m, False), seed + 10 + i) for i in range(runs)]
    ccw = [drive(p, truth, square(side_m, True), seed + 20 + i) for i in range(runs)]
    stages = []
    for name, cal in (("nominal", nominal), ("straight + spin", cal1)):
        stages.append((name, cal, umbmark(return_errors(cw, cal), return_errors(ccw, cal), side_m)))
    cal = cal1
    for _ in range(iterations):
        cal = correct(cal, umbmark(return_errors(cw, cal), return_errors(ccw, cal), side_m), side_m)
    stages.append(("UMBmark", cal, umbmark(return_errors(cw, cal), return_errors(ccw, cal), side_m)))
    return Report(stages, cw, ccw)
