"""Quadrature decoding and wheel speed, mirrored by firmware/rover-encoder (docs/derivations/06)."""
from __future__ import annotations

import itertools

# state = (A << 1) | B. Forward (A leads B): 00 -> 10 -> 11 -> 01 -> 00.
# index = (previous << 2) | current. 2 marks an illegal jump (both channels changed at once).
TABLE = (0, -1, 1, 2, 1, 0, 2, -1, -1, 2, 0, 1, 2, 1, -1, 0)


def step(prev: int, curr: int) -> int:
    """+1, -1, 0 (no change) or 2 (illegal: a missed edge)."""
    return TABLE[((prev & 3) << 2) | (curr & 3)]


def decode(states: list[int]) -> tuple[int, int]:
    """Counts and illegal transitions over a sequence of 2-bit states."""
    count = errors = 0
    for a, b in itertools.pairwise(states):
        s = step(a, b)
        if s == 2:
            errors += 1
        else:
            count += s
    return count, errors


def counter_delta(prev: int, curr: int, limit: int) -> int:
    """Counts between two reads of a hardware counter that resets to zero when it reaches +limit or
    -limit (the ESP32 pulse counter). Valid while fewer than limit / 2 counts pass between reads."""
    d = curr - prev
    if d < -(limit // 2):
        d += limit
    elif d > limit // 2:
        d -= limit
    return d


class WheelSpeed:
    """Speed as the count difference over the last `window` ticks."""

    def __init__(self, window: int, m_per_count: float, tick_s: float):
        self.window, self.m_per_count, self.tick_s = window, m_per_count, tick_s
        self.deltas: list[int] = []

    def push(self, delta_counts: int) -> float:
        self.deltas.append(delta_counts)
        if len(self.deltas) > self.window:
            self.deltas.pop(0)
        return sum(self.deltas) * self.m_per_count / (len(self.deltas) * self.tick_s)
