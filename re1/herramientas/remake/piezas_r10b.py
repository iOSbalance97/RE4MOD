"""piezas_r10b.py: patio y cementerio (r10b) al que se sale desde el vestíbulo, y la cripta de abajo.
Arriba: rellano ante la fachada del vestíbulo y escalera de jardín abierta en U con balaustrada de piedra alrededor de
un parterre; a la derecha el ala de la galería de los cuadros, con el jardín de la máscara cerrado con verja y la
puerta de verja (r117). Paseo con verjas de forja del cementerio de RE4 (r108), campo de tumbas, árboles secos y
bosque en capas hacia la niebla. Al fondo, el monumento del ángel: arco, mosaico del ángel y medallón con el hueco de
la punta de flecha, y delante el foso con la escalera a la cripta. Abajo: cripta de piedra con arcos fajones,
sarcófagos tallados y antorchas."""
import sys, json, os
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work'); sys.path.insert(0, '/home/claude/tools')
from piezas import Piezas, importar_obj, antorcha_re4, candelero_re4, macetero_uc
from hmap import floors, heights
U = '/home/claude/uc/m'; M = f'{U}/m10b'; C = '/home/claude/re1gc/castillo'; RP = '/home/claude/re1gc/modelos/re4p'
OSC = float(os.environ.get('OSCURO', 0.7))
P = Piezas(sys.argv[1])
COL = '/home/claude/re1gc/salas/r10b/colision.obj'; TF = floors(COL)
def ys(x, z, ref=10.0):
    h = heights(TF, x, z)
    if not len(h): return None
    return float(h[np.argmin(abs(h - ref))])
rng = np.random.default_rng(10)
piedra = P.mat('pt_piedra', f'{M}/cas_papel.png', OSC); zoc = P.mat('pt_zocalo', f'{M}/cas_zocalo.png', OSC)
alb = P.mat('pt_albardilla', f'{M}/cas_listel.png', OSC); cesped = P.mat('pt_cesped', f'{C}/r225_01_008.png', OSC * 0.8)
tejado = P.mat('pt_tejado', f'{C}/r214_01_052.png', OSC * 0.6); ventana = P.mat('pt_ventana', f'{U}/r111/r111_wakuwindow.png', 0.4)
bosque = P.mat('pt_bosque', f'{U}/r111/r111_alfa_forest_m.png', 0.45); talla = P.mat('pt_talla', f'{C}/r21a_01_042.png', OSC)
cornisa = P.mat('pt_cornisa', f'{C}/r20d_01_042.png' if os.path.exists(f'{C}/r20d_01_042.png') else f'{U}/r111/r111_ue_ishi.png', OSC)
LUZ = []; LLAMAS = []; CAJAS = []          # CAJAS: colisión de los objetos (x0, x1, z0, z1, y0, y1)

def Q(m, a, b, c, d, uv, dos=True): P.quad(m, [a, b, c, d], uv, dos=dos)
def muro(m, a, b, y0, y1, esc=2.5, dos=True, u0=0.0):
    """paño vertical de a=(x,z) a b de y0 a y1 (y0, y1 escalares o pares (en a, en b))"""
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a)
    ya0, yb0 = (y0, y0) if np.isscalar(y0) else y0; ya1, yb1 = (y1, y1) if np.isscalar(y1) else y1
    Q(m, (a[0], ya0, a[1]), (b[0], yb0, b[1]), (b[0], yb1, b[1]), (a[0], ya1, a[1]), [[u0, ya0 / esc], [u0 + L / esc, yb0 / esc], [u0 + L / esc, yb1 / esc], [u0, ya1 / esc]], dos)

# ---------------- segmentos de la colisión (paredes del patio)
V = []; F = []
for l in open(COL):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('f '): F.append([int(t.split('/')[0]) - 1 for t in l.split()[1:4]])
V = np.array(V); T = V[np.array(F)]
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
SEG = {}
for t, nn in zip(T, n):
    if abs(nn[1]) > 0.3 or t[:, 1].min() < 8.5: continue
    p = t[:, [0, 2]]; tg = np.array([-nn[2], nn[0]]); o = np.argsort(p @ tg)
    ka, kb = tuple(p[o[0]].round(1)), tuple(p[o[-1]].round(1))
    if (ka, kb) in SEG or (kb, ka) in SEG: continue
    SEG[(ka, kb)] = np.array([nn[0], nn[2]])
def es_verja(a, b):
    c = (np.array(a) + np.array(b)) / 2
    return -25.1 <= c[1] <= -13.8 or (c[1] < -13.85 and c[0] > -5.0)
def suelo_lado(a, b, nrm):
    c = (np.array(a) + np.array(b)) / 2 + nrm * 0.3
    return ys(c[0], c[1], 11.0) or 10.0

NV = [0]
FL = np.load('/home/claude/re1gc/modelos/flood_r10b.npy'); FLc = FL[(FL[:, 1] > 9.5)]
from scipy.spatial import cKDTree
kd = cKDTree(FLc[:, [0, 2]])
# ---------------- verjas del cementerio de RE4 (pretil de piedra, barrotes de forja y pilares)
for (a, b), nrm in SEG.items():
    if not es_verja(a, b): continue
    a_ = np.array(a); b_ = np.array(b); L = np.linalg.norm(b_ - a_)
    if L < 0.4: continue
    nseg = max(1, int(np.ceil(L / 3.2))); e = (L / nseg) / 3.11; d = (b_ - a_) / L
    g = np.degrees(np.arctan2(-d[1], d[0]))
    nf = np.array([-d[1], d[0]]); m_ = (a_ + b_) / 2
    if kd.query(m_ + nf * 0.5)[0] < kd.query(m_ - nf * 0.5)[0]: nf = -nf          # hacia fuera del paseo
    for k in range(nseg):
        c = a_ + d * (L / nseg) * (k + 0.5) + nf * 0.36          # la verja (0.74 de fondo) entera fuera del paso
        importar_obj(P, f'{RP}/r108_256/pieza.obj', (c[0], 9.98, c[1]), giro=g, escala=e, prefijo='re4'); NV[0] += 1

# ================= jardín abierto: la mansión detrás, escalera de jardín con balaustrada, jardín de la máscara
balaus = P.mat('pt_balaustre', f'{M}/cas_listel.png', OSC * 0.72); albb = P.mat('pt_albardilla_bal', f'{M}/cas_listel.png', OSC * 0.78)
losas = P.mat('pt_losas', f'{M}/cas_suelo.png', OSC * 0.9)
tapia = P.mat('pt_tapiado', f'{M}/cas_zocalo.png', OSC * 0.75)
def walk(x, z):
    """altura del paso en (x, z) si es pisable (flood), si no None"""
    dd, k = kd.query([x, z])
    return float(FLc[k, 1]) if dd < 0.32 else None
def prisma_tramo(m, A, B, nrm, hA, hB, y0, y1, ancho, esc=0.8):
    """prisma a lo largo de A->B (alturas del paso hA, hB), de hX+y0 a hX+y1, centrado ancho/2 a cada lado de la línea"""
    for s_ in (1, -1):
        pa, pb = A + nrm * s_ * ancho / 2, B + nrm * s_ * ancho / 2; L = np.linalg.norm(B - A)
        Q(m, (pa[0], hA + y0, pa[1]), (pb[0], hB + y0, pb[1]), (pb[0], hB + y1, pb[1]), (pa[0], hA + y1, pa[1]), [[0, 0], [L / esc, 0], [L / esc, (y1 - y0) / esc], [0, (y1 - y0) / esc]])
    for yy_ in (y0, y1):
        pa, pb, pc, pd = A + nrm * ancho / 2, B + nrm * ancho / 2, B - nrm * ancho / 2, A - nrm * ancho / 2
        Q(m, (pa[0], hA + yy_, pa[1]), (pb[0], hB + yy_, pb[1]), (pc[0], hB + yy_, pc[1]), (pd[0], hA + yy_, pd[1]), [[0, 0], [np.linalg.norm(B - A) / esc, 0], [np.linalg.norm(B - A) / esc, ancho / esc], [0, ancho / esc]])
