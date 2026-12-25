//! The rover's control tick without any hardware: counters in, duty and frames out.
//!
//! `rover-fw` is a thin shell around [`Core`]: it reads the four pulse counters, the gyro and the
//! current sense, calls [`Core::tick`] at 50 Hz and applies what comes back. Everything that
//! decides whether the motors turn lives here, so the safety contract is tested on the host
//! (`tests/safety.rs`): the robot boots released, a 500 ms watchdog stops it, the E-stop brakes and
//! latches, a stall, a dead encoder or slipping wheels stop it until a Clear, and a stopped robot has
//! its motors shorted so that it does not roll away. Only an over-current releases them.
#![no_std]

mod config;
mod core_tick;
mod faults;
mod slip;

pub use config::CoreConfig;
pub use core_tick::{Actuation, Core, Inputs, Tick};
pub use faults::{FaultMonitor, Seen};
pub use olivaw_drive::DriveCommand;
pub use slip::yaw_gap;
