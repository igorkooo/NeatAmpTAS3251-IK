"""CN1 (supply input, 5 A fuse F1) pin 2 = GND return of the whole board.

Before: pin 2 had only a 0.38 mm F.Cu track (R5 gate pull-down) and 4 x 0.25 mm thermal spokes on each of
In1/In2 GND, nothing on B.Cu. Now:
  * CN1_GND_B (B.Cu, solid): island around pin 2 out to CN6's GND pins (x 84.4..97.2), with 6 Power vias
    (1.016/0.508) ~2.5 mm around the pin into In1/In2 GND; no via on the left, toward CN1 pin 1 / CN1_P1_IN.
  * CN1_GND_F (F.Cu, 1.0 mm thermal spokes like CN1_P1_IN on pin 1, so the screw terminal still solders):
    free area right of pin 2 below R5/L1, merging with GND_CN6.
Pin 1 (CN1_P1) is left as is: short ~5 mm wide F.Cu pour to the SMD fuse F1 on 4 x 1.0 mm spokes.

Run with KiCad's Python (from KiCADv10/tools):  .../python3 cn1_gnd_pours.py ../NeatAmp.kicad_pcb
"""
import sys
import pcbnew
from pourlib import apply

V = (1.016, 0.508)
CX, CY = 86.84, 144.89  # CN1 pin 2

ZONES = {
    'CN1_GND_B': ('GND', 'B', 1, [(84.4, 137.5), (97.2, 137.5), (97.2, 150.5), (84.4, 150.5)],
                  pcbnew.ZONE_CONNECTION_FULL),
    'CN1_GND_F': ('GND', 'F', 2, [(84.6, 138.3), (92.6, 138.3), (92.6, 150.5), (84.6, 150.5)],
                  pcbnew.ZONE_CONNECTION_THERMAL, 1.0),
}

VIAS = [('GND', CX + dx, CY + dy) + V for dx, dy in
        ((2.5, 0), (-1.8, -1.8), (1.8, -1.8), (-1.8, 1.8), (1.8, 1.8), (0, -2.5))]

if __name__ == '__main__':
    apply(sys.argv[1], ZONES, VIAS)
