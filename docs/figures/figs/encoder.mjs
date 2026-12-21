// Fig 2: the quadrature encoder of one drive unit, turned by hand on the bench. Two Hall channels a
// quarter of a cycle apart light two LEDs on the carrier board; the ESP32 counts every edge of both,
// and the count is distance: 2059.2 counts per wheel turn, 0.122 mm of tyre per count.
import { benchPlate } from "../kit/parts/bench.mjs";
import { esp32DevkitV1 } from "../kit/parts/esp32.mjs";
import { jga25 } from "../kit/parts/motors.mjs";
import { perfboard, r0603 } from "../kit/parts/smd.mjs";
import { terminal } from "../kit/parts/power.mjs";
import { led } from "../kit/parts/common.mjs";
import { builder } from "../kit/core/part.mjs";
import { clamp } from "../kit/core/time.mjs";
import { roverWheel, standBase, standSaddle } from "./rover-parts.mjs";

// The truth, from hardware/params.toml ([measure] there: seller table for the 46.8:1 motor).
const RATIO = 46.8;
const PPR = 11; // Hall pulses per motor turn, per channel
const COUNTS_PER_REV = 4 * PPR * RATIO; // every edge of A and B: 2059.2 per wheel turn
const WHEEL_D = 80; // mm, printed hub plus TPU tyre (the calibration replaces it)
const MM_PER_COUNT = (Math.PI * WHEEL_D) / COUNTS_PER_REV;

const MOTOR = [46, -6, 29.5]; // turned 180: shaft to +x (towards the viewer), axis at z = 42 as on the rover
const AXIS_Z = MOTOR[2] + 12.5;
const SHAFT_TIP = MOTOR[0] + 12.5; // the wheel's inner face is drawn at the shaft's tip
const NX = 22;
const NY = 25;
const PERF = [-62, 24, 1.6]; // the carrier, turned 180: hole (0, 0) is at its +x, +y corner
const PERF_W = (NX - 1) * 2.54 + 3.6;
const PERF_D = (NY - 1) * 2.54 + 3.6;
const lx = (i) => -PERF_W / 2 + 1.8 + i * 2.54;
const ly = (j) => -PERF_D / 2 + 1.8 + j * 2.54;
const on = (x, y) => [PERF[0] - x, PERF[1] - y]; // carrier-local to world
const hole = (i, j) => on(lx(i), ly(j));
const ESP = [...on(lx(6) + 11.43, ly(20) - 16.4), PERF[2] + 10.1]; // pins in the carrier's holes
const TERM = on(lx(2), ly(20));
const TRACES = [
  [[1, 1], [15, 1], [15, 6]], // VCC to 3V3 on the far row
  [[1, 7], [6, 7]], // GND to GND
  [[1, 14], [6, 14]], // B to D33
  [[1, 15], [6, 15]], // A to D32
];

/** Channel levels and the count for a wheel angle: A and B a quarter of a cycle apart. */
function channels(deg) {
  const motorTurns = (deg * RATIO) / 360;
  const a = Math.floor(motorTurns * PPR * 2);
  const b = Math.floor(motorTurns * PPR * 2 - 0.5);
  return { a: ((a % 2) + 2) % 2 === 0, b: ((b % 2) + 2) % 2 === 0, count: Math.floor(motorTurns * PPR * 4) };
}

/** The idle tour: a hand turns the wheel forward 12 degrees, then back 5. */
function tour(t) {
  if (t < 1) return 0;
  if (t < 6) return ((t - 1) / 5) * 12;
  if (t < 7) return 12;
  if (t < 9.5) return 12 - ((t - 7) / 2.5) * 5;
  return 7;
}

