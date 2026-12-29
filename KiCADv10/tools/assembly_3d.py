#!/usr/bin/env python3
"""Mechanical 3D preview: DSP board stacked on the main board.

Builds KiCADv10/assembly/NeatAmp_assembly_H<h>.kicad_pcb, a copy of NeatAmp.kicad_pcb with
extra 3D models on the mounting holes:
  - the DSP board (exported to STEP), lifted by the standoff height,
  - hex M3 standoffs between the boards (main MH2/MH3/MH5/MH6/MH7 = DSP MH1/MH5/MH2/MH3/MH4),
  - M3 pan-head screws on top of the DSP board and on main MH1/MH4,
  - chassis standoffs under all seven main-board holes.
Both boards share XY coordinates, so the DSP STEP is placed with --user-origin 0x0mm.
Then renders PNGs (iso/front/left/right/top) into assembly/ with kicad-cli.
Production files are not touched; assembly/ is git-ignored (regenerate it).
Open the .kicad_pcb in KiCad's PCB editor and press Alt+3 to orbit the stack.

Usage: python3 tools/assembly_3d.py [--height 15] [--height 20] [--no-render]
Run from KiCADv10/.
"""
import argparse, math, os, re, subprocess, sys

CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.dirname(HERE)
OUT = os.path.join(KDIR, 'assembly')
MAIN = os.path.join(KDIR, 'NeatAmp.kicad_pcb')
DSP = os.path.join(KDIR, 'DSP_Board', 'NeatAmp_DSP.kicad_pcb')

STACK_HOLES = ['MH2', 'MH3', 'MH5', 'MH6', 'MH7']   # carry the DSP board
ALL_HOLES = ['MH1', 'MH2', 'MH3', 'MH4', 'MH5', 'MH6', 'MH7']
CHASSIS_H = 10.0      # standoff main board -> chassis floor (mm)
DSP_T = 1.6           # DSP board thickness (mm)

# ---------------------------------------------------------------- VRML models
# KiCad VRML units: 1 unit = 0.1 inch = 2.54 mm.
U = 1 / 2.54


def _prism(r, z0, z1, n):
    """Closed n-sided prism, radius r (mm, to the corners), from z0 to z1 (mm)."""
    pts, faces = [], []
    for z in (z0, z1):
        for k in range(n):
            a = 2 * math.pi * k / n + (math.pi / n if n == 6 else 0)
            pts.append((r * math.cos(a) * U, r * math.sin(a) * U, z * U))
    for k in range(n):
        j = (k + 1) % n
        faces.append([k, j, n + j, n + k])
    faces.append(list(range(n - 1, -1, -1)))
    faces.append(list(range(n, 2 * n)))
    return pts, faces


def _shape(parts, rgb, shin=0.6):
    out = []
    for pts, faces in parts:
        p = ', '.join('%.4f %.4f %.4f' % q for q in pts)
        f = ', '.join(', '.join(map(str, fc)) + ', -1' for fc in faces)
        out.append('Shape { appearance Appearance { material Material { diffuseColor %.2f %.2f %.2f '
                   'specularColor 0.6 0.6 0.6 shininess %.2f } }\n geometry IndexedFaceSet { creaseAngle 0.5 '
                   'coord Coordinate { point [ %s ] } coordIndex [ %s ] } }' % (*rgb, shin, p, f))
    return '\n'.join(out)


def write_wrl(path, body):
    with open(path, 'w') as fh:
        fh.write('#VRML V2.0 utf8\n' + body + '\n')


def make_models(h):
    brass = (0.80, 0.65, 0.25)
    steel = (0.70, 0.70, 0.72)
    nylon = (0.92, 0.92, 0.88)
    # hex 5.5 mm across flats -> corner radius 5.5/sqrt(3)
    rh = 5.5 / math.sqrt(3)
    write_wrl(os.path.join(OUT, 'standoff_H%g.wrl' % h),
              _shape([_prism(rh, 0, h, 6)], brass))
    # chassis standoff below the main board (z from -t-CHASSIS_H to -t, t = main thickness)
    write_wrl(os.path.join(OUT, 'standoff_chassis.wrl'),
              _shape([_prism(rh, -1.6562 - CHASSIS_H, -1.6562, 6)], nylon))
    # pan-head screw: head Ø5.5 × 2.2 mm on z=0, shank Ø3 sticking down 4 mm
    write_wrl(os.path.join(OUT, 'screw_M3.wrl'),
              _shape([_prism(2.75, 0, 2.2, 24), _prism(1.5, -4, 0, 16)], steel, 0.9))


