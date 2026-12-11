//! State and channels shared between tasks. One place, so the data flow is readable: who signals
//! what, who consumes it.

use core::cell::RefCell;

use embassy_sync::blocking_mutex::Mutex;
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::channel::Channel;
use embassy_sync::signal::Signal;
use embassy_sync::watch::Watch;
use olivaw_battery::BatteryState;
use olivaw_drive::DriveCommand;
use olivaw_proto::{Flags, LinkState, ScanFrame, Telemetry};
use rover_proto::{HealthFrame, OdomFrame, RawSample};

/// The mutex flavour used for everything shared.
pub type Raw = CriticalSectionRawMutex;

/// Latest drive frame from any link (BLE or the MQTT `cmd` topic).
pub static DRIVE_CMD: Signal<Raw, DriveCommand> = Signal::new();
/// Events for the control task.
pub static DRIVE_EVENTS: Channel<Raw, DriveEvent, 8> = Channel::new();
/// Lidar on/off requests.
pub static LIDAR_CTL: Signal<Raw, bool> = Signal::new();
/// Uplink publish on/off requests.
pub static UPLINK_CTL: Signal<Raw, bool> = Signal::new();
/// The car's telemetry frame at `config::TELEMETRY_PERIOD_MS`. Receivers: BLE notify, MQTT.
pub static TELEMETRY: Watch<Raw, Telemetry, 2> = Watch::new();
/// Odometry at 10 Hz. Receivers: BLE notify, MQTT.
pub static ODOM: Watch<Raw, OdomSample, 2> = Watch::new();
/// Whole lidar rotations, drop-oldest.
pub static SCANS: Channel<Raw, ScanFrame, 2> = Channel::new();
/// Mutable robot state. Lock briefly; never `await` while holding it.
pub static STATE: Mutex<Raw, RefCell<RoverState>> = Mutex::new(RefCell::new(RoverState::new()));

/// Things that change how the control task behaves.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DriveEvent {
    /// Brake and latch.
    EStop,
    /// Release the latch and forget latched faults.
    Clear,
    /// New speed cap, per-mille.
    SetMaxDuty(u16),
    /// The control link dropped: forget the last command now.
    LinkLost,
}

/// One 10 Hz odometry publication.
#[derive(Debug, Clone, Copy)]
pub struct OdomSample {
    /// The fused estimate.
    pub odom: OdomFrame,
    /// What the calibration needs.
    pub raw: RawSample,
}

/// What every task reports into; the telemetry task snapshots it.
#[derive(Debug, Clone, Copy)]
pub struct RoverState {
    /// Motor pack voltage, millivolts.
    pub battery_mv: u16,
    /// Motor pack state of charge, percent.
    pub battery_pct: u8,
    /// Motor pack verdict.
    pub battery_state: BatteryState,
    /// Applied left and right duty, per-mille.
    pub left: i16,
    /// See `left`.
    pub right: i16,
    /// Speed cap in force, per-mille.
    pub max_duty: u16,
    /// The car's status bits.
    pub flags: Flags,
    /// Last BLE RSSI, dBm (0 = unknown).
    pub rssi_dbm: i8,
    /// Lidar link state.
    pub lidar: LinkState,
    /// Wi-Fi link state.
    pub wifi: LinkState,
    /// MQTT link state.
    pub mqtt: LinkState,
    /// Lidar UART FIFO overruns since boot.
    pub uart_overruns: u32,
    /// Faults, currents, wheel speeds, compute battery.
    pub health: HealthFrame,
    /// The estimated speed and yaw rate, for the scan deskew.
    pub twist: (f32, f32),
}

impl RoverState {
    /// Boot state: everything off, unknown batteries.
    pub const fn new() -> Self {
        Self {
            battery_mv: 0,
            battery_pct: 0,
            battery_state: BatteryState::Ok,
            left: 0,
            right: 0,
            max_duty: rover_params::MAX_DUTY_PERMILLE,
            flags: Flags(0),
            rssi_dbm: 0,
            lidar: LinkState::Off,
            wifi: LinkState::Off,
            mqtt: LinkState::Off,
            uart_overruns: 0,
            health: HealthFrame {
                faults: 0,
                compute_battery_mv: 0,
                current_ma: [0; 2],
                wheel_mm_s: [0; 4],
            },
            twist: (0.0, 0.0),
        }
    }

    /// Build the car's wire telemetry frame.
    pub fn snapshot(&self, uptime_s: u32) -> Telemetry {
        Telemetry {
            flags: self.flags,
            battery_mv: self.battery_mv,
            battery_pct: self.battery_pct,
            left: self.left,
            right: self.right,
            uptime_s,
            rssi_dbm: self.rssi_dbm,
            lidar: self.lidar,
            wifi: self.wifi,
            mqtt: self.mqtt,
            max_duty_permille: self.max_duty,
        }
    }
}

/// Run `f` with the state locked.
pub fn with_state<R>(f: impl FnOnce(&mut RoverState) -> R) -> R {
    STATE.lock(|cell| f(&mut cell.borrow_mut()))
}

/// Milliseconds since boot, wrapping (what the drive watchdog expects).
pub fn now_ms() -> u32 {
    embassy_time::Instant::now().as_millis() as u32
}

/// Seconds since boot, saturating.
pub fn uptime_s() -> u32 {
    u32::try_from(embassy_time::Instant::now().as_secs()).unwrap_or(u32::MAX)
}
