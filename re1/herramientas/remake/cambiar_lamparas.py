"""cambiar_lamparas.py sala [--aplicar] : cambia las lámparas, candelabros y apliques de UC de una sala ya convertida
(salas_uc5/<sala>) por los del castillo de RE4 (modelos/re4p): arañas de hierro con velas (techo), apliques de
pared (pared) y candeleros de bronce (sobre mesas o muebles).

Cada objeto de UC se reconoce por sus materiales (lamparas_uc.json: regex por sala) y se separa en grupos por
cercanía; según dónde está (pegado al techo, pegado a una pared o apoyado) se elige la pieza del castillo, se pone en
el mismo sitio con su tamaño y se quitan los triángulos de UC del grupo. Sin --aplicar solo lista lo que haría.
Con --aplicar escribe la sala nueva (sala.obj/mtl y texturas) en el mismo directorio (copia .orig la primera vez)."""
import sys, os, re, json, shutil
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, '/home/claude/re1gc/work'); sys.path.insert(0, '/home/claude/tools')
from piezas import Piezas, aplique_re4, candelero_re4, arana_re4
from hmap import floors, heights
r = sys.argv[1]; APLICAR = '--aplicar' in sys.argv
D = f'/home/claude/re1gc/salas_uc5/{r}'
CFG = json.load(open('/home/claude/re1gc/work/lamparas_uc.json'))[r]
if not os.path.exists(f'{D}/sala.obj.orig'): shutil.copy(f'{D}/sala.obj', f'{D}/sala.obj.orig'); shutil.copy(f'{D}/sala.mtl', f'{D}/sala.mtl.orig')
L = open(f'{D}/sala.obj.orig').read().splitlines()
V = []; VT = []; caras = []; cur = None
for l in L:
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '): VT.append(l)
    elif l.startswith('usemtl'): cur = l.split()[1]
    elif l.startswith('f '): caras.append((cur, l))
