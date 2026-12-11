//! Two BTS7960 modules on four LEDC channels (low-speed timer 0, 20 kHz, 11-bit duty) and one
//! shared enable line.
//!
//! 20 kHz is above hearing and below the BTS7960's 25 kHz limit; at 80 MHz that leaves
//! 80e6 / 20e3 = 4000 steps, so 11 bits (2048) is the finest resolution that fits.

use esp_hal::gpio::{DriveMode, Level, Output, OutputConfig};
use esp_hal::ledc::channel::{self, ChannelIFace as _};
use esp_hal::ledc::timer::{self, TimerIFace as _};
use esp_hal::ledc::{LSGlobalClkSource, Ledc, LowSpeed};
use esp_hal::peripherals::{GPIO16, GPIO17, GPIO18, GPIO19, GPIO23, LEDC};
use esp_hal::time::Rate;
use rover_bts7960::{Bridge, Bts7960};
use static_cell::StaticCell;

use crate::board::BoardError;

/// One LEDC PWM output.
pub type Pwm = channel::Channel<'static, LowSpeed>;
/// Both modules behind `olivaw_drive::Motors`.
pub type RoverMotors = Bts7960<Pwm, Pwm, Pwm, Pwm, Output<'static>>;

/// The GPIOs the two modules are wired to.
pub struct MotorPins {
    /// Left module RPWM: left wheels forward.
    pub left_rpwm: GPIO18<'static>,
    /// Left module LPWM: left wheels in reverse.
    pub left_lpwm: GPIO19<'static>,
    /// Right module RPWM.
    pub right_rpwm: GPIO16<'static>,
    /// Right module LPWM.
    pub right_lpwm: GPIO17<'static>,
    /// R_EN and L_EN of both modules, with a 10 kOhm pull-down on the board.
    pub enable: GPIO23<'static>,
}

static TIMER0: StaticCell<timer::Timer<'static, LowSpeed>> = StaticCell::new();

/// Configure LEDC and hand back the driver, released (enable low, zero duty).
///
/// # Errors
///
/// [`BoardError::Pwm`] if the timer or a channel rejects its configuration, or on a second call.
pub fn init(ledc: LEDC<'static>, pins: MotorPins) -> Result<RoverMotors, BoardError> {
    // The enable line first: low before any PWM channel exists.
    let enable = Output::new(pins.enable, Level::Low, OutputConfig::default());

    let mut ledc = Ledc::new(ledc);
    ledc.set_global_slow_clock(LSGlobalClkSource::APBClk);
    let timer = TIMER0
        .try_init(ledc.timer::<LowSpeed>(timer::Number::Timer0))
        .ok_or(BoardError::Pwm)?;
    timer
        .configure(timer::config::Config {
            duty: timer::config::Duty::Duty11Bit,
            clock_source: timer::LSClockSource::APBClk,
            frequency: Rate::from_hz(rover_params::PWM_HZ),
        })
        .map_err(|_| BoardError::Pwm)?;
    let timer: &'static timer::Timer<'static, LowSpeed> = timer;

    let config = || channel::config::Config {
        timer,
        duty_pct: 0,
        drive_mode: DriveMode::PushPull,
    };
    let mut left_fwd = ledc.channel::<LowSpeed>(channel::Number::Channel0, pins.left_rpwm);
    let mut left_rev = ledc.channel::<LowSpeed>(channel::Number::Channel1, pins.left_lpwm);
    let mut right_fwd = ledc.channel::<LowSpeed>(channel::Number::Channel2, pins.right_rpwm);
    let mut right_rev = ledc.channel::<LowSpeed>(channel::Number::Channel3, pins.right_lpwm);
    for ch in [&mut left_fwd, &mut left_rev, &mut right_fwd, &mut right_rev] {
        ch.configure(config()).map_err(|_| BoardError::Pwm)?;
    }
    Bts7960::new(
        Bridge::new(left_fwd, left_rev),
        Bridge::new(right_fwd, right_rev),
        enable,
    )
    .map_err(|_| BoardError::Pwm)
}
