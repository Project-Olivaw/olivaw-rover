//! A stopped robot must not roll away: when the motors are shorted and when they are released
//! (docs/safety.md, docs/derivations/07-holding-and-slip.md).
#![allow(clippy::unwrap_used, clippy::float_cmp, missing_docs)]

mod plant;

use plant::Plant;
use rover_core::{Actuation, CoreConfig};
use rover_proto::faults;

#[test]
fn once_it_has_driven_a_stopped_robot_is_held() {
    // whatever the reason for standing still
    let stops: [fn(&mut Plant); 4] = [
        |_| (),
        |r| r.core.link_lost(),
        |r| r.core.set_inhibited(true),
        |r| {
            r.core.estop();
            r.core.clear();
        },
    ];
    for (i, stop) in stops.into_iter().enumerate() {
        let mut rover = Plant::new();
        rover.run(1000, Some((600, 600)));
        stop(&mut rover);
        rover.run(1500, None);
        for _ in 0..500 {
            assert_eq!(rover.step().actuation, Actuation::Brake, "stop {i}");
        }
    }
}

#[test]
fn parked_with_the_link_alive_it_is_held_too() {
    let mut rover = Plant::new();
    rover.run(1000, Some((600, 600)));
    let tick = rover.run(2000, Some((0, 0)));
    assert_eq!(tick.actuation, Actuation::Brake);
}

#[test]
fn before_the_first_command_the_wheels_turn_by_hand() {
    // docs/04 needs it, and nothing may close a bridge that nobody has asked for yet
    let mut rover = Plant::new();
    rover.core.link_lost();
    assert_eq!(rover.run(500, None).actuation, Actuation::Coast);
    rover.core.set_inhibited(true);
    assert_eq!(rover.run(500, None).actuation, Actuation::Coast);
    rover.core.clear();
    assert_eq!(rover.run(500, None).actuation, Actuation::Coast);
    rover.dead_encoder = [true, false, false, false];
    rover.speed_mm_s = [400.0; 4];
    assert_eq!(rover.run(100, None).actuation, Actuation::Coast);
}

#[test]
fn an_over_current_opens_the_bridges_even_when_another_fault_holds_them() {
    // a motor wire on the battery's plus is a short circuit through a closed low side
    let cfg = CoreConfig::from_params();
    let mut rover = Plant::new();
    rover.blocked = [true, true, false, false];
    let tick = rover.run(cfg.stall_ms + 400, Some((500, 500)));
    assert_eq!(
        (tick.actuation, tick.health.faults),
        (Actuation::Brake, faults::STALL)
    );
    rover.extra_current_ma = [(cfg.overcurrent_ma + 500) as u16, 0];
    let tick = rover.run(cfg.overcurrent_ms + 40, None);
    assert_eq!(tick.actuation, Actuation::Coast);
    assert_eq!(tick.health.faults, faults::STALL | faults::OVERCURRENT);
}

#[test]
fn a_brake_is_no_drive() {
    // every way out of a stop goes through the ramp: the first duty after it is small
    let mut rover = Plant::new();
    rover.run(1000, Some((1000, 1000)));
    rover.run(2000, None);
    let Actuation::Drive(first) = rover.run(20, Some((1000, 1000))).actuation else {
        panic!("a command must drive again");
    };
    assert!(first.left <= 150 && first.right <= 150, "{first:?}");
}
