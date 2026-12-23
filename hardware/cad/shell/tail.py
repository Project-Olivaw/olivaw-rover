"""The back: a black bulkhead on the frame's two rear blocks (switches, radiator slots, light strips, the buzzer's
knock-out grille; the hull and the wings screw to it) and a diffuser with fins under it."""
from layout import BULK_BLOCKS, SWITCH_Y, SWITCH_Z, UP_Z0

from shell import kit, voice
from shell.dims import BOSS_D, INSERT_D, INSERT_L, LETTER, M3_HOLE, TAIL, WALL
from shell.hull import BOT, TAIL_X0, TAIL_X1

DECK_SCREW_Z = UP_Z0 + 4.0
LY, LZ = TAIL["light_y_mm"], TAIL["light_z_mm"]


def tail():
    zb, (hy, hz), (wy, wz), (dy, dz) = TAIL["bottom_z_mm"], TAIL["hull_screw_mm"], TAIL["wing_screw_mm"], TAIL["diffuser_screw_mm"]
    x0, x1 = TAIL_X0, TAIL_X1
    t = x1 - x0
    half = [(56.0, zb), (74.0, zb + 18.0), (74.0, 114.0), (65.0, BOT - 0.4), (38.0, BOT - 0.4), (38.0, 136.0)]
    plate = kit.yz_prism(half + [(-y, z) for y, z in half[::-1]], x0, x1)
    adds, cuts = [], []
    for sy in (1, -1):
        cuts += [kit.cyl((x0 - 1, sy * SWITCH_Y, SWITCH_Z), (1, 0, 0), 22.0, t + 2)]
        cuts += [kit.cyl((x0 - 1, y, z), (1, 0, 0), M3_HOLE, t + 2) for y, z in ((sy * wy, wz), (sy * dy, dz))]
        a, b = sorted((sy * LY[0], sy * LY[1]))
        cuts.append(kit.box(x0 - 1, x0 + LETTER + 0.4, a - 0.15, b + 0.15, LZ[0] - 0.15, LZ[1] + 0.15))       # a pocket: the wall stays whole
        adds.append(kit.cyl((x1 - 0.01, sy * hy, hz), (1, 0, 0), BOSS_D, INSERT_L - t + 2.0))
        cuts.append(kit.cyl((x0 - 1, sy * hy, hz), (1, 0, 0), INSERT_D, INSERT_L + 2.0))
    cuts += [kit.cyl((x0 - 1, y, DECK_SCREW_Z), (1, 0, 0), M3_HOLE, t + 2) for y in BULK_BLOCKS]
    inner = kit.plane((x1, 0, 0), (-1, 0, 0), (0, -1, 0))
    cuts.append(kit.slot_field(inner, 0.0, 88.0, 7, 5.6, 24.0, 2.8, t, along_x=False))
    ring, holes = voice.buzzer_seat(x0, x1)
    s = plate.fuse(*adds, ring)
    for c in cuts + holes:
        s = s.cut(c)
    return s.clean()


def light():
    """The left red strip, 0.6 mm proud of the bulkhead."""
    return kit.box(TAIL_X0 - LETTER, TAIL_X0 + LETTER + 0.3, LY[0], LY[1], LZ[0], LZ[1])


def diffuser():
    """A web on the bulkhead's foot with fins swept out behind the axle; two M3 x 8 into nuts behind the
    bulkhead. Printed web down, fins up."""
    xb, (z0, z1), (dy, dz) = TAIL["diffuser_x_mm"], TAIL["diffuser_z_mm"], TAIL["diffuser_screw_mm"]
    x1 = TAIL_X0 - 0.01
    x0 = x1 - WALL
    web = kit.yz_prism([(-44.0, z0), (44.0, z0), (62.0, 55.0), (50.0, 57.0), (46.4, 62.0), (46.4, z1), (37.0, z1), (30.0, 60.0),
                        (-30.0, 60.0), (-37.0, z1), (-46.4, z1), (-46.4, 62.0), (-50.0, 57.0), (-62.0, 55.0)], x0, x1)
    fin = [(x1, z0), (x1, 60.0), (xb, 57.5), (xb, 53.5), (x1 - 7.0, z0)]
    fins = [kit.xz_prism(fin, y - 0.8, y + 0.8) for y in (-26.0, -13.0, 0.0, 13.0, 26.0)]
    ends = [kit.xz_prism([(x1, z0 + 3), (x1, 57.0), (xb, 57.0), (xb, 53.0), (x1 - 5, z0 + 3)], sy * 48.0 - 0.8, sy * 48.0 + 0.8) for sy in (1, -1)]
    s = web.fuse(*fins, *ends)
    for sy in (1, -1):
        s = s.cut(kit.cyl((x0 - 1, sy * dy, dz), (1, 0, 0), M3_HOLE, 5))
    return s.clean()

