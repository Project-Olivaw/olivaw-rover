// Parts of this rover for its figures, built like the kit's parts (kit/core/part.mjs): local frame in
// mm, z up, placed by `at` and `rot`. Sizes come from hardware/params.toml and the CAD (hardware/cad).
import * as k from "../kit/vendor/anatomy/kit/iso-kit.mjs";
import * as G from "../kit/vendor/anatomy/kit/lathe.mjs";
import { builder } from "../kit/core/part.mjs";
import { ic, led, microUsb } from "../kit/parts/common.mjs";
import { jstHeader } from "../kit/parts/connectors.mjs";
import * as g from "../kit/core/geo.mjs";

const halo = (b, plan) => b.raw(`<path class="iso-halo" d="${k.extrude(g.ringIn(b.F, plan, 6), b.F.at[2], 0.01, b.P).fill}"/>`);
const dark = (b, d) => b.raw(`<path class="iso-fill" style="fill:var(--anatomy-shade-0)" d="${d}"/>`);

/**
 * A printed bench stand for one drive unit (black PETG): a base plate and two saddles, one under the
 * gearbox and one under the can, so the gearbox face and the shaft are free for the wheel. The motor's
 * gearbox face is at local x = 0 and its can runs along +x. Each piece is its own item.
 */
export function standBase(P, opts = {}) {
  const { material = "print-black" } = opts;
  const b = builder(P, opts, opts.name ?? "base");
  const base = { x: -5, y: -20, w: 64, d: 40, r: 2.5 };
  halo(b, base);
  b.mat(material, () => {
    b.box(base, 0, 4, { tone: "mid", name: "base" }, { steps: 6, bevel: 0.6 });
    b.line(g.planLine(b.F, P, k.insetPlan(base, 3), 4, 6), { tone: "faint" });
    b.dotsAt([[55, -16, 4], [55, 16, 4], [8, -16, 4], [8, 16, 4]], { size: 0.6 });
  });
  return b.done();
}

/** One saddle of the stand, from local x0 to x1, its top touching a round body of radius `r`. */
export function standSaddle(P, opts = {}) {
  const { axis = 42, material = "print-black", r = 12, x0 = 26, x1 = 46, w = 16 } = opts;
  const b = builder(P, opts, opts.name ?? "saddle");
  const top = axis - r;
  b.mat(material, () => {
    b.box({ x: x0, y: -w / 2, w: x1 - x0, d: w, r: 1.5 }, 4, top - 4, { tone: "mid", name: "saddle" }, { steps: 3, bevel: 0.4 });
    b.line(g.planLine(b.F, P, { x: x0 + 2, y: -w / 2 + 2, w: x1 - x0 - 4, d: w - 4, r: 1 }, top, 3), { tone: "faint" });
  });
  return b.done();
}

/**
 * The rover's wheel on its axle: PLA+ orange hub with two lips and six lightening holes, a TPU tyre
 * between the lips. Axis along local -x from the inner face at `at`; 80 mm over the tyre, 28 wide.
 * `angle` turns the face (degrees); the hole pattern and the clamp screw show the turn.
 */
export function roverWheel(P, opts = {}) {
  const { angle = 0, lit = false, r = 40, rim = 36.5, width = 28 } = opts;
  const b = builder(P, opts, opts.name ?? "wheel");
  const a = [-1, 0, 0];
  const turn = (deg) => (deg * Math.PI) / 180;
  b.mat("print-orange", () => b.turned([0, 0, 0], a, [[0, rim], [1.5, rim]], { tone: "mid", name: "lip" }));
  b.mat("rubber", () => b.turned([-1.5, 0, 0], a, [[0, r - 1, 1], [0.8, r, 1], [width - 3.8, r, 1], [width - 3, r - 1, 1]], { tone: "mid", name: "tyre" }, {
    inner: (A) => k.lineSvg([width * 0.33, width * 0.66].map((s) => G.arcOf(A, s - 1.5, r, P)).join(""), { tone: "faint" }),
  }));
  b.mat("print-orange", () => drawFace(b, P, a, { angle, lit, rim, width, turn }));
  b.anchor("axle", [0, 0, 0]);
  return b.done();
}

function drawFace(b, P, a, { angle, lit, rim, width, turn }) {
  const face = b.turned([-(width - 1.5), 0, 0], a, [[0, rim], [1.5, rim]], { tone: "hi", lit, name: "face" });
  const F2 = { ...face, o: G.pointOf(face, 1.5, 0, 0) };
  const holes = Array.from({ length: 6 }, (_, i) => G.circleOf({ ...F2, o: G.pointOf(F2, 0, 20, turn(angle + 30 + i * 60)) }, 0.02, 6, P, 32)).join("");
  b.mat("black", () => dark(b, holes)); // through the hub: the dark inside of the tyre
  b.line(holes, { tone: "mid" });
  const hub = G.circleOf(F2, 0.02, 9, P, 40);
  b.line(hub + G.circleOf(F2, 0.02, rim - 3, P, 72), { tone: "lo" });
  const bore = G.circleOf(F2, 0.02, 2.1, P, 20);
  b.mat("black", () => dark(b, bore));
  b.line(bore, { tone: "mid" });
  const screw = G.pointOf(F2, 0.02, 15, turn(angle));
  b.dots([k.iso(screw, P)], { size: (1.2 * k.cameraOf(P).k).toFixed(2), tone: "hi" });
}

