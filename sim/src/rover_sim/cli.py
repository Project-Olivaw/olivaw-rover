"""`uv run rover <command>`: codegen, fixtures, the experiments, the plots, calibration from logs."""
from __future__ import annotations

import argparse
import math
import tomllib
from pathlib import Path

import numpy as np

from . import calibration, codegen, control, experiment, fixtures, logio, params
from .model import Truth
from .odometry import Calibration


def _print_cal(p, cal: Calibration) -> None:
    print("[calibration]")
    print(f"wheel_scale_left = {cal.m_per_count_left / p.m_per_count:.5f}")
    print(f"wheel_scale_right = {cal.m_per_count_right / p.m_per_count:.5f}")
    print(f"track_factor = {cal.track_eff_m / p.track_m:.4f}")
    print(f"gyro_scale = {cal.gyro_scale:.4f}")


def cmd_umbmark(p, _args) -> None:
    report = calibration.procedure(p, Truth())
    print("stage              E_max,syst (m)  spread (m)  turn excess (rad)  leg drift (rad)")
    for name, _, u in report.stages:
        print(f"{name:18s} {u.e_max_syst_m:14.3f} {u.spread_m:11.3f} {u.turn_excess_rad:18.4f} {u.leg_drift_rad:16.4f}")
    print("\nCalibration the simulated procedure found (paste into hardware/params.toml only for a real robot):")
    _print_cal(p, report.stages[-1][1])


def cmd_square(p, _args) -> None:
    truth = Truth()
    cal = calibration.procedure(p, truth).stages[-1][1]
    r = experiment.square_test(p, truth, cal)
    print(f"closure, encoders only: mean {r.closure_enc_m.mean() * 100:.1f} cm, worst {r.closure_enc_m.max() * 100:.1f} cm")
    print(f"closure, EKF:           mean {r.closure_ekf_m.mean() * 100:.1f} cm, worst {r.closure_ekf_m.max() * 100:.1f} cm")
    print(f"ratio EKF / encoders:   {r.closure_ekf_m.mean() / r.closure_enc_m.mean():.2f}")
    print(f"pose NEES at the end:   mean {r.nees_mean:.2f}, 95 percent band {r.nees_band[0]:.2f} to {r.nees_band[1]:.2f}")


def cmd_pi(p, _args) -> None:
    g = control.design(p)
    t, ref, speed, _ = control.step_response(p)
    print(g)
    print(f"steady-state error {abs(speed[-1] - ref[-1]) / ref[-1] * 100:.2f} percent, overshoot "
          f"{max(0.0, speed.max() - ref[-1]) / ref[-1] * 100:.1f} percent, "
          f"63 percent rise {t[np.argmax(speed >= 0.632 * ref[-1])] - 0.1:.2f} s")


def cmd_calibrate(p, args) -> None:
    """Calibration from recorded logs. The manifest is a TOML file: see docs/05-odometry-calibration.md."""
    man = tomllib.loads(Path(args.manifest).read_text())
    base = Path(args.manifest).parent

    def load(entry):
        return logio.read_jsonl(base / entry["file"], tuple(entry.get("end_pose", (0.0, 0.0, 0.0))))
    cal = Calibration.nominal(p)
    cal = calibration.from_straight(load(man["straight"]), cal, man["straight"]["distance_m"])
    cal = calibration.from_spin(load(man["spin"]), cal, man["spin"]["turns"] * 2.0 * math.pi)
    side, cw, ccw = man["square"]["side_m"], [load(e) for e in man["square"]["cw"]], [load(e) for e in man["square"]["ccw"]]
    before = calibration.umbmark(calibration.return_errors(cw, cal), calibration.return_errors(ccw, cal), side)
    for _ in range(2):
        cal = calibration.correct(cal, calibration.umbmark(calibration.return_errors(cw, cal),
                                                           calibration.return_errors(ccw, cal), side), side)
    after = calibration.umbmark(calibration.return_errors(cw, cal), calibration.return_errors(ccw, cal), side)
    print(f"E_max,syst before the square: {before.e_max_syst_m:.3f} m, after: {after.e_max_syst_m:.3f} m, "
          f"spread {after.spread_m:.3f} m")
    _print_cal(p, cal)


def calibrated(p) -> Calibration:
    """The calibration written in hardware/params.toml (all ones until the robot is calibrated)."""
    c = p.calibration
    return Calibration(p.m_per_count * c["wheel_scale_left"], p.m_per_count * c["wheel_scale_right"],
                       p.track_m * c["track_factor"], c["gyro_scale"])


def closure_of_logs(p, manifest: Path, cal: Calibration) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The square test from recorded laps: closure in metres per lap, encoders only and with the gyro."""
    from . import replay
    man = tomllib.loads(manifest.read_text())
    enc, ekf, nees = [], [], []
    for entry in man["square"]["cw"] + man["square"]["ccw"]:
        log = logio.read_jsonl(manifest.parent / entry["file"], tuple(entry.get("end_pose", (0.0, 0.0, 0.0))))
        r, truth = replay.run(p, log, cal), np.array(log.truth)
        enc.append(replay.closure(r.enc, truth))
        ekf.append(replay.closure(r.ekf, truth))
        nees.append(r.nees[-1])                 # pose error at the finish against the filter's own covariance
    return np.array(enc), np.array(ekf), np.array(nees)


def cmd_closure(p, args) -> None:
    """docs/06-the-square-test.md: needs the calibration of docs/05 in hardware/params.toml first."""
    enc, ekf, nees = closure_of_logs(p, Path(args.manifest), calibrated(p))
    print(f"laps: {len(enc)}")
    print(f"closure, encoders only: mean {enc.mean() * 100:.1f} cm, worst {enc.max() * 100:.1f} cm")
    print(f"closure, EKF:           mean {ekf.mean() * 100:.1f} cm, worst {ekf.max() * 100:.1f} cm")
    print(f"ratio EKF / encoders:   {ekf.mean() / enc.mean():.2f}  (roadmap criterion: under 0.50)")
    inside = int(np.sum(nees < 7.81))          # chi-square, 3 degrees of freedom, 95 percent
    print(f"final pose inside the filter's 95 percent region: {inside} of {len(nees)} laps (mean NEES {nees.mean():.2f})")


def main() -> None:
    ap = argparse.ArgumentParser(prog="rover", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("codegen", "fixtures", "umbmark", "square", "pi", "plots"):
        sub.add_parser(name)
    sub.add_parser("calibrate").add_argument("manifest")
    sub.add_parser("closure").add_argument("manifest")
    args = ap.parse_args()
    p = params.load()
    if args.cmd == "codegen":
        print(codegen.write(p))
    elif args.cmd == "fixtures":
        print(" ".join(fixtures.write(p)))
    elif args.cmd == "plots":
        from . import plots
        print(" ".join(plots.all_plots(p)))
    else:
        run = {"umbmark": cmd_umbmark, "square": cmd_square, "pi": cmd_pi, "calibrate": cmd_calibrate, "closure": cmd_closure}
        run[args.cmd](p, args)


if __name__ == "__main__":
    main()
