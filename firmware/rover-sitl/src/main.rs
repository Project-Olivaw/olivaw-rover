//! Software in the loop. The simulator writes one JSON line per control tick with what the wheel
//! encoders, the gyro and the current sense would say; this program does what `rover-fw`'s control
//! task does with it and answers with one JSON line: what to apply to the motor drivers, and where
//! the robot believes it is.
//!
//! ```text
//! in:  {"t_ms": 1220, "counts": [fl, rl, fr, rr], "gyro_z": 12, "current_ma": [300, 310],
//!       "drive": "500,500", "event": "clear"}
//! out: {"actuation": "drive", "duty": [410, 408], "faults": 0,
//!       "ekf": {"x_mm", "y_mm", "heading_e4rad", "v_mm_s", "omega_mrad_s", "flags", "t_ms"},
//!       "encoders": [x m, y m, heading rad], "wheel_mm_s": [4],
//!       "raw": {"t_ms", "counts": [4], "gyro_yaw_e4rad"}}
//! ```
//!
//! `counts` are quadrature counts since the start; they go through 16-bit counters that wrap, as
//! on the ESP32. `gyro_z` is the chip's raw reading; leave it out and the IMU did not answer.
//! `drive` is a frame from the phone (per-mille of the maximum speed), `event` is `estop`, `clear`
//! or `link_lost`. `raw` is what the robot publishes as `odom_raw`. `encoders` is the pose from the
//! wheels alone, by the same `rover-odometry` crate: the core uses it only for speed, and the
//! difference between the two poses is the reason for the filter.

use std::io::{BufRead, Write};

use olivaw_drive::DriveCommand;
use rover_core::{Actuation, Core, CoreConfig, Inputs};
use rover_odometry::Odometry;
use serde_json::{Value, json};

/// The ESP32's pulse counters: 16 bits, back to zero at plus and minus the limit.
#[derive(Default)]
struct Counters {
    seen: [i64; 4],
    value: [i64; 4],
}

impl Counters {
    fn read(&mut self, counts: [i64; 4], limit: i64) -> [i16; 4] {
        for i in 0..4 {
            self.value[i] = (self.value[i] + counts[i] - self.seen[i]) % limit;
        }
        self.seen = counts;
        self.value.map(|v| i16::try_from(v).unwrap_or(0))
    }
}

struct Sitl {
    cfg: CoreConfig,
    core: Core,
    counters: Counters,
    encoders: Odometry,
    last: [i32; 4],
}

impl Sitl {
    fn new() -> Self {
        let cfg = CoreConfig::from_params();
        Self {
            cfg,
            core: Core::new(cfg),
            counters: Counters::default(),
            encoders: Odometry::new(cfg.calibration),
            last: [0; 4],
        }
    }

    fn tick(&mut self, v: &Value) -> Result<Value, String> {
        let now_ms = v["t_ms"].as_u64().ok_or("t_ms is missing")? as u32;
        if let Some(frame) = v["drive"].as_str() {
            let cmd = olivaw_drive::parse_frame(frame.as_bytes()).map_err(|e| format!("drive: {e}"))?;
            self.core.feed(cmd, now_ms);
        }
        match v["event"].as_str() {
            None => {}
            Some("estop") => self.core.estop(),
            Some("clear") => self.core.clear(),
            Some("link_lost") => self.core.link_lost(),
            Some(other) => return Err(format!("no event called {other}")),
        }
        let mut counts = [0i64; 4];
        for (i, c) in counts.iter_mut().enumerate() {
            *c = v["counts"][i].as_i64().ok_or("counts needs four whole numbers")?;
        }
        let current = |i: usize| {
            let ma = v["current_ma"][i].as_u64().unwrap_or(0);
            u16::try_from(ma).unwrap_or(u16::MAX)
        };
        let gyro = v["gyro_z"].as_i64().and_then(|raw| i16::try_from(raw).ok());
        let out = self.core.tick(&Inputs {
            now_ms,
            counters: self.counters.read(counts, i64::from(self.cfg.counter_limit)),
            gyro_z_rad_s: gyro.map(|raw| f32::from(raw) * rover_params::GYRO_RAD_S_PER_LSB),
            current_ma: [current(0), current(1)],
        });
        let (actuation, duty) = match out.actuation {
            Actuation::Coast => ("coast", DriveCommand::default()),
            Actuation::Brake => ("brake", DriveCommand::default()),
            Actuation::Drive(cmd) => ("drive", cmd),
        };
        let c = out.raw.counts;
        let side = |a: usize, b: usize| (c[a] - self.last[a] + c[b] - self.last[b]) as f32 / 2.0;
        self.encoders.step(side(0, 1), side(2, 3));
        self.last = c;
        let p = self.encoders.pose();
        Ok(json!({
            "actuation": actuation,
            "duty": [duty.left, duty.right],
            "faults": out.health.faults,
            "ekf": {
                "x_mm": out.odom.x_mm, "y_mm": out.odom.y_mm, "heading_e4rad": out.odom.heading_e4rad,
                "v_mm_s": out.odom.v_mm_s, "omega_mrad_s": out.odom.omega_mrad_s,
                "flags": out.odom.flags, "t_ms": out.odom.t_ms,
            },
            "encoders": [p.x_m, p.y_m, p.theta_rad],
            "wheel_mm_s": out.health.wheel_mm_s,
            "raw": {"t_ms": out.raw.t_ms, "counts": c, "gyro_yaw_e4rad": out.raw.gyro_yaw_e4rad},
        }))
    }
}

fn main() {
    let mut sitl = Sitl::new();
    let stdin = std::io::stdin();
    let mut stdout = std::io::stdout().lock();
    for line in stdin.lock().lines() {
        let Ok(line) = line else { break };
        if line.trim().is_empty() {
            continue;
        }
        let answer = serde_json::from_str::<Value>(&line)
            .map_err(|e| e.to_string())
            .and_then(|v| sitl.tick(&v))
            .unwrap_or_else(|e| json!({ "error": e }));
        if writeln!(stdout, "{answer}")
            .and_then(|()| stdout.flush())
            .is_err()
        {
            break;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counters_wrap_like_the_chip_and_lose_nothing() {
        let limit = 16384;
        let (mut c, mut before, mut total) = (Counters::default(), [0i16; 4], 0i32);
        for k in 1..=400i64 {
            // up to 40 000 and back down to -20 000: both limits are passed
            let at = if k <= 200 {
                k * 200
            } else {
                40_000 - (k - 200) * 300
            };
            let now = c.read([at, 0, 0, 0], limit);
            assert!(i64::from(now[0]).abs() < limit);
            let d = i32::from(now[0]) - i32::from(before[0]);
            let half = limit as i32 / 2;
            total += if d > half {
                d - limit as i32
            } else if d < -half {
                d + limit as i32
            } else {
                d
            };
            before = now;
            assert_eq!(i64::from(total), at);
        }
    }

    #[test]
    fn it_boots_released_and_answers_a_drive_frame() {
        let mut s = Sitl::new();
        let still = json!({"t_ms": 0, "counts": [0, 0, 0, 0], "gyro_z": 0});
        assert_eq!(s.tick(&still).unwrap_or_default()["actuation"], "coast");
        let go = json!({"t_ms": 20, "counts": [0, 0, 0, 0], "gyro_z": 0, "drive": "500,500"});
        let out = s.tick(&go).unwrap_or_default();
        assert_eq!(out["actuation"], "drive");
        assert!(out["duty"][0].as_i64() > Some(0));
        assert!(s.tick(&json!({"t_ms": 40})).is_err());
    }
}
