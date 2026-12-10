//! Skid-steer dead reckoning from wheel travel (docs/derivations/01-skid-steer-odometry.md).
//!
//! A skid-steer rover is treated as a differential drive whose track is wider than the real one:
//! the *effective* track, found by calibration. Everything is single precision, like the ESP32's FPU.
#![no_std]

use core::f32::consts::PI;

/// What the calibration procedure estimates (docs/derivations/03-calibration.md).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Calibration {
    /// Rim travel of one count, left side, metres.
    pub m_per_count_left: f32,
    /// Rim travel of one count, right side, metres.
    pub m_per_count_right: f32,
    /// Effective track, metres.
    pub track_eff_m: f32,
    /// Gyro reading over true rate.
    pub gyro_scale: f32,
}

/// Speed and yaw rate.
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub struct Twist {
    /// Forward speed, m/s.
    pub v_m_s: f32,
    /// Yaw rate, rad/s, counter-clockwise positive.
    pub w_rad_s: f32,
}

/// Position and heading in the frame the robot booted in.
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub struct Pose {
    /// Metres, forward at boot.
    pub x_m: f32,
    /// Metres, left at boot.
    pub y_m: f32,
    /// Radians in (-pi, pi], counter-clockwise.
    pub theta_rad: f32,
}

/// Angle in (-pi, pi].
#[must_use]
pub fn wrap(mut angle: f32) -> f32 {
    while angle > PI {
        angle -= 2.0 * PI;
    }
    while angle <= -PI {
        angle += 2.0 * PI;
    }
    angle
}

/// Encoder-only pose.
#[derive(Debug, Clone, Copy)]
pub struct Odometry {
    cal: Calibration,
    pose: Pose,
}

impl Odometry {
    /// Starts at the origin, heading along x.
    #[must_use]
    pub const fn new(cal: Calibration) -> Self {
        Self {
            cal,
            pose: Pose {
                x_m: 0.0,
                y_m: 0.0,
                theta_rad: 0.0,
            },
        }
    }

    /// The twist the encoders report for one tick. Counts are the mean of the two wheels of a side.
    #[must_use]
    pub fn twist(&self, d_left_counts: f32, d_right_counts: f32, dt_s: f32) -> Twist {
        let dl = d_left_counts * self.cal.m_per_count_left;
        let dr = d_right_counts * self.cal.m_per_count_right;
        Twist {
            v_m_s: (dr + dl) / 2.0 / dt_s,
            w_rad_s: (dr - dl) / self.cal.track_eff_m / dt_s,
        }
    }

    /// Advance by one tick of wheel travel (midpoint rule).
    pub fn step(&mut self, d_left_counts: f32, d_right_counts: f32) {
        let dl = d_left_counts * self.cal.m_per_count_left;
        let dr = d_right_counts * self.cal.m_per_count_right;
        let ds = (dr + dl) / 2.0;
        let dth = (dr - dl) / self.cal.track_eff_m;
        let mid = self.pose.theta_rad + dth / 2.0;
        self.pose.x_m += ds * libm::cosf(mid);
        self.pose.y_m += ds * libm::sinf(mid);
        self.pose.theta_rad = wrap(self.pose.theta_rad + dth);
    }

    /// Where the encoders believe the robot is.
    #[must_use]
    pub const fn pose(&self) -> Pose {
        self.pose
    }

    /// The calibration in use.
    #[must_use]
    pub const fn calibration(&self) -> Calibration {
        self.cal
    }
}
