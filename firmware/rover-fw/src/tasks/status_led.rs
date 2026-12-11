//! On-board LED: slow blink while advertising, solid while a phone is connected, fast blink while
//! E-stopped, on a latched fault or with a critical motor battery.

use embassy_time::{Duration, Timer};
use esp_hal::gpio::Output;
use olivaw_proto::Flags;
use rover_proto::faults;

use crate::shared::with_state;

/// Owns GPIO2.
#[embassy_executor::task]
pub async fn run(mut led: Output<'static>) {
    loop {
        let (flags, health) = with_state(|s| (s.flags, s.health.faults));
        let fault = flags.contains(Flags::E_STOP)
            || flags.contains(Flags::CRITICAL_BATTERY)
            || health & faults::LATCHING != 0;
        let (on_ms, off_ms) = if fault {
            (100, 100)
        } else if flags.contains(Flags::BLE_CONNECTED) {
            (1000, 0)
        } else {
            (100, 900)
        };
        led.set_high();
        Timer::after(Duration::from_millis(on_ms)).await;
        if off_ms > 0 {
            led.set_low();
            Timer::after(Duration::from_millis(off_ms)).await;
        }
    }
}
