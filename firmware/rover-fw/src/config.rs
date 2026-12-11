//! Every number of the binary that is not in `hardware/params.toml`: periods, buffer-free plumbing
//! and the per-robot identity. Robot constants come from `rover-params` (generated).

use olivaw_battery::{AdcModel, Divider, MonitorConfig};
use rover_core::CoreConfig;

/// Identifier in MQTT topics (`olivaw/<CAR_ID>/...`) and the MQTT client id.
pub const CAR_ID: &str = rover_params::CAR_ID;
/// BLE advertised name. In the olivaw-pilot app set Settings > device name to this.
pub const BLE_NAME: &str = rover_params::BLE_NAME;
/// Static random BLE address (top two bits set). Different from the car's.
pub const BLE_ADDRESS: [u8; 6] = [0xC2, 0x02, 0x1A, 0xC0, 0xFF, 0xEE];

/// Wheel sign per encoder (FL, RL, FR, RR): `-1` where rolling forward counts down. Set during
/// docs/04-encoder-and-motor-bring-up.md; the right side is mirrored, so expect to flip it.
pub const ENCODER_SIGN: [i8; 4] = [1, 1, 1, 1];

/// The control core's configuration: the generated constants plus the two board facts.
pub const fn core() -> CoreConfig {
    let mut cfg = CoreConfig::from_params();
    cfg.counter_limit = rover_board::pins::COUNTER_LIMIT;
    cfg.encoder_sign = ENCODER_SIGN;
    cfg
}

/// Control ticks between battery readings (2 Hz).
pub const BATTERY_EVERY_TICKS: u32 = 25;
/// ADC samples averaged per battery reading.
pub const BATTERY_SAMPLES: usize = 8;
/// Both dividers: 100 kOhm over 22 kOhm, as on the car.
pub const BATTERY_DIVIDER: Divider = Divider::CAR_3S;
const _: () = assert!(rover_params::DIVIDER_TOP_OHM == 100_000 && rover_params::DIVIDER_BOTTOM_OHM == 22_000);
/// Raw code to millivolts at 11 dB. `[measure]`: calibrate with a multimeter and replace.
pub const BATTERY_ADC_MODEL: AdcModel = AdcModel::ESP32_11DB_NOMINAL;
/// Raw code to millivolts at 0 dB (current sense). `[measure]`.
pub const CURRENT_ADC_MODEL: AdcModel = rover_board::analog::ADC_0DB_NOMINAL;
/// Low and critical thresholds of a 3S pack, with hysteresis.
pub const BATTERY_MONITOR: MonitorConfig = MonitorConfig::CAR_3S;
/// Below this a divider is taken as not wired: report 0 and never inhibit.
pub const BATTERY_MIN_PLAUSIBLE_MV: u32 = 6_000;

/// Control ticks between odometry publications (10 Hz).
pub const ODOM_EVERY_TICKS: u32 = 5;
/// Telemetry snapshot period, milliseconds (5 Hz, the BLE notify rate of the car's frame).
pub const TELEMETRY_PERIOD_MS: u64 = 200;
/// Battery Level (0x2A19) notify period and the log line, in telemetry ticks (5 s).
pub const BATTERY_LEVEL_EVERY_TICKS: u32 = 25;
/// Wheel-speed log line while any wheel turns, in telemetry ticks (1 s).
pub const WHEEL_LOG_EVERY_TICKS: u32 = 5;
/// RSSI read period, in telemetry ticks (1 s).
pub const RSSI_EVERY_TICKS: u32 = 5;
/// Odometry notifications over BLE: every n-th 10 Hz sample (5 Hz).
pub const BLE_ODOM_EVERY: u32 = 2;
/// MQTT telemetry and health publish period, in telemetry ticks (1 Hz).
pub const MQTT_TELEMETRY_EVERY_TICKS: u32 = 5;
/// MQTT keep-alive, seconds.
pub const MQTT_KEEP_ALIVE_S: u16 = 30;
/// Reconnect back-off after a network failure, seconds.
pub const NET_RETRY_S: u64 = 5;
/// Scans are deskewed on the robot before they are published.
pub const DESKEW_SCANS: bool = true;
/// `+1.0` when the IMU's z axis points up (the module lies flat, parts up), `-1.0` when it is
/// mounted upside down. `[measure]`: turning left must give a positive yaw rate (docs/04).
pub const GYRO_Z_SIGN: f32 = 1.0;
