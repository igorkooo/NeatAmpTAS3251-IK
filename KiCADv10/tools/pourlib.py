"""Shared helpers for the scripted pours (lc_filter_pours.py, bulk_cap_pours.py).

Zones are named; re-running a script first removes its zones (by name) and its vias (by exact position),
so the scripts can be edited and run again.
"""
import pcbnew

MM = pcbnew.FromMM
LAYER = {'F': pcbnew.F_Cu, 'B': pcbnew.B_Cu, 'In1': pcbnew.In1_Cu, 'In2': pcbnew.In2_Cu}


def apply(path, zones, vias):
    """zones: {name: (net, layers 'F,B', priority, [(x, y), ...], pad_connection[, spoke_mm])};
    vias: [(net, x, y, diameter, drill)]. Fills all zones and saves."""
    b = pcbnew.LoadBoard(path)
    nets = b.GetNetsByName()

    # collect first, then delete (Remove() while SWIG still iterates breaks the next GetTracks())
    pos = {(MM(x), MM(y)) for _, x, y, _, _ in vias}
    old = [t for t in b.GetTracks()
           if t.GetClass() == 'PCB_VIA' and (t.GetPosition().x, t.GetPosition().y) in pos]
    old += [z for z in b.Zones() if z.GetZoneName() in zones]
    for item in old:
        b.Delete(item)

    for name, (net, layers, prio, pts, conn, *spoke) in zones.items():
        ls = pcbnew.LSET()
        for l in layers.split(','):
            ls.AddLayer(LAYER[l])
        z = pcbnew.ZONE(b)
        z.SetLayerSet(ls)
        z.SetNet(nets[net])
        z.SetZoneName(name)
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(MM(0.25))
        z.SetMinThickness(MM(0.254))
        z.SetPadConnection(conn)
        z.SetThermalReliefGap(MM(0.25))
        z.SetThermalReliefSpokeWidth(MM(spoke[0] if spoke else 0.25))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for x, y in pts:
            o.Append(MM(x), MM(y))
        b.Add(z)

    for net, x, y, d, drill in vias:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetWidth(MM(d))
        v.SetDrill(MM(drill))
        v.SetNet(nets[net])
        b.Add(v)

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(path)
