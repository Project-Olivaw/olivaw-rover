use crate::CoreConfig;

/// How far the gyro is from every yaw rate that these wheel speeds can mean, rad/s: zero when it
/// lies between the wheels' yaw rate and that rate over the largest track factor
/// (docs/derivations/07-holding-and-slip.md). Wheels that all spin straight ahead leave no gap.
#[must_use]
pub fn yaw_gap(cfg: &CoreConfig, side_mm_s: [f32; 2], gyro_rad_s: f32) -> f32 {
    let wheels = (side_mm_s[1] - side_mm_s[0]) / 1000.0 / cfg.track_m;
    let least = wheels / cfg.slip_track_factor_max;
    let (lo, hi) = (wheels.min(least), wheels.max(least));
    (lo - gyro_rad_s).max(gyro_rad_s - hi).max(0.0)
}
