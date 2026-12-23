/**
 * The whole video as data. A `slot` is a piece of footage: it shows a placeholder until
 * footage/<id>.mp4 exists. A `card` is drawn in code. Build steps come from the assembly manual
 * (docs/manual/steps.json), so the video and the manual cannot drift apart.
 *
 * The robot is not built yet: every slot is a placeholder today. Lines that need a number say
 * where to read it, because the number has to be measured on the day (STORYBOARD.md, the rule).
 */
import stepsJson from "../../docs/manual/steps.json";
import { C } from "./kit/theme";
import { Seg, Step, card, slot, stepSegments } from "./kit/types";

/** What to film and what to say for each manual step. Steps not listed are left out of the video. */
const SHOTS: Record<string, [film: string, say: string]> = {
  A1: ["Top view: motor between the pads of its mount, two screws in from the outside", "Four drive units, all the same. A motor goes into its mount with two screws."],
  A2: ["Close-up: stretch the TPU tyre over the orange wheel until it sits between the lips", "A soft tyre on a printed wheel."],
  A3: ["Nut into the hub, wheel onto the flat of the shaft, tighten the clamp screw", "The wheel clamps on the flat of the shaft. Then three more."],
  B1: ["Chassis lowered onto the four drive units, cables fed up through the slots, eight screws", "The chassis drops onto the four units. Now it stands on its wheels."],
  B2: ["Top view: two motor drivers and the ESP32 board screwed to the deck", "Two motor drivers, one per side, and the ESP32 in the middle with the gyro beside it."],
  B3: ["Robot on its side: one screw from below into each post", ""],
  B4: ["Batteries strapped in left and right, switches clicked into the rear tabs", "Two batteries on purpose. One for the motors, one for the computer."],
  C1: ["Jetson onto its standoffs on the upper deck, four small screws", "Upstairs: a Jetson Nano."],
  C2: ["Tower upside down, lidar screwed on from below", "The laser goes on a tower, so nothing on the robot blocks its view."],
  C3: ["Tower onto the deck, four screws from below", ""],
  C4: ["Camera base and cradle; tilt the cradle by hand to show the three positions", "The depth camera sits on a cradle that tilts."],
  C5: ["Camera strapped in, side view showing it below the lidar's window", ""],
  E1: ["Hub cap onto an orange wheel, three small screws, spin it", "The robot works, so now it gets a body. Turbine caps on the wheels."],
  E2: ["Bend the splitter by hand, then slide it under the chassis and screw it down", "The splitter is soft TPU. It is a bumper."],
  E3: ["Glacis lowered onto the splitter, two screws from below", "A sharp nose on top of it."],
  E4: ["From behind: tail over the two switches, then the finned diffuser", "The tail holds the switches and the red lights."],
  E6: ["Hull lowered over the lidar in one move, long hex key down through the roof holes", "One hull covers the Jetson. It drops over the lidar and stands on the frame."],
  E7: ["Visor onto the roof, four screws, then tilt the camera under it", "The visor bolts to the roof and hides those holes."],
  E8: ["Wing on, then off again: two screws, and slide the battery out sideways", "The wings are the battery doors. Two screws and the pack comes out."],
  E9: ["Show the ribs on the inside of a skirt, then four small screws", ""],
  E10: ["Whip pressed into its socket, name plate on. Slow turn of the finished robot", "Name on the side. That is the Vector shell."],
  D1: ["Upper deck lowered onto the posts, four screws, then a slow turn of the finished robot", "Upper deck on. That is the build."],
};

/** Trims for step clips once the footage exists: seconds inside the clip. Example: a1: { in: 2, out: 14 }. */
const TRIMS: Record<string, { in?: number; out?: number; mute?: boolean }> = {};

const CHAPTER: Record<string, [name: string, makes: string]> = {
  A: ["Drive units", "build it four times"],
  B: ["Lower deck", "drivers, ESP32, batteries"],
  C: ["Upper deck", "Jetson, lidar, camera"],
  D: ["Together", "deck onto the posts, wiring"],
  E: ["Vector shell", "48 pieces, after bring-up"],
};