export default {
  id: "encoder",
  fig: "Fig 2",
  title: "Quadrature encoder into odometry",
  hint: "drag to turn the wheel",
  caption: "Turning the wheel by hand: the magnet disc behind the motor passes two Hall sensors a quarter of a cycle apart, so channels A and B (the two LEDs) change in turn. The ESP32 counts every edge of both, 44 per motor turn, 2059.2 per wheel turn through the 46.8:1 gearbox, and which one changes first gives the direction. One count is 0.122 mm of an 80 mm tyre. Ratio, pulses and wire colours are seller values [measure].",
  keys: [{ mark: "mid", label: "wheel: turned by hand" }, { mark: "lit", label: "LEDs: channel A (red) and B (green)" }],
  width: 920,
  height: 560,
  camera: { azimuth: 38, pad: 26 },
  model: {
    duration: 10,
    init: () => ({ deg: 0 }),
    input: (t) => ({ deg: tour(t) }),
    step: (s, u, dt) => ({ deg: s.deg + (clamp(u.deg, -30, 30) - s.deg) * Math.min(1, dt / 0.15) }),
    readout: (s) => {
      const { a, b, count } = channels(s.deg);
      return `A ${a ? 1 : 0}  B ${b ? 1 : 0} · ${count} counts · ${(count * MM_PER_COUNT).toFixed(1)} mm of tyre`;
    },
  },
  control: { key: "deg", min: -30, max: 30, step: 1, label: "wheel angle", initial: 0, describe: (v) => `wheel turned ${v} degrees` },
  scene(sc, s) {
    const ch = channels(s.deg);
    sc.add("bench", (P) => benchPlate(P, { w: 196, d: 96, at: [-6, 18, 0] }));
    sc.add("base", (P) => standBase(P, { at: [MOTOR[0], MOTOR[1], 0], rot: 180 }));
    sc.add("saddle-gear", (P) => standSaddle(P, { at: [MOTOR[0], MOTOR[1], 0], rot: 180, axis: AXIS_Z, r: 12.5, x0: 3, x1: 17 }));
    sc.add("saddle-can", (P) => standSaddle(P, { at: [MOTOR[0], MOTOR[1], 0], rot: 180, axis: AXIS_Z, r: 12, x0: 28, x1: 48 }));
    sc.add("motor", (P) => jga25(P, { at: MOTOR, rot: 180 }));
    sc.add("wheel", (P) => roverWheel(P, { at: [SHAFT_TIP, MOTOR[1], AXIS_Z], rot: 180, angle: s.deg }), { live: true });
    sc.add("perf", (P) => perfboard(P, { at: PERF, rot: 180, nx: NX, ny: NY, mask: "pcb-green", copper: "tin", traces: TRACES }));
    sc.add("esp32", (P) => esp32DevkitV1(P, { at: ESP, rot: 90 }));
    sc.add("terminal", (P) => {
      const b = builder(P, { at: [0, 0, PERF[2]] }, "terminal");
      terminal(b, TERM[0], TERM[1], 0, { n: 2, face: "+x" }).forEach((q, i) => b.anchor(`way:${i}`, q));
      return b.done();
    });
    for (const [name, j] of [["r-a", 15], ["r-b", 14]]) sc.add(name, (P) => r0603(P, { at: [...on(lx(4), ly(j) + 1.27), PERF[2]] }));
    sc.add("led-a", (P) => ledAt(P, on(lx(2) + 1.27, ly(15)), "red", ch.a), { live: true });
    sc.add("led-b", (P) => ledAt(P, on(lx(2) + 1.27, ly(14)), "green", ch.b), { live: true });
    // The encoder cable: four wires from the socket behind the motor onto the carrier's pads.
    const ends = [["vcc", "wire-blue", hole(1, 1)], ["gnd", "wire-black", hole(1, 7)], ["b", "wire-green", hole(1, 14)], ["a", "wire-yellow", hole(1, 15)]];
    ends.forEach(([name, material, [x, y]], i) => {
      sc.cable(`enc-${name}`, droop(sc.anchor("motor", `wire:${i}`), [x, y, PERF[2]]), 0.5, { material, fillet: 8 });
    });
    // The motor pair to a screw terminal: on the rover it goes to the BTS7960, here it is left open.
    const ways = [["m-", "wire-white", 4, 1], ["m+", "wire-red", 5, 0]];
    for (const [name, material, w, way] of ways) {
      const a = sc.anchor("motor", `wire:${w}`);
      const q = sc.anchor("terminal", `way:${way}`);
      sc.cable(`motor-${name}`, [a, [a[0] - 8, a[1], a[2]], [q[0] + 16, q[1], q[2] + 8], [q[0] + 8, q[1], q[2]], q], 0.55, { material, fillet: 8 });
    }
  },
  stills: [{ name: "fig-encoder", t: 4.2 }],
  still: 4.2,
  video: { from: 0, to: 10 },
  audit: { cover: ["led-a", "led-b"] }, // the glow is drawn light, not a solid; the chip and its pads are recorded
};

/** A wire from the motor's socket down onto a perfboard hole: out, down the slope, square into the hole. */
function droop(a, b) {
  return [a, [a[0] - 8, a[1], a[2]], [b[0] + 8, b[1] - 8, b[2] + 10], [b[0], b[1], b[2] + 10], b];
}

function ledAt(P, [x, y], color, on) {
  const b = builder(P, { at: [0, 0, PERF[2]] }, `led-${color}`);
  b.mat("tin", () => b.box({ x: x - 1.1, y: y - 0.6, w: 2.2, d: 1.2, r: 0.1 }, 0, 0.05, { tone: "lo", name: "pads" }, { steps: 1 }));
  led(b, x, y, 0.05, { color, on });
  return b.done();
}
