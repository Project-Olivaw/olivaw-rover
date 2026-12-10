//! The encoder crate against fixtures/quadrature.json (written by the Python reference) and the
//! numbers of docs/derivations/06-quadrature-and-speed.md.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

use rover_encoder::{Decoder, WheelSpeed, counter_delta, step};
use serde_json::Value;

fn fixture() -> Value {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/quadrature.json");
    serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap()
}

#[test]
fn sequences_decode_like_the_reference() {
    for seq in fixture()["sequences"].as_array().unwrap() {
        let states: Vec<u8> = seq["states"]
            .as_array()
            .unwrap()
            .iter()
            .map(|s| s.as_u64().unwrap() as u8)
            .collect();
        let mut dec = Decoder::new(states[0]);
        for s in &states[1..] {
            dec.push(*s);
        }
        assert_eq!(
            i64::from(dec.count),
            seq["count"].as_i64().unwrap(),
            "{}",
            seq["name"]
        );
        assert_eq!(
            u64::from(dec.errors),
            seq["errors"].as_u64().unwrap(),
            "{}",
            seq["name"]
        );
    }
}

#[test]
fn counter_wrap_matches_the_reference() {
    for c in fixture()["counter_deltas"].as_array().unwrap() {
        let (prev, curr, limit) = (
            c["prev"].as_i64().unwrap(),
            c["curr"].as_i64().unwrap(),
            c["limit"].as_i64().unwrap(),
        );
        assert_eq!(
            i64::from(counter_delta(prev as i16, curr as i16, limit as i16)),
            c["delta"].as_i64().unwrap()
        );
    }
}

#[test]
fn wheel_speed_matches_the_reference() {
    let fx = fixture();
    let ws = &fx["wheel_speed"];
    assert_eq!(
        ws["window"].as_u64().unwrap() as usize,
        rover_params::SPEED_WINDOW_TICKS
    );
    let mut speed = WheelSpeed::<{ rover_params::SPEED_WINDOW_TICKS }>::new(
        rover_params::M_PER_COUNT_LEFT,
        rover_params::TICK_S,
    );
    for s in ws["samples"].as_array().unwrap() {
        let mm_s = speed.push(s["delta"].as_i64().unwrap() as i32) * 1000.0;
        assert!(
            (f64::from(mm_s) - s["mm_s"].as_f64().unwrap()).abs() < 0.01,
            "{mm_s} vs {}",
            s["mm_s"]
        );
    }
}

#[test]
fn derivation_06_numbers() {
    // forward is A leading B: 00 -> 10 -> 11 -> 01 -> 00 is four counts
    assert_eq!([step(0, 2), step(2, 3), step(3, 1), step(1, 0)], [1, 1, 1, 1]);
    assert_eq!(step(0, 3), rover_encoder::ILLEGAL);
    // 11 pulses x 4 edges x 46.8 = 2059.2 counts per wheel turn; 0.1221 mm per count
    assert!((rover_params::COUNTS_PER_WHEEL_REV - 2059.2).abs() < 1e-3);
    assert!((rover_params::M_PER_COUNT_LEFT * 1e6 - 122.051).abs() < 0.01);
    // one count in an 80 ms window is 1.526 mm/s: the speed resolution
    let mut speed = WheelSpeed::<4>::new(rover_params::M_PER_COUNT_LEFT, 0.02);
    let mut last = 0.0;
    for d in [0, 0, 0, 1] {
        last = speed.push(d);
    }
    assert!((last * 1000.0 - 1.526).abs() < 1e-3);
    assert_eq!(counter_delta(16380, 5, 16384), 9);
}

#[test]
fn stillness_needs_a_full_quiet_window() {
    let mut speed = WheelSpeed::<4>::new(1.0, 1.0);
    for _ in 0..3 {
        speed.push(0);
        assert!(!speed.is_still());
    }
    speed.push(0);
    assert!(speed.is_still());
    speed.push(1);
    assert!(!speed.is_still());
}
