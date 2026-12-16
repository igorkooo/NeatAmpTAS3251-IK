"""U12 (TAS3251) left pin row: placement + routing of the DAC -> RC filter -> DC block -> INA/INB chain
and of the support parts on pins 5-21 (charge pump, 3.3V, DVDD_REG, GVDD, OC/FREQ/OSC, DVDD).

Usage (KiCad closed, or on a copy):
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        tools/tas_left_layout.py NeatAmp.kicad_pcb

Re-runnable: before routing it deletes the F.Cu tracks/vias of the nets it owns inside the work box
(x 108..126.3, y 62..96) and the listed old vias; tracks under/right of the U12 pads are not touched.

Signal plan (pin numbers of U12, left row, x = 126.76):
  DAC_OUT  pins 1-4 (B+, B-, A-, A+) leave outward as a staircase (verticals x 125.3/124.8/124.3/123.8)
           up to R23-R26 (499R) at x 122, rows y 71.1 (B+), 72.6 (B-), 74.1 (A-), 75.6 (A+)
           (block moved 2.5 mm closer to the pins by hand on 2026-12-16).
  DAC_FILT rows -> C56/C63 (1 nF diff) at x 120 -> left; each row has its 100k (R27-R30) hanging off it
           with an AGND via, then turns down: A+ x 117.7, A- x 114.45, B- x 112.7, B+ x 111.225.
  DC block A: C57 (A+) / C58 (A-) vertical, pad 1 on top, bottoms -> INA+ y 85.15 / INA- y 85.78 -> pins 15/16.
  DC block B: C60 (B+) horizontal straddles the B- column (B- runs between its pads), C59 (B-) below it;
           this swaps the pair order planar, so INB+ (y 93.5) / INB- (y 94.15) reach pins 25/26 without vias.
           The INB pair drops 45 deg right after the pins to get under the pin 17-21 parts and their vias.
  Pins 17-21 (OC_ADJ, FREQ_ADJ, OSC_IOM, OSC_IOP, DVDD): staircase of vertical parts R36, R38, R39, R40, C78
           between the INA and INB corridors; R39/R40 outputs drop to B.Cu vias (route to CN13 later).
  Pins 5-12: C65/C66 (CPVSS), C64 (CN-CP, horizontal), C67 (3.3V), C71 (DVDD_REG), C69 + C21 (GVDD) and the
           GVDD via moved to (123.45, 84.15) with a short In2 stub to the existing In2 12V_GVDD track.
GND/AGND vias are placed per part; the In1 AGND island outline (AGND_OUTLINE) follows this placement.
TP23 is deleted (removed from the schematic); C20 (B.Cu GVDD bulk) sits below the INB pair on GND.
"""
import sys
import pcbnew

MM = pcbnew.FromMM
TOMM = pcbnew.ToMM

BOX = (108.0, 126.8, 62.0, 98.0)

OWN_NETS = ['/Amplifier/DAC_OUTA+', '/Amplifier/DAC_OUTA-', '/Amplifier/DAC_OUTB+', '/Amplifier/DAC_OUTB-',
            '/Amplifier/DAC_FILTA+', '/Amplifier/DAC_FILTA-', '/Amplifier/DAC_FILTB+', '/Amplifier/DAC_FILTB-',
            'INA+', 'INA-', 'INB+', 'INB-',
            '/Amplifier/U12_CPVSS', 'Net-(U12-CN)', '/Amplifier/U12_CP', 'Net-(U12-DVDD_REG)',
            '/Amplifier/U12_OC_ADJ', '/Amplifier/U12_FREQ_ADJ', '/Amplifier/U12_OSC_IOM', '/Amplifier/U12_OSC_IOP',
            '/Amplifier/U12_DVDD', 'Net-(CN13-Pin_1)', 'Net-(CN13-Pin_3)',
            'GND', 'AGND', '3.3V', '12V_GVDD']
# shared nets: only these F.Cu segments/vias inside the box are ours (the rest of their routing stays)
SHARED = {'GND', '3.3V', '12V_GVDD'}
SHARED_BOX = (117.0, 126.8, 62.0, 93.5)       # tracks of shared nets fully inside this box are replaced
# vias outside the clear boxes that this script owns (earlier and current C20 vias): deleted before re-adding
OLD_VIAS = {('12V_GVDD', 116.0, 88.3), ('GND', 117.3, 91.4), ('12V_GVDD', 117.1, 97.3), ('GND', 122.0, 95.9)}
KEEP_VIAS = {('3.3V', 121.40, 81.30)}           # C68 (B.Cu) 3.3V feed into the In2 lane
IN_BOX = (110.0, 123.1, 80.0, 98.5)             # In2 12V_GVDD feed and C20 B.Cu stubs

