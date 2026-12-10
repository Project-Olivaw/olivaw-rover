//! The odometry EKF (docs/derivations/02-ekf.md).
//!
//! State: position, heading, speed, yaw rate and the gyro's bias. The encoders measure speed (and
//! yaw rate only when it can be trusted); the gyro measures yaw rate plus bias. Every measurement
//! is a scalar update, so there is no matrix inverse anywhere. Single precision, pinned to the
//! Python reference (`sim/src/rover_sim/ekf.py`) by `fixtures/ekf.json`.
#![no_std]

mod filter;

pub use filter::{Ekf, EkfConfig, N, State};
