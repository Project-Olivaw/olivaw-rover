//! The 50 Hz control tick: read the four counters, the gyro and the current sense, run
//! `rover_core::Core` (estimator, watchdog, E-stop, speed loops, fault monitor) and apply what it
//! decides to the BTS7960 modules. Every decision is in the host-tested core; this task is wiring.

use embassy_time::{Duration, Ticker};
use lazaro_imu::Mpu6x;
use olivaw_drive::Motors as _;
use olivaw_proto::Flags;
use rover_board::{Analog, Encoders, RoverMotors, SharedI2c};
use rover_bts7960::sense_ma;
use rover_core::{Actuation, Core, DriveCommand, Inputs};
use rover_proto::faults;

use crate::config;
use crate::shared::{DRIVE_CMD, DRIVE_EVENTS, DriveEvent, ODOM, OdomSample, now_ms, with_state};
use crate::tasks::power::Power;

/// Owns the motors, the encoders, the ADC and the IMU for the life of the firmware.
#[embassy_executor::task]
pub async fn run(
    mut motors: RoverMotors,
    encoders: Encoders,
    mut analog: Analog,
    mut imu: Option<Mpu6x<SharedI2c>>,
) {
    let mut core = Core::new(config::core());
    let mut power = Power::new();
    let mut ticker = Ticker::every(Duration::from_millis(u64::from(rover_params::TICK_MS)));
    let odom = ODOM.sender();
    let mut tick: u32 = 0;
    let mut imu_errors: u32 = 0;
    let mut last_faults = 0u8;
    log::info!(
        "control: {} Hz, speed cap {} per-mille",
        rover_params::TICK_HZ,
        core.max_duty()
    );

    loop {
        ticker.next().await;
        let now = now_ms();

        if let Some(cmd) = DRIVE_CMD.try_take() {
            core.feed(cmd, now);
        }
        while let Ok(event) = DRIVE_EVENTS.try_receive() {
            match event {
                DriveEvent::EStop => core.estop(),
                DriveEvent::Clear => core.clear(),
                DriveEvent::SetMaxDuty(permille) => core.set_max_duty(permille),
                DriveEvent::LinkLost => core.link_lost(),
            }
        }

        let gyro_z_rad_s = match imu.as_mut().map(Mpu6x::read) {
            Some(read) => read.await.ok().map(|sample| {
                f32::from(sample.gyro[2]) * rover_params::GYRO_RAD_S_PER_LSB * config::GYRO_Z_SIGN
            }),
            None => None,
        };
        if imu.is_some() && gyro_z_rad_s.is_none() {
            imu_errors = imu_errors.wrapping_add(1);
            if imu_errors.is_power_of_two() {
                log::warn!("control: IMU read failed ({imu_errors} so far)");
            }
        }
        let current_ma = analog.current_raw().map(|raw| {
            let ma = sense_ma(
                config::CURRENT_ADC_MODEL.pin_mv(raw),
                rover_params::IS_KILIS,
                rover_params::IS_EFFECTIVE_OHM,
            );
            u16::try_from(ma).unwrap_or(u16::MAX)
        });

        let out = core.tick(&Inputs {
            now_ms: now,
            counters: encoders.read(),
            gyro_z_rad_s,
            current_ma,
        });
        let (applied, duty) = match out.actuation {
            Actuation::Coast => (motors.coast(), DriveCommand::default()),
            Actuation::Brake => (motors.brake(), DriveCommand::default()),
            Actuation::Drive(cmd) => (motors.set(cmd), cmd),
        };
        if let Err(e) = applied {
            log::error!("motor driver: {e:?}");
        }

        if tick.is_multiple_of(config::BATTERY_EVERY_TICKS) {
            core.set_inhibited(power.sample(&mut analog));
        }
        let mut health = out.health;
        health.compute_battery_mv = power.compute_mv();
        if power.compute_low() {
            health.faults |= faults::COMPUTE_BATTERY_LOW;
        }
        if health.faults != last_faults {
            log::warn!("control: faults {:#04x} -> {:#04x}", last_faults, health.faults);
            last_faults = health.faults;
        }
        with_state(|s| {
            s.left = duty.left;
            s.right = duty.right;
            s.max_duty = core.max_duty();
            s.flags.set(Flags::E_STOP, core.is_estopped());
            s.flags.set(Flags::WATCHDOG_STALE, core.is_stale());
            s.health = health;
            s.twist = (out.twist.v_m_s, out.twist.w_rad_s);
        });
        if tick.is_multiple_of(config::ODOM_EVERY_TICKS) {
            odom.send(OdomSample {
                odom: out.odom,
                raw: out.raw,
            });
        }
        tick = tick.wrapping_add(1);
    }
}