# ---------------------------------------------------------------- placement
# ref: (x, y, {pad: side}) ; side = where that pad must end up relative to the part centre
PLACE = {
    # DAC series R (pad 1 = FILT on the left, pad 2 = DAC_OUT on the right)
    'R23': (122.00, 71.10, {'1': 'left'}),
    'R24': (122.00, 72.60, {'1': 'left'}),
    'R25': (122.00, 74.10, {'1': 'left'}),
    'R26': (122.00, 75.60, {'1': 'left'}),
    # 1 nF differential
    'C56': (119.95, 71.85, {'2': 'top'}),      # pad 2 FILTB+ (row 71.1), pad 1 FILTB- (row 72.6)
    'C63': (120.00, 74.85, {'1': 'top'}),      # pad 1 FILTA- (row 74.1), pad 2 FILTA+ (row 75.6)
    # 100k to AGND, hanging off their rows (pad 2 = FILT on the row side)
    'R30': (115.00, 70.325, {'2': 'bottom'}),  # B+ row 71.1, hangs up
    'R29': (113.275, 73.375, {'2': 'top'}),    # B- row 72.6, hangs down between the B- and A- columns
    'R28': (115.80, 74.875, {'2': 'top'}),     # A- row 74.1
    'R27': (118.40, 76.375, {'2': 'top'}),     # A+ row 75.6
    # DC block, channel A: vertical, pad 1 (FILT) on top
    'C57': (117.40, 82.93, {'1': 'top'}),
    'C58': (114.15, 82.93, {'1': 'top'}),
    # DC block, channel B: horizontal, pad 1 (FILT) on the left
    'C60': (112.40, 92.40, {'1': 'left'}),     # straddles the B- column
    'C59': (113.875, 95.80, {'1': 'left'}),
    # charge pump / supplies on pins 5-12
    'C65': (121.70, 77.60, {'2': 'right'}),    # CPVSS 100n
    'C66': (121.20, 78.80, {'2': 'right'}),    # CPVSS 1u
    'C64': (124.225, 79.75, {'1': 'right'}),   # CN right (pin 6), CP left (pin 8)
    'C67': (123.50, 81.45, {'2': 'right'}),    # 3.3V right (pin 9), GND left
    'C71': (120.50, 82.70, {'2': 'right'}),    # DVDD_REG right (pin 11), GND left
    'C69': (124.80, 83.80, {'2': 'top'}),      # GVDD top (pin 12), GND bottom (pin 13)
    'C21': (121.60, 84.25, {'1': 'right'}),    # GVDD right (next to the GVDD via), GND left
    'C20': (119.80, 96.40, {'1': 'left'}),     # B.Cu GVDD bulk on the In2 GVDD feed, GND side (below INB)
    # pins 17-21 staircase (vertical, signal pad on top)
    'R36': (118.05, 87.23, {'2': 'top'}),      # OC_ADJ 27k (0402)
    'R38': (119.30, 88.125, {'2': 'top'}),     # FREQ_ADJ 10k
    'R39': (120.80, 88.765, {'2': 'top'}),     # OSC_IOM 22R
    'R40': (122.30, 89.395, {'2': 'top'}),     # OSC_IOP 22R
    'C78': (123.80, 89.875, {'2': 'top'}),     # DVDD 1u
    'TP21': (117.40, 90.20, {}),
    'TP8': (109.60, 72.00, {}),
}

SIDE = {'left': (-1, 0), 'right': (1, 0), 'top': (0, -1), 'bottom': (0, 1)}


def place(b):
    for ref, (x, y, want) in PLACE.items():
        f = b.FindFootprintByReference(ref)
        f.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        for rot in (0, 90, 180, 270):
            f.SetOrientationDegrees(rot)
            ok = True
            for pad, side in want.items():
                p = [q for q in f.Pads() if q.GetNumber() == pad][0].GetPosition()
                dx, dy = TOMM(p.x) - x, TOMM(p.y) - y
                sx, sy = SIDE[side]
                if dx * sx + dy * sy < 0.3:
                    ok = False
            if ok:
                break
        else:
            raise SystemExit('no orientation for %s' % ref)


def padxy(b, ref, num):
    f = b.FindFootprintByReference(ref)
    p = [q for q in f.Pads() if q.GetNumber() == num][0].GetPosition()
    return round(TOMM(p.x), 4), round(TOMM(p.y), 4)


