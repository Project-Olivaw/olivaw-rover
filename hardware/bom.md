# Bill of materials

State on 20 December 2026: **designed and simulated, not built**. Nothing below has been measured
by us. Every size or electrical value marked `[measure]` comes from a seller page, a forum or a data
sheet for a similar part; the source is in the last table. Measure it when the part is on the table,
correct `hardware/params.toml`, and rerun `scripts/verify.sh`.

## Owned

Checked against the project's hardware pool on 20 December 2026.

| Part | Qty | Notes |
| --- | --- | --- |
| ESP32-WROOM-32D DevKit V1, 30 pins | 1 | Motors, encoders, IMU, lidar, both battery voltages |
| JGA25-370 12 V gear motor with Hall encoder, about 130 rpm | 4 | Ratio 46.8:1 and 11 pulses per turn `[measure]` |
| BTS7960 43 A driver module (IBT-2) | 2 | One per side, two motors in parallel on each |
| Slamtec RPLIDAR C1 | 1 | 5 V, 460800 baud, on the ESP32 as on the car |
| ORBBEC Astra Pro | 1 | Colour as a USB camera; depth needs a driver that does not exist yet (`jetson/README.md`) |
| GY-6500 (MPU-6500) | 1 | Gyro z for the odometry; the GY-91 is the spare |
| MP1584EN buck module, fixed at 5 V | 5 | One feeds the ESP32 and the lidar; four spare |
| JST PH 2.0 2-pin sets with 100 mm leads | 20 | Batteries and sensors. The motors' cables are 6-way: whether they plug into anything owned is `[measure]` |
| 3S LiPo 3300 mAh, XT60 | 1 | Spare pack. The battery bays are sized for the 2200 mAh packs; whether this one fits is `[measure]` |
| 5 V buck converter | 1 | Spare |
| Filament: PETG black 2 kg, PLA+ orange 1 kg, TPU 95A black 1 kg | | See "To print" |
| Tools: Fanttik T1 Max iron, lead-free Sn99.3Cu0.7 0.8 mm solder, AstroAI multimeter, VCELINK stripper, HiLetgo logic analyser | | The solder melts at 227 °C (the listing says 217): tip at about 350 °C |

## In transit

| Part | Qty | Arrives | Notes |
| --- | --- | --- | --- |
| OVONIC 3S LiPo 2200 mAh 95C, XT60 | 2 | no date | One per rail. They are LiHV (3.8 V per cell nominal); charged as plain LiPo they stop at 12.6 V, inside the firmware's limits. Store them at about 11.4 V |
| ELEGOO Rapid PETG white | 4 kg | 29 December 2026 | Chassis, upper deck, lidar tower |
| ELEGOO PLA+ orange | 1 kg | 21 to 23 December 2026 | Wheels (the owned spool is enough for four) |
| Taiss M2 to M5 countersunk screw kit, black | 1 | 30 December 2026 | Countersunk heads: check them against the counterbored holes before using them |
| ELEGOO PLA+ white | 2 kg | 21 December 2026 | The Pathfinder shell's covers, hatches and plates |
| ELEGOO PLA matte yellow | 1 kg | 21 to 23 December 2026 | The shell's beacon and lamp lenses |

## To buy

