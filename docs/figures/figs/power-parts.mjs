// The power parts of this rover for its figures: the BTS7960 driver, the Pololu D24V90F5 converter,
// an inline blade-fuse holder, the printed box holding a round rocker switch, a 4-way lever
// connector for the star ground and the 5.5 x 2.1 mm barrel plug. Local frame in mm, z up, placed
// by `at` and `rot`. Sizes from hardware/cad/olivaw_parts/boards_power.py; the rest [measure].
import * as G from "../kit/vendor/anatomy/kit/lathe.mjs";
import { builder } from "../kit/core/part.mjs";
import * as g from "../kit/core/geo.mjs";
import { hole, ic } from "../kit/parts/common.mjs";
import { terminal } from "../kit/parts/power.mjs";
import { electrolytic } from "../kit/parts/smd.mjs";

const dark = (b, d) => b.raw(`<path class="iso-fill" style="fill:var(--anatomy-shade-0)" d="${d}"/>`);

/** A round opening on a face whose outward normal is `n`, centred at local q. */
function mouth(b, q, n, r) {
  const A = G.frameAlong(b.F.p(q), b.F.v(n));
  const d = G.circleOf(A, 0.02, r, b.P, 20);
  dark(b, d);
  b.line(d, { tone: "hi" });
}

/**
 * BTS7960 43 A module (IBT-2): finned heat sink under a red board, the two half bridges, the
 * 74HC244, a 1000 uF cap, the 8-pin header at -x and two screw terminals at +x (B+ B- at +y,
 * M+ M- at -y). Anchors `B-`, `B+`, `M+`, `M-` at the terminal mouths. Pin order [measure].
 */
export function bts7960(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "bts7960");
  const z0 = 28.4;
  const top = z0 + 1.6;
  b.mat("steel", () => {
    const fins = Array.from({ length: 9 }, (_, i) => -19 + i * 4.75);
    b.sorted(fins.map((y) => [[0, y, 2], () => b.box({ x: -20, y: y - 1, w: 40, d: 2, r: 0.2 }, 0, 4, { tone: "mid", name: "fin" }, { steps: 1 })]));
    b.box({ x: -20, y: -21, w: 40, d: 42, r: 0.6 }, 4, z0 - 4, { tone: "mid", name: "sink" }, { steps: 2, bevel: 0.4 });
  });
  b.mat("print-red", () => {
    b.box({ x: -25, y: -25, w: 50, d: 50, r: 0.8 }, z0, 1.6, { tone: "mid", name: "board" }, { steps: 2, bevel: 0.2 });
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) hole(b, sx * 20, sy * 20, top, 1.5);
  });
  b.mat("black", () => {
    for (const sy of [-1, 1]) b.box({ x: -3.1, y: sy * 9 - 4.5, w: 10.2, d: 9, r: 0.3 }, top, 4.4, { tone: "mid", name: "half-bridge" }, { steps: 1, bevel: 0.2 });
    b.box({ x: -23.3, y: -10.2, w: 2.6, d: 20.4, r: 0.2 }, top, 2.5, { tone: "mid", name: "header" }, { steps: 1 });
  });
  b.mat("gold", () => b.dotsAt(Array.from({ length: 8 }, (_, i) => [-22, -8.89 + i * 2.54, top + 6]), { size: 0.35, tone: "hi" }));
  b.mat("gold", () => b.sorted(Array.from({ length: 8 }, (_, i) => [[-22, -8.89 + i * 2.54, top + 4], () => b.box({ x: -22.3, y: -9.19 + i * 2.54, w: 0.6, d: 0.6, r: 0 }, top + 2.5, 3.5, { tone: "mid", name: "pin" }, { steps: 1 })])));
  ic(b, -11, 0, top, { w: 7.5, d: 12.8, h: 2.3, n: 10, pitch: 1.27, lead: 0.8, sides: 2 });
  electrolytic(b, 9, 0, top, { d: 8, h: 11 });
  const pwr = terminal(b, 20.5, 10, top, { n: 2, pitch: 5.08, face: "+x", mat: "pcb-green" });
  const mot = terminal(b, 20.5, -10, top, { n: 2, pitch: 5.08, face: "+x", mat: "pcb-green" });
  b.anchor("B-", pwr[0]).anchor("B+", pwr[1]).anchor("M+", mot[0]).anchor("M-", mot[1]);
  return b.done();
}

/**
 * Pololu D24V90F5 (5 V, 9 A), 40.6 x 20.3 mm, lying on the bench: two inductors, two caps, the
 * controller, and two rows of three holes at each end. Anchors `VIN`, `GIN` (-x end), `VOUT`,
 * `GOUT` (+x end) on the pads' tops. Which hole is which [measure] against Pololu's drawing.
 */
