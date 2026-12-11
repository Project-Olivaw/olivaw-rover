//! Four quadrature encoders on four units of the ESP32 pulse counter (PCNT).
//!
//! Each unit decodes both edges of both channels in hardware (four counts per encoder cycle), so
//! no interrupt runs per edge. A counter resets to zero when it reaches plus or minus
//! [`COUNTER_LIMIT`](crate::pins::COUNTER_LIMIT); `rover_encoder::counter_delta` undoes that from
//! two consecutive reads, so the control tick only ever reads four registers.

use esp_hal::gpio::{Input, InputConfig, InputPin, Pull};
use esp_hal::pcnt::Pcnt;
use esp_hal::pcnt::channel::{CtrlMode, EdgeMode};
use esp_hal::pcnt::unit::Unit;
use esp_hal::peripherals::{GPIO4, GPIO5, GPIO13, GPIO14, GPIO15, GPIO26, GPIO32, GPIO33, PCNT};

use crate::board::BoardError;
use crate::pins::{COUNTER_FILTER_CYCLES, COUNTER_LIMIT};

/// The eight encoder inputs: channel A and B of each wheel.
pub struct EncoderPins {
    /// Front left A, B.
    pub fl: (GPIO32<'static>, GPIO33<'static>),
    /// Rear left A, B.
    pub rl: (GPIO26<'static>, GPIO13<'static>),
    /// Front right A, B.
    pub fr: (GPIO14<'static>, GPIO4<'static>),
    /// Rear right A, B.
    pub rr: (GPIO5<'static>, GPIO15<'static>),
}

/// The four running counters.
pub struct Encoders {
    pcnt: Pcnt<'static>,
    // The pin drivers must live as long as the counters: dropping one releases its pin.
    _pins: [Input<'static>; 8],
}

fn quadrature<const N: usize>(
    unit: &Unit<'static, N>,
    a: impl InputPin + 'static,
    b: impl InputPin + 'static,
) -> Result<[Input<'static>; 2], BoardError> {
    unit.set_low_limit(Some(-COUNTER_LIMIT))
        .map_err(|_| BoardError::Encoder)?;
    unit.set_high_limit(Some(COUNTER_LIMIT))
        .map_err(|_| BoardError::Encoder)?;
    unit.set_filter(Some(COUNTER_FILTER_CYCLES))
        .map_err(|_| BoardError::Encoder)?;
    unit.clear();
    // The Hall boards have their own pull-ups; the internal ones keep an unplugged input quiet.
    let config = InputConfig::default().with_pull(Pull::Up);
    let (a, b) = (Input::new(a, config), Input::new(b, config));
    let (sig_a, sig_b) = (a.peripheral_input(), b.peripheral_input());
    // A leading B counts up: the same convention as `rover_encoder::step`.
    unit.channel0.set_ctrl_signal(sig_b.clone());
    unit.channel0.set_edge_signal(sig_a.clone());
    unit.channel0.set_ctrl_mode(CtrlMode::Keep, CtrlMode::Reverse);
    unit.channel0
        .set_input_mode(EdgeMode::Decrement, EdgeMode::Increment);
    unit.channel1.set_ctrl_signal(sig_a);
    unit.channel1.set_edge_signal(sig_b);
    unit.channel1.set_ctrl_mode(CtrlMode::Reverse, CtrlMode::Keep);
    unit.channel1
        .set_input_mode(EdgeMode::Decrement, EdgeMode::Increment);
    unit.resume();
    Ok([a, b])
}

impl Encoders {
    /// Configure units 0 to 3 as quadrature decoders and start them.
    ///
    /// # Errors
    ///
    /// [`BoardError::Encoder`] if a limit or the filter is rejected.
    pub fn new(pcnt: PCNT<'static>, pins: EncoderPins) -> Result<Self, BoardError> {
        let pcnt = Pcnt::new(pcnt);
        let [a0, b0] = quadrature(&pcnt.unit0, pins.fl.0, pins.fl.1)?;
        let [a1, b1] = quadrature(&pcnt.unit1, pins.rl.0, pins.rl.1)?;
        let [a2, b2] = quadrature(&pcnt.unit2, pins.fr.0, pins.fr.1)?;
        let [a3, b3] = quadrature(&pcnt.unit3, pins.rr.0, pins.rr.1)?;
        Ok(Self {
            pcnt,
            _pins: [a0, b0, a1, b1, a2, b2, a3, b3],
        })
    }

    /// The four counters as they are now: front left, rear left, front right, rear right.
    #[must_use]
    pub fn read(&self) -> [i16; 4] {
        [
            self.pcnt.unit0.value(),
            self.pcnt.unit1.value(),
            self.pcnt.unit2.value(),
            self.pcnt.unit3.value(),
        ]
    }
}
