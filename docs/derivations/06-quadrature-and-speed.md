# 06. Quadrature counting and wheel speed

Code: `sim/src/rover_sim/quadrature.py`, `firmware/rover-encoder`, `firmware/rover-board/src/encoders.rs`.

## Four counts per pulse

Each encoder has two Hall sensors, A and B, a quarter of a period apart. The pair goes through four
states per pulse, and the order tells the direction. With the state written as the two bits AB,
forward is

$$00 \rightarrow 10 \rightarrow 11 \rightarrow 01 \rightarrow 00$$

Each step is one count up; the reverse order is one count down. A jump across two states (both bits
changed) means an edge was missed. The host-tested decoder is a table of 16 entries indexed by the
previous and current state, with the values $+1$, $-1$, $0$ and "illegal".

On the ESP32 the counting is done by the pulse-counter peripheral, one unit per wheel, both channels
of the unit configured so that every edge counts in the right direction. The table is the model the
hardware configuration is checked against, and it is what a software decoder would use on a chip
without the peripheral.

## Reading a counter that wraps

The hardware counter is 16 bits, signed, and returns to zero when it reaches a limit. The limit is
set to $\pm 16384$. The firmware never sees the absolute count, only the difference between two
reads, corrected for a wrap:

$$\Delta = c_\text{now} - c_\text{prev}, \qquad \Delta \leftarrow \Delta + 16384 \ \text{if} \ \Delta < -8192, \qquad \Delta \leftarrow \Delta - 16384 \ \text{if} \ \Delta > 8192$$

This is right while fewer than 8192 counts pass between two reads. At the motor's no-load speed a
wheel makes $128/60 \cdot 2059.2 = 4393$ counts per second, 88 per 20 ms read: a margin of 93 times.

Example: the counter read 16380, then 5. $\Delta = 5 - 16380 = -16375$, below $-8192$, so
$\Delta = 9$: four counts up to the limit, the reset, five more.

## Glitch filter

The pulse counter ignores pulses shorter than a programmable number of 80 MHz clock cycles. It is set
to the maximum, 1023 cycles, 12.8 microseconds. At full speed two edges are $1/4393 = 228$
microseconds apart, 18 times longer, so no real edge is lost and motor switching noise shorter than
12.8 microseconds is.

## Speed and its resolution

Speed is the count difference over the last $W = 4$ ticks (80 ms):

$$v = \frac{m \sum_{i=1}^{W} \Delta_i}{W\,T}$$

One count in the window is

$$\frac{1.22051 \times 10^{-4}}{0.08} = 1.526 \ \text{mm/s}$$

That is the resolution of the speed the PI loop sees. A window of one tick would give 6.1 mm/s
steps, 2 percent of a 300 mm/s target, and a noisy duty; four ticks cost 40 ms of delay, which page
04 accounts for with a slower closed loop.

"At rest" for page 02 means: all four wheels produced zero counts in every tick of the window.

## Worked numbers

- $N = 2059.2$ counts per wheel turn, $m = 1.22051 \times 10^{-4}$ m (page 01).
- Deltas $(0, 0, 0, 1)$ in the window: 1.526 mm/s.
- Counter 16380 then 5 with limit 16384: 9 counts.
- The state sequence $00, 10, 11, 01, 00$: four counts, no illegal step.

`test_06_quadrature_resolution` and `derivation_06_numbers` assert these.

## Not confirmed

Which wire of the motor's cable is A and which is B, and whether the outputs are push-pull or need a
pull-up, is not in any document found for this motor (`[measure]`). A swapped pair counts backwards.
`docs/04-encoder-and-motor-bring-up.md` finds out with the wheels off the ground, and
`ENCODER_SIGN` in `firmware/rover-fw/src/config.rs` records it. Until then the firmware's fault
monitor releases the motors if a wheel turns against its command (`docs/safety.md`).
