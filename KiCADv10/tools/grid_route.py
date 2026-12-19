"""Small 2-layer grid router (F.Cu/B.Cu) that adds tracks for the given nets and touches nothing else.

Use it where Freerouting makes a mess of a dense board: it routes one net at a time with A* on a
fine grid, with a cost for vias and for turns, so the result is short and straight. All existing
copper stays; each routed net becomes an obstacle for the next one.

Obstacles (for a track centre, inflated by clearance + half the track width + a grid margin):
  * pads, tracks and vias of other nets on F.Cu/B.Cu;
  * filled zones of other nets on F.Cu/B.Cu (the buck GND pours: routing through them would
    cut them), unless --cross-zones;
  * the board outline (copper-to-edge clearance from the project);
  * --block x1,y1,x2,y2[,F|B|V] rectangles, to steer a route (F/B: that layer and vias; V: vias
    only, e.g. under a QFN body).
A via may go where its pad clears every copper layer, In1/In2 tracks and pads included (the In1/In2
planes refill around it).

Run with KiCad's bundled python3, with the board closed in KiCad:
  .../Versions/Current/bin/python3 tools/grid_route.py [options] IN.kicad_pcb OUT.kicad_pcb NET...
Options: --grid 0.1 --width 0.2 --clearance 0.15 --via 0.6:0.3 --via-cost 3.0 (mm of track a via
is worth) --turn-cost 0.3 --margin 6 (search window around the net, mm) --block ... --cross-zones
--dump FILE.png [--dump-window x1,y1,x2,y2 --dump-scale N]: after routing, write the free-space map (white free, red F.Cu blocked, blue B.Cu
blocked, black both; 1 px per grid cell)
Nets are routed in the order given. --orders N also tries up to N-1 shuffled orders and keeps
the one that completes the most nets at the lowest cost (length + via cost); it stops at the first
complete one after --orders-min tries. Then check with: kicad-cli pcb drc --refill-zones OUT
"""
import heapq
import json
import math
import os
import sys

import pcbnew

MM = pcbnew.ToMM
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
SQ2 = math.sqrt(2)


def seg_dist2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx, qy = ax + t * dx - px, ay + t * dy - py
    return qx * qx + qy * qy


def poly_contains(px, py, pts):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def polyset_outlines(ps):
    out = []
    for i in range(ps.OutlineCount()):
        chains = [ps.Outline(i)] + [ps.Hole(i, h) for h in range(ps.HoleCount(i))]
        for k, ch in enumerate(chains):
            pts = [(MM(ch.CPoint(j).x), MM(ch.CPoint(j).y)) for j in range(ch.PointCount())]
            out.append((pts, k > 0))
    return out


class Grid:
    def __init__(self, board, g):
        bb = board.GetBoardEdgesBoundingBox()
        self.g = g
        self.x0, self.y0 = MM(bb.GetLeft()), MM(bb.GetTop())
        self.nx = int((MM(bb.GetRight()) - self.x0) / g) + 2
        self.ny = int((MM(bb.GetBottom()) - self.y0) / g) + 2
        n = self.nx * self.ny
        # occupancy per routing layer: 0 free, net code if only that net, -1 blocked for everyone
        self.occ = [[0] * n, [0] * n]
        self.vocc = [0] * n

    def xy(self, i, j):
        return self.x0 + i * self.g, self.y0 + j * self.g

    def cell(self, x, y):
        return int(round((x - self.x0) / self.g)), int(round((y - self.y0) / self.g))

    def mark(self, arr, i, j, net):
        k = j * self.nx + i
        v = arr[k]
        if v == 0:
            arr[k] = net
        elif v != net:
            arr[k] = -1

    def window(self, xmin, ymin, xmax, ymax):
        i0, j0 = self.cell(xmin, ymin)
        i1, j1 = self.cell(xmax, ymax)
        return max(0, i0 - 1), max(0, j0 - 1), min(self.nx - 1, i1 + 1), min(self.ny - 1, j1 + 1)

    def paint_capsule(self, arr, ax, ay, bx, by, r, net):
        i0, j0, i1, j1 = self.window(min(ax, bx) - r, min(ay, by) - r, max(ax, bx) + r, max(ay, by) + r)
        r2 = r * r
        for j in range(j0, j1 + 1):
            y = self.y0 + j * self.g
            for i in range(i0, i1 + 1):
                if seg_dist2(self.x0 + i * self.g, y, ax, ay, bx, by) <= r2:
                    self.mark(arr, i, j, net)

    def paint_poly(self, arr, pts, r, net):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        i0, j0, i1, j1 = self.window(min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r)
        r2 = r * r
        edges = list(zip(pts, pts[1:] + pts[:1]))
        for j in range(j0, j1 + 1):
            y = self.y0 + j * self.g
            for i in range(i0, i1 + 1):
                x = self.x0 + i * self.g
                if poly_contains(x, y, pts) or any(seg_dist2(x, y, a[0], a[1], b[0], b[1]) <= r2 for a, b in edges):
                    self.mark(arr, i, j, net)


