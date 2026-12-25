use rover_control::PiGains;
use rover_ekf::EkfConfig;
use rover_odometry::Calibration;
use rover_params as p;

/// Everything [`Core`](crate::Core) needs to know. [`CoreConfig::from_params`] is what the robot
/// runs; tests change single fields.
#[derive(Debug, Clone, Copy)]
pub struct CoreConfig {
    /// Odometry calibration.
    pub calibration: Calibration,
    /// Estimator noise model.
    pub ekf: EkfConfig,
    /// Speed-loop gains.
    pub gains: PiGains,
    /// Control period, milliseconds.
    pub tick_ms: u32,
    /// Rim speed a full-scale command asks for, mm/s.
    pub max_speed_mm_s: f32,
    /// The value the hardware counters reset at (plus and minus).
    pub counter_limit: i16,
    /// `+1` or `-1` per wheel (FL, RL, FR, RR) so that rolling forward counts up.
    pub encoder_sign: [i8; 4],
    /// Command watchdog, milliseconds.
    pub watchdog_ms: u32,
    /// Command ramp, per-mille per tick.
    pub slew_permille_per_tick: i16,
    /// Speed cap at boot, per-mille of the maximum speed.
    pub max_duty_permille: u16,
    /// Speed cap while the gyro is missing, per-mille of the maximum speed.
    pub imu_fault_speed_cap_permille: u16,
    /// Ticks without a gyro sample before the IMU counts as failed.
    pub imu_fault_ticks: u32,
    /// A side slower than this while commanded is not moving, mm/s.
    pub stall_speed_mm_s: f32,
    /// Commands above this are checked for stall, mm/s.
    pub stall_cmd_mm_s: f32,
    /// How long a stall must last, milliseconds.
    pub stall_ms: u32,
    /// Per-side current limit, milliamperes.
    pub overcurrent_ma: u32,
    /// How long the current may stay above the limit, milliseconds.
    pub overcurrent_ms: u32,
    /// Largest speed difference between the two wheels of a side, mm/s.
    pub encoder_mismatch_mm_s: f32,
    /// How long that difference must last, milliseconds.
    pub encoder_mismatch_ms: u32,
    /// Least share of the asked speeds when a side runs out of voltage.
    pub min_speed_share: f32,
    /// Geometric track, metres: what the slip rule turns wheel speeds into a yaw rate with.
    pub track_m: f32,
    /// A robot that turns at all turns at least at the wheels' yaw rate over this.
    pub slip_track_factor_max: f32,
    /// Distance of the gyro from what the wheels can mean that counts as slip, rad/s.
    pub slip_yaw_rad_s: f32,
    /// How far the faster rim must roll while it lasts, mm.
    pub slip_mm: f32,
}

impl CoreConfig {
    /// The configuration generated from `hardware/params.toml`.
    #[must_use]
    pub const fn from_params() -> Self {
        Self {
            calibration: Calibration {
                m_per_count_left: p::M_PER_COUNT_LEFT,
                m_per_count_right: p::M_PER_COUNT_RIGHT,
                track_eff_m: p::TRACK_EFF_M,
                gyro_scale: p::GYRO_SCALE,
            },
            ekf: EkfConfig {
                accel_noise_m_s2: p::EKF_ACCEL_NOISE_M_S2,
                alpha_noise_rad_s2: p::EKF_ALPHA_NOISE_RAD_S2,
                slip_noise_m_rt_s: p::EKF_SLIP_NOISE_M_RT_S,
                gyro_bias_sigma0_rad_s: p::EKF_GYRO_BIAS_SIGMA0_RAD_S,
                gyro_bias_walk_rad_s_rt_s: p::EKF_GYRO_BIAS_WALK_RAD_S_RT_S,
                enc_v_sigma_m_s: p::EKF_ENC_V_SIGMA_M_S,
                enc_w_sigma_rad_s: p::EKF_ENC_W_SIGMA_RAD_S,
                enc_w_slip_factor: p::EKF_ENC_W_SLIP_FACTOR,
                enc_w_rest_sigma_rad_s: p::EKF_ENC_W_REST_SIGMA_RAD_S,
                gyro_sigma_rad_s: p::EKF_GYRO_SIGMA_RAD_S,
            },
            gains: PiGains {
                kff: p::PI_KFF,
                kp: p::PI_KP,
                ki: p::PI_KI,
                ref_alpha: p::PI_REF_ALPHA,
            },
            tick_ms: p::TICK_MS,
            max_speed_mm_s: p::MAX_SPEED_MM_S,
            counter_limit: 16384,
            encoder_sign: [1; 4],
            watchdog_ms: p::WATCHDOG_MS,
            slew_permille_per_tick: p::SLEW_PERMILLE_PER_TICK,
            max_duty_permille: p::MAX_DUTY_PERMILLE,
            imu_fault_speed_cap_permille: p::IMU_FAULT_SPEED_CAP_PERMILLE,
            imu_fault_ticks: 5,
            stall_speed_mm_s: p::STALL_SPEED_MM_S,
            stall_cmd_mm_s: p::STALL_CMD_MM_S,
            stall_ms: p::STALL_MS,
            overcurrent_ma: p::OVERCURRENT_MA,
            overcurrent_ms: p::OVERCURRENT_MS,
            encoder_mismatch_mm_s: p::ENCODER_MISMATCH_MM_S,
            encoder_mismatch_ms: p::ENCODER_MISMATCH_MS,
            min_speed_share: p::MIN_SPEED_SHARE,
            track_m: p::TRACK_M,
            slip_track_factor_max: p::SLIP_TRACK_FACTOR_MAX,
            slip_yaw_rad_s: p::SLIP_YAW_RAD_S,
            slip_mm: p::SLIP_MM,
        }
    }
}