# ---------------------------------------------------------------- routing
def route(b):
    nets = b.GetNetsByName()
    P = lambda r, n: padxy(b, r, n)
    U = lambda n: P('U12', str(n))
    out = []   # (net, layer, width, [points]) and ('via', net, x, y)

    def T(net, pts, w=0.25, layer='F'):
        out.append((net, layer, w, pts))

    def V(net, x, y):
        out.append(('via', net, x, y))

    A = '/Amplifier/'
    # DAC_OUT staircase: pin -> (v+c, yp) -> (v, yp-c) -> (v, yr+c) -> (v-c, yr) -> R pad 2
    c = 0.3
    for pin, net, v, rref in [(1, A + 'DAC_OUTB+', 125.30, 'R23'), (2, A + 'DAC_OUTB-', 124.80, 'R24'),
                              (3, A + 'DAC_OUTA-', 124.30, 'R25'), (4, A + 'DAC_OUTA+', 123.80, 'R26')]:
        xp, yp = U(pin)
        xr, yr = P(rref, '2')
        T(net, [(xp, yp), (v + c, yp), (v, yp - c), (v, yr + c), (v - c, yr), (xr, yr)])

    # DAC_FILT rows: R pad 1 -> C pad -> 100k -> turn down to the DC block
    # B+ : row 68.6 -> x 111.225 -> down to C60 pad 1
    def row(net, rref, cref, cpad, xcol, ycap, bleed, bleed_pad):
        xr, yr = P(rref, '1')
        T(net, [(xr, yr), (xcol + c, yr), (xcol, yr + c), (xcol, ycap)])
        cx, cy = P(cref, cpad)
        T(net, [(cx, cy), (cx, yr)] if abs(cy - yr) > 0.01 else [(cx, cy), (cx + 0.01, cy)])
        bx, by = P(bleed, bleed_pad)
        T(net, [(bx, by), (bx, yr)])

    c60 = P('C60', '1'); c59 = P('C59', '1'); c58 = P('C58', '1'); c57 = P('C57', '1')
    row(A + 'DAC_FILTB+', 'R23', 'C56', '2', c60[0], c60[1], 'R30', '2')
    row(A + 'DAC_FILTB-', 'R24', 'C56', '1', c59[0], c59[1], 'R29', '2')
    row(A + 'DAC_FILTA-', 'R25', 'C63', '1', c58[0], c58[1], 'R28', '2')
    row(A + 'DAC_FILTA+', 'R26', 'C63', '2', c57[0], c57[1], 'R27', '2')
    # 100k AGND ends -> AGND vias
    for ref, (vx, vy) in [('R30', (116.20, 69.30)), ('R29', (113.275, 75.35)),
                          ('R28', (115.80, 76.80)), ('R27', (118.40, 78.30))]:
        x, y = P(ref, '1')
        T('AGND', [(x, y), (vx, vy)], 0.3)
        V('AGND', vx, vy)
    tp = P('TP8', '1')
    T('AGND', [tp, (tp[0], tp[1] + 1.3)], 0.3)
    V('AGND', tp[0], tp[1] + 1.3)

    # INA: C57 pad 2 -> y 85.15 -> pin 15 ; C58 pad 2 -> y 85.78 -> pin 16
    x, y = P('C57', '2'); xp, yp = U(15)
    T('INA+', [(x, y), (x + (yp - y), yp), (xp, yp)])
    x, y = P('C58', '2'); xp, yp = U(16)
    T('INA-', [(x, y), (x + (yp - y), yp), (xp, yp)])

    # INB: C60 pad 2 (y 92.4) -> right past C59 pad 2 -> y 93.5 -> 45 deg up -> pin 25
    x, y = P('C60', '2'); xp, yp = U(25)
    T('INB+', [(x, y), (116.25, y), (116.25 + (93.5 - y), 93.5), (122.9, 93.5), (124.9, 91.5), (xp, yp)])
    x, y = P('C59', '2'); xp, yp = U(26)
    T('INB-', [(x, y), (x + 0.65, y), (x + 0.65 + (y - 94.15), 94.15), (123.23, 94.15), (125.25, 92.13), (xp, yp)])

    # charge pump
    xp, yp = U(5); x, y = P('C66', '2')
    T(A + 'U12_CPVSS', [(xp, yp), (x, y)])
    T(A + 'U12_CPVSS', [P('C65', '2'), (P('C65', '2')[0], y - 0.3), (x, y)])
    T('GND', [P('C65', '1'), (120.0, 77.6)], 0.3)
    T('GND', [P('C66', '1'), (120.0, 77.6)], 0.3)
    V('GND', 120.0, 77.6)
    xp, yp = U(6); x, y = P('C64', '1')
    T('Net-(U12-CN)', [(xp, yp), (x + 0.3, yp), (x, y)])
    xp, yp = U(8); x, y = P('C64', '2')
    T(A + 'U12_CP', [(xp, yp), (125.0, yp), (124.9, 80.6), (x, 80.6), (x, y)])
    # 3.3V pin 9 -> C67 ; C67 GND -> via
    xp, yp = U(9); x, y = P('C67', '2')
    T('3.3V', [(xp, yp), (x, yp), (x, y)], 0.3)
    x, y = P('C67', '1')
    T('GND', [(x, y), (122.20, 80.35)], 0.3)
    V('GND', 122.20, 80.35)
    # DVDD_REG pin 11 -> C71 ; C71 GND + C21 GND -> via
    xp, yp = U(11); x, y = P('C71', '2')
    T('Net-(U12-DVDD_REG)', [(xp, yp), (x, yp), (x, y)])
    g1 = P('C71', '1'); g2 = P('C21', '2')
    T('GND', [g1, (119.60, 83.70), g2], 0.3)
    V('GND', 119.60, 83.70)
    # GVDD pin 12 -> C69 -> via (123.45, 84.15) -> C21
    xp, yp = U(12); x, y = P('C69', '2')
    T('12V_GVDD', [(xp, yp), (x + 0.3, yp), (x, y)], 0.38)
    T('12V_GVDD', [(x, y), (123.75, y), (123.45, 84.15)], 0.38)
    T('12V_GVDD', [(123.45, 84.15), P('C21', '1')], 0.38)
    V('12V_GVDD', 123.45, 84.15)
    # In2 feed moved off x 123 (the pin 17-21 parts need vias there): via (123,97.3) -> x 116 -> y 85.3 -> GVDD via
    T('12V_GVDD', [(123.00, 97.30), (116.00, 97.30), (116.00, 85.30), (122.65, 85.30), (123.45, 84.50), (123.45, 84.15)],
      1.016, 'In2')
    # C20 (B.Cu bulk) on the feed, outside the AGND area
    V('12V_GVDD', 117.10, 97.30)
    T('12V_GVDD', [(117.10, 97.30), P('C20', '1')], 1.016, 'B')
    V('GND', 122.00, 95.90)
    T('GND', [(122.00, 95.90), P('C20', '2')], 1.016, 'B')
    # C69 GND -> pin 13
    xp, yp = U(13); x, y = P('C69', '1')
    T('GND', [(x, y), (x + 0.3, yp + 0.1), (xp, yp)], 0.3)

    # pins 17-21 staircase
    for pin, net, ref in [(17, A + 'U12_OC_ADJ', 'R36'), (18, A + 'U12_FREQ_ADJ', 'R38'),
                          (19, A + 'U12_OSC_IOM', 'R39'), (20, A + 'U12_OSC_IOP', 'R40'),
                          (21, A + 'U12_DVDD', 'C78')]:
        xp, yp = U(pin); x, y = P(ref, '2')
        T(net, [(xp, yp), (x, yp), (x, y)])
    T(A + 'U12_OC_ADJ', [P('R36', '2'), (117.73, 86.72), (117.265, 87.185), (117.265, 90.065), P('TP21', '1')])
    T('GND', [P('R36', '1'), (118.05, 88.80)], 0.3); V('GND', 118.05, 88.80)
    T('GND', [P('R38', '1'), (119.30, 90.20)], 0.3); V('GND', 119.30, 90.20)
    T('GND', [P('C78', '1'), (123.40, 91.70)], 0.3); V('GND', 123.40, 91.70)
    T('Net-(CN13-Pin_1)', [P('R39', '1'), (120.50, 91.90)]); V('Net-(CN13-Pin_1)', 120.50, 91.90)
    T('Net-(CN13-Pin_3)', [P('R40', '1'), (121.90, 92.50)]); V('Net-(CN13-Pin_3)', 121.90, 92.50)
    return out


