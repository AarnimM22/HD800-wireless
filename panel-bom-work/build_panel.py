"""Build a JLC BOM + CPL for the mouse/dongle panel (HD800 optional, see INCLUDE_HD800).

Usage: python -I -X utf8 build_panel.py [pick_place.txt]
Inputs (same folder): mouse_sch.json, dongle_sch.json, hd800_bom.csv, parts.py
Outputs: panel_jlc_bom.csv, panel_jlc_cpl.csv, panel_build_log.txt
"""
import csv, json, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parts import LINES, OVERRIDES, line_key  # noqa: E402

PNP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'panel_pick_place_computed.txt')
MIL = 0.0254
log = []
INCLUDE_HD800 = False  # HD800 dropped from the panel (cost + CS43131 stock)

# JLC rotation fixes (degrees), keyed by LCSC part, or (board, LCSC part) when the boards' footprints differ.
ROT_FIX = {
    'C12333': 180,     # PRTR5V0U2X
    'C22461783': 90,   # XL-Z1415RGBA-SG LED
    'C385130': 180,    # BM02B-SURS-TF battery connector (mouse J1)
    'C145852': 90,     # K3-1293S-E2 side switches (mouse SW2/SW3)
    # 2450AT07A0100T antenna: JLC's marked end goes on the RF pads, as on the earlier working mouse.
    # The RF pads are at opposite ends of the mouse and dongle footprints.
    ('M', 'C17531353'): -90,
    ('D', 'C17531353'): 90,
}

def jlc_rot(r, lcsc, t):
    """Altium rotation -> JLC rotation.

    Altium stores a bottom part mirrored top-to-bottom (y -> -y) before rotating it; JLC measures the
    angle looking at the bottom, i.e. mirrored left-to-right. That makes the bottom angle 180 - rot.
    The footprint fix is added on both sides.
    """
    a = 180 - r['rot'] if r['layer'] == 'BottomLayer' else r['rot']
    return f"{(a + ROT_FIX.get((t, lcsc), ROT_FIX.get(lcsc, 0))) % 360:g}"

def cpl_row(name, r, lcsc, t):
    return dict(Designator=name, **{'Mid X': f"{r['x'] * MIL:.4f}mm", 'Mid Y': f"{r['y'] * MIL:.4f}mm"},
                Layer='Top' if r['layer'] == 'TopLayer' else 'Bottom', Rotation=jlc_rot(r, lcsc, t))

# ---------------------------------------------------------------- P&P
def read_pnp(path):
    L = open(path, encoding='latin-1').read().splitlines()
    i = [k for k, l in enumerate(L) if l.startswith('Designator ')][0]
    rows = []
    for l in L[i + 1:]:
        if not l.strip():
            continue
        f = l.split()
        li = [k for k, x in enumerate(f) if x in ('TopLayer', 'BottomLayer')][0]
        rows.append(dict(des=f[0], layer=f[li], fp=f[li + 1], x=float(f[li + 2]), y=float(f[li + 3]), rot=float(f[li + 4])))
    return rows

rows = read_pnp(PNP)

KICAD_FP = re.compile(r'(_\d{4}_\d{4}Metric|^Crystal_SMD|^DFN0603|^JST_PH|^LGA-12|^Nordic_AQFN|^PinHeader|^QFN-16|^SOT-23|^TSOT|^TQFN|^Tag-Connect|^TestPoint_Pad|^USB_C_Receptacle_GCT|^24540AT07)')

# ---------------------------------------------------------------- schematic data
def sch_parts(path):
    d = json.load(open(os.path.join(HERE, path), encoding='utf8'))
    out = {}
    for sheet, comps in d.items():
        for c in comps:
            des = c['des']
            if sheet.startswith('Mouse_Click'):
                for m in (1, 2, 3):
                    out[f'{des}_M{m}'] = c
            else:
                out[des] = c
    return out

mouse = sch_parts('mouse_sch.json')
dongle = sch_parts('dongle_sch.json')

hd = {}
for r in csv.DictReader(open(os.path.join(HERE, 'hd800_bom.csv'), encoding='utf8')):
    for d in r['Ref'].split(','):
        hd[d.strip()] = r

# ---------------------------------------------------------------- classify rows by board type
groups = defaultdict(list)
for r in rows:
    if r['fp'] == 'Fiducial':
        continue
    groups[(r['des'], r['fp'])].append(r)

anchors = {
    'M': [(r['x'], r['y']) for r in rows if r['des'] == 'U4' and r['fp'].startswith('BGA98')],
    'D': [(r['x'], r['y']) for r in rows if r['des'] == 'U2' and r['fp'] == 'FP-517CU-MFG'],
}
anchors['M'].sort(key=lambda p: (-round(p[1]), p[0]))
anchors['D'].sort(key=lambda p: (-round(p[1]), p[0]))
assert len(anchors['M']) == 5 and len(anchors['D']) == 6, anchors

def match(rs, anc, tol=2.0):
    """Find translation v so that {r - v} == anchors; return {row_index: instance}."""
    if len(rs) != len(anc):
        return None
    for a in anc:
        vx, vy = rs[0]['x'] - a[0], rs[0]['y'] - a[1]
        assign = {}
        ok = True
        for i, r in enumerate(rs):
            hit = [k for k, b in enumerate(anc) if abs(r['x'] - vx - b[0]) < tol and abs(r['y'] - vy - b[1]) < tol]
            if len(hit) != 1:
                ok = False
                break
            assign[i] = hit[0]
        if ok and len(set(assign.values())) == len(anc):
            return assign
    return None

