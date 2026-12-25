"""The code against the numbers worked out by hand in docs/derivations/."""
import math

import numpy as np
import pytest

from rover_sim import calibration, control, deskew, holding, quadrature
from rover_sim.ekf import B, Ekf, EkfConfig, V, W, X
from rover_sim.odometry import Calibration, Odometry


def test_01_one_tick_of_odometry(p):
    assert p.counts_per_wheel_rev == pytest.approx(2059.2)
    assert p.m_per_count == pytest.approx(1.22051e-4, rel=1e-5)
    odo = Odometry(Calibration(p.m_per_count, p.m_per_count, 0.27))
    odo.step(80, 100)
    x, y, th = odo.pose
    assert x == pytest.approx(0.0109845, abs=1e-7)
    assert y == pytest.approx(0.0000497, abs=1e-7)
    assert th == pytest.approx(0.0090408, abs=1e-7)
    v, w = odo.twist(80, 100, 0.02)
    assert float(v) == pytest.approx(0.54923, abs=1e-5)
    assert float(w) == pytest.approx(0.45204, abs=1e-5)


def test_02_first_predict_and_updates(p):
    ekf = Ekf(EkfConfig.from_params(p))
    ekf.predict(0.02)
    assert ekf.P[V, V] == pytest.approx(1.0e-3, rel=1e-4)
    assert ekf.P[X, X] == pytest.approx(1.36e-6, rel=1e-3)
    assert ekf.P[W, W] == pytest.approx(0.0257, rel=1e-4)
    ekf.update_encoders(0.3, 0.0)
    assert ekf.x[V] == pytest.approx(0.272727, abs=1e-6)
    assert ekf.P[V, V] == pytest.approx(9.0909e-5, rel=1e-4)
    assert ekf.x[W] == 0.0, "a healthy gyro owns the yaw rate while moving"
    ekf.update_gyro(0.01)
    assert ekf.x[W] == pytest.approx(0.0098460, abs=1e-6)
    assert ekf.x[B] == pytest.approx(0.00015325, abs=1e-7)


def test_03_umbmark_formulas():
    u = calibration.umbmark(np.array([[0.2, 0.2]]), np.array([[0.6, -0.6]]), 4.0)
    assert u.turn_excess_rad == pytest.approx(0.05)
    assert u.leg_drift_rad == pytest.approx(0.025)
    assert u.e_max_syst_m == pytest.approx(0.8485, abs=1e-4)
    cal = calibration.correct(Calibration(1.0, 1.0, 0.27), u, 4.0)
    assert cal.track_eff_m == pytest.approx(0.27859, abs=1e-5)
    assert cal.m_per_count_right / cal.m_per_count_left == pytest.approx(0.998314, abs=1e-6)
    assert (cal.m_per_count_left + cal.m_per_count_right) / 2 == pytest.approx(1.0)


def test_04_pi_gains(p):
    g = control.design(p)
    assert p.motor_gain_m_s == pytest.approx(0.53617, abs=1e-5)
    assert g.kff_permille_per_mm_s == pytest.approx(1.8651, abs=1e-4)
    assert g.kp_permille_per_mm_s == pytest.approx(1.2434, abs=1e-4)
    assert g.ki_permille_per_mm == pytest.approx(15.542, abs=1e-3)
    assert g.ref_alpha == pytest.approx(0.2212, abs=1e-4)


def test_04_speed_share(p):
    sides = [control.SpeedPi(control.design(p), p.tick_s) for _ in range(2)]
    sides[0].correction, sides[1].correction = np.float32(60), np.float32(100)
    assert control.speed_share((400.0, 500.0), sides, 0.5) == pytest.approx(0.96510, abs=1e-5)
    assert control.speed_share((-400.0, -500.0), sides, 0.5) == 1.0, "a correction that helps leaves room"
    assert control.speed_share((0.0, 0.0), sides, 0.5) == 1.0
    sides[1].correction = np.float32(900)
    assert control.speed_share((400.0, 500.0), sides, 0.5) == 0.5
    # 10.5 V, no load: the right side is short, the curve keeps its shape
    sides = [control.SpeedPi(control.design(p), p.tick_s) for _ in range(2)]
    motors = [control.Motor(p.motor_gain_m_s * 1000.0 * 10.5 / 12.0, p.motor_tau_s) for _ in range(2)]
    for _ in range(150):
        share = control.speed_share((400.0, 500.0), sides, 0.5)
        for t, pi, m in zip((400.0, 500.0), sides, motors, strict=True):
            m.step(pi.step(t * share, m.speed), p.tick_s)
    assert share == pytest.approx(0.9383, abs=1e-3)
    assert [m.speed for m in motors] == pytest.approx([375.3, 469.15], abs=0.5)


def test_05_deskew_points():
    assert deskew.deskew_point(0, 8000, 0.5, 0.0, 0.1) == (0, 7800)
    assert deskew.deskew_point(90 * 64, 4000, 0.5, 0.0, 0.1) == (5897, 4003)
    a, d = deskew.deskew_point(180 * 64, 8000, 0.0, 1.0, 0.1)          # half a rotation old, turning left
    assert d == 8000 and a == pytest.approx(180 * 64 + math.degrees(0.05) * 64, abs=1)


def test_06_quadrature_resolution(p):
    ws = quadrature.WheelSpeed(p.speed_window_ticks, p.m_per_count, p.tick_s)
    for d in (0, 0, 0, 1):
        speed = ws.push(d)
    assert speed * 1000 == pytest.approx(1.526, abs=1e-3)              # one count per 80 ms window
    assert quadrature.counter_delta(16380, 5, 16384) == 9
    assert quadrature.decode([0, 2, 3, 1, 0]) == (4, 0)


def test_07_creep_on_a_slope(p):
    assert holding.motor_damping_nm_s(p) == pytest.approx(0.043897, abs=1e-6)
    assert holding.friction_holds_deg(p, 2.033, 0.03) == pytest.approx(8.65, abs=0.01)
    for deg, mm_s in ((5, 0.0), (10, 4.2), (15, 19.7), (20, 34.8), (30, 63.5)):
        assert holding.creep_mm_s(p, 2.033, deg, 0.03) == pytest.approx(mm_s, abs=0.05)
    assert holding.creep_mm_s(p, 2.033, 15, 0.0) == pytest.approx(47.0, abs=0.05)


def test_07_yaw_gap(p):
    c = p.raw["control"]

    def gap(left, right, gyro):
        return holding.yaw_gap(left, right, gyro, p.track_m, c["slip_track_factor_max"])
    assert gap(-200, 200, 0.0) == pytest.approx(1.0638, abs=1e-4)
    assert gap(300, 300, 0.5) == pytest.approx(0.5)
    assert gap(-200, 200, 2.1277 / 1.5867) == 0.0, "an honest skid-steer turn"
    assert gap(200, -200, -2.1277 / 1.5867) == 0.0
