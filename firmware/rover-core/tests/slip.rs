//! Wheels that turn without moving the robot, as far as the gyro can tell
//! (docs/derivations/07-holding-and-slip.md), and the path on a low battery (04).
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

mod plant;

use plant::Plant;
use rover_core::{Actuation, CoreConfig, yaw_gap};
use rover_proto::faults;
use serde_json::Value;

#[test]
fn the_yaw_gap_is_the_reference() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/slip.json");
    let fx: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    let cfg = CoreConfig::from_params();
    assert_eq!(fx["track_m"].as_f64().unwrap() as f32, cfg.track_m);
    assert_eq!(
        fx["factor_max"].as_f64().unwrap() as f32,
        cfg.slip_track_factor_max
    );
    let cases = fx["cases"].as_array().unwrap();
    assert!(cases.len() >= 10);
    for case in cases {
        let v: Vec<f32> = (0..4).map(|i| case[i].as_f64().unwrap() as f32).collect();
        let got = yaw_gap(&cfg, [v[0], v[1]], v[2]);
        assert!((got - v[3]).abs() < 1e-5, "{v:?}: {got}");
    }
}

#[test]
fn wheels_that_turn_a_wedged_robot_stop_until_clear() {
    let mut rover = Plant::new();
    rover.run(1000, None);
    rover.yaw_follows = 0.0;
    let tick = rover.run(1500, Some((-400, 400)));
    assert!(matches!(tick.actuation, Actuation::Drive(_)), "it must last");
    // 200 mm/s: 450 mm take 2.25 s, and the ramp a little more
    let tick = rover.run(1200, Some((-400, 400)));
    assert_eq!(
        (tick.actuation, tick.health.faults),
        (Actuation::Brake, faults::SLIP)
    );
    let tick = rover.run(1000, Some((-400, 400)));
    assert_eq!(tick.actuation, Actuation::Brake, "latched");
    rover.yaw_follows = 1.0;
    rover.core.clear();
    let tick = rover.run(3000, Some((-400, 400)));
    assert!(matches!(tick.actuation, Actuation::Drive(_)) && tick.health.faults == 0);
}

#[test]
fn a_corner_caught_on_a_post_is_seen() {
    let mut rover = Plant::new();
    rover.run(1000, None);
    rover.run(1000, Some((600, 600)));
    rover.yaw_forced_rad_s = 0.5;
    let tick = rover.run(1700, Some((600, 600)));
    assert_eq!(
        (tick.actuation, tick.health.faults),
        (Actuation::Brake, faults::SLIP)
    );
}

#[test]
fn an_honest_turn_and_the_edge_of_a_ramp_are_not_slip() {
    // every track factor from 1.0 to the limit, and both ways round
    for factor in [1.0f32, 1.2, 1.6, 1.95] {
        for turn in [400i16, -1000] {
            let mut rover = Plant::new();
            rover.yaw_follows = rover_params::TRACK_EFF_M / rover_params::TRACK_M / factor;
            rover.run(1000, None);
            let tick = rover.run(4000, Some((-turn, turn)));
            assert_eq!(tick.health.faults, 0, "factor {factor}, turn {turn}");
        }
    }
    // the longest honest gap of the simulated ramps, 330 mm of rim travel, at two speeds
    for (cmd, ms) in [((0i16, 600i16), 1100u32), ((0, 300), 2200)] {
        let mut rover = Plant::new();
        rover.run(1000, None);
        rover.run(1000, Some(cmd));
        rover.yaw_follows = 0.0;
        rover.run(ms, Some(cmd));
        rover.yaw_follows = 1.0;
        assert_eq!(rover.run(3000, Some(cmd)).health.faults, 0);
    }
}

#[test]
fn what_the_gyro_cannot_contradict_is_not_reported() {
    // all wheels spinning straight against a wall look like driving: docs/safety.md says so
    let mut rover = Plant::new();
    rover.run(1000, None);
    let tick = rover.run(5000, Some((600, 600)));
    assert_eq!(tick.health.faults, 0);
    // and without a gyro there is nothing to compare with
    let mut rover = Plant::new();
    rover.gyro = false;
    rover.yaw_follows = 0.0;
    assert_eq!(
        rover.run(5000, Some((-400, 400))).health.faults,
        faults::IMU_FAULT
    );
}

#[test]
fn a_low_battery_slows_the_curve_and_does_not_open_it() {
    let mut rover = Plant::new();
    rover.load = 0.8; // 429 mm/s at full duty
    let tick = rover.run(3000, Some((800, 1000)));
    let [left, _, right, _] = tick.health.wheel_mm_s.map(f32::from);
    assert!(
        (left / right - 0.8).abs() < 0.01,
        "{left} and {right} for 400 and 500"
    );
    assert!(
        (right - 429.0).abs() < 6.0,
        "the weak side gives all it has: {right}"
    );
    assert_eq!(tick.health.faults, 0);
}
