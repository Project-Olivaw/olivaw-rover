"""Writes firmware/rover-params/src/lib.rs from hardware/params.toml and the PI design.

The firmware never types a number that lives in params.toml: it reads the generated constants.
"""
from __future__ import annotations

import math

from . import control
from .params import ROOT, Params

OUT = ROOT / "firmware" / "rover-params" / "src" / "lib.rs"


def _f(x: float) -> str:
    s = repr(float(x))
    return s if ("." in s or "e" in s) else s + ".0"


def render(p: Params) -> str:
    r = p.raw
    g = control.design(p)
    c, e, pins, cal, imu = r["control"], r["ekf"], r["pins"], r["calibration"], r["imu"]
    sense, mrail, crail = r["power"]["sense"], r["power"]["motor_rail"], r["power"]["compute_rail"]
    rows: list[tuple[str, str, str, str]] = [
        ("CAR_ID", "&str", f'"{r["robot"]["car_id"]}"', "MQTT topics are `olivaw/<CAR_ID>/...`."),
        ("BLE_NAME", "&str", f'"{r["robot"]["ble_name"]}"', "BLE advertised name."),
        ("COUNTS_PER_WHEEL_REV", "f32", _f(p.counts_per_wheel_rev), "Quadrature counts per wheel revolution."),
        ("M_PER_COUNT_LEFT", "f32", _f(p.m_per_count * cal["wheel_scale_left"]), "Metres per count, left side (calibrated)."),
        ("M_PER_COUNT_RIGHT", "f32", _f(p.m_per_count * cal["wheel_scale_right"]), "Metres per count, right side (calibrated)."),
        ("TRACK_EFF_M", "f32", _f(p.track_m * cal["track_factor"]), "Effective track the odometry uses, metres."),
        ("GYRO_SCALE", "f32", _f(cal["gyro_scale"]), "Gyro scale found by the spin calibration (reading / truth)."),
        ("MAX_SPEED_MM_S", "f32", _f(r["drive"]["max_speed_mm_s"]), "Rim speed a full-scale command asks for."),
        ("TICK_HZ", "u32", str(c["tick_hz"]), "Control loop rate."),
        ("TICK_MS", "u32", str(1000 // c["tick_hz"]), "Control loop period."),
        ("TICK_S", "f32", _f(p.tick_s), "Control loop period, seconds."),
        ("SPEED_WINDOW_TICKS", "usize", str(c["speed_window_ticks"]), "Ticks a wheel speed is measured over."),
        ("PWM_HZ", "u32", str(c["pwm_hz"]), "Motor PWM frequency."),
        ("WATCHDOG_MS", "u32", str(c["watchdog_ms"]), "Command watchdog."),
        ("SLEW_PERMILLE_PER_TICK", "i16", str(c["slew_permille_per_tick"]), "Command ramp per tick."),
        ("MAX_DUTY_PERMILLE", "u16", str(c["max_duty_permille"]), "Governor default."),
        ("STALL_SPEED_MM_S", "f32", _f(c["stall_speed_mm_s"]), "Below this a commanded side counts as stalled."),
        ("STALL_CMD_MM_S", "f32", _f(c["stall_cmd_mm_s"]), "Commands above this are checked for stall."),
        ("STALL_MS", "u32", str(c["stall_ms"]), "How long a stall must last."),
        ("OVERCURRENT_MA", "u32", str(c["overcurrent_ma"]), "Per-side current limit."),
        ("OVERCURRENT_MS", "u32", str(c["overcurrent_ms"]), "How long the current may exceed the limit."),
        ("ENCODER_MISMATCH_MM_S", "f32", _f(c["encoder_mismatch_mm_s"]), "Largest front/rear speed difference of one side."),
        ("ENCODER_MISMATCH_MS", "u32", str(c["encoder_mismatch_ms"]), "How long the mismatch must last."),
        ("IMU_FAULT_SPEED_CAP_PERMILLE", "u16", str(c["imu_fault_speed_cap_permille"]), "Speed cap without a gyro."),
        ("MIN_SPEED_SHARE", "f32", _f(c["min_speed_share"]), "Least share of both targets when a side runs out of voltage."),
        ("TRACK_M", "f32", _f(p.track_m), "Geometric track, never calibrated: what the slip rule compares with."),
        ("SLIP_TRACK_FACTOR_MAX", "f32", _f(c["slip_track_factor_max"]), "Largest effective track over the geometric one."),
        ("SLIP_YAW_RAD_S", "f32", _f(c["slip_yaw_rad_s"]), "Yaw gap between the gyro and the wheels that counts as slip."),
        ("SLIP_MM", "f32", _f(c["slip_mm"]), "How far the rims must roll while the gap lasts."),
        ("PI_KFF", "f32", _f(g.kff_permille_per_mm_s), "Feed-forward, per-mille per mm/s (sim/control.py)."),
        ("PI_KP", "f32", _f(g.kp_permille_per_mm_s), "Proportional gain, per-mille per mm/s."),
        ("PI_KI", "f32", _f(g.ki_permille_per_mm), "Integral gain, per-mille per mm."),
        ("PI_REF_ALPHA", "f32", _f(g.ref_alpha), "Reference model: fraction of the gap closed per tick."),
        ("EKF_ACCEL_NOISE_M_S2", "f32", _f(e["accel_noise_m_s2"]), "Process: linear acceleration."),
        ("EKF_ALPHA_NOISE_RAD_S2", "f32", _f(e["alpha_noise_rad_s2"]), "Process: angular acceleration."),
        ("EKF_SLIP_NOISE_M_RT_S", "f32", _f(e["slip_noise_m_rt_s"]), "Process: sideways creep."),
        ("EKF_GYRO_BIAS_SIGMA0_RAD_S", "f32", _f(e["gyro_bias_sigma0_rad_s"]), "Prior on the gyro bias."),
        ("EKF_GYRO_BIAS_WALK_RAD_S_RT_S", "f32", _f(e["gyro_bias_walk_rad_s_rt_s"]), "Process: bias random walk."),
        ("EKF_ENC_V_SIGMA_M_S", "f32", _f(e["enc_v_sigma_m_s"]), "Encoder speed noise."),
        ("EKF_ENC_W_SIGMA_RAD_S", "f32", _f(e["enc_w_sigma_rad_s"]), "Encoder yaw-rate noise while moving."),
        ("EKF_ENC_W_SLIP_FACTOR", "f32", _f(e["enc_w_slip_factor"]), "Extra encoder yaw-rate noise per rad/s."),
        ("EKF_ENC_W_REST_SIGMA_RAD_S", "f32", _f(e["enc_w_rest_sigma_rad_s"]), "Encoder yaw-rate noise at rest."),
        ("EKF_GYRO_SIGMA_RAD_S", "f32", _f(e["gyro_sigma_rad_s"]), "Gyro noise."),
        ("IMU_I2C_ADDR", "u8", hex(imu["i2c_addr"]), "MPU-6500 address."),
        ("IMU_GYRO_FS_CODE", "u8", str(imu["gyro_fs_code"]), "GYRO_CONFIG full-scale code."),
        ("IMU_DLPF_CODE", "u8", str(imu["dlpf_code"]), "Low-pass filter code."),
        ("IMU_SAMPLE_HZ", "u32", str(imu["sample_hz"]), "IMU output rate."),
        ("GYRO_RAD_S_PER_LSB", "f32", _f(math.radians(1.0 / imu["gyro_lsb_per_dps"])), "Gyro raw count to rad/s."),
        ("LIDAR_BAUD", "u32", str(r["lidar"]["baud"]), "RPLIDAR C1 UART."),
        ("LIDAR_PERIOD_S", "f32", _f(1.0 / r["lidar"]["scan_hz"]), "One lidar rotation."),
        ("BATTERY_CELLS", "u8", str(mrail["cells"]), "Cells per pack (both packs)."),
        ("DIVIDER_TOP_OHM", "u32", str(mrail["divider_top_ohm"]), "Battery divider, top resistor (both packs)."),
        ("DIVIDER_BOTTOM_OHM", "u32", str(mrail["divider_bottom_ohm"]), "Battery divider, bottom resistor."),
        ("IS_KILIS", "u32", str(sense["bts7960_kilis"]), "BTS7960 current-sense ratio (typical)."),
        ("IS_EFFECTIVE_OHM", "u32", str(sense["is_effective_ohm"]), "Resistance the sense current flows through."),
    ]
    assert crail["divider_top_ohm"] == mrail["divider_top_ohm"] and crail["divider_bottom_ohm"] == mrail["divider_bottom_ohm"]
    out = ["//! Constants generated from `hardware/params.toml` by `uv run rover codegen` (sim/). Do not edit.",
           "#![no_std]", "#![allow(clippy::excessive_precision, clippy::unreadable_literal)]", ""]
    for name, ty, val, doc in rows:
        out += [f"/// {doc}", f"pub const {name}: {ty} = {val};"]
    out += ["", "/// GPIO numbers (ESP32 DevKit V1). `rover-board` asserts its wiring against these.", "pub mod pins {"]
    for name, num in pins.items():
        out += [f"    /// `{name}`.", f"    pub const {name.upper()}: u8 = {num};"]
    out += ["}", ""]
    return "\n".join(out)


def write(p: Params) -> str:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(p))
    return str(OUT.relative_to(ROOT))
