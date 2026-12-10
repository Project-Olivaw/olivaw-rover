//! The odometry against fixtures/odometry.json and docs/derivations/01-skid-steer-odometry.md.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

use rover_odometry::{Calibration, Odometry, wrap};
use serde_json::Value;

fn f(v: &Value) -> f32 {
    v.as_f64().unwrap() as f32
}

#[test]
fn replay_matches_the_reference() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/odometry.json");
    let fx: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    let cal = Calibration {
        m_per_count_left: f(&fx["m_per_count_left"]),
        m_per_count_right: f(&fx["m_per_count_right"]),
        track_eff_m: f(&fx["track_eff_m"]),
        gyro_scale: 1.0,
    };
    let dt = f(&fx["dt"]);
    let mut odo = Odometry::new(cal);
    let mut checks = fx["checks"].as_array().unwrap().iter().peekable();
    assert!(checks.len() > 5);
    for (k, step) in fx["steps"].as_array().unwrap().iter().enumerate() {
        let (dl, dr) = (f(&step[0]), f(&step[1]));
        odo.step(dl, dr);
        if checks
            .peek()
            .is_some_and(|c| c["k"].as_u64().unwrap() as usize == k)
        {
            let c = checks.next().unwrap();
            let (pose, twist) = (odo.pose(), odo.twist(dl, dr, dt));
            assert!((pose.x_m - f(&c["pose"][0])).abs() < 2e-5, "x at {k}");
            assert!((pose.y_m - f(&c["pose"][1])).abs() < 2e-5, "y at {k}");
            assert!(
                wrap(pose.theta_rad - f(&c["pose"][2])).abs() < 2e-5,
                "theta at {k}"
            );
            assert!((twist.v_m_s - f(&c["v"])).abs() < 1e-5 && (twist.w_rad_s - f(&c["w"])).abs() < 1e-5);
        }
    }
    assert!(checks.next().is_none());
}

#[test]
fn derivation_01_one_tick() {
    // 80 counts left, 100 right, 0.122051 mm per count, effective track 0.27 m, 20 ms
    let m = rover_params::M_PER_COUNT_LEFT;
    assert!(
        (rover_params::M_PER_COUNT_LEFT - rover_params::M_PER_COUNT_RIGHT).abs() < 1e-9,
        "uncalibrated in the repository"
    );
    let mut odo = Odometry::new(Calibration {
        m_per_count_left: m,
        m_per_count_right: m,
        track_eff_m: 0.27,
        gyro_scale: 1.0,
    });
    odo.step(80.0, 100.0);
    let pose = odo.pose();
    assert!((pose.x_m - 0.010_984_5).abs() < 1e-7);
    assert!((pose.y_m - 0.000_049_7).abs() < 1e-7);
    assert!((pose.theta_rad - 0.009_040_8).abs() < 1e-7);
    let twist = odo.twist(80.0, 100.0, 0.02);
    assert!((twist.v_m_s - 0.549_23).abs() < 1e-5);
    assert!((twist.w_rad_s - 0.452_04).abs() < 1e-5);
}

#[test]
fn a_spin_in_place_does_not_move_the_origin() {
    let mut odo = Odometry::new(Calibration {
        m_per_count_left: 1e-4,
        m_per_count_right: 1e-4,
        track_eff_m: 0.27,
        gyro_scale: 1.0,
    });
    for _ in 0..500 {
        odo.step(-30.0, 30.0);
    }
    let pose = odo.pose();
    assert!(pose.x_m.abs() < 1e-6 && pose.y_m.abs() < 1e-6);
    assert!(pose.theta_rad > -core::f32::consts::PI && pose.theta_rad <= core::f32::consts::PI);
}
