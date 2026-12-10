//! The filter against fixtures/ekf.json (the Python reference) and docs/derivations/02-ekf.md.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

use rover_ekf::{Ekf, EkfConfig, N};
use rover_params as p;
use serde_json::Value;

fn f(v: &Value) -> f32 {
    v.as_f64().unwrap() as f32
}

fn config() -> EkfConfig {
    EkfConfig {
        accel_noise_m_s2: p::EKF_ACCEL_NOISE_M_S2,
        alpha_noise_rad_s2: p::EKF_ALPHA_NOISE_RAD_S2,
        slip_noise_m_rt_s: p::EKF_SLIP_NOISE_M_RT_S,
        gyro_bias_sigma0_rad_s: p::EKF_GYRO_BIAS_SIGMA0_RAD_S,
        gyro_bias_walk_rad_s_rt_s: p::EKF_GYRO_BIAS_WALK_RAD_S_RT_S,
        enc_v_sigma_m_s: p::EKF_ENC_V_SIGMA_M_S,
        enc_w_sigma_rad_s: p::EKF_ENC_W_SIGMA_RAD_S,
        enc_w_slip_factor: p::EKF_ENC_W_SLIP_FACTOR,
        enc_w_rest_sigma_rad_s: p::EKF_ENC_W_REST_SIGMA_RAD_S,
        gyro_sigma_rad_s: p::EKF_GYRO_SIGMA_RAD_S,
    }
}

#[test]
fn replay_matches_the_reference() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/ekf.json");
    let fx: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    // the generated constants and the fixture come from the same params.toml
    assert!((f(&fx["config"]["alpha_noise_rad_s2"]) - p::EKF_ALPHA_NOISE_RAD_S2).abs() < 1e-9);
    assert!((f(&fx["config"]["gyro_sigma_rad_s"]) - p::EKF_GYRO_SIGMA_RAD_S).abs() < 1e-9);
    let dt = f(&fx["dt"]);
    let mut ekf = Ekf::new(config());
    let mut checks = fx["checks"].as_array().unwrap().iter().peekable();
    let (mut outages, mut worst) = (0, 0.0f32);
    for (k, s) in fx["steps"].as_array().unwrap().iter().enumerate() {
        let gyro = s[3].as_f64().map(|g| g as f32);
        ekf.predict(dt);
        ekf.update_encoders(f(&s[0]), f(&s[1]), s[2].as_u64().unwrap() == 1, gyro.is_some());
        match gyro {
            Some(g) => ekf.update_gyro(g),
            None => outages += 1,
        }
        if checks
            .peek()
            .is_some_and(|c| c["k"].as_u64().unwrap() as usize == k)
        {
            let c = checks.next().unwrap();
            for i in 0..N {
                let (got, want) = (ekf.x()[i], f(&c["x"][i]));
                worst = worst.max((got - want).abs());
                assert!(
                    (got - want).abs() < 1e-4,
                    "state {i} at tick {k}: {got} vs {want}"
                );
                let (got, want) = (ekf.covariance()[i][i], f(&c["p_diag"][i]));
                assert!(
                    (got - want).abs() <= 2e-3 * want.abs() + 1e-12,
                    "P[{i}][{i}] at tick {k}: {got} vs {want}"
                );
            }
        }
    }
    assert!(checks.next().is_none());
    assert_eq!(outages, 40, "the fixture covers the encoder-only fallback");
    assert!(
        worst < 1e-4,
        "worst state difference to the Python reference: {worst}"
    );
}

#[test]
fn derivation_02_first_tick() {
    let mut ekf = Ekf::new(config());
    ekf.predict(0.02);
    let pm = ekf.covariance();
    assert!((pm[3][3] - 1.0e-3).abs() < 1e-7, "P_vv = 1e-4 + (1.5 * 0.02)^2");
    assert!(
        (pm[0][0] - 1.36e-6).abs() < 2e-9,
        "P_xx = 1e-6 + dt^2 * 1e-4 + 0.004^2 * dt"
    );
    assert!((pm[4][4] - 0.0257).abs() < 1e-6, "P_ww = 1e-4 + (8 * 0.02)^2");
    ekf.update_encoders(0.3, 0.0, false, true);
    assert!((ekf.state().v_m_s - 0.272_727).abs() < 1e-6, "K = 1e-3 / 1.1e-3");
    assert!((ekf.covariance()[3][3] - 9.0909e-5).abs() < 1e-8);
    assert!(
        ekf.state().w_rad_s == 0.0,
        "a healthy gyro owns the yaw rate while moving"
    );
    ekf.update_gyro(0.01);
    assert!((ekf.state().w_rad_s - 0.009_846_0).abs() < 1e-6);
    assert!((ekf.state().gyro_bias_rad_s - 0.000_153_25).abs() < 1e-7);
}

#[test]
fn the_bias_is_learned_at_rest_and_heading_holds() {
    let mut ekf = Ekf::new(config());
    let bias = 0.005;
    for _ in 0..150 {
        ekf.predict(0.02);
        ekf.update_encoders(0.0, 0.0, true, true);
        ekf.update_gyro(bias);
    }
    assert!((ekf.state().gyro_bias_rad_s - bias).abs() < 2e-4);
    assert!(ekf.state().theta_rad.abs() < 1e-3);
}

#[test]
fn covariance_stays_symmetric_and_positive() {
    let mut ekf = Ekf::new(config());
    for k in 0..2000 {
        ekf.predict(0.02);
        let turning = (k / 200) % 2 == 1;
        ekf.update_encoders(0.3, if turning { 1.0 } else { 0.0 }, false, true);
        ekf.update_gyro(if turning { 0.8 } else { 0.0 });
    }
    let pm = ekf.covariance();
    for i in 0..N {
        assert!(pm[i][i] > 0.0 && pm[i][i].is_finite());
        for j in 0..N {
            assert!((pm[i][j] - pm[j][i]).abs() <= 1e-6 * (pm[i][i] + pm[j][j]));
        }
    }
}
