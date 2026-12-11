//! The I2C bus (400 kHz, SDA 21 / SCL 22) with the MPU-6500 on it.

use embassy_embedded_hal::shared_bus::asynch::i2c::I2cDevice;
use embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex;
use embassy_sync::mutex::Mutex;
use esp_hal::Async;
use esp_hal::i2c::master::{Config, I2c, SoftwareTimeout};
use esp_hal::peripherals::{GPIO21, GPIO22, I2C0};
use esp_hal::time::{Duration, Rate};
use static_cell::StaticCell;

use crate::board::BoardError;
use crate::pins::I2C_HZ;

/// The shared bus.
pub type I2cBus = Mutex<CriticalSectionRawMutex, I2c<'static, Async>>;
/// One user of the shared bus (implements `embedded_hal_async::i2c::I2c`).
pub type SharedI2c = I2cDevice<'static, CriticalSectionRawMutex, I2c<'static, Async>>;

static BUS: StaticCell<I2cBus> = StaticCell::new();

/// Configure I2C0.
///
/// # Errors
///
/// [`BoardError::I2c`] if the configuration is rejected or the bus was already taken.
pub fn init(
    i2c0: I2C0<'static>,
    sda: GPIO21<'static>,
    scl: GPIO22<'static>,
) -> Result<&'static I2cBus, BoardError> {
    let config = Config::default()
        .with_frequency(Rate::from_hz(I2C_HZ))
        // A stuck bus (a loose wire, no pull-ups) must not hang the control loop.
        .with_software_timeout(SoftwareTimeout::Transaction(Duration::from_millis(5)));
    let i2c = I2c::new(i2c0, config)
        .map_err(|_| BoardError::I2c)?
        .with_sda(sda)
        .with_scl(scl)
        .into_async();
    BUS.try_init(Mutex::new(i2c)).map(|b| &*b).ok_or(BoardError::I2c)
}

/// A device handle on the shared bus.
#[must_use]
pub fn device(bus: &'static I2cBus) -> SharedI2c {
    I2cDevice::new(bus)
}
