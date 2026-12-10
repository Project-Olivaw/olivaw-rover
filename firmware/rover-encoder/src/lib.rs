//! Quadrature decoding and wheel speed (docs/derivations/06-quadrature-and-speed.md).
//!
//! On the robot the ESP32 pulse counter decodes the edges in hardware; [`step`] and [`Decoder`]
//! are the same state machine in software, used to test the wiring convention and on hosts.
//! [`counter_delta`] turns two reads of the hardware counter into travel, [`WheelSpeed`] turns
//! travel into speed.
#![no_std]

/// What [`step`] returns for a jump of two states: an edge was missed.
pub const ILLEGAL: i8 = 2;

// state = (A << 1) | B. Forward (A leads B): 00 -> 10 -> 11 -> 01 -> 00.
// index = (previous << 2) | current.
const TABLE: [i8; 16] = [0, -1, 1, 2, 1, 0, 2, -1, -1, 2, 0, 1, 2, 1, -1, 0];

/// One transition between two 2-bit states: `+1`, `-1`, `0` (no change) or [`ILLEGAL`].
#[must_use]
pub const fn step(prev: u8, curr: u8) -> i8 {
    TABLE[(((prev & 3) << 2) | (curr & 3)) as usize]
}

/// Software quadrature decoder: four counts per encoder cycle.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub struct Decoder {
    state: u8,
    /// Counts since the decoder was made.
    pub count: i32,
    /// Illegal transitions seen (missed edges).
    pub errors: u32,
}

impl Decoder {
    /// A decoder that starts from the given pin state.
    #[must_use]
    pub const fn new(state: u8) -> Self {
        Self {
            state: state & 3,
            count: 0,
            errors: 0,
        }
    }

    /// Feed the next sampled state.
    pub fn push(&mut self, state: u8) {
        match step(self.state, state) {
            ILLEGAL => self.errors += 1,
            s => self.count += i32::from(s),
        }
        self.state = state & 3;
    }
}

/// Counts between two reads of a hardware counter that resets to zero when it reaches `+limit` or
/// `-limit` (the ESP32 pulse counter). Valid while fewer than `limit / 2` counts pass between reads.
#[must_use]
pub const fn counter_delta(prev: i16, curr: i16, limit: i16) -> i32 {
    let mut d = curr as i32 - prev as i32;
    let limit = limit as i32;
    if d < -(limit / 2) {
        d += limit;
    } else if d > limit / 2 {
        d -= limit;
    }
    d
}

/// Wheel speed as the count difference over the last `N` ticks.
#[derive(Debug, Clone, Copy)]
pub struct WheelSpeed<const N: usize> {
    deltas: [i32; N],
    len: usize,
    next: usize,
    m_per_count: f32,
    tick_s: f32,
}

impl<const N: usize> WheelSpeed<N> {
    /// `m_per_count` is the rim travel of one count, `tick_s` the period [`push`](Self::push) is called at.
    #[must_use]
    pub const fn new(m_per_count: f32, tick_s: f32) -> Self {
        Self {
            deltas: [0; N],
            len: 0,
            next: 0,
            m_per_count,
            tick_s,
        }
    }

    /// Add the counts of one tick and return the speed in metres per second.
    pub fn push(&mut self, delta_counts: i32) -> f32 {
        if N == 0 {
            return 0.0;
        }
        self.deltas[self.next] = delta_counts;
        self.next = (self.next + 1) % N;
        self.len = (self.len + 1).min(N);
        let sum: i32 = self.deltas.iter().sum();
        sum as f32 * self.m_per_count / (self.len as f32 * self.tick_s)
    }

    /// `true` when no count arrived during the whole window: the wheel stands still.
    #[must_use]
    pub fn is_still(&self) -> bool {
        self.len == N && self.deltas.iter().all(|d| *d == 0)
    }

    /// Forget the window.
    pub fn reset(&mut self) {
        *self = Self::new(self.m_per_count, self.tick_s);
    }
}
