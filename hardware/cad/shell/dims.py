"""The Vector shell's numbers, read from [shell] in params.toml, and its colours and spools."""
from layout import P

SH = P["shell"]
HULL, VISOR, NOSE, WING, SKIRT, TAIL = (SH[k] for k in ("hull", "visor", "nose", "wing", "skirt", "tail"))
VOICE, EYE = SH["voice"], SH["eye"]
SKIN, WALL, PLATE_T, SWAP = SH["skin_mm"], SH["wall_mm"], SH["plate_mm"], SH["swap_z_mm"]
LETTER, INLAY = SH["lettering_mm"], SH["inlay_mm"]

# The assembly gaps and holes of the owned fastener kits (M3 button heads, M3 heat-set inserts, M2 countersunk)
GAP = 0.4                                   # between two shell parts that come apart
M3_HOLE, M3_HEAD, M3_HEAD_H = 3.4, 5.7, 1.65
INSERT_D, INSERT_L = P["cad"]["insert_hole_mm"], P["cad"]["insert_depth_mm"]
BOSS_D = 9.0                                # round an insert
M2_HOLE, M2_HEAD, M2_PILOT = 2.4, 4.0, 1.6  # the pilot: M2 cuts its own thread [measure] on a test print

# colour -> spool. PETG for what carries load or sits by the motors; the two-colour prints are PLA+ in
# both colours, because PETG and PLA do not bond.
SPOOL = {"white": ("white PETG", "PETG"), "black": ("black PETG", "PETG"), "tpu": ("black TPU 95A", "TPU"),
         "orange": ("orange PLA+", "PLA"), "red": ("red PETG", "PETG"),
         "swap": ("black PLA+, then orange PLA+", "PLA")}