| Part | Qty | Why |
| --- | --- | --- |
| Jetson developer kit. Planned: Jetson Orin Nano Super, 2027-Q1 | 1 | **Not owned.** The CAD, the manual and the power budget are drawn for the Jetson Nano (100 x 80 mm, 5 V barrel jack). The Orin Nano Super's hole pattern and power input are not the Nano's `[measure]`: check the deck's standoffs and whether the 5 V converter below is still the right part before buying either |
| M3 socket-head screws (M3 x 6, M3 x 8), M3 nuts, M3 heat-set inserts 4.6 x 5.7 mm | see "Fasteners" | Not in the hardware pool; buy unless a drawer has them |
| M3 standoffs for the two BTS7960, about 30 mm | 8 | The module stands on its heat sink, so its holes are about 30 mm above the deck's bosses `[measure]` (`cad/CAD_REPORT.md`) |
| 5 V converter, 5 A or more continuous. Chosen: Pololu D24V90F5 (item 2866), 5 V 9 A | 1 | **The MP1584EN cannot feed the Jetson.** The Jetson's barrel jack is specified for 5 V 4 A; bench tests of the MP1584EN module show about 2 A continuous and thermal shutdown at 3 A. A 5 A module would work with no margin; the 9 A one stays cool. Its output tolerance still has to be checked: the Jetson wants at least 4.75 V at its jack `[measure]` under load |
| DC barrel plug 5.5 x 2.1 mm, centre positive, with 18 AWG lead | 1 | From the converter to the Jetson's J25 jack |
| Jumper for the Jetson's J48 | 1 | Selects the barrel jack; some kits ship without it `[measure]` |
| Round rocker switch for a 20 mm panel hole, 10 A at 12 V DC or more | 2 | One per rail, in the two tabs at the back of the chassis |
| Inline blade-fuse holder with 10 A fuse (motor rail) and 5 A fuse (compute rail) | 1 + 1 | Within 10 cm of each pack. The motor rail stalls at about 6 A; the compute rail draws up to 2.2 A |
| XT60 female pigtail, 14 AWG | 2 | Pack side of each rail |
| Electrolytic capacitor 1000 uF 25 V | 1 | Across the motor rail at the drivers |
| Resistors 100 kOhm and 22 kOhm, 1 percent | 2 + 2 | Two battery dividers (one pair is on the car already) |
| Resistors 10 kOhm (3) and 1.1 kOhm (2) | 3 + 2 | Enable pull-down, two current-sense series resistors; 1.1 kOhm only if the drivers carry a 10 kOhm sense resistor `[measure]` |
| Perfboard 90 x 34 mm or larger, 2.54 mm female headers | 1 | Carrier for the ESP32, the MP1584EN and the IMU |
| Hook-and-loop strap, 20 mm wide, about 25 cm | 3 | Two batteries, the camera |
| LiPo cell alarm (balance-plug buzzer) | 2 | The compute rail has no cut-off of its own |
| M2.5 x 6 and M2.5 x 8 screws, socket or pan head | 4 + 4 | Lidar and Jetson. The countersunk kit in transit has M2.5, but countersunk heads need countersunk holes `[measure]` |
| microSD card, 32 GB UHS-1 or larger | 1 | Jetson system image, if none is owned |
| USB Wi-Fi adapter or M.2 Wi-Fi card for the Jetson | 1 | The developer kit has no Wi-Fi; needed unless it is on Ethernet `[measure]` which kit revision |

No prices are listed: none were checked.

## To print

Spools from the hardware pool. Colours follow the Olivaw brand: white body, orange on the outside,
black for the brackets that hide inside.

| Part | Qty | Spool | Notes |
| --- | --- | --- | --- |
| `fit_shaft` | 1 | PLA+ orange | **First.** Proves the D bore and the clamp screw |
| `fit_face` | 1 | PETG black | **First.** Proves the motor face holes |
| `chassis` | 1 | Rapid PETG white (in transit; PETG black prints the same part) | 196 x 152 mm, flat side down |
| `motor_mount` | 4 | PETG black | Pads down |
| `deck_post` | 4 | PETG black | Standing |
| `deck_upper` | 1 | Rapid PETG white | Flat side down |
| `lidar_tower` | 1 | Rapid PETG white | Platform down |
| `astra_base` | 1 | PETG black | As drawn |
| `astra_cradle` | 1 | PETG black | On its front lip |
| `wheel` | 4 | PLA+ orange | Disc down |
| `tyre` | 4 | TPU 95A black | On its side |

Sizes, volumes and estimated masses: [`cad/CAD_REPORT.md`](cad/CAD_REPORT.md). Files: `cad/stl/`.

### The Pathfinder shell (optional; after the bare robot is up)

The shell is a variant (`[shell] fitted` in `params.toml`, false by default): print it after
bring-up, as `docs/design/2026-12-redesign.md` and chapter E of the manual describe. Files:
`cad/stl/shell/`, each STL lying as it prints. No part needs supports (checked on the geometry, not
sliced yet). 0.2 mm layers.

