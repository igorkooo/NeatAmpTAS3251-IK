"""Output LC filter pours: inductor input (OUTx, pin 1) and output (A+/A-/B+/B-, pin 2 -> caps -> CN2/CN3).

Each inductor position has two alternative footprints, an SMD XGL1712 (L7/L9/L11/L13, F.Cu pads 3.8 x 15.1 mm)
and a THT MA5172 (L8/L10/L12/L14, pins inside the SMD pads). Both pins of either part get F.Cu + B.Cu copper:

Pin 2 / filter output (A+ ... B-), F.Cu + B.Cu:
  * signal pads of the film caps sit at the outer edge of each leg, GND pads toward the middle, and the
    speaker connector pins sit inside that middle GND band; so each signal pour = a body over its leg + a
    7.5 mm finger (x 209.9..217.4) across the GND band to its connector pin and 0402 HF cap; + and -
    fingers are 0.6 mm apart so no GND sliver fills between them;
  * GND = one band per channel at lower priority; the signal pours cut it;
  * 8 vias per leg beside SMD pad 2 so B.Cu carries current also with the SMD inductor fitted.

Pin 1 / inductor input (OUTx), fed from U12 by the existing F.Cu OUTx_POUR zones:
  * F.Cu zone over SMD pad 1 and 2 mm right of it (x .. 176.2) holding 6 vias beside the pad;
  * B.Cu zone from the F.Cu feed to under the inductor (catches the THT pin 1), stitched to the F.Cu feed;
    for OUTA+/OUTB- that is the 2.7 mm x ~35 mm vertical strip at x 166.8..169.5 (vias every 3.5 mm).

All zones: solid pad connection, 0.25 mm clearance (Speaker netclass). Vias: Speaker 1.016/0.508.

Run with KiCad's Python (from KiCADv10/):
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/lc_filter_pours.py NeatAmp.kicad_pcb
"""
import sys
import pcbnew
from pourlib import apply

FULL = pcbnew.ZONE_CONNECTION_FULL
V = (1.016, 0.508)

ZONES = {
    # --- pin 2 -> caps -> connector (F.Cu + B.Cu) ---
    'LC_A+': ('A+', 'F,B', 2, [(179, 25), (225, 25), (225, 49.6), (217.4, 49.6), (217.4, 54.6), (220.6, 54.6),
                               (220.6, 60.3), (209.9, 60.3), (209.9, 49.6), (179, 49.6)], FULL),
    'LC_A-': ('A-', 'F,B', 2, [(179, 64.5), (187.5, 64.5), (187.5, 72.1), (209.9, 72.1), (209.9, 60.9),
                               (220.6, 60.9), (220.6, 67.3), (217.4, 67.3), (217.4, 72.1), (225, 72.1), (225, 88.0),
                               (179, 88.0)], FULL),
    'LC_B+': ('B+', 'F,B', 2, [(179, 89.0), (225, 89.0), (225, 104.9), (217.4, 104.9), (217.4, 109.7),
                               (220.6, 109.7), (220.6, 115.3), (209.9, 115.3), (209.9, 104.9), (187.5, 104.9),
                               (187.5, 111.2), (179, 111.2)], FULL),
    'LC_B-': ('B-', 'F,B', 2, [(179, 127.1), (209.9, 127.1), (209.9, 115.9), (220.6, 115.9), (220.6, 122.2),
                               (217.4, 122.2), (217.4, 127.1), (225, 127.1), (225, 151), (179, 151)], FULL),
    'LC_GND_A': ('GND', 'F,B', 1, [(187.5, 49.6), (225, 49.6), (225, 72.1), (187.5, 72.1)], FULL),
    'LC_GND_B': ('GND', 'F,B', 1, [(187.5, 104.9), (225, 104.9), (225, 127.1), (187.5, 127.1)], FULL),

    # --- pin 1 (inductor input), F.Cu: over SMD pad 1 + via column right of it ---
    'L_IN_A+_F': ('OUTA+', 'F', 10, [(170.3, 33.2), (176.2, 33.2), (176.2, 49.3), (170.3, 49.3)], FULL),
    'L_IN_A-_F': ('OUTA-', 'F', 10, [(170.0, 65.1), (176.2, 65.1), (176.2, 81.2), (170.0, 81.2)], FULL),
    'L_IN_B+_F': ('OUTB+', 'F', 10, [(170.7, 95.0), (176.2, 95.0), (176.2, 111.0), (170.7, 111.0)], FULL),
    'L_IN_B-_F': ('OUTB-', 'F', 10, [(170.1, 127.1), (176.2, 127.1), (176.2, 143.2), (170.1, 143.2)], FULL),

    # --- pin 1, B.Cu: from the F.Cu feed to under the inductor ---
    'L_IN_A+_B': ('OUTA+', 'B', 2, [(163.8, 30.0), (176.2, 30.0), (176.2, 50.5), (169.3, 50.5), (169.3, 81.6),
                                    (163.8, 81.6)], FULL),
    'L_IN_A-_B': ('OUTA-', 'B', 2, [(170.0, 62.0), (176.2, 62.0), (176.2, 88.0), (165.5, 88.0), (165.5, 84.8),
                                    (170.0, 84.8)], FULL),
    'L_IN_B+_B': ('OUTB+', 'B', 2, [(165.5, 88.6), (176.2, 88.6), (176.2, 111.0), (170.6, 111.0), (170.6, 91.2),
                                    (165.5, 91.2)], FULL),
    'L_IN_B-_B': ('OUTB-', 'B', 2, [(163.8, 94.0), (169.3, 94.0), (169.3, 126.6), (176.2, 126.6), (176.2, 146.0),
                                    (163.8, 146.0)], FULL),
}

