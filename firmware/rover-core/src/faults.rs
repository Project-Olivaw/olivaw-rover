use crate::CoreConfig;
use rover_proto::faults;

/// Watches for the conditions that release the motors until a Clear: a stalled side, too much
/// current, two wheels of one side that disagree, and a side that runs against its command (an
/// encoder wired backwards turns the speed loop into positive feedback). Each must persist for its
/// own time, so a bump or a start-up surge does not trip it.
#[derive(Debug, Clone, Copy)]
pub struct FaultMonitor {
    latched: u8,
    stall_ticks: [u32; 2],
    current_ticks: [u32; 2],
    mismatch_ticks: [u32; 2],
    wrong_way_ticks: [u32; 2],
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
            stall_limit: ticks(cfg.stall_ms),
            current_limit: ticks(cfg.overcurrent_ms),
            mismatch_limit: ticks(cfg.encoder_mismatch_ms),
        }
    }

    /// One tick. `target_mm_s` and `side_mm_s` are per side (left, right), `wheel_mm_s` per wheel
    /// (FL, RL, FR, RR). `driving` is false while the motors are released or braked: a stall cannot
    /// be judged then. Returns the latched fault bits.
    pub fn tick(
        &mut self,
        cfg: &CoreConfig,
        driving: bool,
        target_mm_s: [f32; 2],
        side_mm_s: [f32; 2],
        wheel_mm_s: [f32; 4],
        current_ma: [u16; 2],
    ) -> u8 {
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
    }
}

fn count(counter: &mut u32, condition: bool) -> u32 {
    *counter = if condition { counter.saturating_add(1) } else { 0 };
    *counter
}
