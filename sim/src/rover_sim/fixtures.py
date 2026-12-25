"""Writes fixtures/*.json: numbers both the Python reference and the Rust crates are tested against."""
from __future__ import annotations

import json
import math

import numpy as np

from . import control, deskew, holding, proto, quadrature, replay
from .ekf import Ekf, EkfConfig
from .model import Truth, drive
from .odometry import Calibration, Odometry
from .params import FIXTURES, Params


def _r(x, nd=7):
    return round(float(x), nd)


def quadrature_fixture(p: Params) -> dict:
    rng = np.random.default_rng(7)
    fwd = [0, 2, 3, 1]
    seqs = []
    for name, steps in (("forward", [1] * 40), ("reverse", [-1] * 23), ("mixed", list(rng.choice([-1, 0, 1], 120))),
                        ("missed edges", [1, 1, 2, 1, -1, 2, 2, 1])):
        idx, states = 0, [0]
        for s in steps:
            idx = (idx + int(s)) % 4
            states.append(fwd[idx])
        count, errors = quadrature.decode(states)
        seqs.append(dict(name=name, states=states, count=count, errors=errors))
    deltas = [dict(prev=a, curr=b, limit=16384, delta=quadrature.counter_delta(a, b, 16384))
              for a, b in ((0, 89), (16380, 5), (-16380, -5), (5, -5), (-3, 90), (8000, 8191), (16383, 0), (-16383, 0))]
    ws = quadrature.WheelSpeed(p.speed_window_ticks, p.m_per_count, p.tick_s)
    pushes = [0, 10, 20, 30, 33, 33, 34, 33, 0, 0, 0, 0, -12]
    speed = [dict(delta=d, mm_s=_r(ws.push(d) * 1000.0, 4)) for d in pushes]
    return dict(sequences=seqs, counter_deltas=deltas,
                wheel_speed=dict(window=p.speed_window_ticks, um_per_count=_r(p.m_per_count * 1e6, 5),
                                 tick_ms=round(p.tick_s * 1000), samples=speed))


def _short_log(p: Params):
    return drive(p, Truth(), [("go", 1.0), ("turn", math.pi / 2), ("go", 0.5)], seed=3, rest_s=1.0)


def odometry_fixture(p: Params) -> dict:
    cal = Calibration(p.m_per_count * 1.004, p.m_per_count * 0.996, 0.27)
    log = _short_log(p)
    odo, steps, checks = Odometry(cal), [], []
    for k, (dl, dr) in enumerate(replay.side_deltas(np.array(log.counts))):
        odo.step(dl, dr)
        steps.append([float(dl), float(dr)])
        if k % 25 == 24:
            v, w = odo.twist(dl, dr, log.dt)
            checks.append(dict(k=k, pose=[_r(v_) for v_ in odo.pose], v=_r(v), w=_r(w)))
    return dict(m_per_count_left=cal.m_per_count_left, m_per_count_right=cal.m_per_count_right,
                track_eff_m=cal.track_eff_m, dt=log.dt, steps=steps, checks=checks)


def ekf_fixture(p: Params) -> dict:
    cfg = EkfConfig.from_params(p)
    cal = Calibration(p.m_per_count * 1.004, p.m_per_count * 0.996, 0.27, 1.02)
    log = _short_log(p)
    counts, gyro = np.array(log.counts), np.array(log.gyro)
    moved = np.any(np.diff(counts, axis=0, prepend=counts[:1]) != 0, axis=1)
    odo, ekf, steps, checks, still = Odometry(cal), Ekf(cfg), [], [], 0
    for k, ((dl, dr), g, mv) in enumerate(zip(replay.side_deltas(counts), gyro, moved, strict=True)):
        still = 0 if mv else still + 1
        v, w = odo.twist(dl, dr, log.dt)
        gyro_ok = not (300 <= k < 340)                       # a short gyro outage exercises the fallback
        at_rest = still >= p.speed_window_ticks
        z = float(np.float32(g / cal.gyro_scale))
        ekf.predict(log.dt)
        ekf.update_encoders(float(v), float(w), at_rest=at_rest, gyro_ok=gyro_ok)
        if gyro_ok:
            ekf.update_gyro(z)
        steps.append([float(v), float(w), 1 if at_rest else 0, z if gyro_ok else None])
        if k % 20 == 19:
            checks.append(dict(k=k, x=[_r(v_) for v_ in ekf.x], p_diag=[float(f"{v_:.6e}") for v_ in np.diag(ekf.P)]))
    return dict(config=cfg.__dict__, dt=log.dt, steps=steps, checks=checks)


