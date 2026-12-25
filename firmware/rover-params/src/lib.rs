//! Constants generated from `hardware/params.toml` by `uv run rover codegen` (sim/). Do not edit.
#![no_std]
#![allow(clippy::excessive_precision, clippy::unreadable_literal)]

/// MQTT topics are `olivaw/<CAR_ID>/...`.
pub const CAR_ID: &str = "rover-01";
/// BLE advertised name.
pub const BLE_NAME: &str = "OLIVAW-ROVER";
/// Quadrature counts per wheel revolution.
pub const COUNTS_PER_WHEEL_REV: f32 = 2059.2;
/// Metres per count, left side (calibrated).
pub const M_PER_COUNT_LEFT: f32 = 0.00012205099664296012;
/// Metres per count, right side (calibrated).
pub const M_PER_COUNT_RIGHT: f32 = 0.00012205099664296012;
/// Effective track the odometry uses, metres.
pub const TRACK_EFF_M: f32 = 0.188;
/// Gyro scale found by the spin calibration (reading / truth).
pub const GYRO_SCALE: f32 = 1.0;
/// Rim speed a full-scale command asks for.
pub const MAX_SPEED_MM_S: f32 = 500.0;
/// Control loop rate.
pub const TICK_HZ: u32 = 50;
/// Control loop period.
pub const TICK_MS: u32 = 20;
/// Control loop period, seconds.
pub const TICK_S: f32 = 0.02;
/// Ticks a wheel speed is measured over.
pub const SPEED_WINDOW_TICKS: usize = 4;
/// Motor PWM frequency.
pub const PWM_HZ: u32 = 20000;
/// Command watchdog.
pub const WATCHDOG_MS: u32 = 500;
/// Command ramp per tick.
pub const SLEW_PERMILLE_PER_TICK: i16 = 60;
/// Governor default.
pub const MAX_DUTY_PERMILLE: u16 = 1000;
/// Below this a commanded side counts as stalled.
pub const STALL_SPEED_MM_S: f32 = 15.0;
/// Commands above this are checked for stall.
pub const STALL_CMD_MM_S: f32 = 80.0;
/// How long a stall must last.
pub const STALL_MS: u32 = 600;
/// Per-side current limit.
pub const OVERCURRENT_MA: u32 = 4000;
/// How long the current may exceed the limit.
pub const OVERCURRENT_MS: u32 = 200;
/// Largest front/rear speed difference of one side.
pub const ENCODER_MISMATCH_MM_S: f32 = 150.0;
/// How long the mismatch must last.
pub const ENCODER_MISMATCH_MS: u32 = 1000;
/// Speed cap without a gyro.
pub const IMU_FAULT_SPEED_CAP_PERMILLE: u16 = 300;
/// Least share of both targets when a side runs out of voltage.
pub const MIN_SPEED_SHARE: f32 = 0.5;
/// Geometric track, never calibrated: what the slip rule compares with.
pub const TRACK_M: f32 = 0.188;
/// Largest effective track over the geometric one.
pub const SLIP_TRACK_FACTOR_MAX: f32 = 2.0;
/// Yaw gap between the gyro and the wheels that counts as slip.
pub const SLIP_YAW_RAD_S: f32 = 0.3;
/// How far the rims must roll while the gap lasts.
pub const SLIP_MM: f32 = 450.0;
/// Feed-forward, per-mille per mm/s (sim/control.py).
pub const PI_KFF: f32 = 1.8650969893581486;
/// Proportional gain, per-mille per mm/s.
pub const PI_KP: f32 = 1.2433979929054324;
/// Integral gain, per-mille per mm.
pub const PI_KI: f32 = 15.542474911317907;
/// Reference model: fraction of the gap closed per tick.
pub const PI_REF_ALPHA: f32 = 0.22119921692859512;
/// Process: linear acceleration.
pub const EKF_ACCEL_NOISE_M_S2: f32 = 1.5;
/// Process: angular acceleration.
pub const EKF_ALPHA_NOISE_RAD_S2: f32 = 8.0;
/// Process: sideways creep.
pub const EKF_SLIP_NOISE_M_RT_S: f32 = 0.004;
/// Prior on the gyro bias.
pub const EKF_GYRO_BIAS_SIGMA0_RAD_S: f32 = 0.02;
/// Process: bias random walk.
pub const EKF_GYRO_BIAS_WALK_RAD_S_RT_S: f32 = 5e-05;
/// Encoder speed noise.
pub const EKF_ENC_V_SIGMA_M_S: f32 = 0.01;
/// Encoder yaw-rate noise while moving.
pub const EKF_ENC_W_SIGMA_RAD_S: f32 = 0.02;
/// Extra encoder yaw-rate noise per rad/s.
pub const EKF_ENC_W_SLIP_FACTOR: f32 = 0.25;
/// Encoder yaw-rate noise at rest.
pub const EKF_ENC_W_REST_SIGMA_RAD_S: f32 = 0.001;
/// Gyro noise.
pub const EKF_GYRO_SIGMA_RAD_S: f32 = 0.0014;
/// MPU-6500 address.
pub const IMU_I2C_ADDR: u8 = 0x68;
/// GYRO_CONFIG full-scale code.
pub const IMU_GYRO_FS_CODE: u8 = 1;
/// Low-pass filter code.
pub const IMU_DLPF_CODE: u8 = 3;
/// IMU output rate.
pub const IMU_SAMPLE_HZ: u32 = 100;
/// Gyro raw count to rad/s.
pub const GYRO_RAD_S_PER_LSB: f32 = 0.0002664624812205083;
/// RPLIDAR C1 UART.
pub const LIDAR_BAUD: u32 = 460800;
/// One lidar rotation.
pub const LIDAR_PERIOD_S: f32 = 0.1;
/// Cells per pack (both packs).
pub const BATTERY_CELLS: u8 = 3;
/// Battery divider, top resistor (both packs).
pub const DIVIDER_TOP_OHM: u32 = 100000;
/// Battery divider, bottom resistor.
pub const DIVIDER_BOTTOM_OHM: u32 = 22000;
/// BTS7960 current-sense ratio (typical).
pub const IS_KILIS: u32 = 8500;
/// Resistance the sense current flows through.
pub const IS_EFFECTIVE_OHM: u32 = 1000;

