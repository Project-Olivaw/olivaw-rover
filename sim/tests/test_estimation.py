"""The roadmap's pass criteria for odometry, checked in simulation (never on the robot)."""
import math

import numpy as np

from rover_sim import calibration, control, deskew, experiment, logio, proto, replay
from rover_sim.ekf import B, Ekf, EkfConfig
from rover_sim.model import Truth, drive, square
from rover_sim.odometry import Calibration


def test_calibration_halves_the_systematic_error(report):
    """Milestone 2: the systematic closure error drops by at least half after calibration."""
    nominal, coarse, fine = (u.e_max_syst_m for _, _, u in report.stages)
    assert coarse < nominal / 2
    assert fine < coarse / 2


def test_calibration_recovers_the_true_parameters(p, report):
    truth, cal = Truth(), report.stages[-1][1]
    assert abs(cal.track_eff_m / (truth.track_factor * p.track_m) - 1) < 0.02
    assert abs(cal.gyro_scale / truth.gyro_scale - 1) < 0.002
    assert abs(cal.m_per_count_right / cal.m_per_count_left - truth.radius_right_m / truth.radius_left_m) < 0.004


def test_ekf_beats_encoders_and_is_consistent(p, report):
    """Milestone 3: closure with the EKF under half of encoders only, NEES inside the 95 percent band."""
    r = experiment.square_test(p, Truth(), report.stages[-1][1])
    assert r.closure_ekf_m.mean() < 0.5 * r.closure_enc_m.mean()
    assert r.nees_band[0] < r.nees_mean < r.nees_band[1]


def test_bias_is_learned_at_rest(p):
    truth = Truth()
    log = drive(p, truth, [], seed=5, rest_s=3.0)
    ekf = Ekf(EkfConfig.from_params(p))
    for g in log.gyro:
        ekf.predict(log.dt)
        ekf.update_encoders(0.0, 0.0, at_rest=True)
        ekf.update_gyro(g)
    assert abs(float(ekf.x[B]) - truth.gyro_bias_rad_s) < 5e-4
    assert abs(ekf.pose[2]) < 2e-3, "heading must not drift while parked"


def test_without_a_gyro_the_filter_follows_the_encoders(p, report):
    cal = report.stages[-1][1]
    log = drive(p, Truth(), square(1.0, True), seed=9)
    r = replay.run(p, log, cal, use_gyro=False)
    assert np.hypot(*(r.ekf[-1, :2] - r.enc[-1, :2])) < 0.05


def test_speed_loop_meets_the_step_criterion(p):
    """Milestone 1: under 5 percent steady-state error and no oscillation, on a mismatched motor."""
    t, ref, speed, duty = control.step_response(p)
    assert abs(speed[-1] - ref[-1]) / ref[-1] < 0.05
    assert speed.max() <= ref[-1] * 1.02
    after = speed[t > 0.6]
    assert after.max() - after.min() < 0.02 * ref[-1]
    assert np.all(np.abs(duty) <= 1000.0)


def test_pi_does_not_wind_up_when_saturated(p):
    """A full-scale command with the wheel held back: the output pins at the limit and the integral stays small."""
    pi = control.SpeedPi(control.design(p), p.tick_s)
    out = [pi.step(500.0, 100.0) for _ in range(500)]
    assert out[-1] == 1000.0 and max(out) == 1000.0
    assert abs(float(pi.integral)) < 100.0, "ten seconds of saturation must not charge the integral"
    out = [pi.step(0.0, 100.0) for _ in range(30)]
    assert out[-1] < 0.0, "recovers at once instead of unwinding a huge integral"


def test_deskew_straightens_the_walls():
    v, w, period = 0.5, 1.2, 0.1

    def pose_at(t):
        back = period - t
        th = -w * back
        return -v * back * math.cos(th / 2), -v * back * math.sin(th / 2), th
    pts = deskew.scan_of_room(2.0, pose_at, period)

    def wall_error(points):
        xy = deskew.to_xy(points)
        return float(np.sqrt(np.mean((np.max(np.abs(xy), axis=1) - 2.0) ** 2)))
    assert wall_error(pts) > 0.03
    assert wall_error(deskew.deskew(pts, v, w, period)) < 0.004


def test_frames_round_trip():
    b = proto.encode_odom(3, 123456, 3987, -42, -15708, 300, -125)
    assert len(b) == proto.ODOM_LEN and proto.decode_odom(b + b"\x00\x00")["heading_e4rad"] == -15708
    h = proto.encode_health(17, 10432, (1250, 310), (298, 301, -12, 0))
    assert len(h) == proto.HEALTH_LEN and proto.decode_health(h)["wheel_mm_s"] == [298, 301, -12, 0]


def test_calibration_from_recorded_logs(p, tmp_path):
    """The JSON-lines path the real robot will use gives the same answer as the full-rate log."""
    truth = Truth()
    straight = drive(p, truth, [("go", 4.0)], 1)
    spin = drive(p, truth, [("turn", math.pi / 2)] * 40, 2, turn_rate=1.2)
    full = calibration.from_spin(spin, calibration.from_straight(straight, Calibration.nominal(p), 4.0), 20 * math.pi)
    logio.write_jsonl(straight, tmp_path / "s.jsonl")
    logio.write_jsonl(spin, tmp_path / "t.jsonl")
    cal = calibration.from_straight(logio.read_jsonl(tmp_path / "s.jsonl"), Calibration.nominal(p), 4.0)
    cal = calibration.from_spin(logio.read_jsonl(tmp_path / "t.jsonl"), cal, 20 * math.pi)
    assert abs(cal.track_eff_m / full.track_eff_m - 1) < 0.003
    assert abs(cal.gyro_scale / full.gyro_scale - 1) < 0.003


def test_the_square_test_runs_from_recorded_laps(p, report, tmp_path):
    """docs/06: `rover closure` on 10 Hz logs gives the same verdict as the full-rate experiment."""
    from rover_sim.cli import closure_of_logs
    truth, entries = Truth(), {"cw": [], "ccw": []}
    for i in range(4):
        key = "ccw" if i % 2 == 0 else "cw"
        log = drive(p, truth, square(4.0, ccw=key == "ccw"), 300 + i)
        logio.write_jsonl(log, tmp_path / f"lap{i}.jsonl")
        x, y, th = log.truth[-1]
        entries[key].append(f'{{ file = "lap{i}.jsonl", end_pose = [{x:.4f}, {y:.4f}, {th:.4f}] }}')
    (tmp_path / "m.toml").write_text(
        f"[square]\nside_m = 4.0\ncw = [{', '.join(entries['cw'])}]\nccw = [{', '.join(entries['ccw'])}]\n")
    enc, ekf, nees = closure_of_logs(p, tmp_path / "m.toml", report.stages[-1][1])
    assert len(nees) == 4 and np.all(np.isfinite(nees))
    assert ekf.mean() < 0.5 * enc.mean()
