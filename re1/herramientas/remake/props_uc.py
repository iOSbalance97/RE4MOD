"""props_uc.py lista.json salida_dir : muebles y objetos sueltos de las salas de UC colocados en una sala nueva.
lista: [{"uc": "r108", "mat": "r108_desk_A", "caja": [x0,y0,z0,x1,y1,z1] (opcional, coords UC), "pos": [x,y,z], "giro": grados,
         "escala": 1.0, "que": "..."}]. Cada pieza se lleva con su base (y mínima) a pos y su centro en planta a (x,z).
Salida: props.obj + props.mtl + texturas (nombre único por sala de UC) para MODELOS_EXTRA de sala_mansion/sala_colision."""
import sys, os, json, re, shutil
import numpy as np
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
cache = {}
def cargar(uc):
    if uc in cache: return cache[uc]
    d = f'/home/claude/uc/m/{uc}'; f = f'{d}/sala_sin_env.obj' if os.path.exists(f'{d}/sala_sin_env.obj') else f'{d}/sala.obj'
    mt = {}; m = None
    for l in open(f'{d}/sala.mtl'):
        if l.startswith('newmtl'): m = l.split()[1]
        elif l.startswith('map_Kd'): mt[m] = l.split()[1]
    V = []; VT = []; F = []; M = []; m = None
    for l in open(f):
        if l.startswith('# envolvente'): break
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): VT.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('usemtl'): m = l.split()[1]
        elif l.startswith('f '):
            q = [x.split('/') for x in l.split()[1:]]
            for k in range(1, len(q) - 1):
                F.append([int(q[0][0]) - 1, int(q[k][0]) - 1, int(q[k + 1][0]) - 1, int(q[0][1]) - 1, int(q[k][1]) - 1, int(q[k + 1][1]) - 1]); M.append(m)
    cache[uc] = (d, mt, np.array(V), np.array(VT), np.array(F), np.array(M)); return cache[uc]
ov = []; ot = []; of = []; mats = {}
for p in L:
    d, mt, V, VT, F, M = cargar(p['uc'])
    sel = np.array([bool(re.search(p['mat'], str(m_) + ' ' + str(mt.get(m_, '')), re.I)) for m_ in M])
    if p.get('caja'):
        c = V[F[:, :3]].mean(1); lo = np.array(p['caja'][:3]); hi = np.array(p['caja'][3:])
        sel &= np.all((c >= lo) & (c <= hi), 1)
    if not sel.any(): print('  NADA:', p.get('que', p['mat'])); continue
    Fs = F[sel]; Ms = M[sel]; P = V[Fs[:, :3]].reshape(-1, 3)
    base = np.array([(P[:, 0].min() + P[:, 0].max()) / 2, P[:, 1].min(), (P[:, 2].min() + P[:, 2].max()) / 2])
    th = np.radians(p.get('giro', 0)); c_, s_ = np.cos(th), np.sin(th); R = np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])
    if p.get('espejo'): R = R @ np.diag([-1, 1, 1])
    e = p.get('escala', 1.0)
    for f_, m_ in zip(Fs, Ms):
        tri = (V[f_[:3]] - base) * e @ R.T + np.array(p['pos'])
        uv = VT[f_[3:]]
        if p.get('espejo'): tri = tri[::-1]; uv = uv[::-1]
        nm = f"p_{p['uc']}_{os.path.splitext(mt.get(m_, m_))[0]}"
        if nm not in mats:
            src = f"{d}/{mt.get(m_, '')}"
            if os.path.exists(src): shutil.copy(src, f'{out}/{nm}.png')
            else: print('  sin textura', m_); continue
            mats[nm] = f'{nm}.png'
        b = len(ov) + 1; ov += tri.tolist(); ot += uv.tolist(); of.append((nm, b))
    print(f"  {p.get('que', p['mat'])}: {sel.sum()} tri, tamaño {np.round((P.max(0) - P.min(0)) * e, 2)}")
with open(f'{out}/props.mtl', 'w') as fm:
    for nm, t in mats.items(): fm.write(f'newmtl {nm}\nKd 1 1 1\nmap_Kd {t}\n')
with open(f'{out}/props.obj', 'w') as fo:
    fo.write('mtllib props.mtl\n')
    for v in ov: fo.write(f'v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n')
    for t in ot: fo.write(f'vt {t[0]:.4f} {t[1]:.4f}\n')
    cur = None
    for nm, b in of:
        if nm != cur: fo.write(f'usemtl {nm}\n'); cur = nm
        fo.write(f'f {b}/{b} {b+1}/{b+1} {b+2}/{b+2}\n')
print(len(of), 'triángulos de muebles')
