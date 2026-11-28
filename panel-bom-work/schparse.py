import olefile, struct, sys, json, re, glob, os

def records(path):
    ole = olefile.OleFileIO(path)
    data = ole.openstream('FileHeader').read()
    i = 0
    out = []
    while i + 4 <= len(data):
        n = struct.unpack('<I', data[i:i+4])[0]
        flag = n >> 24
        n &= 0xFFFFFF
        body = data[i+4:i+4+n]
        i += 4 + n
        if flag != 0:
            out.append(None)
            continue
        s = body.rstrip(b'\0').decode('latin-1')
        d = {}
        for kv in s.split('|'):
            if '=' in kv:
                k, v = kv.split('=', 1)
                d[k.upper()] = v
        out.append(d)
    return out

KIND = {'0': 'Standard', '1': 'Mechanical', '2': 'Graphical', '3': 'NetTieBOM', '4': 'NetTieNoBOM', '5': 'StandardNoBOM', '6': 'Jumper'}

def parse(path):
    recs = records(path)
    hdr, body = recs[0], recs[1:]
    comps = {}
    for idx, r in enumerate(body):
        if r and r.get('RECORD') == '1':
            comps[idx] = {'libref': r.get('LIBREFERENCE', ''), 'kind': KIND.get(r.get('COMPONENTKINDVERSION2', r.get('COMPONENTKIND', '0')), 'k?'),
                          'uid': r.get('UNIQUEID', ''), 'desc': r.get('COMPONENTDESCRIPTION', ''), 'params': {}, 'des': ''}
    for r in body:
        if not r:
            continue
        o = r.get('OWNERINDEX')
        if o is None:
            continue
        o = int(o)
        if o not in comps:
            continue
        rt = r.get('RECORD')
        if rt == '34':
            comps[o]['des'] = r.get('TEXT', '')
        elif rt == '41':
            name = r.get('NAME', '')
            comps[o]['params'][name] = r.get('TEXT', '')
        elif rt == '45' and r.get('ISCURRENT') == 'T':
            comps[o]['footprint'] = r.get('MODELNAME', '')
    return list(comps.values())

if __name__ == '__main__':
    res = {}
    for p in sys.argv[1:]:
        res[os.path.basename(p)] = parse(p)
    json.dump(res, sys.stdout, indent=1, ensure_ascii=False)
