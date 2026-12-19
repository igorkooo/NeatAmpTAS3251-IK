"""Autoroute only the given nets with Freerouting, leaving all existing copper untouched.

Why not the KiCad Freerouting plugin: its SES import replaces every track and via on the
board. The DSN has no zone fills, so the router also "completes" GND/power nets that are
joined by pours, and on import KiCad gives every via the drill of its net's netclass:
0.82/0.3 mm GND stitching vias came back as 0.82/0.508 (annular ring 0.156 < 0.254 rule).

This script:
  * exports the DSN with pcbnew;
  * marks In1.Cu/In2.Cu as plane (power) layers: signals go on F.Cu/B.Cu only, and the
    In1 GND reference plane stays solid;
  * fixes all existing wires and vias;
  * puts the requested nets in their own class and has Freerouting ignore every other class;
  * runs Freerouting headless;
  * adds only the new wires/vias to the board. Each via gets the via size of its net's
    netclass in the .kicad_pro (Default/Audio_Diff -> 0.82/0.3 signal via,
    Power/Speaker -> 1.016/0.508).

Run with KiCad's bundled python3, with the board closed in KiCad:
  .../KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
      tools/freeroute_nets.py [--min-width 0.25] NeatAmp.kicad_pcb OUT.kicad_pcb SDA SCL "Net-(U6-EN)" ...
Options (defaults fit the main board's signal class; give the DSP board's Default class with
  --width 0.2 --clearance 0.15 --via 0.6:0.3):
--width W / --clearance C: track width and clearance (mm) for the routed nets.
--via D:H: via pad diameter and drill (mm) that Freerouting may use; it must be one of the board's
via presets (a padstack "Via[0-3]_<D>:<H>_um" in the DSN). Imported vias still take the size of
their net's netclass.
--min-width: Freerouting necks a track down to the board's min track width (0.16 mm here) where it
does not fit. With this option it may not go below the given width (the class width is 0.25 mm), so
it routes round instead; nets that do not fit stay unrouted.
Then check with: kicad-cli pcb drc --refill-zones ... OUT.kicad_pcb
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import pcbnew

JAR = os.path.expanduser(
    '~/Documents/KiCad/10.0/3rdparty/plugins/app_freerouting_kicad-plugin/jar/freerouting-2.6.0.jar')
PLANE_LAYERS = ('In1.Cu', 'In2.Cu')


def dsn_name(n):
    return '"%s"' % n if re.search(r'[\s()"-]', n) else n


def make_dsn(src, dst, nets, width=0.25, clearance=0.2, via=(0.82, 0.3)):
    t = open(src).read()
    for layer in PLANE_LAYERS:
        t = re.sub(r'(\(layer %s\s*\(type )signal' % re.escape(layer), r'\1power', t)
    t = t.replace('(type route)', '(type fix)')
    want = [dsn_name(n) for n in nets]
    classes = []
    for m in re.finditer(r'\(class (\S+) (.*?)\(circuit', t, re.S):
        classes.append(m.group(1))
    for name in classes:
        m = re.search(r'\(class %s (.*?)\(circuit' % re.escape(name), t, re.S)
        toks = re.findall(r'"[^"]*"|[^\s"]+', m.group(1))
        keep = [x for x in toks if x not in want]
        t = t[:m.start(1)] + ' '.join(keep) + '\n      ' + t[m.end(1):]
    padstack = 'Via[0-3]_%d:%d_um' % (round(via[0] * 1000), round(via[1] * 1000))
    if '(padstack "%s"' % padstack not in t:
        sys.exit('no via preset %s in the DSN' % padstack)
    route_cls = ('(class ROUTE %s\n      (circuit\n        (use_via "%s")\n      )\n'
                 '      (rule\n        (width %d)\n        (clearance %d)\n      )\n    )\n    ') % (
        ' '.join(want), padstack, round(width * 1000), round(clearance * 1000))
    i = t.index('(class ')
    t = t[:i] + route_cls + t[i:]
    open(dst, 'w').write(t)
    return classes


def import_ses(board, ses, via_by_class):
    txt = open(ses).read()
    res = float(re.search(r'\(routes\s*\(resolution um (\d+)\)', txt).group(1))

    def mm(v):
        return pcbnew.FromMM(float(v) / res / 1000.0)

    def pt(x, y):
        return pcbnew.VECTOR2I(mm(x), -mm(y))

    layers = {board.GetLayerName(l): l for l in range(pcbnew.PCB_LAYER_ID_COUNT) if pcbnew.IsCopperLayer(l)}
    tok = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', txt[txt.index('(network_out'):])
    pos = [0]

    def parse():
        assert tok[pos[0]] == '('
        pos[0] += 1
        out = []
        while tok[pos[0]] != ')':
            if tok[pos[0]] == '(':
                out.append(parse())
            else:
                out.append(tok[pos[0]].strip('"'))
                pos[0] += 1
        pos[0] += 1
        return out

    nseg = nvia = 0
    for n in parse()[1:]:
        ni = board.FindNet(n[1])
        cls = ni.GetNetClassName()
        vd, vh = via_by_class.get(cls, via_by_class['Default'])
        for it in n[2:]:
            if it[0] == 'wire':
                p = it[1]
                c = p[3:]
                pts = [pt(c[k], c[k + 1]) for k in range(0, len(c), 2)]
                for a, z in zip(pts, pts[1:]):
                    if a == z:
                        continue
                    tr = pcbnew.PCB_TRACK(board)
                    tr.SetStart(a)
                    tr.SetEnd(z)
                    tr.SetWidth(mm(p[2]))
                    tr.SetLayer(layers[p[1]])
                    tr.SetNet(ni)
                    board.Add(tr)
                    nseg += 1
            elif it[0] == 'via':
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pt(it[2], it[3]))
                v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetWidth(pcbnew.FromMM(vd))
                v.SetDrill(pcbnew.FromMM(vh))
                v.SetNet(ni)
                board.Add(v)
                nvia += 1
    return nseg, nvia


def main():
    args = sys.argv[1:]
    min_width = None
    opts = {}
    while args and args[0].startswith('--'):
        key, val = args[0][2:], args[1]
        args = args[2:]
        if key == 'min-width':
            min_width = float(val)
        elif key in ('width', 'clearance'):
            opts[key] = float(val)
        elif key == 'via':
            opts['via'] = tuple(float(x) for x in val.split(':'))
        else:
            sys.exit('unknown option --%s' % key)
    src, out, nets = args[0], args[1], args[2:]
    base = os.path.splitext(src)[0]
    pro = json.load(open(base + '.kicad_pro'))
    via_by_class = {c['name']: (c['via_diameter'], c['via_drill']) for c in pro['net_settings']['classes']}
    board = pcbnew.LoadBoard(src)
    for n in nets:
        if not board.FindNet(n):
            sys.exit('unknown net: %s' % n)
    work = tempfile.mkdtemp(prefix='freeroute_')
    raw, dsn, ses = (os.path.join(work, f) for f in ('raw.dsn', 'route.dsn', 'route.ses'))
    pcbnew.ExportSpecctraDSN(board, raw)
    ignore = make_dsn(raw, dsn, nets, **opts)
    cmd = ['java', '-jar', JAR, '-de', dsn]
    if os.path.isfile(base + '.kicad_dru'):
        cmd.append(base + '.kicad_dru')
    if min_width is not None:
        # Freerouting reads the min track width from the project: hand it a copy with the floor raised.
        pro['board']['design_settings']['rules']['min_track_width'] = min_width
        pro_copy = os.path.join(work, 'route.kicad_pro')
        json.dump(pro, open(pro_copy, 'w'), indent=2)
        cmd.append(pro_copy)
    elif os.path.isfile(base + '.kicad_pro'):
        cmd.append(base + '.kicad_pro')
    cmd += ['-do', ses, '-mp', '30', '-inc', ','.join(ignore), '--gui.enabled=false',
            '--api_server.enabled=false', '--mcp_server.enabled=false']
    log = open(os.path.join(work, 'freerouting.log'), 'w')
    subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    nseg, nvia = import_ses(board, ses, via_by_class)
    pcbnew.SaveBoard(out, board)
    print('added %d segments, %d vias -> %s (work files in %s)' % (nseg, nvia, out, work))


if __name__ == '__main__':
    main()
