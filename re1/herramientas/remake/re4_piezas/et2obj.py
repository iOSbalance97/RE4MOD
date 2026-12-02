"""et2obj.py etXXXX salida : modelo de ETM de RE4 (bin + tpl) a OBJ en metros"""
import sys, os
sys.path.insert(0, '/home/claude/re4src/tools'); sys.path.insert(0, '/home/claude/re4src/tools/motion')
import meshbin, gxtex
from PIL import Image
n, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
m = meshbin.parse(open(f'/tmp/re4p/etm/{n}.bin', 'rb').read())
tp = sys.argv[3] if len(sys.argv) > 3 else f'/tmp/re4p/etm/{n[:6]}.tpl'
if not os.path.exists(tp): tp = f'/tmp/re4p/etm/{n[:4]}00.tpl'
tx = gxtex.parse_tpl(open(tp, 'rb').read())
o = open(f'{out}/{n}.obj', 'w'); o.write(f'mtllib {n}.mtl\n')
for i in range(len(m.vtx)):
    x, y, z = m.position(i); o.write(f'v {x/1000} {y/1000} {z/1000}\n')
for s, t in m.tex: o.write(f'vt {s/256} {1-t/256}\n')
us = set()
for p in m.parts:
    o.write(f'usemtl {n}_t{p.tex_id}\n'); us.add(p.tex_id)
    for a, b, c in p.triangles(): o.write(f'f {a[0]+1}/{a[3]+1} {b[0]+1}/{b[3]+1} {c[0]+1}/{c[3]+1}\n')
with open(f'{out}/{n}.mtl', 'w') as f:
    for i in sorted(us):
        Image.fromarray(tx[i].decode()).save(f'{out}/{n}_t{i}.png'); f.write(f'newmtl {n}_t{i}\nmap_Kd {n}_t{i}.png\n')
print(n, len(m.vtx), sorted(us), len(tx))
