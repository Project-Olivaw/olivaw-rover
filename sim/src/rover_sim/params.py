"""Reads hardware/params.toml, the single source of truth, and derives what the maths needs."""
from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PARAMS_TOML = ROOT / "hardware" / "params.toml"
FIXTURES = ROOT / "fixtures"


@dataclass(frozen=True)
class Params:
    """The numbers the simulator and the firmware share. SI units unless the name says otherwise."""

    raw: dict
    wheel_radius_m: float
    track_m: float
    calibration: dict
    counts_per_wheel_rev: float
    max_speed_m_s: float
    tick_s: float
    speed_window_ticks: int
    motor_gain_m_s: float          # wheel rim speed at full duty and rated voltage, no load
    motor_tau_s: float
    closed_loop_tau_s: float

    @property
    def m_per_count(self) -> float:
        return 2.0 * math.pi * self.wheel_radius_m / self.counts_per_wheel_rev

    @property
    def track_eff_nominal_m(self) -> float:
        """The geometric track: the starting point before any calibration."""
        return self.track_m


def load(path: Path = PARAMS_TOML) -> Params:
    raw = tomllib.loads(path.read_text())
    d, m, c = raw["drive"], raw["motor"], raw["control"]
    radius = d["wheel_diameter_mm"] / 2000.0
    return Params(
        raw=raw,
        wheel_radius_m=radius,
        track_m=d["track_mm"] / 1000.0,
        calibration=raw["calibration"],
        counts_per_wheel_rev=m["encoder_ppr_motor"] * 4 * m["gear_ratio"],
        max_speed_m_s=d["max_speed_mm_s"] / 1000.0,
        tick_s=1.0 / c["tick_hz"],
        speed_window_ticks=c["speed_window_ticks"],
        motor_gain_m_s=m["no_load_rpm"] / 60.0 * 2.0 * math.pi * radius,
        motor_tau_s=m["time_constant_s"],
        closed_loop_tau_s=c["closed_loop_time_constant_s"],
    )
