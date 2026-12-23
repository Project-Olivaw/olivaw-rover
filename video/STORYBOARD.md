# Storyboard: Olivaw Rover

One 16:9 YouTube video, 1920 x 1080 at 30 fps, 6:50 as a draft, about six and a half minutes once the footage is in. The data
is `src/timeline.ts`; this page is the idea behind it. The robot is not built: today every slot is a
placeholder that says what to film, and the video renders as a draft.

## Concept

**"It knows where it is."** A small four-wheel robot drives a square taped on the floor and comes
back to its mark. On screen, two traces: where the wheels alone say it went, far off, and where the
robot's own estimate says it went, back on the mark. Then the reason (skid steer lies in turns, a
gyro does not), then the build in the manual's order, then the calibration and the measured result.

- **Voice:** short lines in English, one idea each. Lines are in `SHOTLIST.md`.
- **Look:** the assembly manual, moving. The title and the thumbnail show the robot in its Vector shell, a colour
  render of the CAD; the build shows the bare frame until the shell chapter.
- **Rule:** every number said or shown is measured on the real robot on the day of filming. The
  lines in the timeline leave the numbers out or say where to read them. Simulated plots may appear
  only with the word "simulation" on screen.

## Reads

| When | Segment | The viewer must understand |
| --- | --- | --- |
| 0:00 | Hook (footage) | The same drive, two answers: wheels alone are wrong, the fused estimate closes |
| 0:17 | Why (cards) | A four-wheel robot has to skid to turn, so its wheels cannot tell how much it turned |
| 0:31 | Parts | It is printable, the motors are cheap, and one converter matters |
| 0:53 | A, B, C, D (footage, from the manual) | Four identical drive units, two decks, a tower: a weekend of screws |
| 3:19 | Wiring (card) | Two batteries on purpose; which pin does what is in the manual |
| 3:33 | Bring-up, calibration, square test (footage and screen) | The robot was measured, and the method fits on a floor with tape |
| 4:32 | Map and end | The same lidar as the car now makes a straighter map |

## Filming notes

- Camera above the table looking down for build steps, on a plain light surface.
- Keep the top-left and both bottom corners free of anything important: overlays sit there.
- One step per clip. Start recording, wait a second, do the step once, slowly, wait a second.
- The square: camera high in a corner of the room so the whole 4 x 4 m tape square is in frame, and
  one low shot at wheel height of the robot arriving on the start mark.
- Screen recordings (calibration command, hub map): 1920 x 1080, dark theme, large font.
- The honest failure to keep: the first drive before calibration, where the on-screen heading is
  visibly wrong after one corner.
