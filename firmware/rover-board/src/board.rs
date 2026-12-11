//! `Board::init`: peripherals in, typed parts out.

use esp_hal::gpio::Output;
use esp_hal::peripherals::{BT, FROM_CPU_INTR0, Peripherals, TIMG0, WIFI};

use crate::analog::{Analog, AnalogPins};
use crate::encoders::{EncoderPins, Encoders};
use crate::i2c::I2cBus;
use crate::motors::{MotorPins, RoverMotors};

/// Human-readable board name.
pub const BOARD_NAME: &str = "ESP32-WROOM-32D DevKit V1";

/// Board bring-up failure.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[non_exhaustive]
pub enum BoardError {
    /// LEDC timer or channel configuration was rejected.
    Pwm,
    /// A pulse-counter limit or filter was rejected.
    Encoder,
    /// The I2C configuration was rejected.
    I2c,
    /// The lidar UART configuration was rejected.
    LidarUart,
}

impl core::fmt::Display for BoardError {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        f.write_str(match self {
            Self::Pwm => "LEDC motor PWM configuration rejected",
            Self::Encoder => "pulse counter configuration rejected",
            Self::I2c => "I2C bus configuration rejected",
            Self::LidarUart => "lidar UART configuration rejected",
        })
    }
}

/// Radio and scheduler peripherals handed back to the binary untouched.
pub struct Radio {
    /// Bluetooth controller peripheral.
    pub bt: BT<'static>,
    /// Wi-Fi peripheral.
    pub wifi: WIFI<'static>,
    /// Timer group 0 (esp-rtos time base).
    pub timg0: TIMG0<'static>,
    /// Software interrupt 0 (esp-rtos context switches).
    pub sw_int0: FROM_CPU_INTR0<'static>,
}

/// Everything the firmware tasks need, already configured.
pub struct Board {
    /// Both BTS7960 modules, released.
    pub motors: RoverMotors,
    /// The four wheel encoders, counting.
    pub encoders: Encoders,
    /// Battery dividers and current sense.
    pub analog: Analog,
    /// The I2C bus with the IMU.
    pub i2c: &'static I2cBus,
    /// RPLIDAR C1 UART.
    pub lidar_uart: esp_hal::uart::Uart<'static, esp_hal::Async>,
    /// On-board status LED, off.
    pub led: Output<'static>,
    /// Radio and scheduler peripherals.
    pub radio: Radio,
}

impl Board {
    /// Take the pins of the rover's wiring and configure every part. The motor driver is
    /// configured first so its enable line is driven low as early as the firmware can.
    ///
    /// # Errors
    ///
    /// [`BoardError`] if a peripheral rejects its configuration.
    pub fn init(p: Peripherals) -> Result<Self, BoardError> {
        let motors = crate::motors::init(
            p.LEDC,
            MotorPins {
                left_rpwm: p.GPIO18,
                left_lpwm: p.GPIO19,
                right_rpwm: p.GPIO16,
                right_lpwm: p.GPIO17,
                enable: p.GPIO23,
            },
        )?;
        let encoders = Encoders::new(
            p.PCNT,
            EncoderPins {
                fl: (p.GPIO32, p.GPIO33),
                rl: (p.GPIO26, p.GPIO13),
                fr: (p.GPIO14, p.GPIO4),
                rr: (p.GPIO5, p.GPIO15),
            },
        )?;
        let analog = Analog::new(
            p.ADC1,
            AnalogPins {
                battery_motor: p.GPIO34,
                battery_compute: p.GPIO35,
                current_left: p.GPIO36,
                current_right: p.GPIO39,
            },
        );
        let i2c = crate::i2c::init(p.I2C0, p.GPIO21, p.GPIO22)?;
        let lidar_uart =
            crate::lidar_uart::init(p.UART1, p.GPIO27, p.GPIO25).map_err(|_| BoardError::LidarUart)?;
        Ok(Self {
            motors,
            encoders,
            analog,
            i2c,
            lidar_uart,
            led: crate::led::init(p.GPIO2),
            radio: Radio {
                bt: p.BT,
                wifi: p.WIFI,
                timg0: p.TIMG0,
                sw_int0: p.FROM_CPU_INTR0,
            },
        })
    }
}