| Part | Qty | Spool | Notes |
| --- | --- | --- | --- |
| `hub_cap` | 4 | PLA+ orange | Back face down |
| `nose` | 1 | TPU 95A black | Underside down, 3 walls, 10 % gyroid |
| `glacis_l`, `glacis_r` | 1 + 1 | PLA+ white | Outer face down |
| `stripe_l`, `stripe_r` | 1 + 1 | PLA+ orange | Outer face down, 1 mm; glued on the glacis halves |
| `side_rail_l`, `side_rail_r` | 1 + 1 | Rapid PETG white | On the blade's outer face; 200 mm long, the longest part |
| `hatch_l`, `hatch_r` | 1 + 1 | PLA+ white | Outer face down. Print one hatch and one rail first and try the latch |
| `name_plate` | 2 | PLA+ white, then PLA+ orange | Face up. **Pause at 2.0 mm** (before layer 11), swap to orange for the letters |
| `model_plate` | 1 | PLA+ white, then PLA+ orange | Face up, pause at 2.0 mm as above |
| `spine_l`, `spine_r` | 1 + 1 | Rapid PETG white | Outer face down |
| `step_1`, `step_2`, `step_3`, `crown` | 1 each | PLA+ white | Top face down |
| `bulkhead` | 1 | Rapid PETG white | Back face down |
| `mast` | 1 | TPU 95A black | Lying on its flat; a flexible whip |
| `hazard` | 4 | PLA matte yellow | Back face down, 0.8 mm; pressed into the bulkhead's chevron pockets |
| `mast_tip` | 1 | PLA matte yellow | Top down |
| `light_bar` (optional) | 1 | PETG black | Top face down |
| `lens` (optional) | 4 | PLA matte yellow | Front face down; press into the light bar |
| `voice_pod` (optional) | 1 | PETG black | Top face down. Only for the droid voice, below |

About 269 g of filament and 32 g of screws with both options: 300 g, 14.8 % of the robot, under
the 15 % budget (305 g); 278 g (13.7 %) without the options, 288 g with the light bar alone, 291 g
with the voice pod alone ([`cad/CAD_REPORT.md`](cad/CAD_REPORT.md)).

### Droid voice (optional; reserved in the shell, nothing depends on it)

The shell keeps room for a voice; the electronics and the sounds come from the `olivaw-voice` kit,
which is not part of this repository. Without these parts the plain shell is complete: the
bulkhead's buzzer grille and the right rail's two screw holes are knock-outs, closed by a skin.

| Part | Qty | Where |
| --- | --- | --- |
| Passive buzzer, about 12 mm round `[measure]`, or a KY-006 board (about 18.5 x 15 mm `[measure]`) | 1 | Ring on the bulkhead's inner face, low on the right beside the power switch; push a pin through the seven grille holes first |
| Micro speaker "1020", 1 W 8 ohm, about 20 x 10 x 4 mm `[measure]` | 1 | Glued into the frame in `voice_pod`, firing sideways through the 5.5 mm port; back cavity 16.1 cm3 |
| Mini PAM8403 amplifier board, about 22 x 18 mm `[measure]` | 1 | Foam tape under the upper deck, over the 5 V converter, away from the motor drivers and wires |
| Double-sided foam tape, about 0.5 mm `[measure]` | a strip | Seals the pod's rim on the right rail's shoulder |

## Fasteners

| Fastener | Qty | Where |
| --- | --- | --- |
| M3 x 6 | 8 | Motors to mounts. The gearbox threads are 4.5 mm deep `[measure]` |
| M3 x 8 | 42 | Chassis to mounts 8, wheel clamps 4, posts 8, tower 4, camera base 2, cradle 4, boards 12 (self-tapping in printed bosses) |
| M3 nut | 4 | Wheel hubs |
| M3 heat-set insert, 4.6 x 5.7 mm | 26 | Mounts 8, posts 8, tower 4, camera base 2, cradle 4 |
| M2.5 x 6 | 4 | Lidar. Its threads are 4 mm deep |
| M2.5 x 8 | 4 | Jetson, self-tapping in printed standoffs |

### Shell fasteners (only with the shell)

From the hardware pool's M3 button-head kit (with washers), M3 insert kit and the Taiss M2
countersunk kit. Which lengths the kits hold is `[measure]`; the M2 pilot holes (1.6 mm) want a test
print first.

