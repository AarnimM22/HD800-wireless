"""Compute the panel pick-and-place from the saved Altium files (no Altium export needed).

Usage: python -X utf8 make_pick_place.py [panel.PcbDoc] [output.txt]     (needs olefile)

Reads the embedded-board arrays in the panel plus the mouse and dongle PcbDocs and writes a file
that build_panel.py can read. Everything must be SAVED in Altium first.
Altium's "Center" is the middle of the bounding box of the pad centres. Checked against Altium's own
export of panel revision fd23398 (28 Nov 2026): all 893 mouse/dongle rows within 0.0007 mil, with
identical rotations and layers.
"""
import collections
import math
import os
import re
import struct
import sys

import olefile

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\Public\Documents\Altium\mouse panel\panel.PcbDoc'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'panel_pick_place_computed.txt')


def mil(s):
    return float(s.replace('mil', ''))


def props(ole, stream):
    d, i = ole.openstream(stream).read(), 0
    while i + 4 <= len(d):
        n = struct.unpack_from('<I', d, i)[0]
        yield dict(p.split('=', 1) for p in d[i + 4:i + 4 + n].decode('latin-1').rstrip('\0').split('|') if '=' in p)
        i += 4 + n


def outline_origin(ole):
    """Lower-left corner of the board shape, including arc bulges."""
    b = ole.openstream('Board6/Data').read().decode('latin-1')

    def seq(k):
        out = {}
        for m in re.finditer(r'\|%s(\d+)=([^|]*)' % k, b):
            out.setdefault(int(m.group(1)), m.group(2))
        return out

    vx, vy, kind, cx, cy, sa, ea, rad = [seq(k) for k in ('VX', 'VY', 'KIND', 'CX', 'CY', 'SA', 'EA', 'R')]
    xs, ys = [mil(v) for v in vx.values()], [mil(v) for v in vy.values()]
    for i in vx:
        if kind[i] == '1':
            s, e = float(sa[i]), float(ea[i])
            e += 360 if e <= s else 0
            for a in [s, e] + [q for q in range(0, 720, 90) if s < q < e]:
                xs.append(mil(cx[i]) + mil(rad[i]) * math.cos(math.radians(a)))
                ys.append(mil(cy[i]) + mil(rad[i]) * math.sin(math.radians(a)))
    return min(xs), min(ys)


def read_board(path):
    """Board origin and [(designator, footprint, layer, rotation, centre x, centre y)] in board coordinates."""
    ole = olefile.OleFileIO(path)
    comps = list(props(ole, 'Components6/Data'))

    d, i, pads = ole.openstream('Pads6/Data').read(), 0, collections.defaultdict(list)
    while i < len(d):
        assert d[i] == 2
        i += 1
        subs = []
        for _ in range(6):
            n = struct.unpack_from('<I', d, i)[0]
            subs.append(d[i + 4:i + 4 + n])
            i += 4 + n
        x, y = struct.unpack_from('<2i', subs[4], 13)
        pads[struct.unpack_from('<H', subs[4], 7)[0]].append((x / 1e4, y / 1e4))

    d, i, des = ole.openstream('Texts6/Data').read(), 0, {}
    while i < len(d):
        assert d[i] == 5
        i += 1
        n = struct.unpack_from('<I', d, i)[0]
        body = d[i + 4:i + 4 + n]
        i += 4 + n
        n = struct.unpack_from('<I', d, i)[0]
        text = d[i + 5:i + 4 + n].decode('latin-1')
        i += 4 + n
        if body[41] == 1:  # "is designator" flag
            des[struct.unpack_from('<H', body, 7)[0]] = text

    rows = []
    for k, c in enumerate(comps):
        xs, ys = zip(*pads[k]) if pads[k] else ((mil(c['X']),), (mil(c['Y']),))
        rows.append((des[k], c['PATTERN'].replace(' ', '_'), c['LAYER'].title() + 'Layer', float(c['ROTATION']),
                     (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
    return outline_origin(ole), rows


def main():
    panel = olefile.OleFileIO(PANEL)
    lines, cache, count = [], {}, collections.Counter()
    for e in props(panel, 'EmbeddedBoards6/Data'):
        path = os.path.normpath(os.path.join(os.path.dirname(PANEL), e['DOCUMENTPATH']))
        assert e['MIRROR'] == 'FALSE', 'mirrored arrays are not supported'
        if path not in cache:
            cache[path] = read_board(path)
        (ox, oy), rows = cache[path]
        x1, y1, rot = mil(e['X1']), mil(e['Y1']), float(e['ROTATION'])
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for r in range(int(e['ROWCOUNT'])):
            for c in range(int(e['COLCOUNT'])):
                count[path] += 1
                for des, fp, layer, a, x, y in rows:
                    u, v = x - ox + c * mil(e['COLSPACING']), y - oy + r * mil(e['ROWSPACING'])
                    px, py = x1 + u * ca - v * sa, y1 + u * sa + v * ca
                    lines.append(f'{des} - {layer} {fp} {px:.3f} {py:.3f} {round((a + rot) % 360, 3):g}')
    with open(OUT, 'w', encoding='latin-1') as f:
        f.write(f'Computed from {PANEL} by make_pick_place.py\nUnits used: mil\n\n'
                'Designator Comment Layer Footprint Center-X(mil) Center-Y(mil) Rotation\n')
        f.write('\n'.join(lines) + '\n')
    for p, n in count.items():
        print(f'{n} x {p}: {len(cache[p][1])} components each')
    print(len(lines), 'rows ->', OUT)


main()
