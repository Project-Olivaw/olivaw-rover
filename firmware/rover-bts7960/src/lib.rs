//! Two BTS7960 half-bridge modules ("IBT-2") as the rover's motor driver.
//!
//! One module per side; the two motors of a side are wired in parallel to it. Each module has two
//! PWM inputs (`RPWM` turns the motor one way, `LPWM` the other) and two enable inputs that the
//! rover ties together across both modules on one GPIO with a pull-down, so the bridges are off
//! until the firmware says otherwise.
//!
//! - drive: one PWM input carries the duty, the other is held at zero (sign-magnitude);
//! - brake: both PWM inputs at zero with the enable high: both low-side switches conduct;
//! - coast: enable low: all four switches off.
#![no_std]

mod sense;

pub use sense::sense_ma;

use embedded_hal::digital::OutputPin;
use embedded_hal::pwm::SetDutyCycle;
use olivaw_drive::{DriveCommand, Motors};

/// Full scale of a speed command, per-mille.
pub const SPEED_MAX: i16 = 1000;

/// A pin or a PWM channel failed.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Error<PinE, PwmE> {
    /// The enable pin.
    Pin(PinE),
    /// A PWM channel.
    Pwm(PwmE),
}

/// One module: the PWM input that drives forward and the one that drives in reverse.
#[derive(Debug)]
pub struct Bridge<Fwd, Rev> {
    forward: Fwd,
    reverse: Rev,
}

impl<Fwd, Rev> Bridge<Fwd, Rev>
where
    Fwd: SetDutyCycle,
    Rev: SetDutyCycle<Error = Fwd::Error>,
{
    /// `forward` is the input that makes the robot's wheels on this side roll forward.
    pub const fn new(forward: Fwd, reverse: Rev) -> Self {
        Self { forward, reverse }
    }

    /// Signed duty in per-mille, clamped to `-1000..=1000`. The input going to zero is written
    /// first, so the two are never both active.
    ///
    /// # Errors
    ///
    /// The PWM channel's failure.
    pub fn drive(&mut self, permille: i16) -> Result<(), Fwd::Error> {
        let p = permille.clamp(-SPEED_MAX, SPEED_MAX);
        let magnitude = p.unsigned_abs();
        if p >= 0 {
            self.reverse.set_duty_cycle_fully_off()?;
            self.forward
                .set_duty_cycle_fraction(magnitude, SPEED_MAX.unsigned_abs())
        } else {
            self.forward.set_duty_cycle_fully_off()?;
            self.reverse
                .set_duty_cycle_fraction(magnitude, SPEED_MAX.unsigned_abs())
        }
    }

    /// Both inputs at zero.
    ///
    /// # Errors
    ///
    /// The PWM channel's failure.
    pub fn zero(&mut self) -> Result<(), Fwd::Error> {
        self.forward.set_duty_cycle_fully_off()?;
        self.reverse.set_duty_cycle_fully_off()
    }
}

/// Both modules and their shared enable line.
#[derive(Debug)]
pub struct Bts7960<LF, LR, RF, RR, En> {
    left: Bridge<LF, LR>,
    right: Bridge<RF, RR>,
    enable: En,
}

impl<LF, LR, RF, RR, En, PwmE> Bts7960<LF, LR, RF, RR, En>
where
    LF: SetDutyCycle<Error = PwmE>,
    LR: SetDutyCycle<Error = PwmE>,
    RF: SetDutyCycle<Error = PwmE>,
    RR: SetDutyCycle<Error = PwmE>,
    En: OutputPin,
{
    /// Takes the pins and releases the motors: enable low, all inputs at zero.
    ///
    /// # Errors
    ///
    /// A pin or channel failure.
    pub fn new(
        left: Bridge<LF, LR>,
        right: Bridge<RF, RR>,
        enable: En,
    ) -> Result<Self, Error<En::Error, PwmE>> {
        let mut this = Self { left, right, enable };
        this.release()?;
        Ok(this)
    }

    fn release(&mut self) -> Result<(), Error<En::Error, PwmE>> {
        self.enable.set_low().map_err(Error::Pin)?;
        self.left.zero().map_err(Error::Pwm)?;
        self.right.zero().map_err(Error::Pwm)
    }
}

impl<LF, LR, RF, RR, En, PwmE> Motors for Bts7960<LF, LR, RF, RR, En>
where
    LF: SetDutyCycle<Error = PwmE>,
    LR: SetDutyCycle<Error = PwmE>,
    RF: SetDutyCycle<Error = PwmE>,
    RR: SetDutyCycle<Error = PwmE>,
    En: OutputPin,
{
    type Error = Error<En::Error, PwmE>;

    fn set(&mut self, cmd: DriveCommand) -> Result<(), Self::Error> {
        self.left.drive(cmd.left).map_err(Error::Pwm)?;
        self.right.drive(cmd.right).map_err(Error::Pwm)?;
        self.enable.set_high().map_err(Error::Pin)
    }

    fn coast(&mut self) -> Result<(), Self::Error> {
        self.release()
    }

    fn brake(&mut self) -> Result<(), Self::Error> {
        self.left.zero().map_err(Error::Pwm)?;
        self.right.zero().map_err(Error::Pwm)?;
        self.enable.set_high().map_err(Error::Pin)
    }
}

#[cfg(test)]
mod tests;
