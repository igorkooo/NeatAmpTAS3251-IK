"""PVDDLMQ link: bottom group (R4 / C5 / U1 input pour PVDDLMQ_U1_IN) -> top group (C24..C28 / U3 input pour).

U3 (LMQ66430, 5V_PVDD) draws < 1 A from PVDDLMQ (15 W out / 0.88 / 24 V = 0.7 A worst case; ~0.5 A at 35 V);
input ripple current stays in C24..C28. 1.016 mm (Power class) on 2 oz B.Cu is ~5x what IPC-2221 needs for 1 A at
10 degC rise; ~105 mm long, ~25 mOhm.

Path (found with a clearance-aware grid router over F.Cu / B.Cu / In2.Cu, then snapped to 45 deg):
  F.Cu  from inside PVDDLMQ_U1_IN (left end, x 99.5) up to via V1 (99.5, 115.8), left of the U2 LDO pours
  B.Cu  45 deg to (86.3, 102.6), straight up x = 86.3 left of the U4 buck B.Cu pour and left of the +5V B.Cu
        track end (88.4, 74.5) - In2 (3V3 trunk y 57..59) and B.Cu (+5V diagonal) block every way further right -
        along y = 59.2 above the U4 pour, 45 deg to (111.9, 44.0), up under C24 to via V2 (114.3, 36.0)
  V2 sits on the existing F.Cu track C24 pad 1 -> C25 pad 2 (between the pads, not in a pad).
Both vias: Power class 1.016 / 0.508, outside the In1 AGND pour.

Re-runnable: removes its own PVDDLMQ tracks/vias (matched by exact end points) before adding them again.
Run with KiCad's Python (from KiCADv10):  .../python3 tools/pvddlmq_link.py NeatAmp.kicad_pcb
"""
import sys
import pcbnew

NET = 'PVDDLMQ'
W = 1.016
V = (1.016, 0.508)
V1, V2 = (99.5, 115.8), (114.3, 36.0)
TRACKS = {
    'F': [(99.5, 120.3), V1],
    'B': [V1, (86.3, 102.6), (86.3, 59.2), (96.7, 59.2), (111.9, 44.0), (111.9, 38.4), V2],
}
VIAS = [V1, V2]

MM = pcbnew.FromMM
LAYER = {'F': pcbnew.F_Cu, 'B': pcbnew.B_Cu}


def pt(p):
    return (MM(p[0]), MM(p[1]))


def main(path):
    b = pcbnew.LoadBoard(path)
    net = b.GetNetsByName()[NET]

    segs = {(l, pt(a), pt(c)) for l, pts in TRACKS.items() for a, c in zip(pts, pts[1:])}
    segs |= {(l, c, a) for l, a, c in segs}
    vias = {pt(p) for p in VIAS}
    old = []
    for t in b.GetTracks():
        if t.GetNetname() != NET:
            continue
        if t.GetClass() == 'PCB_VIA':
            if (t.GetPosition().x, t.GetPosition().y) in vias:
                old.append(t)
        else:
            key = (t.GetLayer(), (t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y))
            if any(key == (LAYER[l], a, c) for l, a, c in segs):
                old.append(t)
    for item in old:
        b.Delete(item)

    for l, pts in TRACKS.items():
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(*pt(a)))
            t.SetEnd(pcbnew.VECTOR2I(*pt(c)))
            t.SetWidth(MM(W))
            t.SetLayer(LAYER[l])
            t.SetNet(net)
            b.Add(t)
    for p in VIAS:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(*pt(p)))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetWidth(MM(V[0]))
        v.SetDrill(MM(V[1]))
        v.SetNet(net)
        b.Add(v)

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(path)
    print('removed', len(old), 'added', sum(len(p) - 1 for p in TRACKS.values()), 'tracks +', len(VIAS), 'vias')


if __name__ == '__main__':
    main(sys.argv[1])
