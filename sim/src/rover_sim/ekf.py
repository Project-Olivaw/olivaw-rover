"""The odometry EKF: state (x, y, theta, v, omega, gyro bias), encoders and gyro z as scalar updates.

Reference implementation for firmware/rover-ekf, in single precision like the firmware. The two are
pinned by the shared fixture fixtures/ekf.json (they agree to rounding: 1e-4 on every state).
Derived in docs/derivations/02-ekf.md.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .odometry import wrap

F = np.float32
N = 6
X, Y, TH, V, W, B = range(N)


@dataclass(frozen=True)
class EkfConfig:
    accel_noise_m_s2: float
    alpha_noise_rad_s2: float
    slip_noise_m_rt_s: float
    gyro_bias_sigma0_rad_s: float
    gyro_bias_walk_rad_s_rt_s: float
    enc_v_sigma_m_s: float
    enc_w_sigma_rad_s: float
    enc_w_slip_factor: float
    enc_w_rest_sigma_rad_s: float
    gyro_sigma_rad_s: float

    @staticmethod
    def from_params(p) -> EkfConfig:
        return EkfConfig(**p.raw["ekf"])


class Ekf:
    def __init__(self, cfg: EkfConfig):
        self.cfg = cfg
        self.x = np.zeros(N, dtype=F)
        self.P = np.zeros((N, N), dtype=F)
        for i, s in ((X, 1e-3), (Y, 1e-3), (TH, 1e-3), (V, 1e-2), (W, 1e-2), (B, cfg.gyro_bias_sigma0_rad_s)):
            self.P[i, i] = F(s) * F(s)

    def predict(self, dt: float) -> None:
        """Constant twist over dt, midpoint heading; the bias is a random walk."""
        dt = F(dt)
        x, c = self.x, self.cfg
        mid = x[TH] + F(0.5) * x[W] * dt
        cs, sn = F(math.cos(mid)), F(math.sin(mid))
        Fm = np.eye(N, dtype=F)
        Fm[X, TH] = -x[V] * dt * sn
        Fm[X, V] = dt * cs
        Fm[X, W] = F(-0.5) * x[V] * dt * dt * sn
        Fm[Y, TH] = x[V] * dt * cs
        Fm[Y, V] = dt * sn
        Fm[Y, W] = F(0.5) * x[V] * dt * dt * cs
        Fm[TH, W] = dt
        x[X] = x[X] + x[V] * dt * cs
        x[Y] = x[Y] + x[V] * dt * sn
        x[TH] = wrap(x[TH] + x[W] * dt)
        Pn = (Fm @ self.P @ Fm.T).astype(F)
        slip = F(c.slip_noise_m_rt_s) * F(c.slip_noise_m_rt_s) * dt
        Pn[X, X] = Pn[X, X] + slip
        Pn[Y, Y] = Pn[Y, Y] + slip
        qa = F(c.accel_noise_m_s2) * dt
        qw = F(c.alpha_noise_rad_s2) * dt
        Pn[V, V] = Pn[V, V] + qa * qa
        Pn[W, W] = Pn[W, W] + qw * qw
        Pn[B, B] = Pn[B, B] + F(c.gyro_bias_walk_rad_s_rt_s) * F(c.gyro_bias_walk_rad_s_rt_s) * dt
        self.P = Pn

    def update(self, h: np.ndarray, z: float, r: float) -> float:
        """One scalar measurement z = h . x + noise of variance r. Returns the normalised innovation squared."""
        h = h.astype(F)
        y = F(z) - F(h @ self.x)
        ph = (self.P @ h).astype(F)
        s = F(h @ ph) + F(r)
        k = (ph / s).astype(F)
        self.x = (self.x + k * y).astype(F)
        P = (self.P - np.outer(k, ph)).astype(F)
        self.P = ((P + P.T) * F(0.5)).astype(F)
        self.x[TH] = wrap(self.x[TH])
        return float(y * y / s)

    def update_encoders(self, v_enc: float, w_enc: float, at_rest: bool = False, gyro_ok: bool = True) -> None:
        """Speed always. Yaw rate only when it can be trusted: at rest (no wheel moved for a whole
        speed window, so it is zero) or when there is no gyro. While the robot moves with a healthy
        gyro the encoder yaw rate is left out: its slip error is not white and would be absorbed
        into the gyro bias (docs/derivations/02-ekf.md)."""
        c = self.cfg
        self.update(_unit(V), v_enc, c.enc_v_sigma_m_s**2)
        if at_rest:
            r_w = F(c.enc_w_rest_sigma_rad_s) * F(c.enc_w_rest_sigma_rad_s)
        elif gyro_ok:
            return
        else:
            slip = F(c.enc_w_slip_factor) * F(abs(w_enc))
            r_w = F(c.enc_w_sigma_rad_s) * F(c.enc_w_sigma_rad_s) + slip * slip
        self.update(_unit(W), w_enc, float(r_w))

    def update_gyro(self, w_gyro: float) -> None:
        """The gyro reads omega plus its bias."""
        h = _unit(W)
        h[B] = 1
        self.update(h, w_gyro, self.cfg.gyro_sigma_rad_s**2)

    @property
    def pose(self) -> tuple[float, float, float]:
        return float(self.x[X]), float(self.x[Y]), float(self.x[TH])


def _unit(i: int) -> np.ndarray:
    h = np.zeros(N, dtype=F)
    h[i] = 1
    return h


def nees_pose(ekf: Ekf, truth: tuple[float, float, float]) -> float:
    """Normalised estimation error squared of the pose (3 degrees of freedom)."""
    e = np.array([ekf.x[X] - truth[0], ekf.x[Y] - truth[1], wrap(float(ekf.x[TH]) - truth[2])], dtype=np.float64)
    P = ekf.P[:3, :3].astype(np.float64)
    return float(e @ np.linalg.solve(P, e))
