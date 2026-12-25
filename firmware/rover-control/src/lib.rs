//! The wheel-speed loop (docs/derivations/04-wheel-speed-pi.md).
//!
//! Feed-forward from the target, plus a PI on the error against a first-order model of the motor
//! following that target, with conditional integration as anti-windup. Speeds are in mm/s, the
//! output is duty in per-mille. The gains are designed in `sim/src/rover_sim/control.py` and reach
//! the firmware through `rover-params`.
#![no_std]

/// Gains of [`SpeedPi`].
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PiGains {
    /// Feed-forward: per-mille per mm/s.
    pub kff: f32,
    /// Proportional: per-mille per mm/s.
    pub kp: f32,
    /// Integral: per-mille per mm.
    pub ki: f32,
    /// Fraction of the gap between model and target closed per tick.
    pub ref_alpha: f32,
}

/// One side's speed controller.
#[derive(Debug, Clone, Copy)]
pub struct SpeedPi {
    g: PiGains,
    dt_s: f32,
    limit: f32,
    integral: f32,
    model: f32,
    correction: f32,
}

impl SpeedPi {
    /// `dt_s` is the tick period, `limit_permille` the largest duty it may ask for.
    #[must_use]
    pub const fn new(g: PiGains, dt_s: f32, limit_permille: f32) -> Self {
        Self {
            g,
            dt_s,
            limit: limit_permille,
            integral: 0.0,
            model: 0.0,
            correction: 0.0,
        }
    }

    /// Change the duty limit (the governor's cap).
    pub fn set_limit(&mut self, limit_permille: f32) {
        self.limit = limit_permille;
    }

    /// Forget the integral and the reference model: call when the motors are released.
    pub fn reset(&mut self) {
        self.integral = 0.0;
        self.model = 0.0;
        self.correction = 0.0;
    }

    /// The integral term, per-mille.
    #[must_use]
    pub const fn integral(&self) -> f32 {
        self.integral
    }

    /// One tick: target and measured rim speed in mm/s, returns duty in per-mille within the limit.
    pub fn step(&mut self, target_mm_s: f32, measured_mm_s: f32) -> f32 {
        self.model += (target_mm_s - self.model) * self.g.ref_alpha;
        let err = self.model - measured_mm_s;
        self.correction = self.g.kp * err + self.integral;
        let unsat = self.g.kff * target_mm_s + self.correction;
        let out = unsat.clamp(-self.limit, self.limit);
        let pushing_out = (unsat > self.limit && err > 0.0) || (unsat < -self.limit && err < 0.0);
        if !pushing_out {
            self.integral += self.g.ki * err * self.dt_s;
        }
        if target_mm_s == 0.0 && measured_mm_s.abs() < 1.0 {
            self.integral = 0.0; // at rest: no creeping on a stale integral
        }
        out
    }
}

/// The share of both sides' targets that the weaker side can still give, between `floor` and 1:
/// its feed-forward plus the correction of its last tick just fits the duty limit. When the battery
/// is too low for the speed, both sides slow down together and the robot stays on its path.
#[must_use]
pub fn speed_share(target_mm_s: [f32; 2], sides: &[SpeedPi; 2], floor: f32) -> f32 {
    let mut share = 1.0f32;
    for (target, pi) in target_mm_s.into_iter().zip(sides) {
        let need = pi.g.kff * target.abs();
        if need > 0.0 {
            share = share.min((pi.limit - target.signum() * pi.correction) / need);
        }
    }
    share.max(floor)
}