V = np.array(V)
pat = re.compile(CFG['mat'], re.I)
idx_l = [i for i, (m, l) in enumerate(caras) if pat.search(m)]
def cen(l): return V[[int(x.split('/')[0]) - 1 for x in l.split()[1:4]]].mean(0)
C = np.array([cen(caras[i][1]) for i in idx_l])
# grupos por cercanía (unión-búsqueda sobre centroides a menos de eps)
eps = CFG.get('eps', 0.35); par = list(range(len(C)))
def raiz(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for a, b in cKDTree(C).query_pairs(eps): par[raiz(a)] = raiz(b)
G = {}
for k in range(len(C)): G.setdefault(raiz(k), []).append(k)
# paredes y techo de la sala (colisión) para saber dónde está cada grupo
Vc = []; Fc = []
for l in open(f'{D}/colision.obj'):
    if l.startswith('v '): Vc.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('f '): Fc.append([int(x.split('/')[0]) - 1 for x in l.split()[1:4]])
Tc = np.array(Vc)[np.array(Fc)]; nc = np.cross(Tc[:, 1] - Tc[:, 0], Tc[:, 2] - Tc[:, 0]); nc /= np.linalg.norm(nc, axis=1)[:, None] + 1e-12
Wc = Tc[np.abs(nc[:, 1]) < 0.3]
def pared_cercana(p, alt=True):
    """punto más cercano de un muro de colisión a la altura de p, en planta: (distancia, normal hacia p)"""
    best = (9e9, None)
    for t in Wc:
        if alt and not (t[:, 1].min() - 0.2 <= p[1] <= t[:, 1].max() + 0.2): continue
        a, b = t[np.argsort(t[:, 0] + t[:, 2])[[0, -1]]][:, [0, 2]]
        ab = b - a; L2 = ab @ ab
        if L2 < 1e-6: continue
        s = np.clip(((p[[0, 2]] - a) @ ab) / L2, 0, 1); q = a + ab * s; d = np.linalg.norm(p[[0, 2]] - q)
        if d < best[0]: best = (d, (p[[0, 2]] - q) / max(d, 1e-6))
    if best[1] is None and alt: return pared_cercana(p, False)
    return best
P = Piezas(f'/home/claude/re1gc/modelos/lamparas_{r}'); TF = floors(f'{D}/colision.obj')
quitar = set(); luces = []; info = []
for g, ks in G.items():
    if len(ks) < CFG.get('min_tri', 6): continue
    pts = C[ks]; lo, hi = pts.min(0), pts.max(0); c = (lo + hi) / 2; tam = hi - lo
    dpar, npar = pared_cercana(c)
    forz = next((f for f in CFG.get('forzar', []) if np.linalg.norm(np.array(f['c']) - c[[0, 2]]) < f.get('r', 0.3)), None)
    if forz: tipo = forz['tipo']
    hs = [h for h in heights(TF, c[0], c[2]) if h <= lo[1] + 0.05]; suelo = max(hs) if hs else 0.0
    if forz: pass
    elif lo[1] - suelo > CFG.get('h_arana', 2.3): tipo = 'arana'          # cuelga del techo
    elif dpar < CFG.get('d_pared', 0.45) and lo[1] - suelo > 1.0 and tam[1] < 0.8: tipo = 'aplique'
    else: tipo = 'candelero'
    if tipo == 'nada': continue
    if tipo == 'arana':
        diam = float(np.clip(CFG.get('diam_arana', 0.9), 0.6, 1.8)); luces.append(arana_re4(P, c[0], hi[1] + 0.02, c[2], diam))
    elif tipo == 'aplique':
        base = c[[0, 2]] - npar * dpar          # en la pared
        luces.append(aplique_re4(P, base[0], c[1] + tam[1] * 0.25, base[1], npar[0], npar[1], escala=float(np.clip(tam[1] / 0.233 * 0.9, 1.4, 2.4))))
    elif tipo == 'candelero' and max(tam[0], tam[2]) > 0.3:          # candelabro de varios brazos -> tres candeleros juntos
        e_ = np.array([1.0, 0.0]) if tam[0] >= tam[2] else np.array([0.0, 1.0]); alto = float(np.clip(tam[1] * 0.7, 0.3, 0.6))
        for k_, (dx, f_) in enumerate(((0.0, 1.0), (-0.13, 0.82), (0.13, 0.82))):
            luz = candelero_re4(P, c[0] + e_[0] * dx, lo[1] - 0.01, c[2] + e_[1] * dx, alto * f_)
            if k_ == 0: luces.append(luz)
    else:
        alto = float(np.clip(tam[1] * 0.8, 0.25, 0.6)); luces.append(candelero_re4(P, c[0], lo[1] - 0.01, c[2], alto))
    for k in ks: quitar.add(idx_l[k])
    info.append((tipo, np.round(c, 2).tolist(), (npar.tolist() if npar is not None else [0.7, 0.7]), np.round(tam, 2).tolist(), 'pared', round(dpar, 2), 'sobre suelo', round(lo[1] - suelo, 2), len(ks)))
for t in sorted(info): print(t[0], t[1], *t[3:])
json.dump([[t[0], t[1], t[2]] for t in info], open(f'/tmp/lamp_{r}.json', 'w'))
# extra: materiales que van con las lámparas (llamas, velas sueltas, cristales del farol) dentro de las cajas quitadas
if CFG.get('mat_extra'):
    pe = re.compile(CFG['mat_extra'], re.I)
    cajas = [(C[ks].min(0) - 0.12, C[ks].max(0) + 0.12) for g, ks in G.items() if any(idx_l[k] in quitar for k in ks)]
    for i, (m, l) in enumerate(caras):
        if pe.search(m):
            p = cen(l)
            if any((p >= a).all() and (p <= b).all() for a, b in cajas): quitar.add(i)
P.escribir()
print(len(info), 'objetos;', len(quitar), 'triángulos de UC fuera')
if not APLICAR: sys.exit()
# sala nueva: la de UC sin esos triángulos + las piezas del castillo
Lp = open(f'{P.out}/piezas.obj').read().splitlines()
out = []; nv = len(V); nvt = len(VT)
out += [l for l in L if not l.startswith('f ') and not l.startswith('usemtl')]
cur = None
for i, (m, l) in enumerate(caras):
    if i in quitar: continue
    if m != cur: out.append(f'usemtl {m}'); cur = m
    out.append(l)
vb = 0; vtb = 0
for l in Lp:
    if l.startswith('v '): out.append(l)
    elif l.startswith('vt '): out.append(l)
for l in Lp:
    if l.startswith('usemtl'): out.append(l)
    elif l.startswith('f '):
        ps = []
        for x in l.split()[1:]:
            a, b = x.split('/'); ps.append(f'{int(a) + nv}/{int(b) + nvt}')
        out.append('f ' + ' '.join(ps))
# los v/vt de las piezas van después de los de la sala: el orden de índices se mantiene si se escriben antes de las caras
vs = [l for l in out if l.startswith('v ') or l.startswith('vt ') or l.startswith('mtllib') or l.startswith('o ') or l.startswith('g ')]
fs = [l for l in out if l.startswith('f ') or l.startswith('usemtl')]
vv = [l for l in vs if l.startswith('v ')]; vt = [l for l in vs if l.startswith('vt ')]; otros = [l for l in vs if not (l.startswith('v ') or l.startswith('vt '))]
open(f'{D}/sala.obj', 'w').write('\n'.join(otros + vv + vt + fs) + '\n')
mt = open(f'{D}/sala.mtl.orig').read()
for l in open(f'{P.out}/piezas.mtl'):
    mt += l
    if l.startswith('map_Kd'):
        fn = l.split()[1]; shutil.copy(f'{P.out}/{fn}', f'{D}/{fn}')
open(f'{D}/sala.mtl', 'w').write(mt)
json.dump(luces, open(f'{D}/luces_castillo.json', 'w'))
print('sala escrita:', D)