def balaustrada(a, b, lado_paso, suelo_fuera=9.95, machon_ini=True, machon_fin=True, alto=0.98):
    """balaustrada de piedra sobre el borde del paso: muro de contención por fuera desde el jardín hasta el paso,
    pretil, balaustres torneados, albardilla siguiendo la pendiente de la escalera y machones con remate"""
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L
    nrm = np.array([-t[1], t[0]])
    if nrm @ np.array(lado_paso) < 0: nrm = -nrm          # nrm apunta al paso
    n_ = max(2, int(np.ceil(L / 0.45)))
    S = [a + (b - a) * k / n_ for k in range(n_ + 1)]
    H = []
    for p in S:
        h = None
        for dd in (0.25, 0.4, 0.6, 0.9):
            h = walk(*(p + nrm * dd))
            if h is not None: break
        H.append(h)
    if all(h is None for h in H): return
    for k in range(len(H)):          # rellena huecos con el vecino
        if H[k] is None: H[k] = next((H[j] for j in sorted(range(len(H)), key=lambda j: abs(j - k)) if H[j] is not None))
    eje = [p - nrm * 0.12 for p in S]          # la balaustrada va por fuera del paso (sin quitar sitio al pasillo)
    for k in range(n_):
        A, B = eje[k], eje[k + 1]; hA, hB = H[k], H[k + 1]
        oa, ob = A - nrm * 0.13, B - nrm * 0.13          # muro de contención por la cara de fuera
        Q(zoc, (oa[0], suelo_fuera, oa[1]), (ob[0], suelo_fuera, ob[1]), (ob[0], hB + 0.16, ob[1]), (oa[0], hA + 0.16, oa[1]),
          [[k * L / n_ / 0.95, suelo_fuera / 0.95], [(k + 1) * L / n_ / 0.95, suelo_fuera / 0.95], [(k + 1) * L / n_ / 0.95, (hB + 0.16) / 0.95], [k * L / n_ / 0.95, (hA + 0.16) / 0.95]])
        prisma_tramo(piedra, A, B, nrm, hA, hB, 0.0, 0.16, 0.26)          # pretil
        prisma_tramo(albb, A, B, nrm, hA, hB, alto - 0.12, alto, 0.32)          # albardilla
        nb = max(1, int(round(np.linalg.norm(B - A) / 0.22)))
        for j in range(nb):
            f = (j + 0.5) / nb; c = A + (B - A) * f; yy = hA + (hB - hA) * f
            P.torneado((c[0], yy + 0.16, c[1]), alto - 0.28, [(0, 0.05), (0.10, 0.036), (0.32, 0.072), (0.62, 0.045), (0.85, 0.03), (1, 0.05)], balaus, lados=5, uv=(1, 1))
    # machones en los extremos y cada ~2.4 m, con bola de remate
    nm = int(L / 2.4)
    idx = sorted(set(([0] if machon_ini else []) + ([n_] if machon_fin else []) + [int(round(n_ * q / (nm + 1))) for q in range(1, nm + 1)]))
    for k in idx:
        c = eje[k]; h = H[k]
        P.caja((c[0] - 0.17, suelo_fuera, c[1] - 0.17), (c[0] + 0.17, h + alto + 0.12, c[1] + 0.17), piedra, 0.5)
        P.caja((c[0] - 0.21, h + alto + 0.12, c[1] - 0.21), (c[0] + 0.21, h + alto + 0.2, c[1] + 0.21), albb, 0.4)
        P.torneado((c[0], h + alto + 0.2, c[1]), 0.3, [(0, 0.08), (0.25, 0.05), (0.6, 0.11), (0.9, 0.07), (1, 0.0)], balaus, lados=8)
def verja_re4(a, b, fuera, pilar_ini=False, pilar_fin=False):
    """verja de forja del cementerio de RE4 (pretil, barrotes y pilares) de a a b, desplazada hacia 'fuera'"""
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L
    nseg = max(1, int(np.ceil(L / 3.2))); e = (L / nseg) / 3.11
    g = np.degrees(np.arctan2(-d[1], d[0])); nf = np.array([-d[1], d[0]])
    if nf @ np.array(fuera) < 0: nf = -nf
    for k in range(nseg):
        c = a + d * (L / nseg) * (k + 0.5) + nf * 0.36
        importar_obj(P, f'{RP}/r108_256/pieza.obj', (c[0], 9.98, c[1]), giro=g, escala=np.array([e, 1.0, 1.0]), prefijo='re4'); NV[0] += 1          # largo a medida, alto entero
    for p, si in ((a, pilar_ini), (b, pilar_fin)):
        if si: importar_obj(P, f'{RP}/r108_273/pieza.obj', (p[0] + nf[0] * 0.36, 9.98, p[1] + nf[1] * 0.36), giro=g, escala=1.0, prefijo='re4')