const steps = stepsJson as Step[];
const builds = stepSegments(steps.filter((s) => s.id[0] !== "E"), {
  shots: SHOTS,
  chapters: CHAPTER,
  trims: TRIMS,
  after: {
    D1: [
      card("wiring", "Together", "figure", "Two packs, two rails", "", 0, "The motor pack feeds the drivers, the compute pack feeds the Jetson, and they share one ground. A motor can stall and the computer never notices.", { figure: "power" }),
    ],
  },
});

/** The shell goes on once the bare robot drives, so its chapter comes after the first run. */
const shellBuild = stepSegments(steps.filter((s) => s.id[0] === "E"), { shots: SHOTS, chapters: CHAPTER, trims: TRIMS });

export const TIMELINE: Seg[] = [
  slot({ id: "hook", chapter: "Intro", secs: 12, film: "From a high corner: the rover drives the taped 4 m square and stops on its start mark. Screen inset or cut: two traces, wheels only ending far off, the fused estimate closing", say: "This robot just drove sixteen metres. Its wheels think it ended up over there. It knows it is back here." }),
  card("title", "Intro", "title", "Olivaw Rover", "It measures its own driving", 5),
  card("why", "Why", "pairs", "Four wheels have to skid", "", 14, "A four-wheel robot cannot turn without dragging its wheels sideways. So the wheels are good at distance and bad at turning. A gyro is the opposite.", {
    pairs: {
      left: "Sensor",
      right: "Trust it for",
      rows: [["4 wheel encoders", "distance", C.blue], ["gyro", "turning", C.green], ["both, fused", "where the robot is", C.yellow]],
      note: "The filter also learns the gyro's drift every time the robot stands still",
    },
  }),
  card("parts", "Parts", "parts", "What you need", "21 printed, 48 for the shell", 14, "Twenty-one printed pieces, four motors with encoders, two drivers, an ESP32 and a gyro. The lidar, the camera and the Jetson come on top. The shell is forty-eight more, later."),
  slot({ id: "print", chapter: "Parts", title: "Printing", film: "The two fit-test pieces on a motor, then the bed with the chassis", say: "Print two small test pieces first. If the motor fits those, it fits everything." }),
  ...builds,
  card("encoder", "First run", "figure", "Counting wheel turns", "", 0, "Each motor has two Hall sensors a quarter of a cycle apart. The ESP32 counts every change of both: about two thousand per wheel turn, an eighth of a millimetre of tyre each. Which one changes first is the direction.", { figure: "encoder" }),
  slot({ id: "bringup", chapter: "First run", title: "Wheels in the air", film: "Robot on a box. Turn a wheel by hand with the console in frame, then all four spinning under power", say: "First run with the wheels in the air. If an encoder is wired backwards, the firmware notices and lets go of the motors." }),
  slot({ id: "estop", chapter: "First run", title: "It stops by itself", film: "Close the app mid-drive: the wheels stop", say: "And if the phone goes quiet, it stops. That rule was tested before any motor turned." }),
  ...shellBuild,
  slot({ id: "before", chapter: "Calibration", title: "Before calibration", film: "One lap of the square with the on-screen pose drifting off after the first corner", say: "Straight out of the printer, it has no idea how much it turns." }),
  slot({ id: "calibrate", chapter: "Calibration", title: "Three runs and a tape measure", secs: 14, film: "Quick cuts: a straight run beside a tape measure, ten spins on the spot, laps of the square. Then the screen: the calibration command printing four numbers", say: "A straight line, ten spins and a few laps of the square. One command turns the logs into four numbers." }),
  slot({ id: "square", chapter: "The square test", title: "The square test", secs: 15, film: "The full lap from the high corner, with both traces drawn live. End on the low shot of the robot on its mark", say: "Same drive, two answers. Read the two closure errors from the screen and say them." }),
  card("lidar", "Map", "figure", "A scan becomes a map", "", 0, "The lidar turns ten times a second and measures the nearest surface in every direction. One turn of points is one slice of the map.", { figure: "lidar" }),
  slot({ id: "map", chapter: "Map", title: "A straighter map", secs: 12, film: "Screen recording of the hub: the map of the room, once with the scan correction off and once on, while the robot turns", say: "And because it knows how it moves during each sweep of the laser, the walls stop bending." }),
  card("end", "Map", "end", "Build your own", "", 10, "Everything is on GitHub: models, manual, firmware and the maths. Next, it finds its own way."),
];
