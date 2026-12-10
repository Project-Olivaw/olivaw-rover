//! The rover's control tick without any hardware: counters in, duty and frames out.
//!
//! `rover-fw` is a thin shell around [`Core`]: it reads the four pulse counters, the gyro and the
//! current sense, calls [`Core::tick`] at 50 Hz and applies what comes back. Everything that
//! decides whether the motors turn lives here, so the safety contract is tested on the host
//! (`tests/safety.rs`): the robot boots released, a 500 ms watchdog stops it, the E-stop brakes and
//! latches, and a stall, an over-current or a dead encoder release the motors until a Clear.
#![no_std]

mod config;
mod core_tick;
mod faults;

pub use config::CoreConfig;
pub use core_tick::{Actuation, Core, Inputs, Tick};
pub use faults::FaultMonitor;
pub use olivaw_drive::DriveCommand;