def pad_poly(pad, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(ps, layer, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
    return [p for p, hole in polyset_outlines(ps) if not hole]


def main():
    args = sys.argv[1:]
    opt = dict(orders=1, orders_min=1, dump='', dump_window='', dump_scale=1.0,grid=0.1, width=0.2, clearance=0.15, via='0.6:0.3', via_cost=3.0, turn_cost=0.3, margin=6.0)
    blocks, cross_zones = [], False
    while args and args[0].startswith('--'):
        k = args[0][2:].replace('-', '_')
        if k == 'cross_zones':
            cross_zones = True
            args = args[1:]
            continue
        v = args[1]
        args = args[2:]
        if k == 'block':
            p = v.split(',')
            blocks.append((tuple(float(x) for x in p[:4]), p[4] if len(p) > 4 else None))
        elif k in opt:
            opt[k] = v if k in ('via', 'dump', 'dump_window') else float(v)
        else:
            sys.exit('unknown option --' + k)
    src, out, nets = args[0], args[1], args[2:]
    g, w, clr = opt['grid'], opt['width'], opt['clearance']
    vd, vh = (float(x) for x in opt['via'].split(':'))
    margin_g = 0.03  # grid error allowance
    rt = clr + w / 2 + margin_g      # track centre to other copper
    rv = clr + vd / 2 + margin_g     # via centre to other copper
    pro = json.load(open(os.path.splitext(src)[0] + '.kicad_pro'))
    edge_clr = pro['board']['design_settings']['rules']['min_copper_edge_clearance']

    board = pcbnew.LoadBoard(src)
    G = Grid(board, g)
    L = [pcbnew.F_Cu, pcbnew.B_Cu]
    copper = [l for l in range(pcbnew.PCB_LAYER_ID_COUNT) if pcbnew.IsCopperLayer(l) and board.IsLayerEnabled(l)]
    codes = {}
    for n in nets:
        ni = board.FindNet(n)
        if not ni:
            sys.exit('unknown net: ' + n)
        codes[n] = ni.GetNetCode()

    def code_of(item):
        c = item.GetNetCode()
        return c if c > 0 else -1

    # board outline: outside cells and the edge band are blocked for tracks and vias
    outline = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outline, False)
    chains = polyset_outlines(outline)
    edges = [(a, b) for pts, hole in chains for a, b in zip(pts, pts[1:] + pts[:1])]
    for j in range(G.ny):
        y = G.y0 + j * g
        xs = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                    for a, b in edges if (a[1] > y) != (b[1] > y))
        for i in range(G.nx):
            x = G.x0 + i * g
            if sum(1 for v in xs if v < x) % 2 == 0:     # even-odd: outside the board or in a cut-out
                for a in (G.occ[0], G.occ[1], G.vocc):
                    a[j * G.nx + i] = -1
    for pts, hole in chains:
        for a, b in zip(pts, pts[1:] + pts[:1]):
            for arr, r in ((G.occ[0], edge_clr + w / 2 + margin_g), (G.occ[1], edge_clr + w / 2 + margin_g),
                           (G.vocc, edge_clr + vd / 2 + margin_g)):
                G.paint_capsule(arr, a[0], a[1], b[0], b[1], r, -1)

    def paint_item(item, li, r_add, arr, net):
        layer = copper[li] if arr is G.vocc else L[li]
        if isinstance(item, pcbnew.PAD):
            for pts in pad_poly(item, layer):
                G.paint_poly(arr, pts, r_add, net)
        elif item.GetClass() == 'PCB_VIA':
            p = item.GetPosition()
            G.paint_capsule(arr, MM(p.x), MM(p.y), MM(p.x), MM(p.y), MM(item.GetWidth(layer)) / 2 + r_add, net)
        elif item.GetClass() == 'PCB_ARC':
            s, m, e = item.GetStart(), item.GetMid(), item.GetEnd()
            for a, b in ((s, m), (m, e)):
                G.paint_capsule(arr, MM(a.x), MM(a.y), MM(b.x), MM(b.y), MM(item.GetWidth()) / 2 + r_add + 0.02, net)
        else:
            s, e = item.GetStart(), item.GetEnd()
            G.paint_capsule(arr, MM(s.x), MM(s.y), MM(e.x), MM(e.y), MM(item.GetWidth()) / 2 + r_add, net)

    items = list(board.GetPads()) + list(board.GetTracks())
    for it in items:
        net = code_of(it)
        for li, layer in enumerate(L):
            if it.IsOnLayer(layer):
                paint_item(it, li, rt, G.occ[li], net)
        for li, layer in enumerate(copper):
            if it.IsOnLayer(layer):
                paint_item(it, li, rv, G.vocc, net)
        if isinstance(it, pcbnew.PAD) and it.GetDrillSizeX() > 0:   # hole to via-hole
            p = it.GetPosition()
            r = MM(max(it.GetDrillSizeX(), it.GetDrillSizeY())) / 2 + 0.25 + vh / 2 + margin_g
            G.paint_capsule(G.vocc, MM(p.x), MM(p.y), MM(p.x), MM(p.y), r, -1)
    for z in board.Zones():
        if z.GetIsRuleArea():
            for li, layer in enumerate(L):
                if z.IsOnLayer(layer) and z.GetDoNotAllowTracks():
                    for pts, hole in polyset_outlines(z.Outline()):
                        G.paint_poly(G.occ[li], pts, w / 2 + margin_g, -1)
            if z.GetDoNotAllowVias():
                for pts, hole in polyset_outlines(z.Outline()):
                    G.paint_poly(G.vocc, pts, vd / 2 + margin_g, -1)
            continue
        if cross_zones:
            continue
        for li, layer in enumerate(L):
            if z.IsOnLayer(layer) and z.IsFilled():
                for pts, hole in polyset_outlines(z.GetFilledPolysList(layer)):
                    if not hole:
                        G.paint_poly(G.occ[li], pts, rt, code_of(z))
                        G.paint_poly(G.vocc, pts, rv, code_of(z))
    for (x1, y1, x2, y2), lay in blocks:
        i0, j0, i1, j1 = G.window(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                for li, ln in enumerate('FB'):
                    if lay in (None, ln):
                        G.occ[li][j * G.nx + i] = -1
                G.vocc[j * G.nx + i] = -1      # F, B and V (vias only) all keep vias out

    # terminals (cells of each copper island) per net, computed once
    def term_cells(group):
        cells = {}
        for it in group:
            for li, layer in enumerate(L):
                if not it.IsOnLayer(layer):
                    continue
                if isinstance(it, pcbnew.PAD):
                    c = it.GetPosition()
                    anchor = (MM(c.x), MM(c.y))
                    for pts in pad_poly(it, layer):
                        xs = [p[0] for p in pts]
                        ys = [p[1] for p in pts]
                        i0, j0, i1, j1 = G.window(min(xs), min(ys), max(xs), max(ys))
                        hit = False
                        for j in range(j0, j1 + 1):
                            for i in range(i0, i1 + 1):
                                if poly_contains(*G.xy(i, j), pts):
                                    cells[(i, j, li)] = anchor
                                    hit = True
                        if not hit:
                            i, j = G.cell(*anchor)
                            cells[(i, j, li)] = anchor
                else:
                    if it.GetClass() == 'PCB_VIA':
                        a = b = it.GetPosition()
                        r = MM(it.GetWidth(layer)) / 2
                    else:
                        a, b = it.GetStart(), it.GetEnd()
                        r = MM(it.GetWidth()) / 2
                    ax, ay, bx, by = MM(a.x), MM(a.y), MM(b.x), MM(b.y)
                    i0, j0, i1, j1 = G.window(min(ax, bx) - r, min(ay, by) - r, max(ax, bx) + r, max(ay, by) + r)
                    for j in range(j0, j1 + 1):
                        for i in range(i0, i1 + 1):
                            x, y = G.xy(i, j)
                            if seg_dist2(x, y, ax, ay, bx, by) <= (r - 0.02) ** 2:
                                cells[(i, j, li)] = None
        return cells

    terms = {}
    for n in nets:
        net = codes[n]
        own = [it for it in items if it.GetNetCode() == net]
        par = list(range(len(own)))

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        for a in range(len(own)):
            for b in range(a + 1, len(own)):
                for layer in copper:
                    if own[a].IsOnLayer(layer) and own[b].IsOnLayer(layer):
                        if own[a].GetEffectiveShape(layer).Collide(own[b].GetEffectiveShape(layer), 0):
                            par[find(a)] = find(b)
                            break
        groups = {}
        for k in range(len(own)):
            groups.setdefault(find(k), []).append(own[k])
        terms[n] = [term_cells(gp) for gp in groups.values()]
        if len(terms[n]) < 2:
            print('%s: already connected' % n)

    if os.environ.get('GR_FLOOD'):     # debug: how far can each island reach?
        for n in nets:
            net = codes[n]
            for k, tc in enumerate(terms[n]):
                seen = set(tc)
                todo = list(tc)
                while todo:
                    i, j, li = todo.pop()
                    nbr = [(i + di, j + dj, li) for di, dj in DIRS]
                    if G.vocc[j * G.nx + i] in (0, net):
                        nbr.append((i, j, 1 - li))
                    for c in nbr:
                        if c not in seen and 0 <= c[0] < G.nx and 0 <= c[1] < G.ny and G.occ[c[2]][c[1] * G.nx + c[0]] in (0, net):
                            seen.add(c)
                            todo.append(c)
                xs = [c[0] for c in seen]
                ys = [c[1] for c in seen]
                print('  %s island %d: %d cells, reach x %.1f-%.1f y %.1f-%.1f' % (
                    n, k, len(seen), G.x0 + min(xs) * g, G.x0 + max(xs) * g, G.y0 + min(ys) * g, G.y0 + max(ys) * g))

    def route_net(n, G):
        """Route one net on grid G (painting its new copper). Returns (complete, [items], length, vias)."""
        net = codes[n]
        tcs = terms[n]
        out_items = []
        length = 0.0
        nv = 0
        if len(tcs) < 2:
            return True, out_items, 0.0, 0
        conn = dict(tcs[0])
        rest = [dict(t) for t in tcs[1:]]
        vcost, tcost = opt['via_cost'], opt['turn_cost']
        while rest:
            targets = {}
            for k, tc in enumerate(rest):
                for c in tc:
                    targets[c] = k
            allc = list(conn) + list(targets)
            xs = [c[0] for c in allc]
            ys = [c[1] for c in allc]
            m = int(opt['margin'] / g)
            wi0, wj0 = max(0, min(xs) - m), max(0, min(ys) - m)
            wi1, wj1 = min(G.nx - 1, max(xs) + m), min(G.ny - 1, max(ys) + m)
            tx = [c[0] for c in targets]
            ty = [c[1] for c in targets]
            tbox = (min(tx), min(ty), max(tx), max(ty))
            occ, vocc, nx = G.occ, G.vocc, G.nx

            def h(i, j):
                dx = max(tbox[0] - i, 0, i - tbox[2])
                dy = max(tbox[1] - j, 0, j - tbox[3])
                return (max(dx, dy) - min(dx, dy) + SQ2 * min(dx, dy)) * g

            def free(i, j, li):
                v = occ[li][j * nx + i]
                return v == 0 or v == net

            best = {}
            prev = {}
            pq = []
            for (i, j, li) in conn:
                st = (i, j, li, -1)
                best[st] = 0.0
                prev[st] = None
                heapq.heappush(pq, (h(i, j), 0.0, st))
            found = None
            while pq:
                f, c, st = heapq.heappop(pq)
                if c > best.get(st, 1e18):
                    continue
                i, j, li, d = st
                if (i, j, li) in targets and (i, j, li) not in conn:
                    found = st
                    break
                for nd, (di, dj) in enumerate(DIRS):
                    ni_, nj = i + di, j + dj
                    if ni_ < wi0 or ni_ > wi1 or nj < wj0 or nj > wj1 or not free(ni_, nj, li):
                        continue
                    if di and dj and not (free(i + di, j, li) or free(i, j + dj, li)):
                        continue
                    step = (SQ2 if di and dj else 1.0) * g
                    if d >= 0 and d != nd:
                        step += tcost
                    ns = (ni_, nj, li, nd)
                    nc = c + step
                    if nc < best.get(ns, 1e18):
                        best[ns] = nc
                        prev[ns] = st
                        heapq.heappush(pq, (nc + h(ni_, nj), nc, ns))
                v = vocc[j * nx + i]
                if v == 0 or v == net:
                    ns = (i, j, 1 - li, -1)
                    nc = c + vcost
                    if nc < best.get(ns, 1e18):
                        best[ns] = nc
                        prev[ns] = st
                        heapq.heappush(pq, (nc + h(i, j), nc, ns))
            if not found:
                return False, out_items, length, nv
            path = []
            st = found
            while st is not None:
                path.append(st)
                st = prev[st]
            path.reverse()
            start_anchor = conn.get(path[0][:3])
            k = targets[found[:3]]
            end_anchor = rest[k].get(found[:3])
            pts = [(G.xy(q[0], q[1]), q[2]) for q in path]
            if start_anchor:
                pts.insert(0, (start_anchor, path[0][2]))
            if end_anchor:
                pts.append((end_anchor, path[-1][2]))
            runs = []
            run = [pts[0]]
            for p in pts[1:]:
                if p[1] != run[-1][1]:
                    runs.append(('trk', run[-1][1], run))
                    runs.append(('via', run[-1][0]))
                    run = [(run[-1][0], p[1])]
                run.append(p)
            runs.append(('trk', run[-1][1], run))
            for e in runs:
                if e[0] == 'via':
                    x, y = e[1]
                    out_items.append(('via', x, y))
                    nv += 1
                    G.paint_capsule(G.occ[0], x, y, x, y, vd / 2 + rt, net)
                    G.paint_capsule(G.occ[1], x, y, x, y, vd / 2 + rt, net)
                    G.paint_capsule(G.vocc, x, y, x, y, vd + clr + margin_g, net)
                    continue
                li, rp = e[1], [p[0] for p in e[2]]
                simp = [rp[0]]
                for q in range(1, len(rp) - 1):
                    ax, ay = simp[-1]
                    bx, by = rp[q]
                    cx, cy = rp[q + 1]
                    if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9:
                        simp.append(rp[q])
                simp.append(rp[-1])
                for a, b in zip(simp, simp[1:]):
                    if abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6:
                        continue
                    out_items.append(('trk', li, a, b))
                    length += math.hypot(b[0] - a[0], b[1] - a[1])
                    G.paint_capsule(G.occ[li], a[0], a[1], b[0], b[1], w / 2 + rt, net)
                    G.paint_capsule(G.vocc, a[0], a[1], b[0], b[1], w / 2 + rv, net)
            conn.update(rest.pop(k))
            for (x, y), li in pts:
                i, j = G.cell(x, y)
                conn[(i, j, li)] = None
        return True, out_items, length, nv

    import random
    base_occ = [G.occ[0][:], G.occ[1][:]]
    base_vocc = G.vocc[:]
    todo = [n for n in nets if len(terms[n]) > 1]
    orders = [list(todo)]
    rnd = random.Random(1)
    tries = int(opt['orders'])
    seen_orders = {tuple(todo)}
    while len(orders) < tries and len(orders) < math.factorial(min(len(todo), 10)):
        o = todo[:]
        rnd.shuffle(o)
        if tuple(o) not in seen_orders:
            seen_orders.add(tuple(o))
            orders.append(o)
    best = None
    for oi, order in enumerate(orders):
        G.occ = [base_occ[0][:], base_occ[1][:]]
        G.vocc = base_vocc[:]
        res = {}
        for n in order:
            res[n] = route_net(n, G)
        done = sum(1 for n in order if res[n][0])
        tot = sum(r[2] for r in res.values()) + opt['via_cost'] * sum(r[3] for r in res.values())
        if len(orders) > 1:
            print('order %d: %d/%d nets, cost %.1f  %s' % (oi, done, len(order), tot,
                  ', '.join(n.split('/')[-1] for n in order if not res[n][0]) or 'all routed'))
        if best is None or (done, -tot) > (best[0], -best[1]):
            best = (done, tot, res, G.occ, G.vocc)
        if done == len(order) and oi >= int(opt['orders_min']) - 1:
            break
    done, tot, res, G.occ, G.vocc = best
    for n in nets:
        if n not in res:
            continue
        ok, its, length, nv = res[n]
        ni = board.FindNet(n)
        for it in its:
            if it[0] == 'via':
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(it[1]), pcbnew.FromMM(it[2])))
                v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetWidth(pcbnew.FromMM(vd))
                v.SetDrill(pcbnew.FromMM(vh))
                v.SetNet(ni)
                board.Add(v)
            else:
                li, a, b = it[1], it[2], it[3]
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]), pcbnew.FromMM(a[1])))
                t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(b[0]), pcbnew.FromMM(b[1])))
                t.SetWidth(pcbnew.FromMM(w))
                t.SetLayer(L[li])
                t.SetNet(ni)
                board.Add(t)
        print('%s: %s %.1f mm, %d vias' % (n, 'routed' if ok else 'NOT COMPLETE (partial kept)', length, nv))
    pcbnew.SaveBoard(out, board)
    print('saved', out)
    if opt['dump']:
        write_png(opt['dump'], G, opt['dump_window'], int(opt['dump_scale']))


def write_png(path, G, window='', scale=1):
    import struct
    import zlib
    i0, j0, i1, j1 = 0, 0, G.nx - 1, G.ny - 1
    if window:
        i0, j0, i1, j1 = G.window(*(float(v) for v in window.split(',')))
    rows = []
    for j in range(j0, j1 + 1):
        row = bytearray(b'\0')
        for i in range(i0, i1 + 1):
            k = j * G.nx + i
            f, b = G.occ[0][k] != 0, G.occ[1][k] != 0
            px = bytes((0, 0, 0) if f and b else (235, 90, 90) if f else (90, 120, 235) if b else (255, 255, 255))
            row += px * scale
        rows += [bytes(row)] * scale
    nx, ny = (i1 - i0 + 1) * scale, (j1 - j0 + 1) * scale

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', nx, ny, 8, 2, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(b''.join(rows), 6)) + chunk(b'IEND', b''))


if __name__ == '__main__':
    main()
