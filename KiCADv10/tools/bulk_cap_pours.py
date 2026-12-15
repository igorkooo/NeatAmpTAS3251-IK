"""PVDD bulk caps C54/C55 (2200 uF THT, pins at x 159): solid B.Cu pours + via rings into the planes.

Without this each pin reaches its plane only through 4 x 0.25 mm thermal spokes on inner copper
(PVDD on In2, GND on In1 / In2). Vias always join planes solidly, so a small solid B.Cu pour per pin
with 7 vias ~2.5 mm around it bypasses the spokes while the pins themselves stay solderable.
C55 GND had no In2 copper (In2 was empty below the PVDD zone, x 140..169, y 107..124.7):
GND_C55_IN2 fills that and joins the In2 GND below and to the right, so C55 GND reaches two planes.

Vias: Power netclass 1.016/0.508. Run with KiCad's Python (from KiCADv10/):
    .../python3 tools/bulk_cap_pours.py NeatAmp.kicad_pcb
"""
import sys
import pcbnew
from pourlib import apply

FULL = pcbnew.ZONE_CONNECTION_FULL
V = (1.016, 0.508)


def ring(net, cx, cy, s):
    """7 vias ~2.5 mm around a pin: left, right, two above, two below, and one on the far side."""
    return [(net, cx + dx, cy + dy) + V for dx, dy in
            ((-2.5, 0), (2.5, 0), (-1.8, -1.8), (1.8, -1.8), (-1.8, 1.8), (1.8, 1.8), (0, s))]


ZONES = {
    'C54_GND_B': ('GND', 'B', 2, [(152.5, 59.0), (163.0, 59.0), (163.0, 69.4), (152.5, 69.4)], FULL),
    'C54_PVDD_B': ('PVDD', 'B', 2, [(152.5, 70.4), (163.0, 70.4), (163.0, 79.6), (152.5, 79.6)], FULL),
    'C55_PVDD_B': ('PVDD', 'B', 2, [(152.5, 96.9), (163.0, 96.9), (163.0, 106.8), (152.5, 106.8)], FULL),
    'C55_GND_B': ('GND', 'B', 2, [(152.5, 107.8), (163.0, 107.8), (163.0, 118.0), (152.5, 118.0)], FULL),
    'GND_C55_IN2': ('GND', 'In2', 1, [(140.0, 106.0), (169.0, 106.0), (169.0, 125.5), (140.0, 125.5)],
                    pcbnew.ZONE_CONNECTION_THERMAL),
}

VIAS = []
# the 7th via goes on the side away from the other pin
for net, cx, cy, s in (('GND', 159.0, 66.22, -2.5), ('PVDD', 159.0, 73.72, 2.5),
                       ('PVDD', 159.0, 103.25, -2.5), ('GND', 159.0, 110.75, 2.5)):
    VIAS += ring(net, cx, cy, s)

if __name__ == '__main__':
    apply(sys.argv[1], ZONES, VIAS)
