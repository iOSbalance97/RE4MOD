"""pieza2obj.py sala w[,w2...] salida : vuelca piezas del SMD de una sala de RE4 a OBJ (coordenadas locales, metros) con sus texturas"""
import sys, struct, os, glob
sys.path.insert(0, '/home/claude/tools'); sys.path.insert(0, '/home/claude/re4src/tools'); sys.path.insert(0, '/home/claude/re4src/tools/motion')
import re4inject as RI, drs, meshbin, gxtex
from PIL import Image
sala, ws, out = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]; os.makedirs(out, exist_ok=True)
das = glob.glob(f'/home/claude/disc/ext1/files/St*/{sala}.das')[0]
sig, sr, snd, body, c = RI.read_das(das); e, _ = RI.parse_body(body)
smd = [d for t, d in e if drs.tag_name(t) == 'SMD'][0]
ver, flag, nw, bt, tt, mt = struct.unpack_from('>BBHIII', smd, 0)
tpl_o = tt + struct.unpack_from('>I', smd, tt)[0]; tx = gxtex.parse_tpl(smd[tpl_o:])
nbin = max(smd[0x10 + 0x48 * w + 0x24] for w in range(nw)) + 1
offs = [bt + struct.unpack_from('>I', smd, bt + 4 * i)[0] for i in range(nbin)] + [tpl_o]
usados = set(); o = open(f'{out}/pieza.obj', 'w'); o.write('mtllib pieza.mtl\n'); vb = 1
for w in ws:
    b = smd[0x10 + 0x48 * w + 0x24]; m = meshbin.parse(smd[offs[b]:offs[b + 1]])
    for i in range(len(m.vtx)):
        x, y, z = m.position(i); o.write(f'v {x/1000} {y/1000} {z/1000}\n')
    for s, t in m.tex: o.write(f'vt {s/256} {1-t/256}\n')
    for p in m.parts:
        o.write(f'usemtl {sala}_t{p.tex_id}\n'); usados.add(p.tex_id)
        for a, b2, c3 in p.triangles(): o.write(f'f {a[0]+vb}/{a[3]+vb} {b2[0]+vb}/{b2[3]+vb} {c3[0]+vb}/{c3[3]+vb}\n')
    vb += len(m.vtx)
with open(f'{out}/pieza.mtl', 'w') as f:
    for i in sorted(usados):
        Image.fromarray(tx[i].decode()).save(f'{out}/{sala}_t{i}.png'); f.write(f'newmtl {sala}_t{i}\nmap_Kd {sala}_t{i}.png\n')
print(out, vb - 1, 'vértices', sorted(usados))