| Fastener | Qty | Where |
| --- | --- | --- |
| M3 x 8 button head | 16 | Spines' feet 2, bulkhead 6, steps 6, crown 2 (4 without the light bar) |
| M3 x 12 button head | 2 | Nose, from the top of the chassis into nuts |
| M3 x 16 button head | 2 | Light bar and crown together (optional) |
| M3 x 20 button head | 2 | Front posts' top screws: deck, glacis flange and side rail; they replace two of the M3 x 8 |
| M3 nut | 2 | Nose |
| M3 heat-set insert, 4.6 x 5.7 mm | 18 | Upper deck 4 (spines' feet, bulkhead), spines 12, side rails 2 |
| M2 x 6 countersunk | 18 | Hub caps 12, name and model plates 6 |
| M3 x 20 button head | 2 more | Voice pod (optional): up through the right rail's rear block |
| M3 heat-set insert | 2 more | Voice pod (optional): its two bosses |

## Power budget

Worked from data-sheet and seller values; measure the real currents during bring-up (`docs/04`).
Pack: 3S 2200 mAh, 11.1 V nominal, 80 percent of the capacity used (1.76 Ah).

### Motor rail (left pack)

| Load | Current from the pack | Basis |
| --- | --- | --- |
| Four motors cruising | 1.4 A | 0.35 A each at the seller's best-efficiency point `[measure]` |
| Four motors stalled | 6.0 A | 1.5 A each, seller `[measure]` |
| ESP32 with Wi-Fi and BLE | about 0.07 A | 0.15 A at 5 V average, converter at 85 percent |
| RPLIDAR C1 | 0.12 A (0.42 A for the start) | 0.23 A typical, 0.8 A start at 5 V (data sheet) |
| Encoders, IMU, driver logic | under 0.02 A | From the ESP32's 3.3 V regulator |
| **Cruising total** | **about 1.6 A** | **About 65 minutes** |
| **Worst case** | **about 6.2 A** | Under the 10 A fuse; the firmware releases the motors after 0.2 s above 4 A per side |

The MP1584EN carries 0.15 + 0.26 A at 5 V in normal use and about 1 A when the lidar starts: inside
its 2 A.

### Compute rail (right pack)

| Load | Power at 5 V | Basis |
| --- | --- | --- |
| Jetson Nano, 10 W mode, with peripherals | up to 20 W (4 A) | Barrel-jack rating in NVIDIA's user guide; typical use is lower |
| Astra Pro, through the Jetson's USB | under 2.4 W | Orbbec's product page; included in the 20 W |
| **Worst case from the pack** | **2.0 A at 11.1 V, 2.2 A at 10 V** | Converter at 90 percent `[measure]` |
| **Typical, 10 W at the Jetson** | **about 1.0 A** | **About 1 hour 45 minutes**; about 50 minutes at the worst case |

The two rails share only the ground. A motor stall cannot pull the Jetson's supply down, which was
the car's weak point with one pack.

## Sources for the bought parts

| Part | Source of the numbers used |
| --- | --- |
| JGA25-370 | Seller table: <https://rcdrone.top/products/jga25-370-dc-gear-motor-with-encoder>; drawing of the JGA25-371: <https://people.ece.ubc.ca/~eng-services/files/courses/elec391-data_sheets/MOT4-info.pdf>. Which encoder wire is A or B: not found |
| BTS7960 | Infineon data sheet: <https://www.infineon.com/dgdl/Infineon-BTS7960-DS-v01_01-en.pdf?fileId=db3a304412b407950112b43945006d5d>; module guide: <https://cdn.hackaday.io/files/1936598285506656/BTS7960%20Motor%20Driver.pdf>; sense resistor report: <https://forum.arduino.cc/t/bts7960-btn7960n-ibt-2-motor-drive-module/1142926> |
| RPLIDAR C1 | Slamtec data sheet v1.1: <https://cdn.shopify.com/s/files/1/0058/3145/8904/files/SLAMTEC_rplidar_datasheet_C1_v1.1_en.pdf> |
| Astra Pro | <https://www.orbbec.com/products/structured-light-camera/astra-series/> and <https://astra-wiki.readthedocs.io/en/latest/about.html> |
| Jetson Nano | User guide: <https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf>; hole pattern: <https://forums.developer.nvidia.com/t/jetson-nano-dev-kit-mounting-holes/239242> |
| MP1584EN module | Bench tests: <https://sparks.gogo.co.nz/assets/_site_/downloads/MP1584_Buck_Module.pdf> |
| Pololu D24V90F5 | <https://www.pololu.com/product/2866> |
| ESP32 pins | <https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/gpio.html> |
| OVONIC 3S 2200 mAh | <https://www.ovonicshop.com/products/ovonic-11-1v-2200mah-50c-3s-lipo-battery-xt60-pack> |
| MPU-6500 | Product specification rev 1.3 (mirror): <https://cdn.eicom.ru/media/PDF/8196992.pdf> |

These links were opened on 10 December 2026.
