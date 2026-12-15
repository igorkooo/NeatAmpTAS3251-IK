"""Add F.Cu + B.Cu pours over the output LC filters (L7..L14 pin 2 -> C88..C103 -> CN2/CN3).

Per channel (A = top, B = bottom) the layout is the same:
  * signal pads of the film caps sit at the outer edge of each leg, GND pads toward the middle,
    and the speaker connector pins sit inside that middle GND band;
  * so each signal pour = a body over its leg + a ~7 mm finger (x 209.9..217.4) that crosses the
    GND band to its connector pin and the 0402 HF cap; + and - fingers are 0.6 mm apart so no GND
    sliver can fill between them;
  * GND = one band rectangle per channel at lower priority; the signal pours cut it.
All zones: solid pad connection, 0.25 mm clearance (Speaker netclass), both outer layers.
A row of stitching vias (Speaker via 1.016/0.508) sits beside each SMD inductor pad 2 so B.Cu
carries current also when the SMD inductor (XGL1712) is fitted instead of the THT one.

Run with KiCad's Python:  <KiCad.app>/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
    tools/lc_filter_pours.py NeatAmp.kicad_pcb
Re-running first deletes the zones/vias it made before (matched by zone name / via position).
"""
import sys
import pcbnew

MM = pcbnew.FromMM

ZONES = {
    # name: (net, priority, outline)
    'LC_A+': ('A+', 2, [(179, 25), (225, 25), (225, 49.6), (217.4, 49.6), (217.4, 54.6), (220.6, 54.6),
                        (220.6, 60.3), (209.9, 60.3), (209.9, 49.6), (179, 49.6)]),
    'LC_A-': ('A-', 2, [(179, 64.5), (187.5, 64.5), (187.5, 72.1), (209.9, 72.1), (209.9, 60.9), (220.6, 60.9),
                        (220.6, 67.3), (217.4, 67.3), (217.4, 72.1), (225, 72.1), (225, 88.0), (179, 88.0)]),
    'LC_B+': ('B+', 2, [(179, 89.0), (225, 89.0), (225, 104.9), (217.4, 104.9), (217.4, 109.7), (220.6, 109.7),
                        (220.6, 115.3), (209.9, 115.3), (209.9, 104.9), (187.5, 104.9), (187.5, 111.2),
                        (179, 111.2)]),
    'LC_B-': ('B-', 2, [(179, 127.1), (209.9, 127.1), (209.9, 115.9), (220.6, 115.9), (220.6, 122.2),
                        (217.4, 122.2), (217.4, 127.1), (225, 127.1), (225, 151), (179, 151)]),
    'LC_GND_A': ('GND', 1, [(187.5, 49.6), (225, 49.6), (225, 72.1), (187.5, 72.1)]),
    'LC_GND_B': ('GND', 1, [(187.5, 104.9), (225, 104.9), (225, 127.1), (187.5, 127.1)]),
}

VIA_COLS = (187.4, 189.0)
VIA_ROWS = {
    'A+': (37.5, 40.0, 42.5, 45.0),
    'A-': (73.5, 76.0, 78.5, 81.0),
    'B+': (95.0, 97.5, 100.0, 102.5),
    'B-': (132.5, 135.0, 137.5, 140.0),
}
VIA_D, VIA_DRILL = 1.016, 0.508


def main(path):
    b = pcbnew.LoadBoard(path)
    nets = b.GetNetsByName()

    for z in list(b.Zones()):
        if z.GetZoneName() in ZONES:
            b.Remove(z)
    want = {(MM(x), MM(y)) for rows in VIA_ROWS.values() for y in rows for x in VIA_COLS}
    for t in list(b.GetTracks()):
        if t.GetClass() == 'PCB_VIA' and (t.GetPosition().x, t.GetPosition().y) in want:
            b.Remove(t)

    layers = pcbnew.LSET()
    layers.AddLayer(pcbnew.F_Cu)
    layers.AddLayer(pcbnew.B_Cu)
    for name, (net, prio, pts) in ZONES.items():
        z = pcbnew.ZONE(b)
        z.SetLayerSet(layers)
        z.SetNet(nets[net])
        z.SetZoneName(name)
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(MM(0.25))
        z.SetMinThickness(MM(0.254))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for x, y in pts:
            o.Append(MM(x), MM(y))
        b.Add(z)

    for net, rows in VIA_ROWS.items():
        for y in rows:
            for x in VIA_COLS:
                v = pcbnew.PCB_VIA(b)
                v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetWidth(MM(VIA_D))
                v.SetDrill(MM(VIA_DRILL))
                v.SetNet(nets[net])
                b.Add(v)

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(path)


if __name__ == '__main__':
    main(sys.argv[1])
