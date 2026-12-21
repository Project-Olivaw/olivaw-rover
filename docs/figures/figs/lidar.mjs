// Fig 3: the RPLIDAR C1 on the bench inside a room of printed blocks. The head turns, the laser
// finds the nearest surface in each direction, and every return lands on a 10 mm grid: the map.
import { benchPlate } from "../kit/parts/bench.mjs";
import { builder } from "../kit/core/part.mjs";

import * as g from "../kit/core/geo.mjs";
import { clamp } from "../kit/core/time.mjs";
import { C1, c1Adapter, lidarC1 } from "./rover-parts.mjs";
import { BLOCKS, CYLINDERS, scan } from "./lidar-room.mjs";

const STEP = 2; // degrees between drawn returns (the C1 takes about 500 a turn)
const MAP = { x: 170, y: 0, s: 0.42, cell: 10 }; // the map card: centre, scale, grid cell in mm of room

export default {
  id: "lidar",
  fig: "Fig 3",
  title: "Lidar scan into a map",
  hint: "drag to turn the head",
  caption: "The C1 head turns and measures the distance to the nearest surface in each direction, in its laser plane 29.8 mm above the base. Each return is a point in the room; on the card each point fills a 10 mm cell, and one turn of points is a map. Shown about 90 times slower than the real 10 turns a second, and with one point every 2 degrees where the C1 gives about 500 a turn.",
  keys: [{ mark: "lit", label: "laser and returns" }, { mark: "mid", label: "the map: one filled cell per return" }],
  width: 920,
  height: 560,
  camera: { azimuth: 38, pad: 22 },
  model: {
    duration: 12,
    init: () => ({ deg: 0 }),
    input: (t) => ({ deg: t < 0.5 ? 0 : t < 9.5 ? ((t - 0.5) / 9) * 360 : 360 }),
    step: (s, u, dt) => ({ deg: s.deg + (clamp(u.deg, 0, 360) - s.deg) * Math.min(1, dt / 0.15) }),
    readout: (s) => {
      const hits = returns(s.deg);
      const last = hits[hits.length - 1];
      return `${Math.round(s.deg)} deg · ${hits.length} returns · ${last ? Math.round(last.r) : "-"} mm`;
    },
  },
  control: { key: "deg", min: 0, max: 360, step: 1, label: "head angle", initial: 0, describe: (v) => `head turned ${v} degrees` },
  scene(sc, s) {
    const hits = returns(s.deg);
    const now = scan(s.deg);
    sc.add("bench", (P) => benchPlate(P, { w: 336, d: 200, at: [50, 0, 0] }));
    sc.add("lidar", (P) => lidarC1(P, { at: [0, 0, 0], angle: s.deg, beam: now ? [now.x, now.y, C1.laser] : null }), { live: true });
    for (const block of BLOCKS) {
      sc.add(block.name, (P) => blockPart(P, block, hits.filter((h) => h.owner === block.name)), { live: true });
    }
    for (const c of CYLINDERS) sc.add(c.name, (P) => drumPart(P, c, hits.filter((h) => h.owner === c.name)), { live: true });
    sc.add("map", (P) => mapCard(P, hits, now), { live: true });
    // The C1 cable: four wires from the socket at its back into the PH header of the USB adapter.
    sc.add("adapter", (P) => c1Adapter(P, { at: [-70, 0, 0], rot: 180 }));
    ["wire-red", "wire-black", "wire-yellow", "wire-white"].forEach((material, i) => {
      const a = sc.anchor("lidar", `wire:${i}`);
      const q = sc.anchor("adapter", `header.pin:${i}`);
      sc.cable(`c1-${i}`, [a, [a[0] - 6, a[1], a[2]], [q[0] + 6, q[1], q[2] + 8], [q[0], q[1], q[2] + 8], q], 0.45, { material, fillet: 3 });
    });
  },
  stills: [{ name: "fig-lidar", t: 6.5 }],
  still: 6.5,
  video: { from: 0, to: 12 },
  audit: { cover: ["lidar"] }, // the laser line is light, not a solid; the scanner itself is recorded
};

/** Every return from 0 up to the head angle, one per STEP degrees. */
function returns(deg) {
  const out = [];
  for (let a = 0; a <= deg + 1e-6; a += STEP) {
    const h = scan(a);
    if (h) out.push(h);
  }
  return out;
}

/** Faces the viewer sees: azimuth 38 looks from +x and +y. */
const seen = (h) => h.nx * Math.cos(0.663) + h.ny * Math.sin(0.663) > 0.15;

function blockPart(P, block, hits) {
  const b = builder(P, {}, block.name);
  b.mat(block.material, () => b.box(block.plan, 0, block.h, { tone: "mid", name: "block" }, { steps: 3, bevel: 0.6 }));
  returnDots(b, hits);
  return b.done();
}

function drumPart(P, c, hits) {
  const b = builder(P, {}, c.name);
  b.mat(c.material, () => b.cyl(c.x, c.y, c.r, 0, c.h, { tone: "mid", name: "drum" }, { steps: 40, bevel: 0.6 }));
  returnDots(b, hits);
  return b.done();
}

function returnDots(b, hits) {
  const front = hits.filter(seen).map((h) => [h.x + h.nx * 0.1, h.y + h.ny * 0.1, C1.laser]);
  if (front.length) b.mat("led-red", () => b.dotsAt(front, { size: 0.9, tone: "hi" }));
}

/** The map card: a printed grid, a filled cell for every return, the scanner and its ray. */
function mapCard(P, hits, now) {
  const b = builder(P, { at: [MAP.x, MAP.y, 0] }, "map");
  const W = 216 * MAP.s;
  const D = 176 * MAP.s;
  const top = 1;
  const m = ([x, y]) => [x * MAP.s, y * MAP.s];
  b.mat("print-white", () => {
    b.box({ x: -W / 2 - 3, y: -D / 2 - 3, w: W + 6, d: D + 6, r: 1.5 }, 0, top, { tone: "mid", name: "card" }, { steps: 3, bevel: 0.2 });
    const lines = [];
    for (let x = -100; x <= 100; x += MAP.cell) lines.push(g.onTop(b.F, P, [m([x, -80]), m([x, 80])], top));
    for (let y = -80; y <= 80; y += MAP.cell) lines.push(g.onTop(b.F, P, [m([-100, y]), m([100, y])], top));
    b.line(lines.join(""), { tone: "faint" });
  });
  const cells = new Map();
  for (const h of hits) {
    const i = Math.floor(h.x / MAP.cell);
    const j = Math.floor(h.y / MAP.cell);
    cells.set(`${i},${j}`, [i, j]);
  }
  const fill = [...cells.values()].map(([i, j]) => {
    const [x0, y0] = [Math.max(-100, i * MAP.cell), Math.max(-80, j * MAP.cell)];
    const [x1, y1] = [Math.min(100, (i + 1) * MAP.cell), Math.min(80, (j + 1) * MAP.cell)];
    return g.onTop(b.F, P, [m([x0, y0]), m([x1, y0]), m([x1, y1]), m([x0, y1])], top + 0.02, true);
  }).join("");
  if (fill) b.mat("black", () => b.raw(`<path class="iso-fill" style="fill:var(--anatomy-shade-1)" d="${fill}"/>`));
  b.mat("led-red", () => {
    if (now) b.line(g.onTop(b.F, P, [[0, 0], m([now.x, now.y])], top + 0.03), { tone: "mid", width: 0.4 });
    b.line(g.onTop(b.F, P, [[3, 0], [-2, 2], [-2, -2]], top + 0.03, true), { tone: "hi", width: 0.4 });
  });
  return b.done();
}


