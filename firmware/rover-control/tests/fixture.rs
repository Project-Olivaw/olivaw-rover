//! The controller against fixtures/pi.json and docs/derivations/04-wheel-speed-pi.md.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

use rover_control::{PiGains, SpeedPi, speed_share};
use rover_params as p;
use serde_json::Value;

const GAINS: PiGains = PiGains {
    kff: p::PI_KFF,
    kp: p::PI_KP,
    ki: p::PI_KI,
    ref_alpha: p::PI_REF_ALPHA,
};

#[test]
fn closed_loop_trace_matches_the_reference() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/pi.json");
    let fx: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    assert!((fx["gains"]["kp_permille_per_mm_s"].as_f64().unwrap() as f32 - p::PI_KP).abs() < 1e-5);
    let mut pi = SpeedPi::new(
        GAINS,
        fx["dt"].as_f64().unwrap() as f32,
        fx["limit_permille"].as_f64().unwrap() as f32,
    );
    let rows = fx["rows"].as_array().unwrap();
    assert!(rows.len() >= 100);
    let mut saturated = 0;
    for (k, row) in rows.iter().enumerate() {
        let (target, measured, want) = (
            row[0].as_f64().unwrap(),
            row[1].as_f64().unwrap(),
            row[2].as_f64().unwrap(),
        );
        let got = pi.step(target as f32, measured as f32);
        assert!((f64::from(got) - want).abs() < 0.05, "tick {k}: {got} vs {want}");
        saturated += usize::from(got >= 1000.0);
    }
    assert!(saturated > 5, "the trace includes a saturated stretch");
}

#[test]
fn derivation_04_gains() {
    // K = 536.17 mm/s at full duty, tau = 0.08 s, lambda = 0.12 s
    assert!((p::PI_KFF - 1.8651).abs() < 1e-4);
    assert!((p::PI_KP - 1.2434).abs() < 1e-4);
    assert!((p::PI_KI - 15.542).abs() < 1e-3);
    assert!((p::PI_REF_ALPHA - 0.2212).abs() < 1e-4);
    // first tick of a 300 mm/s step from rest: model 66.36, error 66.36
    let mut pi = SpeedPi::new(GAINS, 0.02, 1000.0);
    let u = pi.step(300.0, 0.0);
    assert!((u - (559.53 + 82.51)).abs() < 0.05, "{u}");
    assert!((pi.integral() - 20.63).abs() < 0.01);
}

#[test]
fn saturation_does_not_charge_the_integral() {
    let mut pi = SpeedPi::new(GAINS, 0.02, 1000.0);
    let mut out = 0.0;
    for _ in 0..500 {
        out = pi.step(500.0, 100.0);
    }
    assert!(out == 1000.0 && pi.integral().abs() < 100.0);
    pi.set_limit(300.0);
    assert_eq!(pi.step(500.0, 100.0), 300.0);
    pi.reset();
    assert_eq!((pi.step(0.0, 0.0), pi.integral()), (0.0, 0.0));
}

#[test]
fn a_flat_pack_slows_both_sides_together_as_in_the_reference() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/share.json");
    let fx: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    let dt = fx["dt"].as_f64().unwrap() as f32;
    let floor = fx["floor"].as_f64().unwrap() as f32;
    assert_eq!(floor, p::MIN_SPEED_SHARE);
    let mut sides = [SpeedPi::new(GAINS, dt, 1000.0); 2];
    let rows = fx["rows"].as_array().unwrap();
    for (k, row) in rows.iter().enumerate() {
        let v: Vec<f32> = (0..7).map(|i| row[i].as_f64().unwrap() as f32).collect();
        let share = speed_share([v[0], v[1]], &sides, floor);
        assert!((share - v[4]).abs() < 1e-3, "tick {k}: {share} vs {}", v[4]);
        for i in 0..2 {
            let got = sides[i].step(v[i] * share, v[2 + i]);
            assert!((got - v[5 + i]).abs() < 0.5, "tick {k}: {got} vs {}", v[5 + i]);
        }
        if k % 60 == 59 {
            assert!(share < 0.95, "10.5 V is not enough for 500 mm/s");
            let (asked, got) = (v[0] / v[1], v[2] / v[3]);
            assert!((asked - got).abs() < 0.01, "the path bent: {got} for {asked}");
        }
    }
}

#[test]
fn derivation_04_speed_share() {
    // corrections of 60 and 100 per-mille: an error of 0 against the model leaves the integral alone
    let mut sides = [SpeedPi::new(GAINS, 0.02, 1000.0); 2];
    for (pi, want) in sides.iter_mut().zip([60.0f32, 100.0]) {
        // target 0, measured -x: model 0, so e = x and the correction is kp x on the first tick
        pi.step(0.0, -want / p::PI_KP);
    }
    let share = speed_share([400.0, 500.0], &sides, 0.5);
    assert!((share - 0.96510).abs() < 1e-4, "{share}");
    assert_eq!(speed_share([-400.0, -500.0], &sides, 0.5), 1.0);
    assert_eq!(speed_share([0.0, 0.0], &sides, 0.5), 1.0);
    assert_eq!(speed_share([400.0, 500.0], &sides, 0.99), 0.99);
}
