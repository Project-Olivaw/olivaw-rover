use crate::CoreConfig;
use rover_proto::faults;

/// What the monitor judges, once a tick. `side` is left, right; `wheel` is FL, RL, FR, RR.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Seen {
    /// False while the motors are released or braked: a stall cannot be judged then.
    pub driving: bool,
    /// The speeds that were asked for, before a low battery shrinks them, mm/s.
    pub target_mm_s: [f32; 2],
    /// Measured speed per side, mm/s.
    pub side_mm_s: [f32; 2],
    /// Measured speed per wheel, mm/s.
    pub wheel_mm_s: [f32; 4],
    /// Current per side, milliamperes.
    pub current_ma: [u16; 2],
    /// [`yaw_gap`](crate::yaw_gap), rad/s. Zero without a gyro.
    pub yaw_gap_rad_s: f32,
}

/// Watches for the conditions that stop the robot until a Clear: a stalled side, too much current,
/// two wheels of one side that disagree, a side that runs against its command (an encoder wired
/// backwards turns the speed loop into positive feedback), and wheels that the gyro contradicts.
/// Each must persist, so a bump or a start-up surge does not trip it.
#[derive(Debug, Clone, Copy)]
pub struct FaultMonitor {
    latched: u8,
    stall_ticks: [u32; 2],
    current_ticks: [u32; 2],
    mismatch_ticks: [u32; 2],
    wrong_way_ticks: [u32; 2],
    slip_mm: f32,
    stall_limit: u32,
    current_limit: u32,
    mismatch_limit: u32,
}

impl FaultMonitor {
    /// Limits in ticks come from the configuration's milliseconds.
    #[must_use]
    pub fn new(cfg: &CoreConfig) -> Self {
        let ticks = |ms: u32| {
            if cfg.tick_ms == 0 {
                1
            } else {
                ms.div_ceil(cfg.tick_ms)
            }
        };
        Self {
            latched: 0,
            stall_ticks: [0; 2],
            current_ticks: [0; 2],
            mismatch_ticks: [0; 2],
            wrong_way_ticks: [0; 2],
            slip_mm: 0.0,
            stall_limit: ticks(cfg.stall_ms),
            current_limit: ticks(cfg.overcurrent_ms),
            mismatch_limit: ticks(cfg.encoder_mismatch_ms),
        }
    }

    /// One tick. Returns the latched fault bits.
    pub fn tick(&mut self, cfg: &CoreConfig, seen: &Seen) -> u8 {
        let Seen {
            driving,
            target_mm_s,
            side_mm_s,
            wheel_mm_s,
            current_ma,
            yaw_gap_rad_s,
        } = *seen;
        let slipping = driving
            && target_mm_s.iter().any(|t| t.abs() > cfg.stall_cmd_mm_s)
            && yaw_gap_rad_s > cfg.slip_yaw_rad_s;
        // by the way the rims roll, not by time: a crossing of a ramp's edge is as long at any speed
        self.slip_mm = if slipping {
            let fastest = side_mm_s[0].abs().max(side_mm_s[1].abs());
            self.slip_mm + fastest * cfg.tick_ms as f32 / 1000.0
        } else {
            0.0
        };
        if self.slip_mm >= cfg.slip_mm {
            self.latched |= faults::SLIP;
        }
        for side in 0..2 {
            let stalled = driving
                && target_mm_s[side].abs() > cfg.stall_cmd_mm_s
                && side_mm_s[side].abs() < cfg.stall_speed_mm_s;
            if count(&mut self.stall_ticks[side], stalled) >= self.stall_limit {
                self.latched |= faults::STALL;
            }
            if count(
                &mut self.current_ticks[side],
                u32::from(current_ma[side]) > cfg.overcurrent_ma,
            ) >= self.current_limit
            {
                self.latched |= faults::OVERCURRENT;
            }
            let wrong_way = driving
                && target_mm_s[side].abs() > cfg.stall_cmd_mm_s
                && target_mm_s[side] * side_mm_s[side] < 0.0
                && side_mm_s[side].abs() > cfg.stall_speed_mm_s;
            if count(&mut self.wrong_way_ticks[side], wrong_way) >= self.stall_limit {
                self.latched |= faults::ENCODER_FAULT;
            }
            let apart = (wheel_mm_s[2 * side] - wheel_mm_s[2 * side + 1]).abs() > cfg.encoder_mismatch_mm_s;
            if count(&mut self.mismatch_ticks[side], apart) >= self.mismatch_limit {
                self.latched |= faults::ENCODER_FAULT;
            }
        }
        self.latched
    }

    /// The latched fault bits.
    #[must_use]
    pub const fn latched(&self) -> u8 {
        self.latched
    }

    /// Forget every fault and every running count (the Clear command).
    pub fn clear(&mut self) {
        self.latched = 0;
        self.stall_ticks = [0; 2];
        self.current_ticks = [0; 2];
        self.mismatch_ticks = [0; 2];
        self.wrong_way_ticks = [0; 2];
        self.slip_mm = 0.0;
    }
}

fn count(counter: &mut u32, condition: bool) -> u32 {
    *counter = if condition { counter.saturating_add(1) } else { 0 };
    *counter
}
