use crate::{CoreConfig, FaultMonitor, Seen, yaw_gap};
use olivaw_drive::{DriveCommand, DriveConfig, DriveController, DriveOutput};
use rover_control::{SpeedPi, speed_share};
use rover_ekf::Ekf;
use rover_encoder::{WheelSpeed, counter_delta};
use rover_odometry::{Odometry, Twist};
use rover_params::SPEED_WINDOW_TICKS;
use rover_proto::{HealthFrame, OdomFrame, RawSample, faults, odom_flags};

/// What the hardware read this tick.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Inputs {
    /// Milliseconds since boot.
    pub now_ms: u32,
    /// The four hardware counters as read: front left, rear left, front right, rear right.
    pub counters: [i16; 4],
    /// Raw gyro z in rad/s, or `None` when the IMU did not answer.
    pub gyro_z_rad_s: Option<f32>,
    /// Current of the left and right driver, milliamperes.
    pub current_ma: [u16; 2],
}

/// What to do with the motor driver.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Actuation {
    /// Bridges off: the wheels turn freely. From boot to the first command, and after an
    /// over-current, when a closed switch could be part of the short circuit.
    Coast,
    /// Bridges on, zero duty: the motors are shorted and brake with their own back-EMF, without the
    /// pack and without the encoders. The E-stop, and every other way of standing still.
    Brake,
    /// Signed duty per side, per-mille.
    Drive(DriveCommand),
}

/// The result of one tick.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Tick {
    /// For the motor driver.
    pub actuation: Actuation,
    /// The fused pose and twist.
    pub odom: OdomFrame,
    /// Faults, currents and wheel speeds; the caller fills in the compute battery voltage.
    pub health: HealthFrame,
    /// Cumulative counts and raw gyro yaw, for the calibration log.
    pub raw: RawSample,
    /// The estimated twist, for the scan deskew.
    pub twist: Twist,
}

/// Encoders, estimator, speed loops and safety, composed.
#[derive(Debug, Clone, Copy)]
pub struct Core {
    cfg: CoreConfig,
    drive: DriveController,
    faults: FaultMonitor,
    pi: [SpeedPi; 2],
    speed: [WheelSpeed<SPEED_WINDOW_TICKS>; 4],
    odometry: Odometry,
    ekf: Ekf,
    last_counters: Option<[i16; 4]>,
    counts: [i32; 4],
    gyro_yaw_rad: f32,
    imu_missing_ticks: u32,
    user_cap_permille: u16,
    engaged: bool,
}

impl Core {
    /// Stopped, released, at the origin.
    #[must_use]
    pub fn new(cfg: CoreConfig) -> Self {
        let dt = cfg.tick_ms as f32 / 1000.0;
        let cal = cfg.calibration;
        let m_per_count = [
            cal.m_per_count_left,
            cal.m_per_count_left,
            cal.m_per_count_right,
            cal.m_per_count_right,
        ];
        Self {
            cfg,
            drive: DriveController::new(DriveConfig {
                watchdog_ms: cfg.watchdog_ms,
                max_duty_permille: cfg.max_duty_permille,
                slew_step_permille: cfg.slew_permille_per_tick,
            }),
            faults: FaultMonitor::new(&cfg),
            pi: [SpeedPi::new(cfg.gains, dt, 1000.0); 2],
            speed: m_per_count.map(|m| WheelSpeed::new(m, dt)),
            odometry: Odometry::new(cal),
            ekf: Ekf::new(cfg.ekf),
            last_counters: None,
            counts: [0; 4],
            gyro_yaw_rad: 0.0,
            imu_missing_ticks: 0,
            user_cap_permille: cfg.max_duty_permille,
            engaged: false,
        }
    }

    /// A drive command arrived (per-mille of the maximum speed per side).
    pub fn feed(&mut self, cmd: DriveCommand, now_ms: u32) {
        self.engaged = true;
        self.drive.feed(cmd, now_ms);
    }

    /// The link that carried the commands dropped.
    pub fn link_lost(&mut self) {
        self.drive.link_lost();
    }

    /// Latch the emergency stop.
    pub fn estop(&mut self) {
        self.engaged = true;
        self.drive.estop();
    }

    /// Release the emergency stop and forget latched faults.
    pub fn clear(&mut self) {
        self.drive.clear();
        self.faults.clear();
    }

    /// Stop driving while true (a critical battery).
    pub fn set_inhibited(&mut self, inhibited: bool) {
        self.drive.set_inhibited(inhibited);
    }

    /// The car's "max duty" command: on the rover it caps the speed, per-mille of the maximum.
    pub fn set_max_duty(&mut self, permille: u16) {
        self.user_cap_permille = permille.min(1000);
    }

    /// The speed cap in force, per-mille.
    #[must_use]
    pub const fn max_duty(&self) -> u16 {
        self.drive.max_duty()
    }

    /// `true` while the E-stop is latched.
    #[must_use]
    pub const fn is_estopped(&self) -> bool {
        self.drive.is_estopped()
    }

    /// `true` if the last tick found no fresh command.
    #[must_use]
    pub const fn is_stale(&self) -> bool {
        self.drive.is_stale()
    }