VIAS = []
# pin 2: two columns beside SMD pad 2
for net, rows in {'A+': (37.5, 40.0, 42.5, 45.0), 'A-': (73.5, 76.0, 78.5, 81.0),
                  'B+': (95.0, 97.5, 100.0, 102.5), 'B-': (132.5, 135.0, 137.5, 140.0)}.items():
    VIAS += [(net, x, y) + V for y in rows for x in (187.4, 189.0)]
# pin 1: one column right of SMD pad 1
for net, rows in {'OUTA+': (35.0, 37.5, 40.0, 42.5, 45.0, 47.5), 'OUTA-': (67.0, 69.5, 72.0, 74.5, 77.0, 79.5),
                  'OUTB+': (97.0, 99.5, 102.0, 104.5, 107.0, 109.5),
                  'OUTB-': (129.0, 131.5, 134.0, 136.5, 139.0, 141.5)}.items():
    VIAS += [(net, 175.3, y) + V for y in rows]
# pin 1: stitching F.Cu feed <-> B.Cu
VIAS += [('OUTA+', 168.15, y) + V for y in (42.5, 46.0, 49.5, 53.0, 56.5, 60.0, 63.5, 67.0, 70.5, 74.0, 77.5, 81.0)]
VIAS += [('OUTA+', 165.0, 81.0) + V]
VIAS += [('OUTB-', 168.15, y) + V for y in (95.0, 98.5, 102.0, 105.5, 109.0, 112.5, 116.0, 119.5, 123.0, 126.5,
                                            130.0, 133.5, 137.0)]
VIAS += [('OUTB-', 165.0, 95.0) + V]
VIAS += [('OUTA-', x, y) + V for x, y in ((166.5, 86.3), (168.5, 86.3), (171.9, 82.0), (171.9, 84.5),
                                          (171.9, 87.0))]
VIAS += [('OUTB+', x, y) + V for x, y in ((166.5, 89.7), (168.5, 89.7), (172.5, 89.5), (172.5, 92.0),
                                          (172.5, 94.5))]

if __name__ == '__main__':
    apply(sys.argv[1], ZONES, VIAS)