# In1 AGND island (priority 1 over the In1 GND plane; joined to GND only through R49).
# Left of U12 it now follows the new placement: AGND under the DAC staircase, RC filter, FILT columns and
# C57-C60 (the boundary parts); GND under the pin 5-21 parts and their vias. INA crosses the edge at
# x 118.9, INB at x 116.2, each once and straight. The right-hand part (pins 55/56, U5, R49) is unchanged.
AGND_OUTLINE = [(108.5, 65.4), (125.3, 65.4), (125.3, 70.0), (135.2, 70.0), (135.2, 62.5), (141.1, 62.5),
                (141.1, 69.5), (145.6, 69.5), (145.6, 78.0), (142.0, 78.0), (142.0, 77.3), (134.8, 77.3),
                (134.8, 78.48), (123.4, 78.48), (123.4, 76.9), (119.3, 76.9), (119.3, 82.6), (118.9, 82.6),
                (118.9, 86.6), (116.2, 86.6), (116.2, 98.0), (108.5, 98.0)]


def agnd_zone(b):
    z = [z for z in b.Zones() if z.GetZoneName() == 'AGND' and z.GetLayer() == pcbnew.In1_Cu][0]
    o = z.Outline()
    o.RemoveAllContours()
    o.NewOutline()
    for x, y in AGND_OUTLINE:
        o.Append(MM(x), MM(y))


