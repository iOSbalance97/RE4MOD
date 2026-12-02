"""Recorre las salas de RE4 y saca las piezas (entradas del SMD) con su caja, para buscar muebles."""
import sys, struct, os, json, glob
sys.path.insert(0, '/home/claude/tools'); sys.path.insert(0, '/home/claude/re4src/tools'); sys.path.insert(0, '/home/claude/re4src/tools/motion')
import re4inject as RI, drs, meshbin
import numpy as np
res = []
for das in sorted(glob.glob('/home/claude/disc/ext1/files/St*/r*.das')):
    try:
        sig, sr, snd, body, c = RI.read_das(das); e, _ = RI.parse_body(body)
        smd = [d for t, d in e if drs.tag_name(t) == 'SMD'][0]
        ver, flag, nw, bt, tt, mt = struct.unpack_from('>BBHIII', smd, 0)
        tpl_o = tt + struct.unpack_from('>I', smd, tt)[0]
        nbin = max(smd[0x10 + 0x48 * w + 0x24] for w in range(nw)) + 1
        offs = [bt + struct.unpack_from('>I', smd, bt + 4 * i)[0] for i in range(nbin)] + [tpl_o]
        for w in range(nw):
            ent = struct.unpack_from('>9f', smd, 0x10 + 0x48 * w); b = smd[0x10 + 0x48 * w + 0x24]
            m = meshbin.parse(smd[offs[b]:offs[b + 1]])
            P = np.array([m.position(i) for i in range(len(m.vtx))]) / 1000.0
            if not len(P): continue
            d = P.max(0) - P.min(0)
            ntri = sum(len(list(p.triangles())) for p in m.parts)
            res.append(dict(sala=os.path.basename(das)[:4], w=w, bin=b, dim=d.round(2).tolist(), ntri=ntri, ent=[round(x, 3) for x in ent]))
    except Exception as ex:
        print(das, ex)
json.dump(res, open('/tmp/re4p/piezas.json', 'w'))
print(len(res))
