"""The optional droid voice, reserved in the shell; nothing else depends on it.

- Speaker box: sealed, under the left wing at the back. The 1 W 8 ohm "1020" speaker sits against the wing's skin
  and fires up through a 5.5 mm port, a knock-out closed by 0.4 mm. The box seals on the skin with foam tape.
- Buzzer: a ring on the bulkhead's inner face, behind a grille of seven knock-out holes.
- Amplifier: a Mini PAM8403 on foam tape under the upper deck, over the 5 V converter.
"""
import math

from layout import UP_Z0

from shell import kit, sides
from shell.dims import SKIN, VOICE, WALL

SKIN_LEFT = 0.4                             # what closes a knock-out: two 0.2 mm layers
PORT_D = VOICE["port_mm"]


def _plane(depth):
    """Under the wing's skin at the box's place, `depth` below the outer face, normal down (level wing)."""
    n = sides.facet_normal(1)
    x, y = VOICE["box_xy_mm"]
    o = kit.V(x, y, sides.wing_z(y)) - n * depth
    return kit.plane(o.toTuple(), (-n).toTuple(), (1, 0, 0))


def port_knockout():
    pl = _plane(SKIN_LEFT)
    return kit.prism(kit.hexagon(PORT_D / 2, rot=90.0), pl, SKIN)                # a corner up as the wing prints: no flat roof


def speaker_box():
    """(box, cavity cm3, speaker as a block), pitched with the wing. Open side up; prints far wall down."""
    pl = _plane(SKIN + VOICE["foam_mm"])
    w, h, d = VOICE["box_mm"]
    out = kit.prism(kit.chamfered_rect(w / 2, h / 2, 3.0), pl, d, ch_top=3.0)
    inner = kit.prism(kit.chamfered_rect(w / 2 - WALL, h / 2 - WALL, 2.3), pl, d - WALL)
    sl, sw, st = VOICE["speaker_mm"]
    spk = kit.prism(kit.chamfered_rect(sl / 2, sw / 2, 0.01), pl, st)
    box = out.cut(inner).cut(kit.cyl(pl.toWorldCoords((w / 2 - 3.0, 0, 6.0)).toTuple(), (1, 0, 0), 2.4, 6))      # the wire, glued shut
    return sides.pitched(box.clean()), (inner.Volume() - spk.Volume()) / 1000, sides.pitched(spk)


def buzzer_seat(x0, x1):
    """(ring on the inner face, blind holes from the inside)."""
    (d, _), (y, z) = VOICE["buzzer_mm"], VOICE["buzzer_yz_mm"]
    ring = kit.cyl((x1 - 0.01, y, z), (1, 0, 0), d + 2.8, 4.0).cut(kit.cyl((x1 - 1, y, z), (1, 0, 0), d + 0.4, 6))
    holes = []
    for k in range(7):
        r, a = (0.0 if k == 0 else 4.4), math.radians(60 * k + 30)
        holes.append(kit.cyl((x1 + 0.5, y + r * math.cos(a), z + r * math.sin(a)), (-1, 0, 0), 2.0, x1 - x0 - SKIN_LEFT + 0.5))
    return ring, holes


def references(x1):
    """The bought parts as blocks [measure]: for the interference check and the manual's pictures."""
    (bd, bl), (by, bz) = VOICE["buzzer_mm"], VOICE["buzzer_yz_mm"]
    (pw, ph, pt), (px, py) = VOICE["pam8403_mm"], VOICE["pam8403_xy_mm"]
    return {"ref_voice_speaker": speaker_box()[2],
            "ref_voice_buzzer": kit.cyl((x1, by, bz), (1, 0, 0), bd, bl),
            "pcb_voice_pam8403": kit.box(px - pw / 2, px + pw / 2, py - ph / 2, py + ph / 2, UP_Z0 - pt, UP_Z0)}