# ---------------------------------------------------------------- board copy
def export_dsp_step():
    step = os.path.join(OUT, 'NeatAmp_DSP.step')
    if os.path.exists(step) and os.path.getmtime(step) > os.path.getmtime(DSP):
        return step
    print('exporting DSP board STEP …')
    subprocess.run([CLI, 'pcb', 'export', 'step', '--force', '--subst-models', '--user-origin', '0x0mm',
                    '--include-silkscreen', '--include-soldermask', '-o', step, DSP], check=True)
    return step


def model(path, off=(0, 0, 0)):
    return ('\t\t(model "%s"\n\t\t\t(offset\n\t\t\t\t(xyz %.4f %.4f %.4f)\n\t\t\t)\n'
            '\t\t\t(scale\n\t\t\t\t(xyz 1 1 1)\n\t\t\t)\n\t\t\t(rotate\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t)\n'
            % (path, *off))


def build_board(h, step):
    s = open(MAIN).read()
    # model paths relative to the project dir -> one level up
    s = s.replace('(model "libs/', '(model "../libs/')
    s = s.replace('${KIPRJMOD}/libs/', '${KIPRJMOD}/../libs/')
    parts = re.split(r'(?=\n\t\(footprint )', s)
    out = []
    for fp in parts:
        m = re.search(r'\(property "Reference" "(MH\d)"', fp)
        if m and m.group(1) in ALL_HOLES:
            ref = m.group(1)
            x, y = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)', fp).group(1, 2))
            add = model('${KIPRJMOD}/standoff_chassis.wrl')
            if ref in STACK_HOLES:
                add += model('${KIPRJMOD}/standoff_H%g.wrl' % h)
                add += model('${KIPRJMOD}/screw_M3.wrl', (0, 0, h + DSP_T))
            else:
                add += model('${KIPRJMOD}/screw_M3.wrl')
            if ref == 'MH2':   # carries the whole DSP board model
                add += model('${KIPRJMOD}/' + os.path.basename(step), (-x, y, h))
            # insert before the footprint's closing paren
            i = fp.rstrip().rfind(')')
            fp = fp[:i] + add.lstrip('\t').replace('\n\t\t(model', '\n\t\t(model') + '\t' + fp[i:]
        out.append(fp)
    dst = os.path.join(OUT, 'NeatAmp_assembly_H%g.kicad_pcb' % h)
    open(dst, 'w').write(''.join(out))
    return dst


# ---------------------------------------------------------------- render
VIEWS = {
    'iso':   ['--rotate', '-55,0,35', '--perspective', '--zoom', '0.85'],
    'front': ['--side', 'front', '--zoom', '1.6'],
    'left':  ['--side', 'left', '--zoom', '2.0'],
    'right': ['--side', 'right', '--zoom', '2.0'],
    'top':   ['--side', 'top'],
}


def render(pcb, h):
    for name, args in VIEWS.items():
        png = os.path.join(OUT, 'Assembly_H%g_%s.png' % (h, name))
        print('render', os.path.basename(png))
        subprocess.run([CLI, 'pcb', 'render', '--quality', 'high', '--background', 'opaque',
                        '--width', '1800', '--height', '1200', *args, '-o', png, pcb],
                       check=True, stdout=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--height', type=float, action='append', help='standoff height in mm (repeatable)')
    ap.add_argument('--no-render', action='store_true')
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    step = export_dsp_step()
    for h in a.height or [15.0]:
        make_models(h)
        pcb = build_board(h, step)
        print('wrote', os.path.relpath(pcb, KDIR))
        if not a.no_render:
            render(pcb, h)


if __name__ == '__main__':
    sys.exit(main())
