//! The on-board LED (GPIO2, active high).

use esp_hal::gpio::{Level, Output, OutputConfig};
use esp_hal::peripherals::GPIO2;

/// The LED, off.
#[must_use]
pub fn init(pin: GPIO2<'static>) -> Output<'static> {
    Output::new(pin, Level::Low, OutputConfig::default())
}