def ventanas(a, b, nin, y0, y1, paso=2.6, ancho=1.1, alto=2.0, filas=None, saltar=()):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); dd = (b - a) / L
    for k in range(int(L / paso)):
        q = a + dd * (paso / 2 + paso * k) + nin * 0.02
        if any(abs((q - np.array(sx)) @ dd) < paso * 0.5 for sx in saltar): continue
        for yv in (filas if filas is not None else np.arange(y0, y1 - alto + 0.01, 3.6)):
            h = ancho / 2
            Q(ventana, (q[0] - dd[0] * h, yv, q[1] - dd[1] * h), (q[0] + dd[0] * h, yv, q[1] + dd[1] * h), (q[0] + dd[0] * h, yv + alto, q[1] + dd[1] * h), (q[0] - dd[0] * h, yv + alto, q[1] - dd[1] * h), [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
            P.caja(tuple(np.minimum([q[0] - dd[0] * (h + 0.1), yv - 0.14, q[1] - dd[1] * (h + 0.1)], [q[0] + dd[0] * (h + 0.1) + nin[0] * 0.14, yv - 0.02, q[1] + dd[1] * (h + 0.1) + nin[1] * 0.14])),
                   tuple(np.maximum([q[0] - dd[0] * (h + 0.1), yv - 0.14, q[1] - dd[1] * (h + 0.1)], [q[0] + dd[0] * (h + 0.1) + nin[0] * 0.14, yv - 0.02, q[1] + dd[1] * (h + 0.1) + nin[1] * 0.14])), alb, 0.4)          # alféizar
def imposta(a, b, nin, y, alto=0.22, vuelo=0.16):
    pa, pb = np.array(a, float), np.array(b, float)
    lo = np.minimum(pa, pb + nin * vuelo); hi = np.maximum(pa, pb + nin * vuelo)
    lo2 = np.minimum(lo, np.minimum(pa + nin * vuelo, pb)); hi2 = np.maximum(hi, np.maximum(pa + nin * vuelo, pb))
    P.caja((lo2[0], y, lo2[1]), (hi2[0], y + alto, hi2[1]), alb, 0.4)

# ---- cuerpo central de la mansión (vestíbulo): fachada en z -7.1 con la puerta del rellano; tres plantas de alto
ALTO = 3.4
ZF = -7.07; YT = 23.0
nin_f = np.array([0.0, -1.0])
muro(piedra, (-16.0, ZF), (-11.5, ZF), 9.95, YT, 2.5)          # tramo sin muro de colisión: desde el jardín
muro(piedra, (-11.5, ZF), (-5.8, ZF), 9.95, YT, 2.5)          # 3 cm detrás del muro de sala_mansion, también bajo la escalera
muro(piedra, (-5.8, ZF), (8.0, ZF), 16.4, YT, 2.5)          # por encima del tejado de la galería
muro(zoc, (-16.0, ZF - 0.02), (-11.5, ZF - 0.02), 9.95, 10.9, 0.95)
for y_ in (14.75, YT - 0.45): imposta((-16.0, ZF), (8.0, ZF), nin_f, y_) if y_ > 16 else imposta((-16.0, ZF), (-5.8, ZF), nin_f, y_)
ventanas((-16.0, ZF), (-5.8, ZF), nin_f, 15.6, YT - 0.6, saltar=[(-6.56, ZF)])
ventanas((-5.8, ZF), (8.0, ZF), nin_f, 0, 0, filas=[19.2])
ventanas((-16.0, ZF), (-11.5, ZF), nin_f, 0, 0, filas=[11.2])
# ventana alta sobre la puerta: óculo con cerco
P.caja((-7.15, 17.3, ZF - 0.16), (-5.97, 17.45, ZF), alb, 0.4)
Q(ventana, (-6.98, 17.5, ZF - 0.02), (-6.14, 17.5, ZF - 0.02), (-6.14, 19.6, ZF - 0.02), (-6.98, 19.6, ZF - 0.02), [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
P.caja((-7.25, YT - 0.2, ZF - 0.3), (8.0, YT + 0.15, ZF + 0.02), alb, 0.4)          # cornisa
P.caja((-16.0, YT - 0.2, ZF - 0.3), (-7.25, YT + 0.15, ZF + 0.02), alb, 0.4)
Q(tejado, (-16.2, YT + 0.15, ZF - 0.3), (8.2, YT + 0.15, ZF - 0.3), (8.2, YT + 2.6, ZF + 4.2), (-16.2, YT + 2.6, ZF + 4.2), [[0, 0], [16.3, 0], [16.3, 3.2], [0, 3.2]])
muro(piedra, (-16.0, ZF), (-16.0, ZF + 6.0), 9.95, YT, 2.5)          # esquina oeste del cuerpo central

# ---- ala de la galería de los cuadros (r117): crujía de una planta alta que sale de la fachada hacia el jardín,
# a la derecha del rellano; su fachada sur da al jardín de la máscara y tiene el arco tapiado que se abrirá después
GX0, GX1, GZ, YG = -5.80, 8.0, -9.40, 16.4
nin_g = np.array([0.0, -1.0])
muro(piedra, (GX0, GZ), (GX1, GZ), 9.95, YG, 2.5)
muro(zoc, (GX0, GZ - 0.02), (GX1, GZ - 0.02), 9.95, 10.9, 0.95)
muro(piedra, (GX0 + 0.02, ZF + 0.06), (GX0 + 0.02, GZ), 9.95, YG, 2.5)          # testero hacia el rellano (entra 6 cm en la fachada: sin rendija en la esquina)
imposta((GX0, GZ), (GX1, GZ), nin_g, 13.2, 0.18, 0.12)
P.caja((GX0 - 0.25, YG - 0.2, GZ - 0.3), (GX1, YG + 0.12, GZ + 0.02), alb, 0.4)          # cornisa
P.caja((GX0 - 0.25, YG - 0.2, GZ), (GX0 + 0.02, YG + 0.12, ZF), alb, 0.4)
Q(tejado, (GX0 - 0.3, YG + 0.12, GZ - 0.35), (GX1, YG + 0.12, GZ - 0.35), (GX1, 18.5, ZF - 0.03), (GX0 - 0.3, 18.5, ZF - 0.03), [[0, 0], [9, 0], [9, 2.2], [0, 2.2]])          # tejado a un agua contra el vestíbulo
for xg in (GX0 + 0.02, GX1):
    P.tri(piedra, [(xg, YG, GZ), (xg, YG, ZF), (xg, 18.5, ZF)], [[0, YG / 2.5], [0.9, YG / 2.5], [0.9, 18.5 / 2.5]], dos=True)
muro(piedra, (GX1, ZF), (GX1, GZ), 9.95, YG, 2.5)          # testero este
ventanas((-0.8, GZ), (GX1, GZ), nin_g, 0, 0, paso=2.6, ancho=1.0, alto=2.4, filas=[13.6])
ventanas((-0.8, GZ), (GX1, GZ), nin_g, 0, 0, paso=2.6, ancho=0.8, alto=1.3, filas=[10.9])
# arco tapiado en el eje del jardín y de la verja (x -3.05): dovelas de piedra y relleno de mampostería más oscura
AX, AR, AY = -3.05, 0.85, 12.35
zA = GZ - 0.03
muro(tapia, (AX - AR, zA), (AX + AR, zA), 9.95, AY, 0.95)
pts = [(AX + AR * np.cos(a), AY + AR * np.sin(a)) for a in np.linspace(0, np.pi, 17)]
for k in range(16):
    (x0_, y0_), (x1_, y1_) = pts[k], pts[k + 1]
    P.tri(tapia, [(AX, AY, zA), (x0_, y0_, zA), (x1_, y1_, zA)], [[AX / 0.95, AY / 0.95], [x0_ / 0.95, y0_ / 0.95], [x1_ / 0.95, y1_ / 0.95]], dos=True)
    a0, a1 = np.pi * k / 16, np.pi * (k + 1) / 16          # dovela: corona de 0.26 de canto y 0.10 de vuelo
    o0 = (AX + (AR + 0.26) * np.cos(a0), AY + (AR + 0.26) * np.sin(a0)); o1 = (AX + (AR + 0.26) * np.cos(a1), AY + (AR + 0.26) * np.sin(a1))
    i0 = (AX + AR * np.cos(a0), AY + AR * np.sin(a0)); i1 = (AX + AR * np.cos(a1), AY + AR * np.sin(a1))
    zf3 = GZ - 0.10
    Q(alb, (i0[0], i0[1], zf3), (o0[0], o0[1], zf3), (o1[0], o1[1], zf3), (i1[0], i1[1], zf3), [[0, 0], [0.26 / 0.4, 0], [0.26 / 0.4, 0.33], [0, 0.33]])
    Q(alb, (i0[0], i0[1], GZ), (i0[0], i0[1], zf3), (i1[0], i1[1], zf3), (i1[0], i1[1], GZ), [[0, 0], [0.25, 0], [0.25, 0.33], [0, 0.33]])
    Q(alb, (o0[0], o0[1], GZ), (o0[0], o0[1], zf3), (o1[0], o1[1], zf3), (o1[0], o1[1], GZ), [[0, 0], [0.25, 0], [0.25, 0.33], [0, 0.33]])
for s_ in (-1, 1):          # jambas del arco
    xj = AX + s_ * (AR + 0.13)
    P.caja((xj - 0.13, 9.95, GZ - 0.10), (xj + 0.13, AY, GZ), alb, 0.4)
P.caja((AX - 0.16, AY + AR + 0.1, GZ - 0.13), (AX + 0.16, AY + AR + 0.42, GZ), alb, 0.3)          # clave

# ---- balaustradas de la escalera de jardín (en U alrededor del parterre) y del arranque del paseo
balaustrada((-11.5, -7.15), (-11.5, -12.05), (1, 0))                     # tramo oeste, por fuera
balaustrada((-9.7, -8.5), (-5.85, -8.5), (0, 1))                          # tramo alto, hacia el parterre
balaustrada((-9.7, -8.5), (-9.7, -10.4), (-1, 0), machon_ini=False)       # tramo oeste, hacia el parterre
balaustrada((-11.7, -12.0), (-9.3, -13.0), (0.38, 0.93))                  # pie de la escalera
balaustrada((-9.3, -13.0), (-7.4, -13.0), (0, 1), machon_ini=False)      # arranque del paseo, lado sur
balaustrada((-9.7, -10.4), (-7.4, -10.4), (0, -1), machon_ini=False)      # paseo, lado del parterre
balaustrada((-7.4, -10.4), (-6.6, -10.2), (0.21, -0.98), machon_ini=False)
# parterre dentro de la U: césped, un macetero grande y setos secos
macetero_uc(P, -7.75, 9.97, -9.45, 1.2)

# ---- jardín de la máscara: entre el paseo y la galería, cerrado con verja de forja y la puerta de verja a la galería
verja_re4((-6.6, -10.2), (-4.3, -12.1), (0.63, 0.78))                     # a lo largo del paseo (hacia el jardín)
_A, _B = np.array([-5.8, GZ - 0.05]), np.array([-6.55, -10.15]); _n = np.array([-(_B - _A)[1], (_B - _A)[0]]) / np.linalg.norm(_B - _A)
prisma_tramo(piedra, _A, _B, _n, 9.95, 9.95, 0.0, 1.45, 0.26, 2.5)          # tapia baja entre el parterre y el jardín
prisma_tramo(albb, _A, _B, _n, 9.95, 9.95, 1.45, 1.57, 0.34, 0.5)
# línea de la verja con la puerta (z -12.1): pilar, puerta de forja (r108_171) de 1.82 m, pilar y machón de esquina
ZV = -12.1; nfv = np.array([0.0, 1.0])          # hacia el jardín
GA, GB = -3.95, -2.13
for xp in (GA - 0.37, GB + 0.37):
    importar_obj(P, f'{RP}/r108_273/pieza.obj', (xp, 9.98, ZV + 0.37), giro=0, escala=1.0, prefijo='re4')
# la puerta de verja queda abierta hacia el jardín (de momento siempre accesible): hoja girada sobre el pilar oeste
pg = importar_obj(P, f'{RP}/r108_171/pieza.obj', (GA + 0.08, 9.98, ZV + 0.37 + 0.93), giro=0, escala=1.0, prefijo='re4')
CAJAS.append((GA + 0.0, GA + 0.16, ZV + 0.45, ZV + 2.25, 9.98, 13.2))
# de la puerta a la esquina este: tramo de verja y pilar de esquina
importar_obj(P, f'{RP}/r108_273/pieza.obj', (-0.62, 9.98, ZV + 0.37), giro=0, escala=1.0, prefijo='re4')          # pilar de esquina
P.caja((GB + 0.74, 9.98, ZV + 0.2), (-0.99, 10.62, ZV + 0.54), piedra, 0.5)          # pretil entre el pilar de la puerta y el de esquina
P.caja((GB + 0.70, 10.62, ZV + 0.16), (-0.97, 10.70, ZV + 0.58), alb, 0.4)
# lado este del jardín y fondo del paseo (x -0.8): verja hasta la galería
verja_re4((-0.8, ZV + 0.74), (-0.8, GZ), (1, 0))
verja_re4((-0.8, -13.9), (-0.8, ZV), (1, 0))
# suelo del jardín: losas del eje (de la verja al arco tapiado) y el pedestal donde estará la máscara
Q(losas, (-3.6, 9.985, ZV + 0.05), (-2.5, 9.985, ZV + 0.05), (-2.5, 9.985, GZ - 0.05), (-3.6, 9.985, GZ - 0.05), [[-3.6 / 1.4, ZV / 1.4], [-2.5 / 1.4, ZV / 1.4], [-2.5 / 1.4, GZ / 1.4], [-3.6 / 1.4, GZ / 1.4]], dos=False)
PX_, PZ_ = -1.32, -10.05          # pedestal a un lado (pegado a la verja este), el paso del jardín queda libre
P.caja((PX_ - 0.32, 9.98, PZ_ - 0.32), (PX_ + 0.32, 10.12, PZ_ + 0.32), alb, 0.4)
P.torneado((PX_, 10.12, PZ_), 0.82, [(0, 0.2), (0.08, 0.15), (0.2, 0.13), (0.5, 0.1), (0.8, 0.12), (0.92, 0.17), (1, 0.2)], piedra, lados=12)
P.caja((PX_ - 0.27, 10.94, PZ_ - 0.27), (PX_ + 0.27, 11.02, PZ_ + 0.27), alb, 0.4)
CAJAS.append((PX_ - 0.34, PX_ + 0.34, PZ_ - 0.34, PZ_ + 0.34, 9.98, 11.05))
macetero_uc(P, -4.95, 9.97, -9.95, 0.8); CAJAS.append((-5.4, -4.5, -10.4, -9.5, 9.97, 10.9))

# ---------------- suelo del cementerio y del jardín (césped) fuera del paseo, y bosque en capas hasta la niebla
MAU = (-8.45, -4.45, -30.45, -25.0)          # foso de la bajada + monumento + losa apartada (sin tumbas)
FOSO_A = (-6.99, -6.10, -28.2, -25.06)          # boca del foso: ninguna celda de césped la pisa
MONU = (-8.40, -4.80, -30.40, -28.20)            # planta del monumento: fuera solo las celdas enteras dentro (sin rendijas)
def libre_suelo(cx, cz):
    x0, z0 = cx - 0.25, cz - 0.25
    if x0 < FOSO_A[1] and x0 + 0.5 > FOSO_A[0] and z0 < FOSO_A[3] and z0 + 0.5 > FOSO_A[2]: return False
    if x0 >= MONU[0] and x0 + 0.5 <= MONU[1] and z0 >= MONU[2] and z0 + 0.5 <= MONU[3]: return False
    if GX0 - 0.05 < cx < GX1 + 0.1 and GZ - 0.05 < cz < ZF + 0.1: return False          # bajo la galería
    if -3.62 < cx < -2.48 and ZV < cz < GZ: return False          # losas del jardín
    if kd.query([cx, cz])[0] < 0.2: return False
    return cz < ZF
for x0 in np.arange(-16.0, 9.0, 0.5):
    for z0 in np.arange(-34.0, -7.0, 0.5):
        cx, cz = x0 + 0.25, z0 + 0.25
        if not libre_suelo(cx, cz): continue
        Q(cesped, (x0, 9.97, z0), (x0, 9.97, z0 + 0.5), (x0 + 0.5, 9.97, z0 + 0.5), (x0 + 0.5, 9.97, z0), [[x0 / 2, z0 / 2], [x0 / 2, (z0 + .5) / 2], [(x0 + .5) / 2, (z0 + .5) / 2], [(x0 + .5) / 2, z0 / 2]], dos=False)
for (X0, X1, Z0, Z1) in ((-48, -16, -66, 30), (9, 40, -66, 30), (-16, 9, -66, -34)):          # campo lejano en losas de 6 m (re4room: cada pieza < 32 m)
    for x0 in np.arange(X0, X1, 6.0):
        for z0 in np.arange(Z0, Z1, 6.0):
            x1, z1 = min(x0 + 6.0, X1), min(z0 + 6.0, Z1)
            Q(cesped, (x0, 9.96, z0), (x0, 9.96, z1), (x1, 9.96, z1), (x1, 9.96, z0), [[x0 / 2, z0 / 2], [x0 / 2, z1 / 2], [x1 / 2, z1 / 2], [x1 / 2, z0 / 2]], dos=False)
# bosque de fondo (imagen) lejos, en tres capas que se come la niebla; delante, árboles de verdad (modelos de RE4)
for k, (dist, alto_, u0) in enumerate(((0, 20.0, 0.0), (8, 26.0, 0.37), (16, 32.0, 0.71))):
    for a, b in (((-30 - dist, -48 - dist), (22 + dist, -48 - dist)), ((-30 - dist, -48 - dist), (-30 - dist, 12.0 + dist)), ((22 + dist, -48 - dist), (22 + dist, 12.0 + dist)),
                 ((-30 - dist, 12.0 + dist), (22 + dist, 12.0 + dist))):          # también detrás de la mansión (sin huecos al cielo)
        a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); ns = int(np.ceil(L / 6.0)); per = 12 + 3 * k
        for j in range(ns):          # en tramos de <= 6 m (re4room)
            pa, pb = a + (b - a) * j / ns, a + (b - a) * (j + 1) / ns; ua, ub = u0 + L * j / ns / per, u0 + L * (j + 1) / ns / per
            Q(bosque, (pa[0], 9.9, pa[1]), (pb[0], 9.9, pb[1]), (pb[0], 9.9 + alto_, pb[1]), (pa[0], 9.9 + alto_, pa[1]), [[ua, 0], [ub, 0], [ub, 1], [ua, 1]])
ARB = [(-14.5, -11.0), (-15.5, -19.5), (-15.0, -29.0), (-6.0, -34.0), (4.0, -34.0), (10.5, -27.5), (10.0, -17.5), (-18.5, -5.5)]
for k, (x, z) in enumerate(ARB):
    m_ = ('r108_357', 'r108_377')[k % 2]
    importar_obj(P, f'{RP}/{m_}/pieza.obj', (x + rng.uniform(-0.6, 0.6), 9.9, z + rng.uniform(-0.6, 0.6)), giro=rng.uniform(0, 360), escala=rng.uniform(1.15, 1.6), prefijo='re4')

# ---------------- tumbas y árboles secos (cementerio de RE4), fuera del paseo
TUMBAS = ['r108_323', 'r108_157', 'r108_151', 'r108_332', 'r108_323', 'r108_157']
def libre(x, z, r=0.9):
    if kd.query([x, z])[0] < r: return False
    if MAU[0] - 0.6 < x < MAU[1] + 0.6 and MAU[2] - 0.6 < z < MAU[3] + 0.6: return False
    return True
NT = 0
for fila_z in np.arange(-15.6, -30.0, -2.6):
    for x in list(np.arange(-4.4, 3.0, 2.2)) + list(np.arange(-12.6, -7.8, 2.2)):
        xx = x + rng.uniform(-0.3, 0.3); zz = fila_z + rng.uniform(-0.25, 0.25)
        if not libre(xx, zz): continue
        if rng.random() < 0.25 or NT >= 17: continue
        m_ = TUMBAS[NT % len(TUMBAS)] if rng.random() > 0.15 else 'r108_330'; NT += 1
        importar_obj(P, f'{RP}/{m_}/pieza.obj', (xx, 9.96 - rng.uniform(0, 0.08), zz), giro=rng.uniform(-14, 14) + (180 if rng.random() < 0.5 else 0), escala=rng.uniform(0.85, 1.05), prefijo='re4')
for x, z, m_, e in ((4.5, -21.5, 'r108_344', 0.8), (-13.8, -26.0, 'r108_365', 0.85)):
    importar_obj(P, f'{RP}/{m_}/pieza.obj', (x, 9.9, z), giro=rng.uniform(0, 360), escala=e, prefijo='re4')

# ================= monumento del ángel sobre la bajada a la cripta
# El paseo acaba en el foso de la escalera (z -25.06 a -28.2), abierto en el suelo entre bordillos de piedra. Detrás
# se alza el monumento: basamento con la inscripción, dos columnas y un arco de medio punto, y dentro del arco el
# mosaico del ángel, que sostiene el medallón con el hueco de la punta de flecha. La escalera pasa bajo el monumento
# por una boca con dintel. La losa que cerraba el foso está apartada a un lado (la ruta queda abierta).
mos = P.mat('mn_angel_caido', f'{M}/angel_caido.png', OSC * 1.35)
est = P.mat('es_piedra', f'{M}/estela_piedra.png', OSC * 1.1); med = P.mat('es_medallon', f'{M}/estela_medallon.png', OSC * 1.1)
hue = P.mat('es_hueco', f'{M}/estela_hueco.png', OSC * 0.55); ins = P.mat('es_inscripcion', f'{M}/estela_inscripcion.png', OSC * 1.1)
ZM = -28.20; ZB = -30.40; MX0, MX1 = -8.40, -4.80; MC_X = -6.545          # frente, fondo, lados y eje (centro de la escalera)
YB = 10.0; YP = 10.62                       # suelo y tablero del basamento
# foso: bordillos a los lados de la escalera, frente del basamento bajo tierra con la boca y su dintel
for x0_, x1_ in ((-7.30, -6.995), (-6.095, -5.79)):
    P.caja((x0_, 9.86, -28.2), (x1_, 10.1, -25.06), alb, 0.4)
P.caja((-7.12, 9.92, ZM - 0.02), (-5.97, 10.12, ZM + 0.12), alb, 0.4)          # dintel de la boca
Q(piedra, (-6.99, 9.92, ZM), (-6.10, 9.92, ZM), (-6.10, 9.92, -29.86), (-6.99, 9.92, -29.86), [[0, 0], [0.4, 0], [0.4, 0.7], [0, 0.7]])          # techo del pasadizo
# basamento
P.caja((MX0, YB - 0.05, ZB), (MX1, YP, ZM), piedra, 0.6, caras=['+x', '-x', '-z', '+y'])
Q(piedra, (MX0, YB - 0.05, ZM), (-7.3, YB - 0.05, ZM), (-7.3, YP, ZM), (MX0, YP, ZM), [[0, 0], [0.45, 0], [0.45, 0.28], [0, 0.28]])
Q(piedra, (-5.79, YB - 0.05, ZM), (MX1, YB - 0.05, ZM), (MX1, YP, ZM), (-5.79, YP, ZM), [[0, 0], [0.45, 0], [0.45, 0.28], [0, 0.28]])
Q(piedra, (-7.3, 10.12, ZM), (-5.79, 10.12, ZM), (-5.79, YP, ZM), (-7.3, YP, ZM), [[0, 0], [0.6, 0], [0.6, 0.2], [0, 0.2]])
P.caja((MX0 - 0.08, YP - 0.08, ZB - 0.08), (MX1 + 0.08, YP + 0.04, ZM + 0.08), alb, 0.4)          # moldura del tablero
Q(ins, (MC_X - 0.62, 10.16, ZM + 0.004), (MC_X + 0.62, 10.16, ZM + 0.004), (MC_X + 0.62, 10.50, ZM + 0.004), (MC_X - 0.62, 10.50, ZM + 0.004), [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
# cuerpo: muro de fondo del arco (con el mosaico), machones laterales y columnas exentas delante
ZR = ZM - 0.42                     # plano del mosaico (rehundido)
YS = YP + 2.95                     # arranque del arco
R_ = 1.0                           # radio de la luz del arco (mosaico 2.0 x 4.0: de YP a YS + R_ ... se ajusta abajo)
YC = YP + 3.0                      # centro del medio punto del mosaico (panel de 2 x 4 m: 3 m rectos + 1 m de arco)
Q(mos, (MC_X - 1.0, YP, ZR), (MC_X + 1.0, YP, ZR), (MC_X + 1.0, YP + 4.0, ZR), (MC_X - 1.0, YP + 4.0, ZR), [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
# enjutas y muro alrededor del arco (frente del cuerpo, en ZM): tapan las esquinas del panel por encima del arco
YTOP = YC + R_ + 0.55
for k in range(20):
    a0, a1 = np.pi * k / 20, np.pi * (k + 1) / 20
    p0 = (MC_X + (R_ + 0.0) * np.cos(a0), YC + R_ * np.sin(a0)); p1 = (MC_X + R_ * np.cos(a1), YC + R_ * np.sin(a1))
    q0 = (MX1 if np.cos(a0) > 0 else MX0, YTOP) if abs(np.cos((a0 + a1) / 2)) > 0.3 else ((p0[0], YTOP))
    # enjuta como abanico al borde superior
    P.quad(piedra, [(p0[0], p0[1], ZM), (p1[0], p1[1], ZM), (p1[0], YTOP, ZM), (p0[0], YTOP, ZM)], [[p0[0] / 2.5, p0[1] / 2.5], [p1[0] / 2.5, p1[1] / 2.5], [p1[0] / 2.5, YTOP / 2.5], [p0[0] / 2.5, YTOP / 2.5]], dos=True)
    # intradós del arco, de ZM a ZR
    P.quad(alb, [(p0[0], p0[1], ZM), (p1[0], p1[1], ZM), (p1[0], p1[1], ZR), (p0[0], p0[1], ZR)], [[k / 4, 0], [(k + 1) / 4, 0], [(k + 1) / 4, 0.5], [k / 4, 0.5]], dos=True)
for s_ in (-1, 1):
    xa, xb = (MX0, MC_X - R_) if s_ < 0 else (MC_X + R_, MX1)
    P.quad(piedra, [(xa, YP, ZM), (xb, YP, ZM), (xb, YTOP, ZM), (xa, YTOP, ZM)], [[xa / 2.5, YP / 2.5], [xb / 2.5, YP / 2.5], [xb / 2.5, YTOP / 2.5], [xa / 2.5, YTOP / 2.5]], dos=True)
    xi = MC_X + s_ * R_
    P.quad(alb, [(xi, YP, ZM), (xi, YC, ZM), (xi, YC, ZR), (xi, YP, ZR)], [[0, 0], [1.5, 0], [1.5, 0.5], [0, 0.5]], dos=True)          # jambas del arco (intradós)
for a, b in (((MX0, ZM), (MX0, ZB)), ((MX1, ZM), (MX1, ZB)), ((MX0, ZB), (MX1, ZB))):
    muro(piedra, a, b, YP, YTOP, 2.5)
Q(piedra, (MX0, YTOP, ZM), (MX1, YTOP, ZM), (MX1, YTOP, ZB), (MX0, YTOP, ZB), [[0, 0], [1.4, 0], [1.4, 0.9], [0, 0.9]])
# archivolta: dovelas en relieve alrededor de la luz, con clave
for k in range(15):
    a0, a1 = np.pi * k / 15, np.pi * (k + 1) / 15
    r0, r1 = R_ + 0.02, R_ + 0.30; zf_ = ZM + 0.09
    pi0 = (MC_X + r0 * np.cos(a0), YC + r0 * np.sin(a0)); pi1 = (MC_X + r0 * np.cos(a1), YC + r0 * np.sin(a1))
    po0 = (MC_X + r1 * np.cos(a0), YC + r1 * np.sin(a0)); po1 = (MC_X + r1 * np.cos(a1), YC + r1 * np.sin(a1))
    P.quad(alb, [(pi0[0], pi0[1], zf_), (po0[0], po0[1], zf_), (po1[0], po1[1], zf_), (pi1[0], pi1[1], zf_)], [[0, 0], [0.7, 0], [0.7, 0.5], [0, 0.5]], dos=True)
    P.quad(alb, [(po0[0], po0[1], ZM), (po0[0], po0[1], zf_), (po1[0], po1[1], zf_), (po1[0], po1[1], ZM)], [[0, 0], [0.2, 0], [0.2, 0.5], [0, 0.5]], dos=True)
P.caja((MC_X - 0.17, YC + R_ + 0.0, ZM), (MC_X + 0.17, YC + R_ + 0.42, ZM + 0.14), talla, 0.4)          # clave tallada
# columnas exentas sobre plintos, con capitel y entablamento encima
for xc in (MX0 + 0.42, MX1 - 0.42):
    zc = ZM + 0.28
    P.caja((xc - 0.27, YP, zc - 0.27), (xc + 0.27, YP + 0.42, zc + 0.27), alb, 0.4)
    P.torneado((xc, YP + 0.42, zc), YS - YP - 0.42, [(0, 0.2), (0.04, 0.17), (0.1, 0.16), (0.5, 0.15), (0.92, 0.135), (0.96, 0.16), (1, 0.17)], piedra, lados=12, uv=(1, 2))
    P.caja((xc - 0.25, YS, zc - 0.25), (xc + 0.25, YS + 0.3, zc + 0.25), talla, 0.35)
    P.caja((xc - 0.25, YS + 0.3, zc - 0.25), (xc + 0.25, YTOP - 0.05, zc + 0.25), piedra, 0.6)          # pilar hasta la cornisa
P.caja((MX0 - 0.12, YTOP - 0.05, ZB - 0.12), (MX1 + 0.12, YTOP + 0.28, ZM + 0.6), alb, 0.4)          # cornisa (vuela sobre las columnas)
# frontón triangular con cruz de remate
yb_, yc_ = YTOP + 0.28, YTOP + 1.25
P.tri(piedra, [(MX0 - 0.05, yb_, ZM + 0.5), (MX1 + 0.05, yb_, ZM + 0.5), (MC_X, yc_, ZM + 0.5)], [[0, 0], [1.5, 0], [0.75, 0.4]], dos=True)
P.tri(piedra, [(MX0 - 0.05, yb_, ZB - 0.05), (MX1 + 0.05, yb_, ZB - 0.05), (MC_X, yc_, ZB - 0.05)], [[0, 0], [1.5, 0], [0.75, 0.4]], dos=True)
for s_ in (-1, 1):
    xe = MX0 - 0.15 if s_ < 0 else MX1 + 0.15; Lr = (ZM + 0.6) - (ZB - 0.15)
    Q(tejado, (xe, yb_ - 0.04, ZM + 0.62), (MC_X, yc_ + 0.06, ZM + 0.62), (MC_X, yc_ + 0.06, ZB - 0.15), (xe, yb_ - 0.04, ZB - 0.15), [[0, 0], [1.3, 0], [1.3, Lr / 1.2], [0, Lr / 1.2]])
P.caja((MC_X - 0.05, yc_, ZM + 0.45), (MC_X + 0.05, yc_ + 0.75, ZM + 0.55), alb, 0.3)
P.caja((MC_X - 0.25, yc_ + 0.42, ZM + 0.45), (MC_X + 0.25, yc_ + 0.52, ZM + 0.55), alb, 0.3)
# medallón de piedra con el hueco de la punta de flecha, sobre el pecho del ángel (en sus manos)
def medallon(O, MR=0.255, zgros=0.06):
    """medallón en el plano z = O[2] (mirando a +z), centro O; relieve de anillos, canto, bisel y hueco de 4 cm"""
    MC = np.array([O[0], O[1]]); z0 = O[2]; zd = z0 + zgros; prof_h = 0.04
    W_ = lambda p, z: (p[0], p[1], z)
    hz = np.array([(0, 1.0), (0.48, -0.30), (0.40, -0.52), (0.14, -0.28), (0.14, -0.85), (0.0, -0.92), (-0.14, -0.85), (-0.14, -0.28), (-0.40, -0.52), (-0.48, -0.30)])
    ES = MR * 0.37
    pts = []
    for k in range(len(hz)):
        a_, b_ = hz[k], hz[(k + 1) % len(hz)]; ns = max(2, int(np.linalg.norm(b_ - a_) / 0.04))
        for s in range(ns): pts.append(a_ + (b_ - a_) * s / ns)
    pts = np.array(pts) * ES; ang = np.arctan2(pts[:, 1], pts[:, 0])
    out = np.c_[np.cos(ang), np.sin(ang)] * MR
    uvm = lambda p: [0.5 + p[0] / (2 * MR) * 0.99, 0.5 + p[1] / (2 * MR) * 0.99]
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        A, B, Cc, D = out[i], out[j], pts[j], pts[i]
        P.quad(med, [W_(MC + A, zd), W_(MC + B, zd), W_(MC + Cc, zd), W_(MC + D, zd)], [uvm(A), uvm(B), uvm(Cc), uvm(D)], dos=True)
    for i in range(48):
        a0, a1 = 2 * np.pi * i / 48, 2 * np.pi * (i + 1) / 48
        A = MC + MR * np.array([np.cos(a0), np.sin(a0)]); B = MC + MR * np.array([np.cos(a1), np.sin(a1)])
        P.quad(est, [W_(A, z0), W_(B, z0), W_(B, zd), W_(A, zd)], [[i / 12, 0], [(i + 1) / 12, 0], [(i + 1) / 12, .03], [i / 12, .03]], dos=True)
    bis = pts * 0.93; zfondo = zd - prof_h
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        P.quad(hue, [W_(MC + pts[i], zd), W_(MC + pts[j], zd), W_(MC + bis[j], zd - 0.006), W_(MC + bis[i], zd - 0.006)], [[i / 20, 0], [(i + 1) / 20, 0], [(i + 1) / 20, .05], [i / 20, .05]], dos=True)
        P.quad(hue, [W_(MC + bis[i], zd - 0.006), W_(MC + bis[j], zd - 0.006), W_(MC + bis[j] * 0.97, zfondo), W_(MC + bis[i] * 0.97, zfondo)], [[i / 20, .05], [(i + 1) / 20, .05], [(i + 1) / 20, .3], [i / 20, .3]], dos=True)
        P.tri(hue, [W_(MC, zfondo), W_(MC + bis[i] * 0.97, zfondo), W_(MC + bis[j] * 0.97, zfondo)], [[0.5, 0.5], [0.5 + bis[i][0], 0.5 + bis[i][1]], [0.5 + bis[j][0], 0.5 + bis[j][1]]], dos=True)
    return (MC[0], MC[1], zd + 0.05)
pm = medallon((MC_X, YP + 1.0, ZR + 0.004))
# antorchas en los costados del monumento y luz tenue sobre el medallón
LUZ.append(antorcha_re4(P, MX0, YP + 1.9, ZM - 1.0, -1, 0, 2.0)); LUZ.append(antorcha_re4(P, MX1, YP + 1.9, ZM - 1.0, 1, 0, 2.0))
LUZ.append([pm[0], pm[1] + 0.9, pm[2] + 1.2])
# la losa que tapaba el foso, apartada sobre el césped junto al foso (con su cruz en relieve)
SLX, SLZ = -5.05, -26.75
P.caja((SLX - 0.55, 9.97, SLZ - 1.62), (SLX + 0.55, 10.15, SLZ + 1.62), est, 0.5)
P.caja((SLX - 0.06, 10.15, SLZ - 1.1), (SLX + 0.06, 10.19, SLZ + 1.1), est, 0.3); P.caja((SLX - 0.35, 10.15, SLZ + 0.45), (SLX + 0.35, 10.19, SLZ + 0.57), est, 0.3)

# ---------------- rincón del fondo: tumba abierta con la lápida rota (sitio para que salga un zombi)
importar_obj(P, f'{RP}/r108_321/pieza.obj', (-10.15, 9.97, -21.75), giro=np.degrees(np.arctan2(0.13, 0.99)) + 180, escala=1.0, prefijo='re4')
importar_obj(P, f'{RP}/r108_330/pieza.obj', (-10.75, 9.95, -22.25), giro=25, escala=1.0, prefijo='re4')
CAJAS.append((-10.65, -9.65, -22.45, -21.05, 9.97, 10.45))
LUZ.append([-10.1, 11.6, -21.0])          # resplandor tenue en el rincón

# ---------------- antorchas: fachada del vestíbulo junto a la puerta, galería y pilares de la verja
for x, z, nx, nz in ((-8.3, ZF - 0.02, 0, -1), (-4.9, GZ - 0.02, 0, -1), (-1.4, GZ - 0.02, 0, -1)):
    yb_ = (walk(x + nx * 0.6, z + nz * 0.6) or 10.0)
    LUZ.append(antorcha_re4(P, x, yb_ + 2.1, z, nx, nz, 2.2))
LUZ.append(antorcha_re4(P, GA - 0.37, 12.1, ZV + 0.0, 0, -1, 2.0))

# ================= cripta (y 0): crematorio bajo el monumento
# Bóveda de piedra con arcos fajones. Al fondo (muro este, x 3.6) el horno crematorio de mármol con su boca de fuego
# y la campana, y a sus lados dos rejillas en el muro de las que sale fuego. En el muro norte, entre los arcos, las
# cuatro estatuas de rostro liso donde irán las máscaras; en el sur, el ataúd de hierro colgado de cuatro cadenas
# sobre el atril (el libro irá ahí). Todo diseño propio con piedra y mármol; el ataúd y las cadenas, modelados aquí.
cr = P.mat('cr_piedra', f'{M}/cas_papel.png', OSC * 0.85); crb = P.mat('cr_sillar', f'{C}/r22a_01_071.png', OSC * 0.75)
mar = P.mat('cr_marmol', f'{M}/marmol_vetas.png', OSC * 1.45); marn = P.mat('cr_marmol_osc', f'{M}/marmol_vetas.png', OSC * 0.8)
hierro = P.mat('cr_hierro', f'{M}/hierro_remachado.png', OSC * 0.95); brasa = P.mat('cr_brasa', f'{C}/r22a_01_071.png', 1.0, ) 
import PIL.Image as _I
_b = np.asarray(_I.open(f'{C}/r22a_01_071.png').convert('RGB'), np.float32) / 255; _L = _b.mean(2, keepdims=True)
_I.fromarray(np.clip(np.concatenate([_L * 330, _L * 110, _L * 30], 2), 0, 255).astype(np.uint8)).save(f'{P.out}/{brasa}.png')          # piedra al rojo
negro = P.mat('cr_negro', f'{C}/r22a_01_071.png', 0.08)
XN, XS = -39.23, -43.83          # muros norte y sur (z)
XE = 3.62                       # muro del fondo (este)
for xa in (-7.6, -5.0, -2.9, -1.2, 0.8, 2.6):          # arcos fajones apuntados sobre pilastras
    za, zb2 = XN, XS
    for zz, sg in ((za, -1), (zb2, 1)):
        P.caja((xa - 0.22, 0.0, zz + (0 if sg > 0 else -0.25)), (xa + 0.22, 2.35, zz + (0.25 if sg > 0 else 0)), crb, 0.5)
    nseg = 12
    for k in range(nseg):
        t0, t1 = k / nseg, (k + 1) / nseg
        def ptz(t): return zb2 + (za - zb2) * t
        def pty(t): return 2.35 + 1.0 * (1 - abs(2 * t - 1) ** 1.6)
        z0_, z1_ = ptz(t0), ptz(t1); y0_, y1_ = pty(t0), pty(t1)
        for xx in (xa - 0.2, xa + 0.2):
            Q(crb, (xx, y0_, z0_), (xx, y1_, z1_), (xx, min(3.39, y1_ + 0.35), z1_), (xx, min(3.39, y0_ + 0.35), z0_), [[t0 * 3, 0], [t1 * 3, 0], [t1 * 3, .3], [t0 * 3, .3]])
        Q(crb, (xa - 0.2, y0_, z0_), (xa + 0.2, y0_, z0_), (xa + 0.2, y1_, z1_), (xa - 0.2, y1_, z1_), [[0, t0 * 3], [.4, t0 * 3], [.4, t1 * 3], [0, t1 * 3]])

# ---- horno crematorio de mármol en el muro del fondo
HZ = -41.53; HW = 0.85; HD = 0.95; HH = 1.45          # centro, medio ancho, fondo y alto del cuerpo del horno
hx0 = XE - HD
P.caja((hx0 - 0.06, 0.0, HZ - HW - 0.06), (XE, 0.14, HZ + HW + 0.06), marn, 0.6)          # zócalo
for (z0_, z1_) in ((HZ - HW, HZ - 0.42), (HZ + 0.42, HZ + HW)):          # machones a los lados de la boca
    P.caja((hx0, 0.14, z0_), (XE, HH, z1_), mar, 0.6)
P.caja((hx0, 0.14, HZ - 0.42), (XE, 0.36, HZ + 0.42), mar, 0.6)          # solera bajo la boca
# boca en arco: dintel con el medio punto recortado
yb0, rb = 0.84, 0.42
P.caja((hx0, yb0 + rb, HZ - 0.42), (XE, HH, HZ + 0.42), mar, 0.6, caras=['-x', '+y', '+x'])
for k in range(12):
    a0, a1 = np.pi * k / 12, np.pi * (k + 1) / 12
    p0 = (HZ + rb * np.cos(a0), yb0 + rb * np.sin(a0)); p1 = (HZ + rb * np.cos(a1), yb0 + rb * np.sin(a1))
    P.quad(mar, [(hx0, p0[1], p0[0]), (hx0, p1[1], p1[0]), (hx0, yb0 + rb, p1[0]), (hx0, yb0 + rb, p0[0])], [[p0[0] / 0.6, p0[1] / 0.6], [p1[0] / 0.6, p1[1] / 0.6], [p1[0] / 0.6, (yb0 + rb) / 0.6], [p0[0] / 0.6, (yb0 + rb) / 0.6]], dos=True)
    P.quad(brasa, [(hx0, p0[1], p0[0]), (hx0, p1[1], p1[0]), (XE - 0.1, p1[1], p1[0]), (XE - 0.1, p0[1], p0[0])], [[0, k / 6], [0, (k + 1) / 6], [1, (k + 1) / 6], [1, k / 6]], dos=True)          # intradós al rojo
for z_ in (HZ - rb, HZ + rb):
    P.quad(brasa, [(hx0, 0.36, z_), (hx0, yb0, z_), (XE - 0.1, yb0, z_), (XE - 0.1, 0.36, z_)], [[0, 0], [0.5, 0], [0.5, 1], [0, 1]], dos=True)
P.quad(brasa, [(hx0, 0.36, HZ - rb), (XE - 0.1, 0.36, HZ - rb), (XE - 0.1, 0.36, HZ + rb), (hx0, 0.36, HZ + rb)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)          # lecho de brasas
P.quad(negro, [(XE - 0.1, 0.36, HZ - rb), (XE - 0.1, 0.36, HZ + rb), (XE - 0.1, yb0 + rb, HZ + rb), (XE - 0.1, yb0 + rb, HZ - rb)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)          # fondo hollinado
for k in range(5):          # rejilla de hierro en la boca
    zg = HZ - rb + 0.14 + k * (2 * rb - 0.28) / 4
    P.caja((hx0 - 0.03, 0.36, zg - 0.012), (hx0 - 0.005, yb0 + rb * np.sqrt(max(0, 1 - ((zg - HZ) / rb) ** 2)) - 0.02, zg + 0.012), hierro, 0.2)
P.caja((hx0 - 0.08, HH, HZ - HW - 0.08), (XE, HH + 0.12, HZ + HW + 0.08), marn, 0.5)          # cornisa del horno
# campana de humos hasta la bóveda (prisma que se estrecha)
yc0, yc1 = HH + 0.12, 3.39; w0, w1 = HW + 0.02, 0.38; d0, d1 = HD, 0.45
for k_, (za_, zb_) in enumerate(((HZ - w0, HZ - w1), (HZ + w0, HZ + w1))):
    P.quad(cr, [(XE - d0, yc0, za_), (XE, yc0, za_), (XE, yc1, zb_), (XE - d1, yc1, zb_)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
P.quad(cr, [(XE - d0, yc0, HZ - w0), (XE - d0, yc0, HZ + w0), (XE - d1, yc1, HZ + w1), (XE - d1, yc1, HZ - w1)], [[0, 0], [1.4, 0], [1.4, 1.6], [0, 1.6]], dos=True)
P.caja((XE - d0 - 0.04, yc0 + 0.35, HZ - w0 + 0.03), (XE - d0 + 0.0, yc0 + 0.47, HZ + w0 - 0.03), marn, 0.4)          # moldura de la campana
LLAMAS.append([XE - 0.45, 0.4, HZ - 0.12]); LLAMAS.append([XE - 0.45, 0.4, HZ + 0.15])
LUZ.append([hx0 - 0.4, 0.9, HZ])
CAJAS.append((hx0 - 0.1, XE, HZ - HW - 0.1, HZ + HW + 0.1, 0.0, HH + 0.15))
# rejillas de fuego en el muro del fondo, a los lados del horno
for zc_ in (HZ - 1.55, HZ + 1.45):
    P.caja((XE - 0.12, 0.42, zc_ - 0.38), (XE, 0.52, zc_ + 0.38), marn, 0.4)
    P.caja((XE - 0.12, 0.86, zc_ - 0.38), (XE, 0.96, zc_ + 0.38), marn, 0.4)
    P.quad(brasa, [(XE - 0.02, 0.52, zc_ - 0.34), (XE - 0.02, 0.52, zc_ + 0.34), (XE - 0.02, 0.86, zc_ + 0.34), (XE - 0.02, 0.86, zc_ - 0.34)], [[0, 0], [1, 0], [1, 0.5], [0, 0.5]], dos=True)
    for k in range(7):
        zg = zc_ - 0.33 + k * 0.11
        P.caja((XE - 0.1, 0.52, zg - 0.01), (XE - 0.08, 0.86, zg + 0.01), hierro, 0.2)
    LLAMAS.append([XE - 0.15, 0.62, zc_])
    LUZ.append([XE - 0.6, 1.0, zc_])

# ---- las cuatro estatuas de las máscaras, en el muro norte entre los arcos: plinto con número y busto de rostro liso
ROM = ['I', 'II', 'III', 'IV']
pl_tex = P.mat('cr_placa', f'{M}/estela_inscripcion.png', OSC * 0.9)
for k, xe in enumerate((-3.95, -2.05, -0.2, 1.7)):
    ze = XN - 0.42          # el busto mira al sur (hacia la sala)
    P.caja((xe - 0.3, 0.0, XN - 0.62), (xe + 0.3, 0.12, XN), marn, 0.5)
    P.caja((xe - 0.25, 0.12, XN - 0.55), (xe + 0.25, 1.05, XN), mar, 0.5)
    P.caja((xe - 0.29, 1.05, XN - 0.6), (xe + 0.29, 1.13, XN), marn, 0.4)
    for j_ in range(len(ROM[k])):          # número romano en relieve en el frente del plinto
        xr = xe + (j_ - (len(ROM[k]) - 1) / 2) * 0.07 if ROM[k] != 'IV' else xe + (-0.05 if j_ == 0 else 0.04)
        if ROM[k] == 'IV' and j_ == 1:
            P.quad(marn, [(xr - 0.045, 0.82, XN - 0.556), (xr - 0.005, 0.82, XN - 0.556), (xr + 0.045, 0.62, XN - 0.556), (xr + 0.005, 0.62, XN - 0.556)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
            P.quad(marn, [(xr + 0.005, 0.82, XN - 0.556), (xr + 0.045, 0.82, XN - 0.556), (xr - 0.005, 0.62, XN - 0.556), (xr - 0.045, 0.62, XN - 0.556)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
        else:
            P.caja((xr - 0.014, 0.62, XN - 0.565), (xr + 0.014, 0.82, XN - 0.55), marn, 0.2)
    # busto: hombros, pecho, cuello y cabeza ovalada sin rasgos (la máscara pone la cara)
    # pecho y hombros: dos volúmenes (busto ancho, no un peón), cuello y cabeza con mentón
    P.caja((xe - 0.27, 1.13, ze - 0.13), (xe + 0.27, 1.22, ze + 0.13), mar, 0.4)
    P.torneado((xe - 0.15, 1.22, ze), 0.24, [(0, 0.13), (0.5, 0.13), (0.85, 0.1), (1, 0.04)], mar, lados=10)
    P.torneado((xe + 0.15, 1.22, ze), 0.24, [(0, 0.13), (0.5, 0.13), (0.85, 0.1), (1, 0.04)], mar, lados=10)
    P.torneado((xe, 1.22, ze), 0.33, [(0, 0.17), (0.4, 0.16), (0.8, 0.12), (1, 0.07)], mar, lados=12)
    P.torneado((xe, 1.52, ze), 0.12, [(0, 0.065), (1, 0.06)], mar, lados=10)
    P.torneado((xe, 1.62, ze), 0.31, [(0, 0.05), (0.1, 0.085), (0.3, 0.112), (0.55, 0.118), (0.8, 0.1), (0.94, 0.055), (1, 0.0)], mar, lados=14)
    P.caja((xe - 0.075, 1.70, ze + 0.095), (xe + 0.075, 1.86, ze + 0.118), marn, 0.3)          # óvalo rehundido del rostro (donde encaja la máscara)
    CAJAS.append((xe - 0.32, xe + 0.32, XN - 0.64, XN, 0.0, 1.95))
    LUZ.append([xe, 2.4, XN - 1.0]) if k in (0, 3) else None

# ---- el ataúd de hierro colgado de cuatro cadenas sobre el atril, en el lado sur
AX_, AZ_ = -1.05, -42.85; AL, AW, AH = 2.05, 0.72, 0.62; AY0 = 1.95          # centro, largo (x), ancho, alto y base
def ataud(cx, cz, y0):
    """ataúd de seis lados (más ancho a los hombros), de hierro remachado, con tapa a dos aguas y cruz"""
    zs = np.array([[-AL / 2, -AW * 0.32], [-AL / 2 + 0.55, -AW / 2], [AL / 2, -AW * 0.36], [AL / 2, AW * 0.36], [-AL / 2 + 0.55, AW / 2], [-AL / 2, AW * 0.32]])
    pts = [(cx + a, cz + b) for a, b in zs]
    for i in range(6):
        a, b = pts[i], pts[(i + 1) % 6]; L = np.hypot(b[0] - a[0], b[1] - a[1])
        P.quad(hierro, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + AH, b[1]), (a[0], y0 + AH, a[1])], [[0, 0], [L / 0.6, 0], [L / 0.6, AH / 0.6], [0, AH / 0.6]], dos=True)
        for yb in (y0 + 0.06, y0 + AH - 0.06):          # flejes
            P.quad(negro, [(a[0], yb - 0.02, a[1]), (b[0], yb - 0.02, b[1]), (b[0], yb + 0.02, b[1]), (a[0], yb + 0.02, a[1])], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
    c_ = (cx - 0.0, cz)
    for i in range(1, 5):          # fondo
        P.tri(hierro, [(pts[0][0], y0, pts[0][1]), (pts[i][0], y0, pts[i][1]), (pts[i + 1][0], y0, pts[i + 1][1])], [[0, 0], [1, 0], [1, 1]], dos=True)
    yt = y0 + AH + 0.12          # tapa a dos aguas: cumbrera sobre el eje
    for i in range(6):
        a, b = pts[i], pts[(i + 1) % 6]
        ca = (cx + (a[0] - cx) * 0.25, cz); cb = (cx + (b[0] - cx) * 0.25, cz)
        P.quad(hierro, [(a[0], y0 + AH, a[1]), (b[0], y0 + AH, b[1]), (cb[0], yt, cb[1]), (ca[0], yt, ca[1])], [[0, 0], [1, 0], [1, 0.4], [0, 0.4]], dos=True)
    P.caja((cx - 0.55, yt - 0.01, cz - 0.03), (cx + 0.6, yt + 0.04, cz + 0.03), negro, 0.2); P.caja((cx - 0.3, yt - 0.01, cz - 0.2), (cx - 0.22, yt + 0.04, cz + 0.2), negro, 0.2)
    return pts
pts_a = ataud(AX_, AZ_, AY0)
def cadena(a, b, esl=0.085):
    """cadena de eslabones ovalados alternos de a a b"""
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L
    v1 = np.cross(u, [0, 0, 1.0]); v1 = v1 / (np.linalg.norm(v1) + 1e-9) if np.linalg.norm(v1) > 1e-3 else np.array([1.0, 0, 0]); v2 = np.cross(u, v1)
    n_ = int(L / (esl * 0.78))
    for k in range(n_):
        c = a + u * (k + 0.5) * L / n_; w = v1 if k % 2 == 0 else v2
        ring = [c + u * esl / 2 * np.cos(t) + w * esl * 0.32 * np.sin(t) for t in np.linspace(0, 2 * np.pi, 9)]
        for i in range(8):
            p0, p1 = ring[i], ring[i + 1]; o0 = p0 + np.cross(w, u) * 0.012; o1 = p1 + np.cross(w, u) * 0.012
            P.quad(hierro, [tuple(p0), tuple(p1), tuple(o1), tuple(o0)], [[0, 0], [1, 0], [1, 0.1], [0, 0.1]], dos=True)
ytecho = 3.36
for i, (dx, dz) in enumerate(((-AL / 2 + 0.25, -AW * 0.34), (AL / 2 - 0.2, -AW * 0.3), (AL / 2 - 0.2, AW * 0.3), (-AL / 2 + 0.25, AW * 0.34))):
    a = (AX_ + dx, AY0 + AH * 0.85, AZ_ + dz); b = (AX_ + dx * 1.25, ytecho, AZ_ + dz * 1.6)
    P.caja((a[0] - 0.04, a[1] - 0.04, a[2] - 0.04), (a[0] + 0.04, a[1] + 0.06, a[2] + 0.04), negro, 0.2)          # argolla
    cadena(a, b)
    P.caja((b[0] - 0.08, ytecho - 0.03, b[2] - 0.08), (b[0] + 0.08, ytecho + 0.04, b[2] + 0.08), hierro, 0.2)          # anclaje en la bóveda
# atril de piedra bajo el ataúd (el libro irá aquí)
P.caja((AX_ - 0.3, 0.0, AZ_ - 0.25), (AX_ + 0.3, 0.1, AZ_ + 0.25), marn, 0.4)
P.torneado((AX_, 0.1, AZ_), 0.82, [(0, 0.16), (0.1, 0.11), (0.5, 0.09), (0.85, 0.11), (1, 0.16)], mar, lados=10)
P.quad(marn, [(AX_ - 0.26, 0.92, AZ_ - 0.2), (AX_ + 0.26, 0.92, AZ_ - 0.2), (AX_ + 0.26, 1.04, AZ_ + 0.2), (AX_ - 0.26, 1.04, AZ_ + 0.2)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
CAJAS.append((AX_ - AL / 2 - 0.05, AX_ + AL / 2 + 0.05, AZ_ - AW / 2 - 0.05, AZ_ + AW / 2 + 0.05, 0.0, AY0 + AH + 0.2))
LUZ.append([AX_, 2.9, AZ_ + 0.9])
# antorchas en los muros y a media bajada
for x, z, nx, nz in ((-5.95, XN, 0, -1), (-6.9, XS, 0, 1), (2.9, XS, 0, 1)):
    LUZ.append(antorcha_re4(P, x, 1.9, z, nx, nz, 2.0))
LUZ.append(antorcha_re4(P, -6.1, ys(-6.1, -32.0, 5) + 2.0, -32.0, -1, 0, 2.0))          # a media bajada

print('verjas', NV[0], 'tumbas', NT)
P.escribir('piezas')
json.dump({'intensidad': 0.32, 'apliques': LUZ, 'lamparas': [], 'llamas': LLAMAS}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
json.dump(CAJAS, open(f'{sys.argv[1]}/cajas_colision.json', 'w'))
