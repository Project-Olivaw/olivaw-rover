//! The pin map. The numbers live in `hardware/params.toml` and reach this crate through
//! `rover-params`; the assertions below fail the build if the typed GPIOs that [`crate::Board`]
//! takes ever disagree with that file. The reasons for each pin are in
//! `hardware/schematics/pinmap.md` (generated, with the strapping and input-only checks).

use rover_params::pins as p;

const _: () = assert!(p::LEFT_RPWM == 18 && p::LEFT_LPWM == 19);
const _: () = assert!(p::RIGHT_RPWM == 16 && p::RIGHT_LPWM == 17);
const _: () = assert!(p::DRIVER_ENABLE == 23);
const _: () = assert!(p::I2C_SDA == 21 && p::I2C_SCL == 22);
const _: () = assert!(p::LIDAR_RX == 27 && p::LIDAR_TX == 25);
const _: () = assert!(p::STATUS_LED == 2);
const _: () = assert!(p::BATTERY_MOTOR_ADC == 34 && p::BATTERY_COMPUTE_ADC == 35);
const _: () = assert!(p::CURRENT_LEFT_ADC == 36 && p::CURRENT_RIGHT_ADC == 39);
const _: () = assert!(p::ENC_FL_A == 32 && p::ENC_FL_B == 33);
const _: () = assert!(p::ENC_RL_A == 26 && p::ENC_RL_B == 13);
const _: () = assert!(p::ENC_FR_A == 14 && p::ENC_FR_B == 4);
const _: () = assert!(p::ENC_RR_A == 5 && p::ENC_RR_B == 15);

/// The value the pulse counters reset at, plus and minus. A wheel at full speed makes about 90
/// counts per 20 ms tick, far below half of this.
pub const COUNTER_LIMIT: i16 = 16384;
/// Glitch filter of the pulse counters, in 12.5 ns APB clock cycles (the maximum: 12.8 us).
/// The shortest real pulse, at 128 rpm, lasts about 220 us.
pub const COUNTER_FILTER_CYCLES: u16 = 1023;
/// I2C clock for the MPU-6500.
pub const I2C_HZ: u32 = 400_000;
