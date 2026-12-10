//! The rover's frames, next to `olivaw-proto` (docs/protocol.md).
//!
//! The car's contract is untouched: same BLE service, same drive, telemetry and control
//! characteristics, same MQTT topics. The rover adds two notify characteristics and three topics.
//! Binary frames are little-endian with a version byte first, like the car's telemetry frame; the
//! JSON forms are the same structs through serde.
#![no_std]

mod health;
mod odom;

pub use health::{HEALTH_LEN, HealthFrame, faults};
pub use odom::{ODOM_LEN, OdomFrame, RawSample, odom_flags};

/// BLE characteristic for [`OdomFrame`] (notify): the car's service UUID with the last byte `f4`.
pub const ODOM_CHARACTERISTIC_UUID: &str = "12345678-1234-5678-1234-56789abcdef4";
/// BLE characteristic for [`HealthFrame`] (notify).
pub const HEALTH_CHARACTERISTIC_UUID: &str = "12345678-1234-5678-1234-56789abcdef5";
/// MQTT topic segment for [`OdomFrame`] as JSON: `olivaw/<car_id>/odom`.
pub const TOPIC_ODOM: &str = "odom";
/// MQTT topic segment for [`HealthFrame`] as JSON.
pub const TOPIC_HEALTH: &str = "health";
/// MQTT topic segment for [`RawSample`] as JSON, published only while calibration logging is on.
pub const TOPIC_ODOM_RAW: &str = "odom_raw";
/// Version byte of both binary frames.
pub const FRAME_VERSION: u8 = 1;

/// Why a frame could not be decoded.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum FrameError {
    /// Fewer bytes than the frame needs.
    TooShort,
    /// A version this code does not know.
    Version(u8),
}