placed = []  # (type, inst, row)
for (des, fp), rs in groups.items():
    if KICAD_FP.search(fp) and len(rs) == 1:
        placed.append(('H', 0, rs[0]))
        continue
    done = False
    for t in ('M', 'D'):
        a = match(rs, anchors[t])
        if a is not None:
            placed += [(t, a[i], r) for i, r in enumerate(rs)]
            done = True
            break
    if done:
        continue
    if len(rs) == 11:  # shared mouse+dongle footprint/designator
        from itertools import combinations
        for combo in combinations(range(11), 5):
            ms = [rs[i] for i in combo]
            ds = [rs[i] for i in range(11) if i not in combo]
            am, ad = match(ms, anchors['M']), match(ds, anchors['D'])
            if am is not None and ad is not None:
                placed += [('M', am[i], r) for i, r in enumerate(ms)]
                placed += [('D', ad[i], r) for i, r in enumerate(ds)]
                done = True
                break
    if not done:
        log.append(f'UNCLASSIFIED {des} {fp} n={len(rs)}')
        for r in rs:
            placed.append(('?', 0, r))

# ---------------------------------------------------------------- package + line key
def pkg(fp):
    f = fp.lower()
    if '0201' in f:
        return '0201'
    if '0402' in f or '1005' in f:
        return '0402'
    if '1608' in f or '0603' in f:
        return '0603'
    if '2012' in f or '0805' in f:
        return '0805'
    return ''

EXCLUDE_NOTE = {}
bom = defaultdict(list)
cpl = []
for t, inst, r in placed:
    des, fp = r['des'], r['fp']
    if t == '?' or (t == 'H' and not INCLUDE_HD800):
        continue
    prefix = {'M': f'M{inst + 1}-', 'D': f'D{inst + 1}-', 'H': 'H-'}[t]
    name = prefix + des
    if (t, des) in OVERRIDES:
        key = OVERRIDES[(t, des)]
        bom[key].append(name)
        cpl.append(cpl_row(name, r, LINES[key]['lcsc'], t))
        log.append(f'OVERRIDE {name} -> {key}')
        continue
    if t == 'H':
        src = hd.get(des)
        if src is None:
            EXCLUDE_NOTE[name] = 'not in current KiCad schematic BOM (PCB-only or stale import)'
            continue
        if des.startswith('TP'):
            EXCLUDE_NOTE[name] = 'test pad'
            continue
        value, comment, kind = src['Value'], src['Note'], 'Standard'
    else:
        db = mouse if t == 'M' else dongle
        c = db.get(des)
        if c is None:
            EXCLUDE_NOTE[name] = 'no schematic component'
            continue
        kind = c['kind']
        value, comment = c['params'].get('Value', ''), c['params'].get('Comment', '')
        if kind != 'Standard':
            EXCLUDE_NOTE[name] = f'{kind} (not in BOM)'
            continue
    key = line_key(t, des, value, comment, pkg(fp), fp)
    if key is None:
        EXCLUDE_NOTE[name] = f'excluded by rule ({value or comment})'
        continue
    if key not in LINES:
        log.append(f'NO LINE for {name}: key={key!r} value={value!r} comment={comment!r} fp={fp}')
        continue
    bom[key].append(name)
    cpl.append(cpl_row(name, r, LINES[key]['lcsc'], t))

# ---------------------------------------------------------------- write
def natkey(s):
    return [int(p) if p.isdigit() else p for p in re.split(r'(\d+)', s)]

with open(os.path.join(HERE, 'panel_jlc_bom.csv'), 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Quantity', 'MPN', 'Notes'])
    for key in sorted(bom, key=lambda k: LINES[k]['order']):
        L = LINES[key]
        ds = sorted(bom[key], key=natkey)
        w.writerow([L['comment'], ','.join(ds), L['footprint'], L['lcsc'], len(ds), L['mpn'], L.get('note', '')])

with open(os.path.join(HERE, 'panel_jlc_cpl.csv'), 'w', newline='', encoding='utf8') as f:
    w = csv.DictWriter(f, fieldnames=['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    w.writeheader()
    for c in sorted(cpl, key=lambda c: natkey(c['Designator'])):
        w.writerow(c)

h_in_panel = {r['des'] for t, _, r in placed if t == 'H'}
missing = sorted((d for d, r in hd.items() if d not in h_in_panel), key=natkey)
if missing and INCLUDE_HD800:
    log.append(f'HD800 parts in KiCad BOM but MISSING from panel placement: {missing}')

counts = {k: len(v) for k, v in bom.items()}
log.append(f'BOM lines: {len(bom)}, placements: {sum(counts.values())}')
for k in sorted(bom, key=lambda k: LINES[k]['order']):
    log.append(f'  {counts[k]:4d}  {LINES[k]["lcsc"]:<10} {LINES[k]["comment"]}')
unused = [k for k in LINES if k not in bom]
if unused:
    log.append(f'Unused LINES entries: {unused}')
log.append('Excluded placements:')
for n in sorted(EXCLUDE_NOTE, key=natkey):
    log.append(f'  {n}: {EXCLUDE_NOTE[n]}')
open(os.path.join(HERE, 'panel_build_log.txt'), 'w', encoding='utf8').write('\n'.join(log) + '\n')
print('\n'.join(log))
