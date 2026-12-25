//! A rover on the bench for the tests: four first-order wheels driven by the duty the core asks
//! for, their hardware counters (which wrap), a gyro and the current sense.
#![allow(dead_code, clippy::unwrap_used, missing_docs)]

use rover_core::{Actuation, Core, CoreConfig, DriveCommand, Inputs, Tick};
use rover_params as p;

pub const DT: f32 = 0.02;
/// Rim speed at full duty in mm/s: 128 rpm on an 80 mm wheel (hardware/params.toml).
pub const GAIN_MM_S: f32 = 536.17;

pub struct Plant {
    pub core: Core,
    pub cfg: CoreConfig,
    pub now_ms: u32,
    pub speed_mm_s: [f32; 4],
    travel_counts: [f64; 4],
    /// A blocked wheel does not turn whatever the duty.
    pub blocked: [bool; 4],
    /// A dead encoder stops counting although the wheel turns.
    pub dead_encoder: [bool; 4],
    pub gyro: bool,
    pub gyro_bias_rad_s: f32,
    /// How much of the turn of its wheels the robot follows: 1 on a floor, 0 wedged between chairs.
    pub yaw_follows: f32,
    /// A turn that the wheels know nothing of, rad/s: a corner caught on a post.
    pub yaw_forced_rad_s: f32,
    /// Motor strength relative to the model the gains were designed for.
    pub load: f32,
    pub extra_current_ma: [u16; 2],
    pub last: Option<Tick>,
}

impl Plant {
    pub fn new() -> Self {
        Self::with(CoreConfig::from_params())
    }

    pub fn with(cfg: CoreConfig) -> Self {
        Self {
            core: Core::new(cfg),
            cfg,
            now_ms: 0,
            speed_mm_s: [0.0; 4],
            travel_counts: [0.0; 4],
            blocked: [false; 4],
            dead_encoder: [false; 4],
            gyro: true,
            gyro_bias_rad_s: 0.004,
            yaw_follows: 1.0,
            yaw_forced_rad_s: 0.0,
            load: 0.85,
            extra_current_ma: [0; 2],
            last: None,
        }
    }

    fn counters(&self) -> [i16; 4] {
        let limit = i64::from(self.cfg.counter_limit);
        self.travel_counts.map(|c| ((c as i64) % limit) as i16)
    }

    /// True yaw rate: a differential drive with the effective track, as far as the floor lets it.
    fn yaw_rate(&self) -> f32 {
        let (l, r) = (
            (self.speed_mm_s[0] + self.speed_mm_s[1]) / 2.0,
            (self.speed_mm_s[2] + self.speed_mm_s[3]) / 2.0,
        );
        (r - l) / 1000.0 / p::TRACK_EFF_M * self.yaw_follows + self.yaw_forced_rad_s
    }

    /// One 20 ms period: the core decides, then the wheels respond.
    pub fn step(&mut self) -> Tick {
        let input = Inputs {
            now_ms: self.now_ms,
            counters: self.counters(),
            gyro_z_rad_s: self.gyro.then(|| self.yaw_rate() + self.gyro_bias_rad_s),
            current_ma: self.extra_current_ma,
        };
        let tick = self.core.tick(&input);
        let duty = match tick.actuation {
            Actuation::Drive(c) => [c.left, c.left, c.right, c.right],
            Actuation::Coast | Actuation::Brake => [0; 4],
        };
        let alpha = 1.0 - (-DT / p_tau()).exp();
        for i in 0..4 {
            let steady = if self.blocked[i] {
                0.0
            } else {
                f32::from(duty[i]) / 1000.0 * GAIN_MM_S * self.load
            };
            self.speed_mm_s[i] += (steady - self.speed_mm_s[i]) * alpha;
            if self.blocked[i] {
                self.speed_mm_s[i] = 0.0;
            }
            if !self.dead_encoder[i] {
                let m_per_count = if i < 2 {
                    p::M_PER_COUNT_LEFT
                } else {
                    p::M_PER_COUNT_RIGHT
                };
                self.travel_counts[i] += f64::from(self.speed_mm_s[i] / 1000.0 * DT / m_per_count);
            }
        }
        self.now_ms += self.cfg.tick_ms;
        self.last = Some(tick);
        tick
    }

    /// Run for `ms`, sending `cmd` every tick like the app does (or nothing when `None`).
    pub fn run(&mut self, ms: u32, cmd: Option<(i16, i16)>) -> Tick {
        let mut tick = None;
        for _ in 0..ms / self.cfg.tick_ms {
            if let Some((left, right)) = cmd {
                self.core.feed(DriveCommand { left, right }, self.now_ms);
            }
            tick = Some(self.step());
        }
        tick.unwrap()
    }
}

fn p_tau() -> f32 {
    0.08
}