export function d24v90f5(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "d24v90f5");
  const L = 40.6;
  const W = 20.3;
  const T = 1.57;
  b.mat("pcb-green", () => {
    b.box({ x: -L / 2, y: -W / 2, w: L, d: W, r: 0.3 }, 0, T, { tone: "mid", name: "board" }, { steps: 2, bevel: 0.2 });
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) hole(b, sx * (L / 2 - 2.5), sy * (W / 2 - 2.5), T, 1.09);
    for (const sx of [-1, 1]) for (const dx of [0, 2.54]) for (const y of [-2.54, 0, 2.54]) hole(b, sx * (L / 2 - 2.5 - dx), y, T, 0.51, { ring: 0.45 });
  });
  b.mat("black", () => b.sorted([-8.5, 9].map((x) => [[x, 2.5, 3], () => b.box({ x: x - 3.65, y: -1.15, w: 7.3, d: 7.3, r: 0.6 }, T, 4, { tone: "mid", name: "inductor" }, { steps: 2, bevel: 0.3 })])));
  for (const x of [-15.5, 2]) {
    b.mat("black", () => b.box({ x: x - 3.3, y: -8.8, w: 6.6, d: 6.6, r: 0.4 }, T, 0.6, { tone: "mid", name: "cap-base" }, { steps: 1 }));
    b.mat("tin", () => b.cyl(x, -5.5, 3.15, T + 0.6, 5.5, { tone: "mid", name: "cap" }, { steps: 28, bevel: 0.3 }));
  }
  const px = L / 2 - 2.5;
  b.anchor("VIN", [-px, 2.54, T]).anchor("GIN", [-px, 0, T]).anchor("VOUT", [px, 2.54, T]).anchor("GOUT", [px, 0, T]);
  return b.done();
}

/** An inline blade-fuse holder lying along x: the black body, the fuse's handle on top in its colour. */
export function fuseHolder(P, opts = {}) {
  const { fuse = "wire-red" } = opts;
  const b = builder(P, opts, opts.name ?? "fuse");
  b.mat("black", () => b.box({ x: -14, y: -5.5, w: 28, d: 11, r: 2 }, 0, 9, { tone: "mid", name: "holder" }, { steps: 4, bevel: 0.6 }));
  b.mat(fuse, () => b.box({ x: -9.5, y: -2.6, w: 19, d: 5.2, r: 0.6 }, 9, 3.5, { tone: "mid", name: "blade" }, { steps: 2, bevel: 0.3 }));
  b.anchor("in", [-14, 0, 4.5]).anchor("out", [14, 0, 4.5]);
  return b.done();
}

/**
 * A printed box carrying one round rocker switch on top (20 mm hole, as in the chassis tabs), the
 * leads entering through the -x face and leaving through the +x face. `on` lights the rocker's lamp.
 */
export function switchBox(P, opts = {}) {
  const { on = true, w = 40, d = 28, h = 30 } = opts;
  const b = builder(P, opts, opts.name ?? "switch");
  b.mat("print-white", () => {
    b.box({ x: 0, y: -d / 2, w, d, r: 2 }, 0, h, { tone: "mid", name: "box" }, { steps: 4, bevel: 0.8 });
    mouth(b, [w + 0.02, 0, h / 2], [1, 0, 0], 2.4);
  });
  b.mat("black", () => {
    b.cyl(w / 2, 0, 12.5, h, 1.8, { tone: "mid", name: "bezel" }, { steps: 40, bevel: 0.4 });
    b.box({ x: w / 2 - 7.5, y: -5, w: 15, d: 10, r: 1 }, h + 1.8, 2.4, { tone: "hi", name: "rocker" }, { steps: 3, bevel: 0.4 });
    b.line(g.onTop(b.F, P, [[w / 2, -5], [w / 2, 5]], h + 4.2), { tone: "lo" });
  });
  b.mat(on ? "led-red" : "black", () => b.dotsAt([[w / 2 + 4, 0, h + 4.2]], { size: 1.1, tone: "hi" }));
  b.anchor("in", [0, 0, h / 2]).anchor("out", [w, 0, h / 2]);
  return b.done();
}

/** A 4-way lever connector (Wago 221-414 class): grey body, orange levers, mouths on the -x face. */
export function leverBlock(P, opts = {}) {
  const { ways = 4, pitch = 5.5 } = opts;
  const b = builder(P, opts, opts.name ?? "lever");
  const ys = Array.from({ length: ways }, (_, i) => -((ways - 1) * pitch) / 2 + i * pitch);
  const half = (ways * pitch) / 2;
  b.mat("tin", () => b.box({ x: -9, y: -half, w: 18, d: 2 * half, r: 1 }, 0, 8.5, { tone: "mid", name: "body" }, { steps: 3, bevel: 0.5 }));
  b.mat("wire-orange", () => b.sorted(ys.map((y) => [[-3, y, 9.5], () => b.box({ x: -8, y: y - 2.2, w: 11, d: 4.4, r: 0.6 }, 8.5, 2, { tone: "mid", name: "lever" }, { steps: 2, bevel: 0.3 })])));
  ys.forEach((y, i) => b.anchor(`way:${i}`, [-9, y, 4]));
  return b.done();
}

/** A 5.5 x 2.1 mm barrel plug lying on the bench, tip toward +x; its lead enters the back at -x. */
export function barrelPlug(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "plug");
  const z = 5;
  b.mat("black", () => b.turned([-26, 0, z], [1, 0, 0], [[0, 3.6, 1], [6, 4.2, 1], [8, 5, 1], [26, 5, 1]], { tone: "mid", name: "overmould" }));
  b.mat("steel", () => b.turned([0, 0, z], [1, 0, 0], [[0, 2.75], [9.5, 2.75, 1], [10, 2.4, 1]], { tone: "hi", name: "sleeve" }));
  b.anchor("wire+", [-26, 1.27, z]).anchor("wire-", [-26, -1.27, z]);
  return b.done();
}

