"""extraer_obj.py: saca una pieza de un OBJ (por material y caja, o por mitad en x) a su propia carpeta con texturas y escala."""
import sys, os, re, shutil, numpy as np
def extraer(src, out, mat=None, caja=None, xmax=None, escala=1.0):
    os.makedirs(out, exist_ok=True); base = os.path.dirname(src); V = []; T = []; cur = None; caras = []; tex = {}
    mtl = None
    for l in open(src):
        if l.startswith('mtllib'): mtl = os.path.join(base, l.split()[1])
    if mtl:
        n_ = None
        for l in open(mtl):
            if l.startswith('newmtl'): n_ = l.split()[1]
            elif l.startswith('map_Kd') and n_: tex[n_] = os.path.join(base, l.split()[1])
    for l in open(src):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('usemtl'): cur = l.split()[1]
        elif l.startswith('f '): caras.append((cur, [x.split('/') for x in l.split()[1:]]))
    V = np.array(V); usados = set(); fo = open(f'{out}/pieza.obj', 'w'); fo.write('mtllib pieza.mtl\n'); vb = 1; lines = []
    for m, idx in caras:
        if mat and not re.search(mat, m or ''): continue
        P = V[[int(i[0]) - 1 for i in idx]]; c = P.mean(0)
        if caja is not None and not (np.all(c >= caja[:3]) and np.all(c <= caja[3:])): continue
        if xmax is not None and c[0] > xmax: continue
        if m not in usados: usados.add(m)
        s = []
        for k, i in enumerate(idx):
            fo.write('v %f %f %f\n' % tuple(P[k] * escala)); t = T[int(i[1]) - 1] if len(i) > 1 and i[1] else [0, 0]; fo.write('vt %f %f\n' % tuple(t)); s.append(f'{vb}/{vb}'); vb += 1
        fo.write(f'usemtl {m}\nf ' + ' '.join(s) + '\n')
    with open(f'{out}/pieza.mtl', 'w') as f:
        for m in usados:
            if m in tex and os.path.exists(tex[m]): shutil.copy(tex[m], out); f.write(f'newmtl {m}\nmap_Kd {os.path.basename(tex[m])}\n')
    print(out, vb - 1, 'vértices', len(usados), 'materiales')