/**
 * Slamtec RPLIDAR C1 (hardware/cad/olivaw_parts/vision.py): a 55.6 mm square base, the turning head
 * above it with the window band round the laser plane at z = 29.8, local x the 0 degree direction.
 * `angle` turns the mark on the head (clockwise from above, as the C1 counts); `beam` is a world
 * point the laser line runs to from the window.
 */
export const C1 = { base: 55.6, baseH: 23.1, total: 41.3, laser: 29.8, dome: 26 };

export function lidarC1(P, opts = {}) {
  const { angle = 0, beam = null } = opts;
  const b = builder(P, opts, opts.name ?? "lidar");
  const h = C1.base / 2;
  const a = (-angle * Math.PI) / 180;
  // the cable socket on the back face (-x), drawn first: from the front the base hides it
  b.mat("ivory", () => b.box({ x: -h - 1.2, y: -5, w: 1.6, d: 10, r: 0.2 }, 3.5, 5, { tone: "mid", name: "socket" }, { steps: 1 }));
  b.mat("black", () => {
    b.box({ x: -h, y: -h, w: C1.base, d: C1.base, r: 6 }, 0, C1.baseH - 1, { tone: "mid", name: "base" }, { steps: 6, bevel: 0.5 });
    b.line(g.seam(b.F, P, { x: -h, y: -h, w: C1.base, d: C1.base, r: 6 }, 8), { tone: "faint" });
  });
  b.mat("black-alu", () => b.box({ x: -h + 0.6, y: -h + 0.6, w: C1.base - 1.2, d: C1.base - 1.2, r: 5.4 }, C1.baseH - 1, 1, { tone: "mid", name: "trim" }, { steps: 6 }));
  b.mat("black", () => b.turned([0, 0, C1.baseH], [0, 0, 1], [[0, C1.dome], [C1.total - C1.baseH - 3, C1.dome, 1], [C1.total - C1.baseH, C1.dome - 3, 1]], {
    tone: "mid", name: "head",
  }, { inner: (A) => k.lineSvg([C1.laser - 3.2, C1.laser + 3.2].map((z) => G.arcOf(A, z - C1.baseH, C1.dome, P)).join(""), { tone: "lo" }) }));
  // the mark that shows the head turning
  b.mat("tin", () => b.dotsAt([[18 * Math.cos(a), 18 * Math.sin(a), C1.total]], { size: 1.4, tone: "hi" }));
  if (beam) {
    const from = [C1.dome * Math.cos(a), C1.dome * Math.sin(a), C1.laser];
    b.mat("led-red", () => b.line(k.pathOf([g.at(b.F, P, from), k.iso(beam, P)]), { tone: "mid", width: 0.7 }));
  }
  for (let i = 0; i < 4; i++) b.anchor(`wire:${i}`, [-h - 1.2, -3 + i * 2, 6]);
  b.anchor("centre", [0, 0, C1.laser]);
  return b.done();
}

/**
 * The USB adapter board that comes with the C1 (a USB to serial bridge): board, bridge chip, power
 * LED, micro-USB at local +x, the 4-way PH header for the C1 cable at local -x (anchors
 * `header.pin:<i>`). Sizes [measure].
 */
export function c1Adapter(P, opts = {}) {
  const b = builder(P, opts, opts.name ?? "adapter");
  const plan = { x: -16, y: -11, w: 32, d: 22, r: 1.2 };
  b.mat("pcb-black", () => {
    b.box(plan, 0, 1.6, { tone: "mid", name: "board" }, { steps: 3, bevel: 0.2 });
    b.line(g.circleTop(b.F, P, -13, 8, 1.2, 1.6, 16) + g.circleTop(b.F, P, -13, -8, 1.2, 1.6, 16), { tone: "lo" });
  });
  ic(b, 0, 0, 1.6, { w: 5, d: 5, h: 0.9, n: 7, pitch: 0.5, lead: 0.3, sides: 4 });
  microUsb(b, 15.4, 0, 1.6);
  led(b, 4, 7, 1.6, { color: "green", on: true });
  b.add(jstHeader(P, { at: b.F.p([-11, 0, 1.6]), rot: b.F.rot - 90, pins: 4, name: "header" })); // anchors header.pin:<i>
  return b.done();
}
