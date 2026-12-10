//! The safety contract of the rover, as tests. Every statement in docs/safety.md has one here.
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

mod plant;

use plant::Plant;
use rover_core::{Actuation, CoreConfig, DriveCommand};
use rover_proto::faults;

fn is_drive(a: Actuation) -> bool {
    matches!(a, Actuation::Drive(_))
}

#[test]
fn boots_released_and_stays_released_without_a_command() {
    let mut rover = Plant::new();
    for _ in 0..100 {
        assert_eq!(rover.step().actuation, Actuation::Coast);
    }
    assert!(rover.core.is_stale() && !rover.core.is_estopped());
}

#[test]
fn a_command_drives_and_the_speed_loop_reaches_it() {
    let mut rover = Plant::new();
    let tick = rover.run(1500, Some((600, 600)));
    assert!(is_drive(tick.actuation));
    for w in tick.health.wheel_mm_s {
        assert!(
            (i32::from(w) - 300).abs() <= 6,
            "600 per-mille is 300 mm/s, got {w}"
        );
    }
    assert_eq!(tick.health.faults, 0);
}

#[test]
fn the_watchdog_stops_the_robot_500_ms_after_the_last_command() {
    let mut rover = Plant::new();
    rover.run(1000, Some((600, 600)));
    let tick = rover.run(480, None);
    assert!(
        is_drive(tick.actuation),
        "inside the window the last command still holds"
    );
    let tick = rover.run(60, None);
    assert!(rover.core.is_stale());
    assert!(is_drive(tick.actuation), "the ramp down has begun");
    let tick = rover.run(400, None);
    assert_eq!(
        tick.actuation,
        Actuation::Coast,
        "ramped to zero and released within 0.9 s of the last command"
    );
    let tick = rover.run(1000, None);
    assert_eq!(tick.actuation, Actuation::Coast);
    assert!(tick.health.wheel_mm_s.iter().all(|w| w.abs() <= 2));
}

#[test]
fn a_lost_link_does_not_wait_for_the_watchdog() {
    let mut rover = Plant::new();
    rover.run(1000, Some((600, 600)));
    rover.core.link_lost();
    let tick = rover.run(400, None);
    assert_eq!(tick.actuation, Actuation::Coast);
}

#[test]
fn the_emergency_stop_brakes_at_once_and_latches() {
    let mut rover = Plant::new();
    rover.run(1000, Some((800, 800)));
    rover.core.estop();
    assert_eq!(rover.step().actuation, Actuation::Brake, "the very next tick");
    let tick = rover.run(2000, Some((800, 800)));
    assert_eq!(
        tick.actuation,
        Actuation::Brake,
        "commands are ignored while latched"
    );
    rover.core.clear();
    let tick = rover.run(200, Some((800, 800)));
    assert!(is_drive(tick.actuation));
}

#[test]
fn a_stalled_side_releases_the_motors_until_clear() {
    let mut rover = Plant::new();
    rover.blocked = [true, true, false, false];
    let cfg = CoreConfig::from_params();
    let tick = rover.run(cfg.stall_ms - 40, Some((500, 500)));
    assert!(is_drive(tick.actuation), "a stall must persist before it counts");
    let tick = rover.run(400, Some((500, 500)));
    assert_eq!(tick.actuation, Actuation::Coast);
    assert_eq!(tick.health.faults & faults::STALL, faults::STALL);
    let tick = rover.run(1000, Some((500, 500)));
    assert_eq!(
        tick.actuation,
        Actuation::Coast,
        "latched: commands do not bring it back"
    );
    rover.blocked = [false; 4];
    rover.core.clear();
    let tick = rover.run(1000, Some((500, 500)));
    assert!(is_drive(tick.actuation) && tick.health.faults == 0);
}

#[test]
fn a_slow_start_is_not_a_stall() {
    let mut rover = Plant::new();
    rover.load = 0.5;
    let tick = rover.run(3000, Some((300, 300)));
    assert!(is_drive(tick.actuation) && tick.health.faults == 0);
    let tick = rover.run(2000, Some((0, 0)));
    assert_eq!(tick.health.faults, 0, "standing still on purpose is not a stall");
}

