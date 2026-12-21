// Fig 1: the two power rails. The motor pack feeds the BTS7960 through a 10 A fuse and its own
// switch; the compute pack feeds the 5 V converter for the Jetson through a 5 A fuse and the other
// switch; the two negatives meet at one lever connector. One motor of four is drawn.
import { benchPlate } from "../kit/parts/bench.mjs";
import { lipo } from "../kit/parts/power.mjs";
import { jga25 } from "../kit/parts/motors.mjs";
import { clamp } from "../kit/core/time.mjs";
import { standBase, standSaddle } from "./rover-parts.mjs";
import { barrelPlug, bts7960, d24v90f5, fuseHolder, leverBlock, switchBox } from "./power-parts.mjs";

const YM = -57.5; // the motor rail's line: pack lead+, fuse, switch, B+
const YC = 47.54; // the compute rail's line: pack lead+, fuse, switch, VIN
const PACK_X = -120;
const MOTOR = [160, 8, 29.5]; // turned 180: shaft toward +x, socket toward the driver

/** The idle tour: the motor command rises to 80 %, holds, reverses to -50 %, and stops. */
function tour(t) {
  if (t < 1) return 0;
  if (t < 3) return ((t - 1) / 2) * 0.8;
  if (t < 6) return 0.8;
  if (t < 8) return 0.8 - ((t - 6) / 2) * 1.3;
  if (t < 10) return -0.5;
  return -0.5 + Math.min(1, (t - 10) / 1.5) * 0.5;
}

