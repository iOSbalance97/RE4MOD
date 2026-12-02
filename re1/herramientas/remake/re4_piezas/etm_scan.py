import sys, struct, os, glob, json
sys.path.insert(0, '/home/claude/tools'); sys.path.insert(0, '/home/claude/re4src/tools'); sys.path.insert(0, '/home/claude/re4src/tools/motion')
import re4inject as RI, drs, meshbin
import numpy as np
res = {}
os.makedirs('/tmp/re4p/etm', exist_ok=True)
for das in sorted(glob.glob('/home/claude/disc/ext1/files/St*/r*.das')):
    sala = os.path.basename(das)[:4]
    try:
        sig, sr, snd, body, c = RI.read_das(das); e, _ = RI.parse_body(body)
    except Exception as ex: print(sala, ex); continue
    for t, d in e:
        if drs.tag_name(t) not in ('ETM', 'ITM'): continue
        n = struct.unpack('>I', d[:4])[0]; p = 0x20
        for k in range(n):
            if p + 0x40 > len(d): break
            sz = struct.unpack('>I', d[p:p + 4])[0]; name = d[p + 0x20:p + 0x40].split(b'\0')[0].decode('latin1')
            data = d[p + 0x40:p + sz]
            if name not in res and name.endswith(('.bin', '.tpl')):
                open(f'/tmp/re4p/etm/{name}', 'wb').write(data)
                info = dict(sala=sala, tag=drs.tag_name(t))
                if name.endswith('.bin'):
                    try:
                        m = meshbin.parse(data); P = np.array([m.position(i) for i in range(len(m.vtx))]) / 1000
                        info['dim'] = (P.max(0) - P.min(0)).round(2).tolist(); info['ntri'] = sum(len(list(q.triangles())) for q in m.parts)
                    except Exception as ex: info['err'] = str(ex)[:60]
                res[name] = info
            p += sz
            if sz == 0: break
json.dump(res, open('/tmp/re4p/etm.json', 'w'), indent=0)
print(len(res))
