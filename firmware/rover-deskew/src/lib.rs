//! Lidar scan deskew (docs/derivations/05-scan-deskew.md).
//!
//! The RPLIDAR C1 takes 100 ms for one rotation. A rover at 0.5 m/s moves 5 cm in that time, so
//! the points of one rotation were not measured from one place. [`deskew_point`] moves a point into
//! the robot frame at the end of the rotation, assuming a constant twist during it. Units are the
//! lidar's wire units: angle in 1/64 degree clockwise, distance in 1/4 mm, zero meaning "no return".
#![no_std]

/// Angle units in one rotation.
pub const Q6_PER_REV: i32 = 360 * 64;

const RAD_PER_Q6: f32 = core::f32::consts::PI / (180.0 * 64.0);

/// The twist the scan was taken under and the rotation period.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Motion {
    /// Forward speed, m/s.
    pub v_m_s: f32,
    /// Yaw rate, rad/s, counter-clockwise positive.
    pub w_rad_s: f32,
    /// Time of one lidar rotation, seconds.
    pub period_s: f32,
    /// Angle of the first point of the rotation, 1/64 degree: where the sweep began.
    pub start_q6: u16,
}

/// One point, measured when the beam was at `angle_q6` of a clockwise rotation that started at
/// `m.start_q6`. Returns the corrected `(angle_q6, dist_q2)`.
#[must_use]
pub fn deskew_point(angle_q6: u16, dist_q2: u16, m: Motion) -> (u16, u16) {
    if dist_q2 == 0 {
        return (angle_q6, 0);
    }
    let swept = (i32::from(angle_q6) - i32::from(m.start_q6)).rem_euclid(Q6_PER_REV);
    let age = m.period_s * (1.0 - swept as f32 / Q6_PER_REV as f32); // seconds before the end
    let phi = -f32::from(angle_q6) * RAD_PER_Q6; // counter-clockwise radians
    let r = f32::from(dist_q2) * 0.000_25;
    let (px, py) = (r * libm::cosf(phi), r * libm::sinf(phi));
    let dth = m.w_rad_s * age;
    let half = dth / 2.0;
    let (tx, ty) = (m.v_m_s * age * libm::cosf(half), m.v_m_s * age * libm::sinf(half));
    let (qx, qy) = (px - tx, py - ty);
    let (c, s) = (libm::cosf(dth), libm::sinf(dth));
    let (ex, ey) = (c * qx + s * qy, -s * qx + c * qy); // rotate by -dth
    let dist = libm::sqrtf(ex * ex + ey * ey);
    let ang = -libm::atan2f(ey, ex) / RAD_PER_Q6;
    let a = (libm::roundf(ang) as i32).rem_euclid(Q6_PER_REV);
    (a as u16, libm::roundf(dist * 4000.0).min(65535.0) as u16)
}

/// Deskew a whole rotation in place. Each item is `(angle_q6, dist_q2)`.
pub fn deskew_in_place<'a>(points: impl Iterator<Item = (&'a mut u16, &'a mut u16)>, m: Motion) {
    for (angle, dist) in points {
        (*angle, *dist) = deskew_point(*angle, *dist, m);
    }
}

/// Nothing to correct below these speeds: the shift would be under a millimetre.
#[must_use]
pub fn is_worth_it(m: Motion) -> bool {
    libm::fabsf(m.v_m_s) > 0.01 || libm::fabsf(m.w_rad_s) > 0.02
}
