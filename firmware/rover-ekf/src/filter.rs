use core::f32::consts::PI;

/// Number of states.
pub const N: usize = 6;
const X: usize = 0;
const Y: usize = 1;
const TH: usize = 2;
const V: usize = 3;
const W: usize = 4;
const B: usize = 5;

/// Noise model. Every value comes from `hardware/params.toml` through `rover-params`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct EkfConfig {
    /// Process: white linear acceleration, m/s^2.
    pub accel_noise_m_s2: f32,
    /// Process: white angular acceleration, rad/s^2.
    pub alpha_noise_rad_s2: f32,
    /// Process: sideways creep, m per sqrt(s).
    pub slip_noise_m_rt_s: f32,
    /// Prior standard deviation of the gyro bias, rad/s.
    pub gyro_bias_sigma0_rad_s: f32,
    /// Process: bias random walk, rad/s per sqrt(s).
    pub gyro_bias_walk_rad_s_rt_s: f32,
    /// Encoder speed noise, m/s.
    pub enc_v_sigma_m_s: f32,
    /// Encoder yaw-rate noise while moving, rad/s.
    pub enc_w_sigma_rad_s: f32,
    /// Extra encoder yaw-rate noise as a fraction of the yaw rate.
    pub enc_w_slip_factor: f32,
    /// Encoder yaw-rate noise at rest, rad/s.
    pub enc_w_rest_sigma_rad_s: f32,
    /// Gyro noise, rad/s.
    pub gyro_sigma_rad_s: f32,
}

/// The estimate, named.
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub struct State {
    /// Metres.
    pub x_m: f32,
    /// Metres.
    pub y_m: f32,
    /// Radians in (-pi, pi].
    pub theta_rad: f32,
    /// m/s.
    pub v_m_s: f32,
    /// rad/s.
    pub w_rad_s: f32,
    /// rad/s.
    pub gyro_bias_rad_s: f32,
}

/// The filter.
#[derive(Debug, Clone, Copy)]
pub struct Ekf {
    cfg: EkfConfig,
    x: [f32; N],
    p: [[f32; N]; N],
}

fn wrap(mut a: f32) -> f32 {
    while a > PI {
        a -= 2.0 * PI;
    }
    while a <= -PI {
        a += 2.0 * PI;
    }
    a
}

impl Ekf {
    /// At the origin, at rest, with the bias unknown to within its prior.
    #[must_use]
    pub fn new(cfg: EkfConfig) -> Self {
        let mut p = [[0.0; N]; N];
        for (i, s) in [1e-3, 1e-3, 1e-3, 1e-2, 1e-2, cfg.gyro_bias_sigma0_rad_s]
            .into_iter()
            .enumerate()
        {
            p[i][i] = s * s;
        }
        Self { cfg, x: [0.0; N], p }
    }

    /// Constant twist over `dt_s`, midpoint heading; the bias is a random walk.
    pub fn predict(&mut self, dt_s: f32) {
        let (dt, c) = (dt_s, self.cfg);
        let (v, w) = (self.x[V], self.x[W]);
        let mid = self.x[TH] + 0.5 * w * dt;
        let (cs, sn) = (libm::cosf(mid), libm::sinf(mid));
        let mut f = [[0.0f32; N]; N];
        for i in 0..N {
            f[i][i] = 1.0;
        }
        f[X][TH] = -v * dt * sn;
        f[X][V] = dt * cs;
        f[X][W] = -0.5 * v * dt * dt * sn;
        f[Y][TH] = v * dt * cs;
        f[Y][V] = dt * sn;
        f[Y][W] = 0.5 * v * dt * dt * cs;
        f[TH][W] = dt;
        self.x[X] += v * dt * cs;
        self.x[Y] += v * dt * sn;
        self.x[TH] = wrap(self.x[TH] + w * dt);

        let mut fp = [[0.0f32; N]; N];
        for i in 0..N {
            for j in 0..N {
                let mut acc = 0.0;
                for k in 0..N {
                    acc += f[i][k] * self.p[k][j];
                }
                fp[i][j] = acc;
            }
        }
        let mut pn = [[0.0f32; N]; N];
        for i in 0..N {
            for j in 0..N {
                let mut acc = 0.0;
                for k in 0..N {
                    acc += fp[i][k] * f[j][k];
                }
                pn[i][j] = acc;
            }
        }
        let slip = c.slip_noise_m_rt_s * c.slip_noise_m_rt_s * dt;
        let (qa, qw) = (c.accel_noise_m_s2 * dt, c.alpha_noise_rad_s2 * dt);
        pn[X][X] += slip;
        pn[Y][Y] += slip;
        pn[V][V] += qa * qa;
        pn[W][W] += qw * qw;
        pn[B][B] += c.gyro_bias_walk_rad_s_rt_s * c.gyro_bias_walk_rad_s_rt_s * dt;
        self.p = pn;
    }

