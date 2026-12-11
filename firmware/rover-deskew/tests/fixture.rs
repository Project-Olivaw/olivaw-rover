//! Deskew against fixtures/deskew.json and docs/derivations/05-scan-deskew.md.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

use rover_deskew::{Motion, deskew_in_place, deskew_point, is_worth_it};
use serde_json::Value;

#[test]
fn points_match_the_reference() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/deskew.json");
    let fx: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    let mut n = 0;
    for case in fx["cases"].as_array().unwrap() {
        let m = Motion {
            v_m_s: case["v_m_s"].as_f64().unwrap() as f32,
            w_rad_s: case["w_rad_s"].as_f64().unwrap() as f32,
            period_s: case["period_s"].as_f64().unwrap() as f32,
            start_q6: case["start_q6"].as_u64().unwrap() as u16,
        };
        for (p, want) in case["points"]
            .as_array()
            .unwrap()
            .iter()
            .zip(case["out"].as_array().unwrap())
        {
            let (a, d) = deskew_point(p[0].as_u64().unwrap() as u16, p[1].as_u64().unwrap() as u16, m);
            let da = (i32::from(a) - want[0].as_i64().unwrap() as i32).rem_euclid(23040);
            assert!(da <= 1 || da >= 23039, "angle {a} vs {}", want[0]);
            assert!(
                (i64::from(d) - want[1].as_i64().unwrap()).abs() <= 1,
                "distance {d} vs {}",
                want[1]
            );
            n += 1;
        }
    }
    assert!(n >= 35);
}

#[test]
fn derivation_05_points() {
    let straight = Motion {
        v_m_s: 0.5,
        w_rad_s: 0.0,
        period_s: 0.1,
        start_q6: 0,
    };
    // dead ahead at the start of the rotation, 2 m away: the robot drove 50 mm closer since
    assert_eq!(deskew_point(0, 8000, straight), (0, 7800));
    // 90 degrees clockwise (to the right), 1 m: measured 75 ms before the end, 37.5 mm behind now
    assert_eq!(deskew_point(90 * 64, 4000, straight), (5897, 4003));
    // spinning left at 1 rad/s: a point half a rotation old is 0.05 rad further clockwise now
    let (a, d) = deskew_point(
        180 * 64,
        8000,
        Motion {
            v_m_s: 0.0,
            w_rad_s: 1.0,
            period_s: 0.1,
            start_q6: 0,
        },
    );
    assert_eq!(d, 8000);
    assert!((i32::from(a) - (180 * 64 + 183)).abs() <= 1);
}

#[test]
fn no_return_stays_no_return_and_rest_changes_nothing() {
    let still = Motion {
        v_m_s: 0.0,
        w_rad_s: 0.0,
        period_s: 0.1,
        start_q6: 0,
    };
    assert!(!is_worth_it(still));
    let (mut angles, mut dists) = ([0u16, 5760, 11520], [4000u16, 0, 9000]);
    deskew_in_place(angles.iter_mut().zip(dists.iter_mut()), still);
    assert_eq!((angles, dists), ([0, 5760, 11520], [4000, 0, 9000]));
    assert_eq!(
        deskew_point(
            100,
            0,
            Motion {
                v_m_s: 0.5,
                w_rad_s: 1.0,
                period_s: 0.1,
                start_q6: 0,
            }
        ),
        (100, 0)
    );
}
