#![allow(clippy::unwrap_used)]

use super::*;
use core::cell::RefCell;
use core::convert::Infallible;

/// What the pins saw, in order, so the tests can check sequencing too.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Ev {
    Duty(&'static str, u16),
    Enable(bool),
}

struct Log(RefCell<([Option<Ev>; 32], usize)>);

impl Log {
    fn new() -> Self {
        Self(RefCell::new(([None; 32], 0)))
    }
    fn push(&self, e: Ev) {
        let mut l = self.0.borrow_mut();
        let n = l.1;
        l.0[n] = Some(e);
        l.1 = n + 1;
    }
    fn take(&self) -> ([Option<Ev>; 32], usize) {
        core::mem::take(&mut *self.0.borrow_mut())
    }
    fn last_duty(&self, name: &str) -> Option<u16> {
        let l = self.0.borrow();
        l.0[..l.1].iter().rev().find_map(|e| match e {
            Some(Ev::Duty(n, d)) if *n == name => Some(*d),
            _ => None,
        })
    }
}

struct Pwm<'a>(&'static str, &'a Log);

impl embedded_hal::pwm::ErrorType for Pwm<'_> {
    type Error = Infallible;
}

impl SetDutyCycle for Pwm<'_> {
    fn max_duty_cycle(&self) -> u16 {
        4000
    }
    fn set_duty_cycle(&mut self, duty: u16) -> Result<(), Infallible> {
        self.1.push(Ev::Duty(self.0, duty));
        Ok(())
    }
}

struct En<'a>(&'a Log);

impl embedded_hal::digital::ErrorType for En<'_> {
    type Error = Infallible;
}

impl OutputPin for En<'_> {
    fn set_low(&mut self) -> Result<(), Infallible> {
        self.0.push(Ev::Enable(false));
        Ok(())
    }
    fn set_high(&mut self) -> Result<(), Infallible> {
        self.0.push(Ev::Enable(true));
        Ok(())
    }
}

type Driver<'a> = Bts7960<Pwm<'a>, Pwm<'a>, Pwm<'a>, Pwm<'a>, En<'a>>;

fn driver(log: &Log) -> Driver<'_> {
    Bts7960::new(
        Bridge::new(Pwm("lf", log), Pwm("lr", log)),
        Bridge::new(Pwm("rf", log), Pwm("rr", log)),
        En(log),
    )
    .unwrap()
}

#[test]
fn construction_releases_the_motors_enable_first() {
    let log = Log::new();
    let _d = driver(&log);
    let (events, n) = log.take();
    assert_eq!(
        events[0],
        Some(Ev::Enable(false)),
        "the enable goes low before anything else"
    );
    assert_eq!(n, 5);
    assert!(events[1..5].iter().all(|e| matches!(e, Some(Ev::Duty(_, 0)))));
}

#[test]
fn forward_and_reverse_use_one_input_each() {
    let log = Log::new();
    let mut d = driver(&log);
    log.take();
    d.set(DriveCommand {
        left: 500,
        right: -250,
    })
    .unwrap();
    assert_eq!(log.last_duty("lf"), Some(2000));
    assert_eq!(log.last_duty("lr"), Some(0));
    assert_eq!(log.last_duty("rr"), Some(1000));
    assert_eq!(log.last_duty("rf"), Some(0));
    let (events, n) = log.take();
    assert_eq!(
        events[n - 1],
        Some(Ev::Enable(true)),
        "enabled only after the duties are set"
    );
    assert_eq!(
        events[0],
        Some(Ev::Duty("lr", 0)),
        "the input going to zero is written first"
    );
}

#[test]
fn commands_are_clamped() {
    let log = Log::new();
    let mut d = driver(&log);
    d.set(DriveCommand {
        left: 3000,
        right: i16::MIN,
    })
    .unwrap();
    assert_eq!(log.last_duty("lf"), Some(4000));
    assert_eq!(log.last_duty("rr"), Some(4000));
}

#[test]
fn brake_is_zero_duty_with_the_bridges_on() {
    let log = Log::new();
    let mut d = driver(&log);
    d.set(DriveCommand {
        left: 800,
        right: 800,
    })
    .unwrap();
    log.take();
    d.brake().unwrap();
    let (events, n) = log.take();
    assert!(events[..4].iter().all(|e| matches!(e, Some(Ev::Duty(_, 0)))));
    assert_eq!(events[n - 1], Some(Ev::Enable(true)));
}

#[test]
fn coast_turns_the_bridges_off_first() {
    let log = Log::new();
    let mut d = driver(&log);
    d.set(DriveCommand {
        left: 800,
        right: 800,
    })
    .unwrap();
    log.take();
    d.coast().unwrap();
    let (events, _) = log.take();
    assert_eq!(events[0], Some(Ev::Enable(false)));
}

#[test]
fn current_sense_scale() {
    // 1 A through kILIS 8500 into 1 kOhm is 117.6 mV
    assert_eq!(sense_ma(118, 8500, 1000), 1003);
    assert_eq!(sense_ma(470, 8500, 1000), 3995);
    assert_eq!(sense_ma(100, 8500, 0), 0);
}