    /// One scalar measurement `z = h . x + noise` of variance `r`. Returns the normalised
    /// innovation squared (about 1 on average when the model is right).
    fn update(&mut self, h: &[f32; N], z: f32, r: f32) -> f32 {
        let mut hx = 0.0;
        let mut ph = [0.0f32; N];
        for i in 0..N {
            hx += h[i] * self.x[i];
            for j in 0..N {
                ph[i] += self.p[i][j] * h[j];
            }
        }
        let y = z - hx;
        let mut s = r;
        for i in 0..N {
            s += h[i] * ph[i];
        }
        let mut k = [0.0f32; N];
        for i in 0..N {
            k[i] = ph[i] / s;
            self.x[i] += k[i] * y;
        }
        let mut p = self.p;
        for i in 0..N {
            for j in 0..N {
                p[i][j] -= k[i] * ph[j];
            }
        }
        for i in 0..N {
            for j in 0..N {
                self.p[i][j] = (p[i][j] + p[j][i]) * 0.5;
            }
        }
        self.x[TH] = wrap(self.x[TH]);
        y * y / s
    }

    /// The encoders' twist. Speed is always used. Yaw rate is used only when it can be trusted:
    /// at rest (it is zero) or when there is no gyro. While the robot moves with a healthy gyro the
    /// encoder yaw rate is left out: its slip error is not white and would leak into the bias.
    pub fn update_encoders(&mut self, v_enc_m_s: f32, w_enc_rad_s: f32, at_rest: bool, gyro_ok: bool) {
        let c = self.cfg;
        let mut h = [0.0; N];
        h[V] = 1.0;
        self.update(&h, v_enc_m_s, c.enc_v_sigma_m_s * c.enc_v_sigma_m_s);
        let r_w = if at_rest {
            c.enc_w_rest_sigma_rad_s * c.enc_w_rest_sigma_rad_s
        } else if gyro_ok {
            return;
        } else {
            let slip = c.enc_w_slip_factor * libm::fabsf(w_enc_rad_s);
            c.enc_w_sigma_rad_s * c.enc_w_sigma_rad_s + slip * slip
        };
        let mut h = [0.0; N];
        h[W] = 1.0;
        self.update(&h, w_enc_rad_s, r_w);
    }

    /// The gyro reads yaw rate plus its bias. Give it the reading already divided by the gyro scale.
    pub fn update_gyro(&mut self, w_gyro_rad_s: f32) {
        let mut h = [0.0; N];
        h[W] = 1.0;
        h[B] = 1.0;
        self.update(
            &h,
            w_gyro_rad_s,
            self.cfg.gyro_sigma_rad_s * self.cfg.gyro_sigma_rad_s,
        );
    }

    /// The estimate.
    #[must_use]
    pub const fn state(&self) -> State {
        State {
            x_m: self.x[X],
            y_m: self.x[Y],
            theta_rad: self.x[TH],
            v_m_s: self.x[V],
            w_rad_s: self.x[W],
            gyro_bias_rad_s: self.x[B],
        }
    }

    /// The state as an array, in the order x, y, theta, v, omega, bias.
    #[must_use]
    pub const fn x(&self) -> &[f32; N] {
        &self.x
    }

    /// The covariance.
    #[must_use]
    pub const fn covariance(&self) -> &[[f32; N]; N] {
        &self.p
    }
}
