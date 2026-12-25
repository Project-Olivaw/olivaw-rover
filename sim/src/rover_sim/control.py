"""The wheel-speed loop: motor model, PI design and the discrete controller.

Reference for firmware/rover-control. The gains are computed here from hardware/params.toml and
exported to firmware/rover-params by codegen.py: they are never typed twice. Derived in
docs/derivations/04-wheel-speed-pi.md.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

F = np.float32
DUTY_MAX = 1000.0


@dataclass(frozen=True)
class PiGains:
    """Units: speed in mm/s, output in per-mille of full duty."""

    kff_permille_per_mm_s: float
    kp_permille_per_mm_s: float
    ki_permille_per_mm: float       # per (mm/s) per second
    ref_alpha: float                # per tick: how fast the reference model follows the target

    def as_dict(self) -> dict:
        return {k: round(v, 6) for k, v in self.__dict__.items()}


def design(p) -> PiGains:
    """Pole-zero cancellation: integral time = motor time constant, closed loop = first order."""
    gain_mm_s_per_permille = p.motor_gain_m_s * 1000.0 / DUTY_MAX
    kp = p.motor_tau_s / (gain_mm_s_per_permille * p.closed_loop_tau_s)
    ki = 1.0 / (gain_mm_s_per_permille * p.closed_loop_tau_s)
    return PiGains(1.0 / gain_mm_s_per_permille, kp, ki, 1.0 - math.exp(-p.tick_s / p.motor_tau_s))


class SpeedPi:
    """Feed-forward plus PI with conditional integration (anti-windup), single precision.
    The PI corrects the error against a model of the motor following the target, not against the
    raw target: a step does not wind the integral up while the motor is still on its way."""

    def __init__(self, g: PiGains, dt: float, limit_permille: float = DUTY_MAX):
        self.kff, self.kp, self.ki = F(g.kff_permille_per_mm_s), F(g.kp_permille_per_mm_s), F(g.ki_permille_per_mm)
        self.alpha = F(g.ref_alpha)
        self.dt, self.limit, self.integral, self.model = F(dt), F(limit_permille), F(0), F(0)
        self.correction = F(0)          # what the last tick added to the feed-forward

    def reset(self) -> None:
        self.integral, self.model, self.correction = F(0), F(0), F(0)

    def step(self, target_mm_s: float, measured_mm_s: float) -> float:
        target, measured = F(target_mm_s), F(measured_mm_s)
        self.model = self.model + (target - self.model) * self.alpha
        err = self.model - measured
        self.correction = self.kp * err + self.integral
        unsat = self.kff * target + self.correction
        out = min(max(unsat, -self.limit), self.limit)
        pushing_out = (unsat > self.limit and err > 0) or (unsat < -self.limit and err < 0)
        if not pushing_out:
            self.integral = self.integral + self.ki * err * self.dt
        if target == 0 and abs(float(measured)) < 1.0:
            self.integral = F(0)        # at rest: no creeping on a stale integral
        return float(out)


def speed_share(targets_mm_s, sides, floor: float) -> float:
    """The share of both targets that the weaker side can still give: feed-forward plus its last
    correction just fits the duty limit. One share for both keeps the shape of the path."""
    share = F(1)
    for target, pi in zip(targets_mm_s, sides, strict=True):
        need = pi.kff * abs(F(target))
        if need > 0:
            share = min(share, (pi.limit - np.copysign(F(1), F(target)) * pi.correction) / need)
    return float(max(share, F(floor)))


class Motor:
    """First order from duty to rim speed, with a deadband and a load that scales the gain."""

    def __init__(self, gain_mm_s: float, tau_s: float, deadband_permille: float = 0.0, load: float = 1.0):
        self.gain, self.tau, self.deadband, self.load = gain_mm_s, tau_s, deadband_permille, load
        self.speed = 0.0

    def step(self, duty_permille: float, dt: float) -> float:
        duty = float(np.clip(duty_permille, -DUTY_MAX, DUTY_MAX))
        if abs(duty) < self.deadband:
            duty = 0.0
        steady = self.gain * self.load * duty / DUTY_MAX
        self.speed += (steady - self.speed) * (1.0 - np.exp(-dt / self.tau))
        return self.speed


def step_response(p, target_mm_s: float = 300.0, seconds: float = 1.5, load: float = 0.8, deadband: float = 80.0):
    """Closed loop on a motor that is 20 percent slower than the model and has a deadband."""
    pi = SpeedPi(design(p), p.tick_s)
    motor = Motor(p.motor_gain_m_s * 1000.0, p.motor_tau_s, deadband, load)
    t, ref, speed, duty = [], [], [], []
    n = round(seconds / p.tick_s)
    for k in range(n):
        target = target_mm_s if k * p.tick_s >= 0.1 else 0.0
        u = pi.step(target, motor.speed)
        motor.step(u, p.tick_s)
        t.append(k * p.tick_s)
        ref.append(target)
        speed.append(motor.speed)
        duty.append(u)
    return np.array(t), np.array(ref), np.array(speed), np.array(duty)