#[test]
fn over_current_releases_the_motors_until_clear() {
    let mut rover = Plant::new();
    let cfg = CoreConfig::from_params();
    rover.run(1000, Some((500, 500)));
    rover.extra_current_ma = [0, (cfg.overcurrent_ma + 500) as u16];
    let tick = rover.run(cfg.overcurrent_ms - 40, Some((500, 500)));
    assert!(is_drive(tick.actuation), "a short surge is tolerated");
    let tick = rover.run(100, Some((500, 500)));
    assert_eq!(tick.actuation, Actuation::Coast);
    assert_eq!(tick.health.faults, faults::OVERCURRENT);
    rover.extra_current_ma = [0, 0];
    let tick = rover.run(500, Some((500, 500)));
    assert_eq!(tick.actuation, Actuation::Coast);
    rover.core.clear();
    assert!(is_drive(rover.run(200, Some((500, 500))).actuation));
}

#[test]
fn a_dead_encoder_is_noticed() {
    let mut rover = Plant::new();
    rover.dead_encoder = [false, false, false, true];
    let tick = rover.run(3000, Some((700, 700)));
    assert_eq!(tick.actuation, Actuation::Coast);
    assert_eq!(tick.health.faults & faults::ENCODER_FAULT, faults::ENCODER_FAULT);
}

#[test]
fn an_encoder_wired_backwards_cannot_run_away() {
    // the right side counts down while rolling forward: the speed loop would push harder for ever
    let mut cfg = CoreConfig::from_params();
    cfg.encoder_sign = [1, 1, -1, -1];
    let mut rover = Plant::with(cfg);
    let tick = rover.run(cfg.stall_ms + 400, Some((400, 400)));
    assert_eq!(tick.actuation, Actuation::Coast);
    assert_eq!(tick.health.faults & faults::ENCODER_FAULT, faults::ENCODER_FAULT);
    assert!(tick.raw.counts[2] < 0 && tick.raw.counts[0] > 0);
}

#[test]
fn without_a_gyro_the_robot_crawls_and_says_so() {
    let mut rover = Plant::new();
    rover.gyro = false;
    let tick = rover.run(2000, Some((1000, 1000)));
    assert_eq!(tick.health.faults, faults::IMU_FAULT);
    assert_eq!(tick.odom.flags & rover_proto::odom_flags::FUSED, 0);
    assert_eq!(rover.core.max_duty(), 300);
    for w in tick.health.wheel_mm_s {
        assert!((i32::from(w) - 150).abs() <= 5, "30 percent of 500 mm/s, got {w}");
    }
    rover.gyro = true;
    let tick = rover.run(2000, Some((1000, 1000)));
    assert_eq!(
        tick.health.faults, 0,
        "not latched: the cap lifts when the gyro is back"
    );
    assert!(tick.health.wheel_mm_s.iter().all(|w| *w > 400));
}

#[test]
fn the_speed_cap_command_limits_speed() {
    let mut rover = Plant::new();
    rover.core.set_max_duty(400);
    let tick = rover.run(2000, Some((1000, -1000)));
    assert!((i32::from(tick.health.wheel_mm_s[0]) - 200).abs() <= 5);
    assert!((i32::from(tick.health.wheel_mm_s[2]) + 200).abs() <= 5);
    rover.core.set_max_duty(5000);
    rover.run(20, Some((0, 0)));
    assert_eq!(rover.core.max_duty(), 1000);
}

#[test]
fn a_critical_battery_stops_driving_and_recovers_by_itself() {
    let mut rover = Plant::new();
    rover.run(1000, Some((600, 600)));
    rover.core.set_inhibited(true);
    let tick = rover.run(1500, Some((600, 600)));
    assert_eq!(tick.actuation, Actuation::Coast);
    rover.core.set_inhibited(false);
    assert!(is_drive(rover.run(200, Some((600, 600))).actuation));
}

#[test]
fn duty_never_exceeds_full_scale_and_never_jumps_at_start() {
    let mut rover = Plant::new();
    let mut first = None;
    for _ in 0..200 {
        rover.core.feed(
            DriveCommand {
                left: 1000,
                right: -1000,
            },
            rover.now_ms,
        );
        if let Actuation::Drive(c) = rover.step().actuation {
            first.get_or_insert(c);
            assert!(c.left.abs() <= 1000 && c.right.abs() <= 1000);
        }
    }
    let first = first.unwrap();
    assert!(
        first.left <= 150 && first.right >= -150,
        "the ramp limits the first step: {first:?}"
    );
}
