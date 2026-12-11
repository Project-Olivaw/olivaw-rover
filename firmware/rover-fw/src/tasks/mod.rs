//! One file per task. Each task owns its hardware and talks to the others only through
//! `crate::shared`.

pub mod ble;
pub mod control;
pub mod lidar;
pub mod mqtt;
pub mod power;
pub mod status_led;
pub mod telemetry;
pub mod wifi;