/// GPIO numbers (ESP32 DevKit V1). `rover-board` asserts its wiring against these.
pub mod pins {
    /// `left_rpwm`.
    pub const LEFT_RPWM: u8 = 18;
    /// `left_lpwm`.
    pub const LEFT_LPWM: u8 = 19;
    /// `right_rpwm`.
    pub const RIGHT_RPWM: u8 = 16;
    /// `right_lpwm`.
    pub const RIGHT_LPWM: u8 = 17;
    /// `driver_enable`.
    pub const DRIVER_ENABLE: u8 = 23;
    /// `i2c_sda`.
    pub const I2C_SDA: u8 = 21;
    /// `i2c_scl`.
    pub const I2C_SCL: u8 = 22;
    /// `lidar_rx`.
    pub const LIDAR_RX: u8 = 27;
    /// `lidar_tx`.
    pub const LIDAR_TX: u8 = 25;
    /// `status_led`.
    pub const STATUS_LED: u8 = 2;
    /// `battery_motor_adc`.
    pub const BATTERY_MOTOR_ADC: u8 = 34;
    /// `battery_compute_adc`.
    pub const BATTERY_COMPUTE_ADC: u8 = 35;
    /// `current_left_adc`.
    pub const CURRENT_LEFT_ADC: u8 = 36;
    /// `current_right_adc`.
    pub const CURRENT_RIGHT_ADC: u8 = 39;
    /// `enc_fl_a`.
    pub const ENC_FL_A: u8 = 32;
    /// `enc_fl_b`.
    pub const ENC_FL_B: u8 = 33;
    /// `enc_rl_a`.
    pub const ENC_RL_A: u8 = 26;
    /// `enc_rl_b`.
    pub const ENC_RL_B: u8 = 13;
    /// `enc_fr_a`.
    pub const ENC_FR_A: u8 = 14;
    /// `enc_fr_b`.
    pub const ENC_FR_B: u8 = 4;
    /// `enc_rr_a`.
    pub const ENC_RR_A: u8 = 5;
    /// `enc_rr_b`.
    pub const ENC_RR_B: u8 = 15;
}
