"""The figures in docs/images/. Every one is drawn from the simulator and says so in its title:
none of this was measured on the robot."""
from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import calibration, control, deskew, experiment
from .model import Truth
from .params import ROOT, Params

OUT = ROOT / "docs" / "images"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"     # categorical slots 1 to 3, validated
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
SIM = " (simulation)"


def _style(ax, title, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, labelsize=9)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=140, facecolor="white")
    plt.close(fig)
    return name


def umbmark(p: Params, report: calibration.Report) -> str:
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.3))
    for ax, (name, _, u) in zip(axes, report.stages, strict=True):
        lim = max(0.3, 1.25 * float(np.abs(np.vstack([u.cw, u.ccw])).max()))
        ax.scatter(u.cw[:, 0], u.cw[:, 1], s=46, color=BLUE, marker="o", edgecolor="white", linewidth=1, label="clockwise")
        ax.scatter(u.ccw[:, 0], u.ccw[:, 1], s=52, color=ORANGE, marker="s", edgecolor="white", linewidth=1,
                   label="counter-clockwise")
        ax.plot(0, 0, marker="+", color=INK, markersize=12)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
        _style(ax, f"{name}: E_max,syst {u.e_max_syst_m:.2f} m", "x error at the start mark (m)", "y error (m)")
    axes[0].legend(frameon=False, fontsize=9, loc="upper left")
    fig.suptitle("UMBmark on a 4 x 4 m square: where encoder odometry believes each lap ended" + SIM, x=0.01, ha="left",
                 fontsize=12, color=INK)
    return _save(fig, "umbmark.png")


def square(p: Params, res: experiment.SquareResult) -> str:
    truth, enc, ekf = res.sample
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.8), gridspec_kw={"width_ratios": [1.15, 1]})
    a.plot(truth[:, 0], truth[:, 1], color=MUTED, linewidth=4, alpha=0.35, label="true path")
    a.plot(enc[:, 0], enc[:, 1], color=ORANGE, linewidth=2, label="encoders only")
    a.plot(ekf[:, 0], ekf[:, 1], color=BLUE, linewidth=2, label="encoders + gyro (EKF)")
    a.set_aspect("equal")
    a.legend(frameon=False, fontsize=9, loc="center")
    _style(a, "One lap, calibrated odometry" + SIM, "x (m)", "y (m)")
    n = np.arange(len(res.closure_enc_m))
    b.bar(n - 0.19, res.closure_enc_m * 100, width=0.34, color=ORANGE, label="encoders only")
    b.bar(n + 0.19, res.closure_ekf_m * 100, width=0.34, color=BLUE, label="EKF")
    b.axhline(res.closure_enc_m.mean() * 100, color=ORANGE, linewidth=1, linestyle="--")
    b.axhline(res.closure_ekf_m.mean() * 100, color=BLUE, linewidth=1, linestyle="--")
    b.text(len(n) - 0.4, res.closure_enc_m.mean() * 100, f" mean {res.closure_enc_m.mean() * 100:.0f} cm", va="bottom",
           ha="right", fontsize=9, color=INK)
    b.text(len(n) - 0.4, res.closure_ekf_m.mean() * 100, f" mean {res.closure_ekf_m.mean() * 100:.1f} cm", va="bottom",
           ha="right", fontsize=9, color=INK)
    b.set_xticks(n, [str(i + 1) for i in n])
    b.legend(frameon=False, fontsize=9, loc="upper left")
    _style(b, "Closure error per lap of 16 m" + SIM, "lap", "distance from the true end (cm)")
    return _save(fig, "square-test.png")


def pi_step(p: Params) -> str:
    t, ref, speed, duty = control.step_response(p)
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.5, 5.6), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    a.step(t, ref, where="post", color=MUTED, linewidth=1.5, label="reference")
    a.plot(t, speed, color=BLUE, linewidth=2, label="wheel speed")
    a.legend(frameon=False, fontsize=9, loc="lower right")
    _style(a, "Speed step, motor 20 percent weaker than the model" + SIM, "", "rim speed (mm/s)")
    b.plot(t, duty, color=ORANGE, linewidth=2)
    _style(b, "Duty", "time (s)", "per-mille")
    return _save(fig, "pi-step.png")


def deskew_plot(p: Params) -> str:
    v, w, period = 0.5, 1.2, 0.1

    def pose_at(t):
        back = period - t                       # seconds before the end of the rotation
        th = -w * back
        return -v * back * math.cos(th / 2), -v * back * math.sin(th / 2), th
    pts = deskew.scan_of_room(2.0, pose_at, period)
    raw, fixed = deskew.to_xy(pts), deskew.to_xy(deskew.deskew(pts, v, w, period))
    fig, ax = plt.subplots(figsize=(6.2, 6))
    ax.plot([-2, 2, 2, -2, -2], [-2, -2, 2, 2, -2], color=MUTED, linewidth=4, alpha=0.35, label="the room")
    ax.scatter(raw[:, 0], raw[:, 1], s=7, color=ORANGE, label="scan as received")
    ax.scatter(fixed[:, 0], fixed[:, 1], s=7, color=BLUE, label="after deskew")
    ax.set_aspect("equal")
    ax.legend(frameon=False, fontsize=9, loc="center")
    _style(ax, f"One rotation at {v} m/s and {w} rad/s" + SIM, "x (m)", "y (m)")
    return _save(fig, "deskew.png")


def all_plots(p: Params) -> list[str]:
    truth = Truth()
    report = calibration.procedure(p, truth)
    res = experiment.square_test(p, truth, report.stages[-1][1])
    return [umbmark(p, report), square(p, res), pi_step(p), deskew_plot(p)]
