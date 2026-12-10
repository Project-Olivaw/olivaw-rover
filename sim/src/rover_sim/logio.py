"""Logs of the `odom_raw` topic as JSON lines: what the real robot records and the simulator can fake.

One line per sample: {"t_ms": 1200, "counts": [fl, rl, fr, rr], "gyro_yaw_e4rad": 31416}
`counts` are cumulative quadrature counts; `gyro_yaw_e4rad` is the raw gyro z integrated on the
robot (no bias removed, no scale applied), in 1e-4 rad.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .model import Log


def write_jsonl(log: Log, path: Path, every: int = 5) -> None:
    """Decimate a simulator log to the rate the firmware publishes (10 Hz at every = 5)."""
    yaw = np.cumsum(np.array(log.gyro) * log.dt)
    with path.open("w") as f:
        for k in range(0, len(log.counts), every):
            f.write(json.dumps({"t_ms": round(k * log.dt * 1000), "counts": [int(c) for c in log.counts[k]],
                                "gyro_yaw_e4rad": round(float(yaw[k]) * 1e4)}) + "\n")


def read_jsonl(path: Path, end_pose: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> Log:
    """A log the calibration can use. `end_pose` is where the robot really stopped relative to its
    start (x, y in metres, heading in radians), measured with a tape; zero if it returned to the mark."""
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    t = np.array([r["t_ms"] for r in rows]) / 1000.0
    dt = float(np.median(np.diff(t)))
    yaw = np.array([r["gyro_yaw_e4rad"] for r in rows]) * 1e-4
    log = Log(dt)
    log.counts = [np.array(r["counts"]) for r in rows]
    log.gyro = list(np.diff(yaw, prepend=yaw[0]) / dt)
    log.truth = [(0.0, 0.0, 0.0)] * (len(rows) - 1) + [tuple(end_pose)]
    log.twist = [(0.0, 0.0)] * len(rows)
    return log
