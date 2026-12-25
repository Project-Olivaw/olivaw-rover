use crate::{FRAME_VERSION, FrameError};
use serde::{Deserialize, Serialize};

/// Bits of [`HealthFrame::faults`].
pub mod faults {
    /// A side was commanded to move and did not (latched until Clear).
    pub const STALL: u8 = 1;
    /// A side drew more than the limit (latched until Clear).
    pub const OVERCURRENT: u8 = 2;
    /// Front and rear wheel of one side disagree, or a side runs against its command: a dead or
    /// reversed encoder, or a loose wheel (latched).
    pub const ENCODER_FAULT: u8 = 4;
    /// The gyro does not answer: odometry is encoders only and the duty is capped.
    pub const IMU_FAULT: u8 = 8;
    /// The compute battery is below its warning level.
    pub const COMPUTE_BATTERY_LOW: u8 = 16;
    /// The wheels turn and the robot does not follow, says the gyro (latched until Clear).
    pub const SLIP: u8 = 32;
    /// The faults that stop the robot until a Clear command.
    pub const LATCHING: u8 = STALL | OVERCURRENT | ENCODER_FAULT | SLIP;
}

/// Encoded length of [`HealthFrame`].
pub const HEALTH_LEN: usize = 16;

/// What the car's telemetry frame has no room for.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
pub struct HealthFrame {
    /// [`faults`].
    pub faults: u8,
    /// Compute (Jetson) pack voltage, millivolts. The motor pack is in the car's telemetry frame.
    pub compute_battery_mv: u16,
    /// Current of the left and right driver, milliamperes (two motors each).
    pub current_ma: [u16; 2],
    /// Rim speed per wheel, mm/s: front left, rear left, front right, rear right.
    pub wheel_mm_s: [i16; 4],
}

impl HealthFrame {
    /// Little-endian, version byte first.
    #[must_use]
    pub fn encode(&self) -> [u8; HEALTH_LEN] {
        let mut b = [0; HEALTH_LEN];
        b[0] = FRAME_VERSION;
        b[1] = self.faults;
        b[2..4].copy_from_slice(&self.compute_battery_mv.to_le_bytes());
        b[4..6].copy_from_slice(&self.current_ma[0].to_le_bytes());
        b[6..8].copy_from_slice(&self.current_ma[1].to_le_bytes());
        for (i, w) in self.wheel_mm_s.iter().enumerate() {
            b[8 + 2 * i..10 + 2 * i].copy_from_slice(&w.to_le_bytes());
        }
        b
    }

    /// Decode; bytes after the frame are ignored.
    ///
    /// # Errors
    ///
    /// [`FrameError`] when the slice is short or the version is unknown.
    pub fn decode(b: &[u8]) -> Result<Self, FrameError> {
        let b: &[u8; HEALTH_LEN] = b
            .get(..HEALTH_LEN)
            .and_then(|s| s.try_into().ok())
            .ok_or(FrameError::TooShort)?;
        if b[0] != FRAME_VERSION {
            return Err(FrameError::Version(b[0]));
        }
        let u = |i: usize| u16::from_le_bytes([b[i], b[i + 1]]);
        let s = |i: usize| i16::from_le_bytes([b[i], b[i + 1]]);
        Ok(Self {
            faults: b[1],
            compute_battery_mv: u(2),
            current_ma: [u(4), u(6)],
            wheel_mm_s: [s(8), s(10), s(12), s(14)],
        })
    }
}
