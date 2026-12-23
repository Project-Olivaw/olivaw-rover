/** What this video is about: names, links, thumbnail words, the parts card, the YouTube text. */
import { Project } from "./kit/types";

export const PROJECT: Project = {
  slug: "olivaw-rover",
  name: "Olivaw Rover",
  titleLines: ["Olivaw", "Rover"],
  kicker: "Full build guide",
  author: "Juan Manuel Young Hoyos",
  handle: "@Youngermaster",
  org: "Project Olivaw",
  repo: "github.com/Project-Olivaw/olivaw-rover",
  links: [
    { what: "Models, manual, firmware, parts list", url: "github.com/Project-Olivaw/olivaw-rover" },
    { what: "The hub that draws the map", url: "github.com/Project-Olivaw/olivaw-hub" },
  ],
  hero: "hero-shell-cutout",
  map: "map",
  thumb: { lines: ["IT KNOWS", "WHERE IT IS"], badge: "ENCODERS + GYRO" },
  parts: {
    items: [
      ["part-chassis", "1", "chassis"], ["part-mount", "4", "motor mounts"], ["part-wheel", "4", "wheels"], ["part-tyre", "4", "TPU tyres"],
      ["part-motor", "4", "encoder motors"], ["part-bts", "2", "BTS7960 drivers"], ["part-lidar", "1", "RPLIDAR C1"], ["part-jetson", "1", "Jetson (to buy)"],
    ],
    footer: "plus an ESP32, an IMU, an Astra Pro camera, two 3S packs and two 5 V converters · full list in the manual",
  },
  youtube: {
    titles: [
      "This robot knows where it is (encoders + gyro, measured)",
      "I taught a 4-wheel robot to measure its own driving",
      "Skid-steer rover with real odometry: full build guide (ESP32, Rust, lidar)",
    ],
    about:
      "A four-wheel skid-steer rover that fuses four wheel encoders and a gyro in its own Kalman filter, calibrated on a taped square on the floor.\nEverything is open: CAD in code, assembly manual (PDF), Rust firmware, the simulator and the derivations.",
    partsLine:
      "Parts: 4 JGA25-370 12 V encoder gear motors, 2 BTS7960 drivers, ESP32 DevKit V1, MPU-6500 IMU, RPLIDAR C1, Jetson Nano, ORBBEC Astra Pro, two 3S LiPo packs, 5 V converters, M3 screws and heat-set inserts. PETG, PLA+ and TPU.",
    tags: "odometry, skid steer, rover, esp32, rust, kalman filter, ekf, wheel encoders, lidar, slam, 3d printed robot, jetson nano, umbmark, robot build",
  },
};
