"""GND pour on In2.Cu for the left (digital) part of the board: `GND_LEFT_IN2`.

Why: left of the TAS, In2 carried only the 3V3 lanes and the PVDD feed, so B.Cu signals there (I2C,
DSP_RESET/SELFBOOT, EN, IO10, U8 CKI/SDI, UART) had no near reference plane (In1 GND is 1.07 mm away
through the core). This zone gives B.Cu an adjacent GND plane.

Outline: x 61 .. 133, y 25 .. 126 (overlaps the In2 GND band at y >= 124.7 and GND_I2S_IN2 at x >= 133,
so they fill as one copper area), minus the In1 AGND zone grown by 1 mm. That keeps digital GND out
from under the AGND area, as the 3V3 lanes do.
Priority 1: every other In2 zone (3V3_LANE_* 11..30, PVDD 4..10) has a higher priority, so they keep
their copper and this zone clears round them. Islands with no GND connection are removed.

Re-runnable: removes its zone (by name) and its stitching vias (by exact position) first.
Run with KiCad's bundled python3, with the board closed in KiCad:
  .../KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 tools/in2_gnd_pour.py NeatAmp.kicad_pcb
"""
import sys

import pcbnew

from pourlib import MM, apply

NAME = 'GND_LEFT_IN2'
BOX = [(61.0, 25.0), (133.0, 25.0), (133.0, 126.0), (61.0, 126.0)]
AGND_MARGIN = 1.0

# GND stitching vias (0.82/0.3) where the pour would otherwise be an island or poorly tied to In1.
VIAS = [
]


def outline(path):
    b = pcbnew.LoadBoard(path)
    agnd = [z for z in b.Zones() if z.GetNetname() == 'AGND' and z.IsOnLayer(pcbnew.In1_Cu)]
    box = pcbnew.SHAPE_POLY_SET()
    box.NewOutline()
    for x, y in BOX:
        box.Append(MM(x), MM(y))
    for z in agnd:
        cut = z.Outline().CloneDropTriangulation()
        cut.Inflate(MM(AGND_MARGIN), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, MM(0.05))
        box.BooleanSubtract(cut)
    box.Simplify()
    assert box.OutlineCount() == 1 and box.HoleCount(0) == 0, 'outline is not one simple polygon'
    o = box.Outline(0)
    return [(pcbnew.ToMM(o.CPoint(i).x), pcbnew.ToMM(o.CPoint(i).y)) for i in range(o.PointCount())]


def main(path):
    pts = outline(path)
    apply(path, {NAME: ('GND', 'In2', 1, pts, pcbnew.ZONE_CONNECTION_THERMAL)},
          [('GND', x, y, 0.82, 0.3) for x, y in VIAS])
    print('%s: %d outline points, %d stitching vias' % (NAME, len(pts), len(VIAS)))


if __name__ == '__main__':
    main(sys.argv[1])
