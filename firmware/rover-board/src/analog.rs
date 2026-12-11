//! ADC1: the two battery dividers (GPIO34, GPIO35) and the two BTS7960 current-sense lines
//! (GPIO36, GPIO39). ADC2 is not used: it does not work while Wi-Fi is on.
//!
//! The batteries are read at 11 dB like the car (2.27 V at the pin for a full 3S pack). The
//! current-sense lines are read at 0 dB, where the ESP32 ADC is usable from about 0.1 V to 0.95 V:
//! with 1 kOhm on the IS pins that is 0.85 A to 8 A per side. Below that the reading is zero, which
//! is fine for what it is used for (a stalled side draws about 3 A).

use esp_hal::Blocking;
use esp_hal::analog::adc::{Adc, AdcConfig, AdcPin, Attenuation};
use esp_hal::peripherals::{ADC1, GPIO34, GPIO35, GPIO36, GPIO39};
use olivaw_battery::{AdcModel, mean_u16};

/// Nominal, uncalibrated ESP32 at 0 dB, 12 bit: about 75 mV offset, 1.1 V full scale.
/// `[measure]`: replace both points after comparing with a multimeter (docs/04).
pub const ADC_0DB_NOMINAL: AdcModel = AdcModel {
    raw_lo: 0,
    mv_lo: 75,
    raw_hi: 4095,
    mv_hi: 1100,
};

type Pin<P> = AdcPin<P, ADC1<'static>>;

/// The pins this module reads.
pub struct AnalogPins {
    /// Motor pack divider.
    pub battery_motor: GPIO34<'static>,
    /// Compute pack divider.
    pub battery_compute: GPIO35<'static>,
    /// IS of the left module.
    pub current_left: GPIO36<'static>,
    /// IS of the right module.
    pub current_right: GPIO39<'static>,
}

/// Owns ADC1 and its four inputs; produces raw 12-bit codes.
pub struct Analog {
    adc: Adc<'static, ADC1<'static>, Blocking>,
    battery_motor: Pin<GPIO34<'static>>,
    battery_compute: Pin<GPIO35<'static>>,
    current_left: Pin<GPIO36<'static>>,
    current_right: Pin<GPIO39<'static>>,
}

impl Analog {
    /// Configure the four channels.
    #[must_use]
    pub fn new(adc1: ADC1<'static>, pins: AnalogPins) -> Self {
        let mut cfg = AdcConfig::new();
        let battery_motor = cfg.enable_pin(pins.battery_motor, Attenuation::_11dB);
        let battery_compute = cfg.enable_pin(pins.battery_compute, Attenuation::_11dB);
        let current_left = cfg.enable_pin(pins.current_left, Attenuation::_0dB);
        let current_right = cfg.enable_pin(pins.current_right, Attenuation::_0dB);
        Self {
            adc: Adc::new(adc1, cfg),
            battery_motor,
            battery_compute,
            current_left,
            current_right,
        }
    }

    /// Mean of `N` conversions of the motor pack divider.
    pub fn battery_motor_raw<const N: usize>(&mut self) -> u16 {
        let mut samples = [0u16; N];
        for s in &mut samples {
            *s = nb::block!(self.adc.read_oneshot(&mut self.battery_motor)).unwrap_or(0);
        }
        mean_u16(&samples)
    }

    /// Mean of `N` conversions of the compute pack divider.
    pub fn battery_compute_raw<const N: usize>(&mut self) -> u16 {
        let mut samples = [0u16; N];
        for s in &mut samples {
            *s = nb::block!(self.adc.read_oneshot(&mut self.battery_compute)).unwrap_or(0);
        }
        mean_u16(&samples)
    }

    /// One conversion of each current-sense line: left, right.
    pub fn current_raw(&mut self) -> [u16; 2] {
        [
            nb::block!(self.adc.read_oneshot(&mut self.current_left)).unwrap_or(0),
            nb::block!(self.adc.read_oneshot(&mut self.current_right)).unwrap_or(0),
        ]
    }
}