    /// One control period.
    pub fn tick(&mut self, input: &Inputs) -> Tick {
        let cfg = self.cfg;
        let wheels = self.read_encoders(input.counters);
        let imu_fault = self.estimate(&wheels, input.gyro_z_rad_s);

        // command path: watchdog, E-stop, cap, ramp (the car's controller), then the speed loops
        let cap = if imu_fault {
            self.user_cap_permille.min(cfg.imu_fault_speed_cap_permille)
        } else {
            self.user_cap_permille
        };
        self.drive.set_max_duty(cap);
        let stopped = if self.engaged {
            Actuation::Brake
        } else {
            Actuation::Coast
        };
        let mut target_mm_s = [0.0f32; 2];
        let mut actuation = match self.drive.tick(input.now_ms) {
            DriveOutput::Brake => Actuation::Brake,
            DriveOutput::Drive(cmd)
                if cmd == DriveCommand::default() && (self.drive.is_stale() || wheels.at_rest) =>
            {
                stopped
            }
            DriveOutput::Drive(cmd) => {
                target_mm_s = [cmd.left, cmd.right].map(|c| f32::from(c) / 1000.0 * cfg.max_speed_mm_s);
                let share = speed_share(target_mm_s, &self.pi, cfg.min_speed_share);
                let [left, right] = [0, 1].map(|i| {
                    let duty = self.pi[i].step(target_mm_s[i] * share, wheels.side_mm_s[i]);
                    libm::roundf(duty) as i16
                });
                Actuation::Drive(DriveCommand { left, right })
            }
        };
        let latched = self.faults.tick(
            &cfg,
            &Seen {
                driving: matches!(actuation, Actuation::Drive(_)) && self.faults.latched() == 0,
                target_mm_s,
                side_mm_s: wheels.side_mm_s,
                wheel_mm_s: wheels.wheel_mm_s,
                current_ma: input.current_ma,
                yaw_gap_rad_s: input
                    .gyro_z_rad_s
                    .map_or(0.0, |_| yaw_gap(&cfg, wheels.side_mm_s, self.ekf.state().w_rad_s)),
            },
        );
        if latched != 0 && !self.drive.is_estopped() {
            // a motor wire on the battery's plus is a short through a closed low side: open them
            actuation = if latched & faults::OVERCURRENT == 0 {
                stopped
            } else {
                Actuation::Coast
            };
        }
        if !matches!(actuation, Actuation::Drive(_)) {
            self.pi.iter_mut().for_each(SpeedPi::reset);
        }

        let s = self.ekf.state();
        let mut flags = if wheels.at_rest {
            odom_flags::AT_REST
        } else {
            odom_flags::MOVING
        };
        if input.gyro_z_rad_s.is_some() {
            flags |= odom_flags::FUSED;
        }
        Tick {
            actuation,
            odom: OdomFrame {
                flags,
                t_ms: input.now_ms,
                x_mm: libm::roundf(s.x_m * 1000.0) as i32,
                y_mm: libm::roundf(s.y_m * 1000.0) as i32,
                heading_e4rad: libm::roundf(s.theta_rad * 1e4) as i16,
                v_mm_s: libm::roundf(s.v_m_s * 1000.0) as i16,
                omega_mrad_s: libm::roundf(s.w_rad_s * 1000.0) as i16,
            },
            health: HealthFrame {
                faults: latched | if imu_fault { faults::IMU_FAULT } else { 0 },
                compute_battery_mv: 0,
                current_ma: input.current_ma,
                wheel_mm_s: wheels.wheel_mm_s.map(|w| libm::roundf(w) as i16),
            },
            raw: RawSample {
                t_ms: input.now_ms,
                counts: self.counts,
                gyro_yaw_e4rad: libm::roundf(self.gyro_yaw_rad * 1e4) as i32,
            },
            twist: Twist {
                v_m_s: s.v_m_s,
                w_rad_s: s.w_rad_s,
            },
        }
    }

    /// Travel and speed per wheel and per side from the hardware counters.
    fn read_encoders(&mut self, counters: [i16; 4]) -> Wheels {
        let cfg = self.cfg;
        let last = self.last_counters.replace(counters).unwrap_or(counters);
        let mut delta = [0i32; 4];
        let mut wheel_mm_s = [0.0f32; 4];
        for i in 0..4 {
            delta[i] =
                counter_delta(last[i], counters[i], cfg.counter_limit) * i32::from(cfg.encoder_sign[i]);
            self.counts[i] = self.counts[i].wrapping_add(delta[i]);
            wheel_mm_s[i] = self.speed[i].push(delta[i]) * 1000.0;
        }
        Wheels {
            side_counts: [
                (delta[0] + delta[1]) as f32 / 2.0,
                (delta[2] + delta[3]) as f32 / 2.0,
            ],
            wheel_mm_s,
            side_mm_s: [
                (wheel_mm_s[0] + wheel_mm_s[1]) / 2.0,
                (wheel_mm_s[2] + wheel_mm_s[3]) / 2.0,
            ],
            at_rest: self.speed.iter().all(WheelSpeed::is_still),
        }
    }

    /// Dead reckoning and the EKF. Returns `true` while the IMU counts as failed.
    fn estimate(&mut self, wheels: &Wheels, gyro_z_rad_s: Option<f32>) -> bool {
        let dt = self.cfg.tick_ms as f32 / 1000.0;
        self.odometry.step(wheels.side_counts[0], wheels.side_counts[1]);
        let enc = self
            .odometry
            .twist(wheels.side_counts[0], wheels.side_counts[1], dt);
        self.imu_missing_ticks = if gyro_z_rad_s.is_some() {
            0
        } else {
            self.imu_missing_ticks.saturating_add(1)
        };
        self.ekf.predict(dt);
        self.ekf
            .update_encoders(enc.v_m_s, enc.w_rad_s, wheels.at_rest, gyro_z_rad_s.is_some());
        if let Some(g) = gyro_z_rad_s {
            self.gyro_yaw_rad += g * dt;
            self.ekf.update_gyro(g / self.cfg.calibration.gyro_scale);
        }
        self.imu_missing_ticks >= self.cfg.imu_fault_ticks
    }
}

/// One tick of encoder readings, digested.
struct Wheels {
    side_counts: [f32; 2],
    wheel_mm_s: [f32; 4],
    side_mm_s: [f32; 2],
    at_rest: bool,
}