export default {
  id: "power",
  fig: "Fig 1",
  title: "Two packs, two rails, one ground",
  hint: "drag to drive the motor",
  caption: "The motor pack feeds the BTS7960 drivers through a 10 A fuse and its own switch; the compute pack feeds the 5 V 9 A converter for the Jetson through a 5 A fuse and the other switch. The two negatives meet at one lever connector, the star ground, so the ESP32 can measure both packs. A motor that stalls pulls down the motor pack, never the Jetson's supply. One motor of four is drawn, the Jetson (still to buy) plugs into the barrel plug, and the switches sit in printed bench boxes where the robot has its chassis tabs.",
  keys: [{ mark: "lit", label: "motor: the command drives it" }, { mark: "mid", label: "rails: fixed wiring" }],
  width: 920,
  height: 560,
  camera: { azimuth: 38, pad: 22 },
  model: {
    duration: 12,
    init: () => ({ duty: 0, deg: 0 }),
    input: (t) => ({ duty: tour(t) }),
    step: (s, u, dt) => {
      const duty = s.duty + (clamp(u.duty, -1, 1) - s.duty) * Math.min(1, dt / 0.2);
      return { duty, deg: (s.deg + duty * 780 * dt) % 360 }; // 130 rpm at full command, no load
    },
    readout: (s) => `motor rail: driver at ${Math.round(s.duty * 100)} % · compute rail: 5 V, untouched`,
  },
  control: { key: "duty", min: -1, max: 1, step: 0.05, label: "motor command", initial: 0, describe: (v) => `motor command ${Math.round(v * 100)} percent` },
  scene(sc, s) {
    sc.add("bench", (P) => benchPlate(P, { w: 375, d: 155, at: [8, -7, 0] }));
    sc.add("pack-motor", (P) => lipo(P, { cells: 3, at: [PACK_X, YM - 4, 0], rot: 180 }));
    sc.add("pack-compute", (P) => lipo(P, { cells: 3, at: [PACK_X, YC - 4, 0], rot: 180 }));
    sc.add("fuse-motor", (P) => fuseHolder(P, { at: [-35, YM, 0], fuse: "wire-red" }));
    sc.add("fuse-compute", (P) => fuseHolder(P, { at: [-35, YC, 0], fuse: "ceramic" }));
    sc.add("switch-motor", (P) => switchBox(P, { at: [0, YM, 0] }));
    sc.add("switch-compute", (P) => switchBox(P, { at: [0, YC, 0] }));
    sc.add("star", (P) => leverBlock(P, { at: [-45, -4, 0] }));
    sc.add("driver", (P) => bts7960(P, { at: [100, -45, 0], rot: 180 }));
    sc.add("converter", (P) => d24v90f5(P, { at: [100, YC - 2.54, 0] }));
    sc.add("plug", (P) => barrelPlug(P, { at: [175, 34.27, 0] }));
    sc.add("base", (P) => standBase(P, { at: [MOTOR[0], MOTOR[1], 0], rot: 180 }));
    sc.add("saddle-gear", (P) => standSaddle(P, { at: [MOTOR[0], MOTOR[1], 0], rot: 180, axis: MOTOR[2] + 12.5, r: 12.5, x0: 3, x1: 17 }));
    sc.add("saddle-can", (P) => standSaddle(P, { at: [MOTOR[0], MOTOR[1], 0], rot: 180, axis: MOTOR[2] + 12.5, r: 12, x0: 28, x1: 48 }));
    sc.add("motor", (P) => jga25(P, { at: MOTOR, rot: 180, angle: s.deg, lit: true }), { live: true });

    const A = (item, key) => sc.anchor(item, key);
    const wire = (name, pts, material, r = 0.7, fillet = 12) => sc.cable(name, pts, r, { material, fillet });
    // Every lead leaves its pad, cup or mouth square to it (`out` mm along the face's normal); short
    // leads then run straight, long ones bend few times on long legs, so no bend folds on screen.
    const X = [1, 0, 0];
    const NX = [-1, 0, 0];
    const UP = [0, 0, 1];
    const off = (p, n, s) => [p[0] + n[0] * s, p[1] + n[1] * s, p[2] + n[2] * s];
    const lead = (a, na, b, nb, mids = [], out = [6, 6]) => [a, off(a, na, out[0]), ...mids, off(b, nb, out[1]), b];
    const run = (name, [ia, ka, na], [ib, kb, nb], material, mids, out) => wire(name, lead(A(ia, ka), na, A(ib, kb), nb, mids, out), material);
    run("m-pack-fuse", ["pack-motor", "lead+", X], ["fuse-motor", "in", NX], "wire-red");
    run("m-fuse-switch", ["fuse-motor", "out", X], ["switch-motor", "in", NX], "wire-red");
    run("m-switch-driver", ["switch-motor", "out", X], ["driver", "B+", NX], "wire-red", [], [8, 8]);
    run("c-pack-fuse", ["pack-compute", "lead+", X], ["fuse-compute", "in", NX], "wire-red");
    run("c-fuse-switch", ["fuse-compute", "out", X], ["switch-compute", "in", NX], "wire-red");
    run("c-switch-converter", ["switch-compute", "out", X], ["converter", "VIN", UP], "wire-red", [], [8, 10]);
    // The curved leads: cubic curves whose ends run square out of the mount (smooth, no fillet).
    const bez = (p0, c1, c2, p3, n = 24) => Array.from({ length: n + 1 }, (_, i) => {
      const t = i / n;
      const u = 1 - t;
      return [0, 1, 2].map((j) => u * u * u * p0[j] + 3 * u * u * t * c1[j] + 3 * u * t * t * c2[j] + t * t * t * p3[j]);
    });
    const curve = (name, a, na, b, nb, [la, lb], material, r = 0.7, mids = null) => {
      const q0 = off(a, na, 6);
      const q3 = off(b, nb, 6);
      const body = mids ? mids(q0, q3) : bez(q0, off(q0, na, la), off(q3, nb, lb), q3);
      sc.cable(name, [a, ...body, b], r, { material, fillet: 0 });
    };
    // the two negatives into the star: along the pack's end, past the fuse, round into the mouth
    curve("m-pack-star", A("pack-motor", "lead-"), X, A("star", "way:0"), NX, [40, 30], "wire-black");
    curve("c-pack-star", A("pack-compute", "lead-"), X, A("star", "way:3"), NX, [40, 30], "wire-black");
    // out of the star, up and back over it, and on to the driver's B- and the converter's GND
    const uturn = (q0, H, q3, nb, lb) => [...bez(q0, off(q0, NX, 14), off(H, NX, 16), H), ...bez(H, off(H, X, 45), off(q3, nb, lb), q3).slice(1)];
    curve("m-star-driver", A("star", "way:1"), NX, A("driver", "B-"), NX, [0, 0], "wire-black", 0.7, (q0, q3) => uturn(q0, [-46, q0[1], 40], q3, NX, 34));
    curve("c-star-converter", A("star", "way:2"), NX, A("converter", "GIN"), UP, [0, 0], "wire-black", 0.7, (q0, q3) => uturn(q0, [-46, q0[1], 44], q3, UP, 30));
    // the converter's 5 V out to the barrel plug's lead
    curve("c-out+", A("converter", "VOUT"), UP, A("plug", "wire+"), NX, [16, 18], "wire-red", 0.6);
    curve("c-out-", A("converter", "GOUT"), UP, A("plug", "wire-"), NX, [16, 18], "wire-black", 0.6);
    // the motor's two power wires (M1 and M2 of its six-way cable) over to the driver's M ways
    curve("motor-a", A("motor", "wire:0"), NX, A("driver", "M+"), NX, [14, 22], "wire-red", 0.5);
    curve("motor-b", A("motor", "wire:5"), NX, A("driver", "M-"), NX, [30, 22], "wire-white", 0.5);
  },
  stills: [{ name: "fig-power", t: 4.5 }],
  still: 4.5,
  video: { from: 0, to: 12 },
  // The GND lead drops onto its pad beside the converter's cap: in front of the board, behind nothing.
  audit: { allow: [["c-star-converter*", "converter"]] },
};
