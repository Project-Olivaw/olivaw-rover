# Print it

**Sliced, not printed yet.** The robot has not been built.

Open a file in [OrcaSlicer](https://github.com/SoftFever/OrcaSlicer), slice, upload, print. The settings are inside, for a Creality Ender-3 V3 KE with a 0.4 mm nozzle; with another printer, pick yours after opening. Print in the order of the numbers, and never scale a part. Grams and times are the slicer's, supports included.

| Spool | Grams | Beds |
| --- | --- | --- |
| black PETG | 200 | 7 |
| black PLA+ | 41 | 2 |
| black TPU 95A | 106 | 3 |
| orange PLA+ | 148 | 4 |
| red PETG | 1 | 1 |
| white Rapid PETG | 299 | 5 |
| **All** | **796** | **22, 42h 29m** |

## 1 fit test

Print these two first: the shaft piece on a real motor shaft, the face piece on a real motor.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/01-fit-test.3mf](black-petg/01-fit-test.3mf) | fit_face | Olivaw Fit 0.20mm | black PETG, 5 g | 0h 16m |
| [orange-pla/02-fit-test.3mf](orange-pla/02-fit-test.3mf) | fit_shaft | Olivaw Fit 0.20mm | orange PLA+, 3 g | 0h 11m |

## 2 frame

The bare robot. Build it and bring it up before the shell.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/03-frame.3mf](black-petg/03-frame.3mf) | 4 x motor_mount, astra_cradle, astra_base, 4 x deck_post | Olivaw Strong 0.20mm | black PETG, 100 g | 5h 34m |
| [black-tpu-95a/04-frame-1.3mf](black-tpu-95a/04-frame-1.3mf) | 2 x tyre | Olivaw Flex 0.20mm TPU | black TPU 95A, 44 g | 4h 13m |
| [black-tpu-95a/05-frame-2.3mf](black-tpu-95a/05-frame-2.3mf) | 2 x tyre | Olivaw Flex 0.20mm TPU | black TPU 95A, 44 g | 4h 13m |
| [orange-pla/06-frame-1.3mf](orange-pla/06-frame-1.3mf) | 2 x wheel | Olivaw Fit 0.20mm | orange PLA+, 72 g | 4h 07m |
| [orange-pla/07-frame-2.3mf](orange-pla/07-frame-2.3mf) | 2 x wheel | Olivaw Fit 0.20mm | orange PLA+, 72 g | 4h 07m |
| [white-rapid-petg/08-frame-1.3mf](white-rapid-petg/08-frame-1.3mf) | chassis | Olivaw Fast 0.28mm | white Rapid PETG, 100 g | 2h 59m |
| [white-rapid-petg/09-frame-2.3mf](white-rapid-petg/09-frame-2.3mf) | deck_upper, lidar_tower | Olivaw Fast 0.28mm | white Rapid PETG, 84 g | 2h 40m |

## 3 shell

The Vector shell (manual, chapter E), after bring-up.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/10-shell-1.3mf](black-petg/10-shell-1.3mf) | visor, tail | Olivaw Fast 0.28mm | black PETG, 46 g | 2h 07m |
| [black-petg/11-shell-2.3mf](black-petg/11-shell-2.3mf) | skirt_l, skirt_r | Olivaw Fast 0.28mm | black PETG, 30 g | 1h 04m |
| [black-petg/12-shell-3.3mf](black-petg/12-shell-3.3mf) | collar, diffuser | Olivaw Fast 0.28mm | black PETG, 11 g | 0h 36m |
| [black-pla/13-shell-1-pause-for-orange-pla.3mf](black-pla/13-shell-1-pause-for-orange-pla.3mf) | 2 x hub_cap_l, 2 x hub_cap_r, tag_p2, tag_r01, name_l, name_r **The printer pauses at 1.6 mm: change to orange PLA+, then resume.** | Olivaw Fit 0.20mm | black PLA+, 38 g | 2h 14m |
| [black-pla/14-shell-2-pause-for-orange-pla.3mf](black-pla/14-shell-2-pause-for-orange-pla.3mf) | model **The printer pauses at 1.6 mm: change to orange PLA+, then resume.** | Olivaw Fit 0.20mm | black PLA+, 3 g | 0h 10m |
| [black-tpu-95a/15-shell.3mf](black-tpu-95a/15-shell.3mf) | splitter, mast | Olivaw Flex 0.20mm TPU | black TPU 95A, 18 g | 1h 59m |
| [orange-pla/16-shell.3mf](orange-pla/16-shell.3mf) | nose_bars_r, nose_bars_l, wing_slash_r, wing_slash_l, hull_slash_l, hull_slash_r, glacis_slash_l, glacis_slash_r, brow_strip_l, brow_strip_r, wing_slash_thin_l, wing_slash_thin_r, hull_slash_thin_l, hull_slash_thin_r, lamp_1_l, lamp_2_l, lamp_3_l, lamp_1_r, lamp_2_r, lamp_3_r | Olivaw Fine 0.12mm | orange PLA+, 3 g | 0h 15m |
| [red-petg/17-shell.3mf](red-petg/17-shell.3mf) | mast_tip, wing_tip_l, wing_tip_r, tail_light_l, tail_light_r | Olivaw Fine 0.12mm | red PETG, 1 g | 0h 12m |
| [white-rapid-petg/18-shell-1.3mf](white-rapid-petg/18-shell-1.3mf) | hull | Olivaw Fast 0.28mm | white Rapid PETG, 54 g | 2h 08m |
| [white-rapid-petg/19-shell-2.3mf](white-rapid-petg/19-shell-2.3mf) | wing_l, wing_r | Olivaw Fast 0.28mm | white Rapid PETG, 44 g | 2h 00m |
| [white-rapid-petg/20-shell-3.3mf](white-rapid-petg/20-shell-3.3mf) | glacis | Olivaw Fast 0.28mm | white Rapid PETG, 18 g | 0h 58m |

## 4 options

The eye and the droid voice. The eye bed has both `eye_blank` (no eye) and `eye_bezel` (with the eye): delete the one you do not need.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/21-options.3mf](black-petg/21-options.3mf) | voice_box (optional) | Olivaw Fast 0.28mm | black PETG, 6 g | 0h 20m |
| [black-petg/22-options.3mf](black-petg/22-options.3mf) | eye_bezel (optional), eye_blank (optional) | Olivaw Fine 0.12mm | black PETG, 2 g | 0h 08m |

## Notes

- `chassis`: black PETG prints the same part if the white has not arrived.
- `astra_cradle`: the only part with supports: two ledges, 13 and 9 mm deep, start in the air.
- `hub_cap_l`: both colours must be PLA+: PETG and PLA do not bond.
- `wing_l`: watch its first 60 mm: the slicer has sometimes reported floating regions there, the layer check finds none.
- `voice_box`: only for the droid voice; measure the speaker first.
- `eye_bezel`: only with the OLED eye; measure the module first.
- `eye_blank`: only without the OLED eye.

Made by `olivaw_print/make.py` from [print.toml](print.toml): edit that, then run `./print.sh`. To have the presets in your own OrcaSlicer: close it, then `python3 olivaw_print/orca.py install` (Python 3.11 or newer).
