//! Board support for the Olivaw Rover: an ESP32-WROOM-32D DevKit V1 (30 pin) wired as in
//! `hardware/schematics/pinmap.md`. The only crate that knows which GPIO does what; `rover-fw`
//! receives typed parts from [`Board::init`].
//!
//! Built only for `xtensa-esp32-none-elf` (from `rover-fw/`). It is compiled, not yet run: the
//! robot does not exist.
#![no_std]

pub mod analog;
pub mod board;
pub mod encoders;
pub mod i2c;
pub mod led;
pub mod lidar_uart;
pub mod motors;
pub mod pins;

pub use analog::Analog;
pub use board::{Board, BoardError, Radio};
pub use encoders::Encoders;
pub use i2c::{I2cBus, SharedI2c};
pub use motors::RoverMotors;
