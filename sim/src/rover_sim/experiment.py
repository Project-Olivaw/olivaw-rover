"""The square test: closure error on a 4 x 4 m square with and without gyro fusion."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import replay
from .model import Truth, drive, square
from .odometry import Calibration


@dataclass
class SquareResult:
    closure_enc_m: np.ndarray       # per run
    closure_ekf_m: np.ndarray
    nees_mean: float                # time and run average of the pose NEES (3 degrees of freedom)
    nees_band: tuple[float, float]  # two-sided 95 percent band for that average
    sample: tuple                   # (truth, enc, ekf) of the first run, for the plot


def chi2_band(dof: int, n: int) -> tuple[float, float]:
    """95 percent band for the mean of n independent chi-square(dof) values (Wilson-Hilferty)."""
    k = dof * n
    lo = k * (1 - 2 / (9 * k) - 1.96 * (2 / (9 * k)) ** 0.5) ** 3
    hi = k * (1 - 2 / (9 * k) + 1.96 * (2 / (9 * k)) ** 0.5) ** 3
    return lo / n, hi / n


def square_test(p, truth: Truth, cal: Calibration, seed: int = 100, side_m: float = 4.0, runs: int = 10) -> SquareResult:
    enc, ekf, nees_end, sample = [], [], [], None
    for i in range(runs):
        log = drive(p, truth, square(side_m, ccw=i % 2 == 0), seed + i)
        r = replay.run(p, log, cal)
        tr = np.array(log.truth)
        enc.append(replay.closure(r.enc, tr))
        ekf.append(replay.closure(r.ekf, tr))
        nees_end.append(r.nees[-1])
        if sample is None:
            sample = (tr, r.enc, r.ekf)
    return SquareResult(np.array(enc), np.array(ekf), float(np.mean(nees_end)), chi2_band(3, runs), sample)