def clear(b):
    nets = set(OWN_NETS)
    x0, x1, y0, y1 = BOX
    sx0, sx1, sy0, sy1 = SHARED_BOX

    def inside(p, bx):
        return bx[0] <= TOMM(p.x) <= bx[1] and bx[2] <= TOMM(p.y) <= bx[3]
    dead = []
    for t in b.GetTracks():
        n = t.GetNetname()
        if n not in nets:
            continue
        box = SHARED_BOX if n in SHARED else BOX
        if t.GetClass() == 'PCB_VIA':
            p = t.GetPosition()
            if (n, round(TOMM(p.x), 2), round(TOMM(p.y), 2)) in KEEP_VIAS:
                continue
            # vias of the own (non-shared) nets left of the U12 pad row, shared-net vias in the shared box
            if (n, round(TOMM(p.x), 2), round(TOMM(p.y), 2)) in OLD_VIAS:
                dead.append(t)
            elif inside(p, box) and TOMM(p.x) < 126.0 and \
                    (n, round(TOMM(p.x), 2), round(TOMM(p.y), 2)) != ('12V_GVDD', 123.0, 97.3):
                dead.append(t)
        elif t.GetLayer() != pcbnew.F_Cu:
            # inner/bottom: only the 12V_GVDD feed (In2, x <= 123) and the C20 B.Cu stubs are ours
            if n in ('12V_GVDD', 'GND') and inside(t.GetStart(), IN_BOX) and inside(t.GetEnd(), IN_BOX) and \
                    (t.GetLayer() == pcbnew.In2_Cu and n == '12V_GVDD' or t.GetLayer() == pcbnew.B_Cu and
                     max(TOMM(t.GetStart().x), TOMM(t.GetEnd().x)) < 122.5):
                dead.append(t)
        else:
            if inside(t.GetStart(), box) and inside(t.GetEnd(), box) and \
                    min(TOMM(t.GetStart().x), TOMM(t.GetEnd().x)) < 126.70:
                # keep U12 inward stubs (start at the pad centre and go right)
                if max(TOMM(t.GetStart().x), TOMM(t.GetEnd().x)) > 126.80:
                    continue
                dead.append(t)
    for t in dead:
        b.Delete(t)
    return len(dead)


def build(b, items):
    nets = b.GetNetsByName()
    lay = {'F': pcbnew.F_Cu, 'B': pcbnew.B_Cu, 'In2': pcbnew.In2_Cu}
    n = 0
    for it in items:
        if it[0] == 'via':
            _, net, x, y = it
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetWidth(MM(0.82)); v.SetDrill(MM(0.3))
            v.SetNet(nets[net]); b.Add(v)
            continue
        net, layer, w, pts = it
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if abs(xa - xb) < 1e-4 and abs(ya - yb) < 1e-4:
                continue
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(MM(xa), MM(ya))); t.SetEnd(pcbnew.VECTOR2I(MM(xb), MM(yb)))
            t.SetWidth(MM(w)); t.SetLayer(lay[layer]); t.SetNet(nets[net]); b.Add(t); n += 1
    return n


if __name__ == '__main__':
    path = sys.argv[1]
    b = pcbnew.LoadBoard(path)
    tp = b.FindFootprintByReference('TP23')     # removed from the schematic (probe C78 instead)
    if tp:
        b.Delete(tp)
    place(b)
    print('removed', clear(b), 'items')
    print('added', build(b, route(b)), 'segments')
    agnd_zone(b)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(path)
