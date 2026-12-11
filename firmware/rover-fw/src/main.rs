//! Olivaw Rover firmware: ESP32-WROOM-32D.
//!
//! `main` only brings up the board, the scheduler, the IMU and the radio, then spawns one task per
//! concern (see `tasks/`). What the robot does lives in the host-tested `rover-core`; the numbers
//! live in `hardware/params.toml` (through `rover-params`) and in `config.rs`.
//!
//! Compiled, never run: the robot is not built yet.

#![no_std]
#![no_main]

mod config;
mod control;
mod heap;
mod secrets;
mod shared;
mod tasks;

use embassy_executor::{SpawnError, SpawnToken, Spawner};
use embassy_time::{Duration, Timer};
use esp_backtrace as _;
use esp_hal::clock::CpuClock;
use esp_hal::timer::timg::TimerGroup;
use esp_radio::ble::controller::BleConnector;
use lazaro_imu::{Config as ImuConfig, Mpu6x};
use rover_board::Board;
use trouble_host::prelude::ExternalController;

esp_bootloader_esp_idf::esp_app_desc!();

/// The IMU exactly as `hardware/params.toml` describes it.
const IMU_CONFIG: ImuConfig = ImuConfig {
    accel_fs: 1,
    gyro_fs: rover_params::IMU_GYRO_FS_CODE,
    dlpf: rover_params::IMU_DLPF_CODE,
    sample_div: (1000 / rover_params::IMU_SAMPLE_HZ - 1) as u8,
};

#[esp_rtos::main]
async fn main(spawner: Spawner) -> ! {
    esp_println::logger::init_logger_from_env();
    log::info!(
        "rover-fw {} starting as {}",
        env!("CARGO_PKG_VERSION"),
        config::BLE_NAME
    );

    let peripherals = esp_hal::init(esp_hal::Config::default().with_cpu_clock(CpuClock::max()));
    heap::init();

    // The board first: this drives the motor enable line low.
    let board = match Board::init(peripherals) {
        Ok(board) => board,
        Err(e) => {
            log::error!("board init failed: {e}");
            halt().await
        }
    };
    let radio = board.radio;

    // The preemptive scheduler must run before any radio initialisation.
    let timg0 = TimerGroup::new(radio.timg0);
    esp_rtos::start(timg0.timer0, radio.sw_int0);

    let imu = match Mpu6x::probe(rover_board::i2c::device(board.i2c), rover_params::IMU_I2C_ADDR).await {
        Ok(mut dev) => match dev.init(IMU_CONFIG, &mut embassy_time::Delay).await {
            Ok(()) => {
                log::info!(
                    "imu: {} at {:#04x}",
                    dev.chip().name(),
                    rover_params::IMU_I2C_ADDR
                );
                Some(dev)
            }
            Err(e) => {
                log::error!("imu: init failed {e:?}");
                None
            }
        },
        Err((_, e)) => {
            log::error!("imu: not found ({e:?}): check SDA 21, SCL 22, 3V3; odometry falls back to encoders");
            None
        }
    };

    let connector = match BleConnector::new(radio.bt, esp_radio::ble::Config::default()) {
        Ok(c) => c,
        Err(e) => {
            log::error!("BLE controller init failed: {e:?}");
            halt().await
        }
    };
    let controller: tasks::ble::Controller = ExternalController::new(connector);

    spawn(
        spawner,
        "control",
        tasks::control::run(board.motors, board.encoders, board.analog, imu),
    );
    spawn(spawner, "telemetry", tasks::telemetry::run());
    spawn(spawner, "status_led", tasks::status_led::run(board.led));
    spawn(spawner, "ble", tasks::ble::run(controller));
    spawn(spawner, "lidar", tasks::lidar::run(board.lidar_uart));
    tasks::wifi::spawn(spawner, radio.wifi);

    loop {
        Timer::after(Duration::from_secs(30)).await;
        heap::log_stats();
    }
}

/// Spawn a task or say which one could not start (task pool exhausted).
fn spawn<S>(spawner: Spawner, name: &str, token: Result<SpawnToken<S>, SpawnError>) {
    match token {
        Ok(token) => spawner.spawn(token),
        Err(e) => log::error!("could not spawn task {name}: {e:?}"),
    }
}

/// Park forever after an unrecoverable init error (the log line says why).
async fn halt() -> ! {
    loop {
        Timer::after(Duration::from_secs(60)).await;
    }
}
