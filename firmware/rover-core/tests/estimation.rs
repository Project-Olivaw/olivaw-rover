//! The estimator inside the control tick, on the bench plant.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

mod plant;

use plant::Plant;
use rover_proto::odom_flags;

#[test]
fn a_straight_run_is_measured_in_millimetres() {
    let mut rover = Plant::new();
    rover.run(1000, None);
    let tick = rover.run(4000, Some((500, 500)));
    let expected = tick.raw.counts[0] as f32 * rover_params::M_PER_COUNT_LEFT * 1000.0;
    assert!(expected > 800.0);
    assert!(
        (tick.odom.x_mm as f32 - expected).abs() < 6.0,
        "{} vs {expected}",
        tick.odom.x_mm
    );
    assert!(tick.odom.y_mm.abs() <= 2 && tick.odom.heading_e4rad.abs() < 60);
    assert_eq!(tick.odom.flags, odom_flags::FUSED | odom_flags::MOVING);
    assert!((i32::from(tick.odom.v_mm_s) - 250).abs() <= 5);
}

#[test]
fn the_counters_may_wrap_many_times() {
    let mut rover = Plant::new();
    let tick = rover.run(20_000, Some((1000, 1000)));
    assert!(
        tick.raw.counts[0] > 60_000,
        "past the 16384 wrap several times: {}",
        tick.raw.counts[0]
    );
    let metres = tick.raw.counts[0] as f32 * rover_params::M_PER_COUNT_LEFT;
    assert!((tick.odom.x_mm as f32 / 1000.0 - metres).abs() < 0.03);
}

#[test]
fn a_spin_turns_the_heading_and_the_bias_does_not_leak() {
    let mut rover = Plant::new();
    rover.run(2000, None); // parked: the filter learns the gyro bias
    let tick = rover.run(3000, Some((-300, 300)));
    assert!(
        tick.odom.omega_mrad_s > 800,
        "150 mm/s each way over 0.188 m is 1.6 rad/s, got {}",
        tick.odom.omega_mrad_s
    );
    rover.run(600, Some((0, 0)));
    let parked = rover.run(3000, None);
    assert_eq!(parked.odom.flags, odom_flags::FUSED | odom_flags::AT_REST);
    let later = rover.run(5000, None);
    assert!(
        (i32::from(later.odom.heading_e4rad) - i32::from(parked.odom.heading_e4rad)).abs() <= 20,
        "heading holds while parked"
    );
    assert_eq!(later.odom.omega_mrad_s, 0);
}

#[test]
fn raw_yaw_is_the_integral_of_the_raw_gyro() {
    let mut rover = Plant::new();
    rover.gyro_bias_rad_s = 0.01;
    let tick = rover.run(10_000, None);
    assert!(
        (tick.raw.gyro_yaw_e4rad - 1000).abs() <= 2,
        "0.01 rad/s for 10 s, bias included: {}",
        tick.raw.gyro_yaw_e4rad
    );
}