def pi_fixture(p: Params) -> dict:
    g = control.design(p)
    pi = control.SpeedPi(g, p.tick_s)
    motor = control.Motor(p.motor_gain_m_s * 1000.0, p.motor_tau_s, 80.0, 0.8)
    rows = []
    for k in range(120):
        target = 0.0 if k < 5 else 300.0 if k < 60 else 2000.0 if k < 90 else 0.0     # 2000: saturates
        measured = round(motor.speed, 3)
        u = pi.step(target, measured)
        motor.step(u, p.tick_s)
        rows.append([target, measured, _r(u, 3)])
    return dict(gains=g.as_dict(), dt=p.tick_s, limit_permille=1000.0, rows=rows)


def share_fixture(p: Params) -> dict:
    """Both sides on a pack at 10.5 V: a curve, a straight run, a turn on the spot, a curve in reverse."""
    c = p.raw["control"]
    volts = 10.5 / p.raw["motor"]["rated_voltage_v"]
    sides = [control.SpeedPi(control.design(p), p.tick_s) for _ in range(2)]
    motors = [control.Motor(p.motor_gain_m_s * 1000.0 * volts, p.motor_tau_s, 80.0, load) for load in (0.95, 0.9)]
    rows = []
    for k in range(240):
        targets = ((400.0, 500.0), (500.0, 500.0), (-500.0, 500.0), (-500.0, -300.0))[k // 60]
        share = control.speed_share(targets, sides, c["min_speed_share"])
        measured = [round(m.speed, 3) for m in motors]
        duty = [pi.step(float(np.float32(t) * np.float32(share)), v) for pi, t, v in zip(sides, targets, measured, strict=True)]
        for m, u in zip(motors, duty, strict=True):
            m.step(u, p.tick_s)
        rows.append([*targets, *measured, _r(share, 5), _r(duty[0], 3), _r(duty[1], 3)])
    return dict(dt=p.tick_s, limit_permille=1000.0, floor=c["min_speed_share"], rows=rows)


def slip_fixture(p: Params) -> dict:
    c = p.raw["control"]
    cases = [(-200, 200, 0.0), (300, 300, 0.5), (300, 300, -0.5), (300, 300, 0.0), (-200, 200, 1.4), (-200, 200, 2.5),
             (200, -200, -1.4), (200, -200, 0.4), (100, 350, 0.0), (0, 0, 0.1)]
    most = c["slip_track_factor_max"]
    return dict(track_m=p.track_m, factor_max=most,
                cases=[[le, ri, w, _r(holding.yaw_gap(le, ri, w, p.track_m, most), 6)] for le, ri, w in cases])


def deskew_fixture() -> dict:
    cases = []
    for v, w, start in ((0.5, 0.0, 0), (0.0, 1.0, 0), (0.4, -0.8, 0), (0.0, 0.0, 0), (0.4, 0.8, 300 * 64)):
        pts = [(a * 64, d) for a, d in ((0, 8000), (45, 6000), (90, 4000), (180, 12000), (270, 2400), (359, 8000), (120, 0))]
        cases.append(dict(v_m_s=v, w_rad_s=w, period_s=0.1, start_q6=start, points=pts,
                          out=deskew.deskew(pts, v, w, 0.1, start)))
    return dict(cases=cases)


def proto_fixture() -> dict:
    odom = dict(flags=proto.FUSED | proto.MOVING, t_ms=123_456, x_mm=3987, y_mm=-42, heading_e4rad=-15708,
                v_mm_s=300, omega_mrad_s=-125)
    health = dict(faults=proto.STALL | proto.COMPUTE_BATTERY_LOW, compute_battery_mv=10_432, current_ma=(1250, 310),
                  wheel_mm_s=(298, 301, -12, 0))
    return dict(odom=dict(fields=odom, bytes=list(proto.encode_odom(**odom))),
                health=dict(fields={**health, "current_ma": list(health["current_ma"]),
                                    "wheel_mm_s": list(health["wheel_mm_s"])},
                            bytes=list(proto.encode_health(**health))))


def build(p: Params) -> dict[str, dict]:
    return {"quadrature": quadrature_fixture(p), "odometry": odometry_fixture(p), "ekf": ekf_fixture(p),
            "pi": pi_fixture(p), "share": share_fixture(p), "slip": slip_fixture(p),
            "deskew": deskew_fixture(), "proto": proto_fixture()}


def write(p: Params) -> list[str]:
    FIXTURES.mkdir(exist_ok=True)
    names = []
    for name, data in build(p).items():
        (FIXTURES / f"{name}.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
        names.append(name)
    return names
