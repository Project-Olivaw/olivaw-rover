// An example figure: a board drives a servo. Replace it with this project's own figures.
import { benchPlate } from "../kit/parts/bench.mjs";
import { esp32DevkitV1 } from "../kit/parts/esp32.mjs";
import { servoHorn, servoMg90s } from "../kit/parts/servos.mjs";
import { leadOf } from "../kit/parts/connectors.mjs";
import { clamp } from "../kit/core/time.mjs";

const SERVO = [18, 4, 0];
const SHAFT = [SERVO[0] + 22.8 / 2 - 6.1, SERVO[1], 28.5];

export default {
  id: "wiring",
  fig: "Fig 1",
  title: "Board to servo",
  hint: "drag to turn the horn",
  caption: "Signal, power and ground run from the board to the servo; the horn follows the commanded angle.",
  keys: [{ mark: "lit", label: "servo horn" }],
  width: 900,
  height: 520,
  camera: { azimuth: 36 },
  model: {
    duration: 6,
    // The tour commands a few angles; the horn eases toward each one (a model with a control
    // needs init, input and step: dragging overrides input().deg).
    init: () => ({ deg: 90 }),
    input: (t) => ({ deg: t < 1.5 ? 40 : t < 3.5 ? 150 : 90 }),
    step: (s, u, dt) => ({ deg: s.deg + (clamp(u.deg, 0, 180) - s.deg) * Math.min(1, dt / 0.25) }),
    readout: (s) => `horn ${Math.round(s.deg)}°`,
  },
  control: { key: "deg", min: 0, max: 180, step: 10, label: "angle", initial: 90, describe: (v) => `${v} degrees` },
  scene(sc, s) {
    sc.add("bench", (P) => benchPlate(P, { w: 130, d: 76 }));
    sc.add("board", (P) => esp32DevkitV1(P, { at: [-34, -6, 10.1], rot: 90 }));
    sc.add("servo", (P) => servoMg90s(P, { at: SERVO, horn: false }));
    sc.add("horn", (P) => servoHorn(P, { at: SHAFT, angle: 124 - s.deg, lit: true }), { live: true });
    const cable = sc.anchor("servo", "cable");
    [["signal", "wire-orange", -1.3, "D13"], ["ground", "wire-brown", 0, "GND"], ["power", "wire-red", 1.3, "VIN"]].forEach(([name, material, dy, pin]) => {
      const a = [cable[0], cable[1] + dy, cable[2]];
      sc.cable(name, leadOf(a, [-1, 0, 0], sc.anchor("board", `pin:${pin}`), [0, 0, 1], { out: [6, 4], lift: 6 }), 0.5, { material, fillet: 10 });
    });
  },
  stills: [{ name: "fig-wiring", t: 1.5 }],
  video: { from: 0, to: 6 },
};
