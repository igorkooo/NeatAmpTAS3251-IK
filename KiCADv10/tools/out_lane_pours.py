"""Outlines of the two outer speaker-output lanes on F.Cu: OUTA+_POUR and OUTB-_POUR.

The lanes run from U12 pins 41 (OUTA+) / 34 (OUTB-) right to the A+ / B- risers at x 166.8-169.5
(see README "U12 output stage"). This script only rewrites the outline of those two existing zones,
by name; net, priority (A+ 5, B- 4), clearance and pad connection stay as set in the board.

Shape (B- is A+ mirrored about y 88.009, the centre line between the two channels):
  * neck at the pin: unchanged (y 85.45-86.104), limited by the 0.635 mm pin pitch, the BST_A- via
    at (137.95, 84.82) and the PVDD lane below;
  * widening: vertical at x 139.95 past the C72 BST pad, 45 deg chamfers round the SDOUT via
    (141.85, 82.35) and its vertical track, then 45 deg up to the lane body;
  * body 3.4 mm wide (y 79.0-82.4), like OUTA-/OUTB+, so both outputs of a channel have the same
    width (was 2.8 mm, y 79.6-82.4);
  * 45 deg chamfer (1.5 mm) in the inside corner where the body turns into the riser, and 1 mm on
    the outer corner of the riser foot.
The lower edge (toward the PVDD lane, which has a higher priority) and the riser are unchanged.

Run with KiCad's bundled python3, with the board closed in KiCad:
  .../KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 tools/out_lane_pours.py NeatAmp.kicad_pcb
then refill / DRC with kicad-cli (--refill-zones).
"""
import sys

import pcbnew

MIRROR_Y = 88.009  # A+ y + B- y = 176.018 (pins 41/34, lanes 85.45 / 90.568)

OUTA_PLUS = [
    (136.9, 85.45), (139.95, 85.45),           # neck top edge, under the BST_A- via
    (139.95, 83.75), (140.45, 83.25),          # past the C72 BST pad
    (142.0, 83.25), (142.6, 82.65),            # under / right of the SDOUT via
    (142.6, 80.45), (144.05, 79.0),            # beside the SDOUT track, 45 deg up to the body
    (165.3, 79.0), (166.8, 77.5),              # body top edge, chamfer into the riser
    (166.8, 40.0), (170.9, 40.0), (170.9, 48.0), (169.5, 48.0),   # riser (unchanged)
    (169.5, 81.4), (168.5, 82.4),              # riser foot, outer chamfer
    (147.5, 82.4), (140.6, 86.104), (136.9, 86.104),             # lower edge (unchanged)
]

OUTB_MINUS_RISER = [(166.8, 140.0), (170.7, 140.0), (170.7, 129.0), (169.5, 129.0)]  # unchanged


def mirror(pts):
    return [(x, round(2 * MIRROR_Y - y, 3)) for x, y in pts]


def outb_minus():
    # Mirror A+ except its riser: the B- riser goes down to L13/L14 and has its own end shape.
    head = mirror(OUTA_PLUS[:10])                 # neck .. chamfer into the riser
    tail = mirror(OUTA_PLUS[14:])                 # riser foot chamfer .. lower edge
    return head + OUTB_MINUS_RISER + tail


SHAPES = {'OUTA+_POUR': OUTA_PLUS, 'OUTB-_POUR': outb_minus()}


def main(path):
    b = pcbnew.LoadBoard(path)
    done = []
    for z in b.Zones():
        if z.GetZoneName() in SHAPES:
            pts = SHAPES[z.GetZoneName()]
            o = z.Outline()
            o.RemoveAllContours()
            o.NewOutline()
            for x, y in pts:
                o.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
            done.append(z.GetZoneName())
    assert sorted(done) == sorted(SHAPES), 'zones not found: %s' % (set(SHAPES) - set(done))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(path)
    print('outlines set:', ', '.join(done))


if __name__ == '__main__':
    main(sys.argv[1])
