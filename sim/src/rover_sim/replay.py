"""Replays a log through the estimators, exactly as the firmware runs them each tick."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .ekf import Ekf, EkfConfig, nees_pose
from .odometry import Calibration, Odometry


@dataclass
class Replay:
    enc: np.ndarray        # encoder-only pose per tick (x, y, theta)
    ekf: np.ndarray        # fused pose per tick
    nees: np.ndarray       # pose NEES of the fused estimate per tick


def gyro_bias(gyro: np.ndarray, dt: float, rest_s: float = 2.0) -> float:
    """Mean of the gyro over the rest at the start. Only the spin calibration uses this: the EKF
    estimates the bias itself."""
    n = max(1, round(rest_s / dt) - 5)
    return float(np.mean(gyro[:n]))


def side_deltas(counts: np.ndarray) -> np.ndarray:
    """Per-tick travel of the left and right side in counts: the mean of front and rear wheel."""
    d = np.diff(counts, axis=0, prepend=counts[:1])
    return np.stack([(d[:, 0] + d[:, 1]) / 2.0, (d[:, 2] + d[:, 3]) / 2.0], axis=1)


def run(p, log, cal: Calibration, cfg: EkfConfig | None = None, use_gyro: bool = True) -> Replay:
    counts, gyro, truth, _ = log.arrays()
    cfg = cfg or EkfConfig.from_params(p)
    odo, ekf = Odometry(cal), Ekf(cfg)
    enc, fused, nees = [], [], []
    still = 0
    moved = np.any(np.diff(counts, axis=0, prepend=counts[:1]) != 0, axis=1)
    for (dl, dr), g, tr, mv in zip(side_deltas(counts), gyro, truth, moved, strict=True):
        still = 0 if mv else still + 1
        odo.step(dl, dr)
        v, w = odo.twist(dl, dr, log.dt)
        ekf.predict(log.dt)
        ekf.update_encoders(float(v), float(w), at_rest=still >= p.speed_window_ticks, gyro_ok=use_gyro)
        if use_gyro:
            ekf.update_gyro(g / cal.gyro_scale)
        enc.append(odo.pose)
        fused.append(ekf.pose)
        nees.append(nees_pose(ekf, tr))
    return Replay(np.array(enc), np.array(fused), np.array(nees))


def closure(pose: np.ndarray, truth: np.ndarray) -> float:
    """Distance between where the estimate ends and where the robot really ended, metres."""
    return float(np.hypot(pose[-1, 0] - truth[-1, 0], pose[-1, 1] - truth[-1, 1]))
