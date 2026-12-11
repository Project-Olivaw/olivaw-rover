//! The two battery packs, sampled at 2 Hz from the control task (which owns the ADC).
//!
//! The motor pack feeds the car's telemetry fields and inhibits driving when critical. The compute
//! pack (the Jetson's) is reported in the health frame; when it runs low the robot says so and
//! keeps driving, because stopping the motors does not save the Jetson.

use olivaw_battery::{BatteryMonitor, BatteryState, pack_percent};
use olivaw_proto::Flags;
use rover_board::Analog;

use crate::config;
use crate::shared::with_state;

/// Not a task: a helper the control task calls.
pub struct Power {
    motor: BatteryMonitor,
    compute: BatteryMonitor,
    compute_mv: u16,
    compute_state: BatteryState,
    last_motor: BatteryState,
}

impl Power {
    /// Both packs unknown.
    pub const fn new() -> Self {
        Self {
            motor: BatteryMonitor::new(config::BATTERY_MONITOR),
            compute: BatteryMonitor::new(config::BATTERY_MONITOR),
            compute_mv: 0,
            compute_state: BatteryState::Ok,
            last_motor: BatteryState::Ok,
        }
    }

    fn pack_mv(raw: u16) -> Option<u32> {
        let mv = config::BATTERY_DIVIDER.pack_mv(config::BATTERY_ADC_MODEL.pin_mv(raw));
        (mv >= config::BATTERY_MIN_PLAUSIBLE_MV).then_some(mv)
    }

    /// Read both packs. Returns `true` when driving must be inhibited (motor pack critical).
    pub fn sample(&mut self, analog: &mut Analog) -> bool {
        let motor = Self::pack_mv(analog.battery_motor_raw::<{ config::BATTERY_SAMPLES }>());
        let compute = Self::pack_mv(analog.battery_compute_raw::<{ config::BATTERY_SAMPLES }>());

        // A divider that is not wired reads noise near zero: report unknown, never inhibit.
        let (mv, pct, state) = match motor {
            Some(mv) => (
                mv,
                pack_percent(mv, rover_params::BATTERY_CELLS),
                self.motor.update(mv),
            ),
            None => (0, 0, BatteryState::Ok),
        };
        if state != self.last_motor {
            log::warn!("power: motor pack {mv} mV ({pct} %) is {state:?}");
            self.last_motor = state;
        }
        with_state(|s| {
            s.battery_mv = u16::try_from(mv).unwrap_or(u16::MAX);
            s.battery_pct = pct;
            s.battery_state = state;
            s.flags.set(Flags::LOW_BATTERY, state != BatteryState::Ok);
            s.flags
                .set(Flags::CRITICAL_BATTERY, state == BatteryState::Critical);
        });

        let compute_state = compute.map_or(BatteryState::Ok, |mv| self.compute.update(mv));
        if compute_state != self.compute_state {
            log::warn!("power: compute pack {compute:?} mV is {compute_state:?}");
            self.compute_state = compute_state;
        }
        self.compute_mv = compute.map_or(0, |mv| u16::try_from(mv).unwrap_or(u16::MAX));
        state == BatteryState::Critical
    }

    /// Compute pack voltage, millivolts (0 = not wired).
    pub const fn compute_mv(&self) -> u16 {
        self.compute_mv
    }

    /// `true` when the compute pack is below its warning level.
    pub fn compute_low(&self) -> bool {
        self.compute_state != BatteryState::Ok
    }
}
