use crate::{FRAME_VERSION, FrameError};
use serde::{Deserialize, Serialize};

/// Bits of [`OdomFrame::flags`].
pub mod odom_flags {
    /// The pose comes from the EKF with a healthy gyro (otherwise: encoders only).
    pub const FUSED: u8 = 1;
    /// At least one wheel turned during the last speed window.
    pub const MOVING: u8 = 2;
    /// No wheel turned during the last speed window: the filter is learning the gyro bias.
    pub const AT_REST: u8 = 4;
}

/// Encoded length of [`OdomFrame`].
pub const ODOM_LEN: usize = 20;

/// The estimated pose and twist in the frame the robot booted in.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
pub struct OdomFrame {
    /// [`odom_flags`].
    pub flags: u8,
    /// Milliseconds since boot when the estimate was made.
    pub t_ms: u32,
    /// Millimetres, forward at boot.
    pub x_mm: i32,
    /// Millimetres, left at boot.
    pub y_mm: i32,
    /// Heading in 1e-4 rad, counter-clockwise, within +/- 31416.
    pub heading_e4rad: i16,
    /// Forward speed, mm/s.
    pub v_mm_s: i16,
    /// Yaw rate, mrad/s.
    pub omega_mrad_s: i16,
}

impl OdomFrame {
    /// Little-endian, version byte first.
    #[must_use]
    pub fn encode(&self) -> [u8; ODOM_LEN] {
        let mut b = [0; ODOM_LEN];
        b[0] = FRAME_VERSION;
        b[1] = self.flags;
        b[2..6].copy_from_slice(&self.t_ms.to_le_bytes());
        b[6..10].copy_from_slice(&self.x_mm.to_le_bytes());
        b[10..14].copy_from_slice(&self.y_mm.to_le_bytes());
        b[14..16].copy_from_slice(&self.heading_e4rad.to_le_bytes());
        b[16..18].copy_from_slice(&self.v_mm_s.to_le_bytes());
        b[18..20].copy_from_slice(&self.omega_mrad_s.to_le_bytes());
        b
    }

    /// Decode; bytes after the frame are ignored so a later version may append fields.
    ///
    /// # Errors
    ///
    /// [`FrameError`] when the slice is short or the version is unknown.
    pub fn decode(b: &[u8]) -> Result<Self, FrameError> {
        let b: &[u8; ODOM_LEN] = b
            .get(..ODOM_LEN)
            .and_then(|s| s.try_into().ok())
            .ok_or(FrameError::TooShort)?;
        if b[0] != FRAME_VERSION {
            return Err(FrameError::Version(b[0]));
        }
        Ok(Self {
            flags: b[1],
            t_ms: u32::from_le_bytes([b[2], b[3], b[4], b[5]]),
            x_mm: i32::from_le_bytes([b[6], b[7], b[8], b[9]]),
            y_mm: i32::from_le_bytes([b[10], b[11], b[12], b[13]]),
            heading_e4rad: i16::from_le_bytes([b[14], b[15]]),
            v_mm_s: i16::from_le_bytes([b[16], b[17]]),
            omega_mrad_s: i16::from_le_bytes([b[18], b[19]]),
        })
    }
}

/// What the calibration needs, before any calibration is applied (JSON only).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
pub struct RawSample {
    /// Milliseconds since boot.
    pub t_ms: u32,
    /// Cumulative quadrature counts: front left, rear left, front right, rear right.
    pub counts: [i32; 4],
    /// The raw gyro z integrated since boot, 1e-4 rad: no bias removed, no scale applied.
    pub gyro_yaw_e4rad: i32,
}
