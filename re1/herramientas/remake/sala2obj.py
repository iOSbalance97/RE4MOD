"""sala2obj.py sala salida [max_tex]: vuelca una sala entera de RE4 (todas las piezas del SMD colocadas, en metros) a
OBJ con sus texturas, para estudiarla o reaprovechar partes."""
import sys, struct, os, glob
sys.path.insert(0, '/home/claude/tools'); sys.path.insert(0, '/home/claude/re4src/tools'); sys.path.insert(0, '/home/claude/re4src/tools/motion')
import re4inject as RI, drs, meshbin, gxtex
import numpy as np
from PIL import Image
meshbin._zero_pad = lambda *a, **k: None
_bs = gxtex.base_size          # formato 6 (RGBA8): 4 bytes por texel en teselas de 4x4; luego se pinta gris si no se decodifica
gxtex.base_size = lambda fmt, w, h: ((w + 3) // 4) * ((h + 3) // 4) * 64 if fmt == 6 else _bs(fmt, w, h)          # algunas salas del castillo traen relleno no nulo
sala, out = sys.argv[1], sys.argv[2]; TM = int(sys.argv[3]) if len(sys.argv) > 3 else 256; os.makedirs(out, exist_ok=True)
das = glob.glob(f'/home/claude/disc/ext1/files/St*/{sala}.das')[0]
sig, sr, snd, body, c = RI.read_das(das); e, _ = RI.parse_body(body)
smd = [d for t, d in e if drs.tag_name(t) == 'SMD'][0]
ver, flag, nw, bt, tt, mt = struct.unpack_from('>BBHIII', smd, 0)
tpl_o = tt + struct.unpack_from('>I', smd, tt)[0]; tx = gxtex.parse_tpl(smd[tpl_o:])
nbin = max(smd[0x10 + 0x48 * w + 0x24] for w in range(nw)) + 1
offs = [bt + struct.unpack_from('>I', smd, bt + 4 * i)[0] for i in range(nbin)] + [tpl_o]
def rot(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx
usados = set(); o = open(f'{out}/sala.obj', 'w'); o.write('mtllib sala.mtl\n'); vb = 1; vt = 1
for w in range(nw):
    ent = struct.unpack_from('>9f', smd, 0x10 + 0x48 * w); b = smd[0x10 + 0x48 * w + 0x24]
    try: m = meshbin.parse(smd[offs[b]:offs[b + 1]])
    except Exception as ex: print('pieza', w, 'no leída:', ex); continue
    R = rot(*ent[3:6]); S = np.array(ent[6:9]); T = np.array(ent[0:3])
    o.write(f'g w{w}\n')
    for i in range(len(m.vtx)):
        p = R @ (np.array(m.position(i)) * S) + T; o.write(f'v {p[0]/1000:.4f} {p[1]/1000:.4f} {p[2]/1000:.4f}\n')
    for s, t in m.tex: o.write(f'vt {s/256} {1-t/256}\n')
    for p in m.parts:
        o.write(f'usemtl {sala}_t{p.tex_id}\n'); usados.add(p.tex_id)
        for a, b2, c3 in p.triangles(): o.write(f'f {a[0]+vb}/{a[3]+vt} {b2[0]+vb}/{b2[3]+vt} {c3[0]+vb}/{c3[3]+vt}\n')
    vb += len(m.vtx); vt += len(m.tex)
with open(f'{out}/sala.mtl', 'w') as f:
    for i in sorted(usados):
        try: im = Image.fromarray(tx[i].decode())
        except Exception: im = Image.new('RGB', (8, 8), (128, 128, 128))          # formato que no sabemos leer
        im.thumbnail((TM, TM)); im.save(f'{out}/{sala}_t{i}.png'); f.write(f'newmtl {sala}_t{i}\nmap_Kd {sala}_t{i}.png\n')
print(out, nw, 'piezas', vb - 1, 'vértices', len(usados), 'texturas')
