"""piezas_r10b.py: patio y cementerio (r10b) al que se sale desde el vestíbulo, y la cripta de abajo.
Arriba: rellano ante la fachada del vestíbulo y escalera de jardín abierta en U con balaustrada de piedra alrededor de
un parterre; a la derecha el ala de la galería de los cuadros, con el jardín de la máscara cerrado con verja y la
puerta de verja (r117). Paseo con verjas de forja del cementerio de RE4 (r108), campo de tumbas, árboles secos y
bosque en capas hacia la niebla. Al fondo, el monumento del ángel: arco, mosaico del ángel y medallón con el hueco de
la punta de flecha, y delante el foso con la escalera a la cripta. Abajo: cripta de piedra con arcos fajones,
sarcófagos tallados y antorchas."""
import sys, json, os
import numpy as np, os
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
hierro_f = P.mat('pt_forja', f'{M}/hierro_remachado.png', OSC * 0.6); negro = P.mat('cr_negro', f'{C}/r22a_01_071.png', 0.08)
# balaustrada en caliza envejecida (tex/piedra_balaustrada.py: grano, churretes de lluvia, musgo, liquen, grietas)
# piedra agrietada del castillo (r225_01_044), entonada a caliza gris cálida: una sola textura (memoria)
from PIL import Image as _Ib
_a = np.asarray(_Ib.open(f'{C}/r225_01_044.png').convert('RGB'), np.float32); _a = _a * np.array([1.0, 0.95, 0.85]) * 0.9
_Ib.fromarray(np.clip(_a, 0, 255).astype(np.uint8)).save('/tmp/_piedra_agrietada.png')
balaus = P.mat('pt_balaustre', '/tmp/_piedra_agrietada.png', OSC * 0.85); albb = piedra_bal = balaus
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
        prisma_tramo(piedra_bal, A, B, nrm, hA, hB, 0.0, 0.16, 0.26)          # pretil
        # pasamanos moldurado: filete, toro (bocel), escocia y tapa con goterón, a lo largo de la pendiente
        prisma_tramo(albb, A, B, nrm, hA, hB, alto - 0.16, alto - 0.13, 0.24)
        prisma_tramo(albb, A, B, nrm, hA, hB, alto - 0.13, alto - 0.07, 0.34)
        prisma_tramo(albb, A, B, nrm, hA, hB, alto - 0.07, alto - 0.04, 0.29)
        prisma_tramo(albb, A, B, nrm, hA, hB, alto - 0.04, alto, 0.36)
        prisma_tramo(albb, A, B, nrm, hA, hB, alto, alto + 0.025, 0.3)
        nb = max(1, int(round(np.linalg.norm(B - A) / 0.24)))
        for j in range(nb):
            f = (j + 0.5) / nb; c = A + (B - A) * f; yy = hA + (hB - hA) * f
            P.torneado((c[0], yy + 0.16, c[1]), alto - 0.28, [(0, 0.05), (0.10, 0.036), (0.32, 0.072), (0.62, 0.045), (0.85, 0.03), (1, 0.05)], balaus, lados=8, uv=(1, 1))
    # machones en los extremos y cada ~2.4 m, con bola de remate
    nm = int(L / 2.4)
    idx = sorted(set(([0] if machon_ini else []) + ([n_] if machon_fin else []) + [int(round(n_ * q / (nm + 1))) for q in range(1, nm + 1)]))
    for k in idx:
        c = eje[k]; h = H[k]
        # machón: basa moldurada, neto con panel rehundido, cornisa en dos vuelos y remate de copa con bola y pináculo
        yt_ = h + alto + 0.12
        P.caja((c[0] - 0.21, suelo_fuera, c[1] - 0.21), (c[0] + 0.21, h + 0.14, c[1] + 0.21), albb, 0.4)
        P.caja((c[0] - 0.185, h + 0.14, c[1] - 0.185), (c[0] + 0.185, h + 0.2, c[1] + 0.185), albb, 0.4)
        P.caja((c[0] - 0.17, h + 0.2, c[1] - 0.17), (c[0] + 0.17, yt_, c[1] + 0.17), piedra_bal, 0.5)
        for dx_, dz_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):          # paneles rehundidos (marco en relieve)
            px_, pz_ = c[0] + dx_ * 0.172, c[1] + dz_ * 0.172; tx_, tz_ = -dz_ * 0.11, dx_ * 0.11
            for (a0, a1, b0, b1) in ((-1, 1, 0.3, 0.33), (-1, 1, alto - 0.05, alto - 0.02)):
                P.quad(albb, [(px_ + tx_ * a0, h + b0, pz_ + tz_ * a0), (px_ + tx_ * a1, h + b0, pz_ + tz_ * a1), (px_ + tx_ * a1, h + b1, pz_ + tz_ * a1), (px_ + tx_ * a0, h + b1, pz_ + tz_ * a0)], [[0, 0], [1, 0], [1, 0.05], [0, 0.05]], dos=True)
            for a0 in (-1, 1):
                P.quad(albb, [(px_ + tx_ * a0 * 0.97, h + 0.3, pz_ + tz_ * a0 * 0.97), (px_ + tx_ * a0, h + 0.3, pz_ + tz_ * a0), (px_ + tx_ * a0, h + alto - 0.02, pz_ + tz_ * a0), (px_ + tx_ * a0 * 0.97, h + alto - 0.02, pz_ + tz_ * a0 * 0.97)], [[0, 0], [0.05, 0], [0.05, 1], [0, 1]], dos=True)
        P.caja((c[0] - 0.2, yt_, c[1] - 0.2), (c[0] + 0.2, yt_ + 0.05, c[1] + 0.2), albb, 0.4)
        P.caja((c[0] - 0.235, yt_ + 0.05, c[1] - 0.235), (c[0] + 0.235, yt_ + 0.11, c[1] + 0.235), albb, 0.4)
        P.torneado((c[0], yt_ + 0.11, c[1]), 0.46, [(0, 0.1), (0.08, 0.06), (0.16, 0.075), (0.24, 0.05), (0.3, 0.09), (0.45, 0.125), (0.6, 0.13), (0.72, 0.11), (0.8, 0.06), (0.86, 0.035), (0.93, 0.045), (1, 0.0)], balaus, lados=12)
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
# pedestal trabajado: gradas, neto con paneles tallados, columna estriada con anillos, capitel tallado y cojín de
# terciopelo donde se dejará la máscara, bajo un pequeño templete de forja
dam = P.mat('pt_terciopelo', f'{U}/re5/re5_damasco_tela.png', OSC * 0.5)
for k_, (r_, h0, h1) in enumerate(((0.4, 9.98, 10.07), (0.34, 10.07, 10.16))):
    P.caja((PX_ - r_, h0, PZ_ - r_), (PX_ + r_, h1, PZ_ + r_), alb, 0.4)
P.caja((PX_ - 0.24, 10.16, PZ_ - 0.24), (PX_ + 0.24, 10.52, PZ_ + 0.24), piedra, 0.5)          # neto
for nx_, nz_ in ((0, 1), (0, -1), (1, 0), (-1, 0)):          # paneles tallados en las cuatro caras
    cx_, cz_ = PX_ + nx_ * 0.243, PZ_ + nz_ * 0.243; tx_, tz_ = -nz_ * 0.16, nx_ * 0.16
    Q(talla, (cx_ - tx_, 10.2, cz_ - tz_), (cx_ + tx_, 10.2, cz_ + tz_), (cx_ + tx_, 10.48, cz_ + tz_), (cx_ - tx_, 10.48, cz_ - tz_), [[0, 0], [1, 0], [1, 0.9], [0, 0.9]], dos=False)
P.caja((PX_ - 0.28, 10.52, PZ_ - 0.28), (PX_ + 0.28, 10.58, PZ_ + 0.28), alb, 0.4)
P.torneado((PX_, 10.58, PZ_), 0.62, [(0, 0.15), (0.05, 0.12), (0.09, 0.135), (0.14, 0.11), (0.5, 0.1), (0.82, 0.095), (0.86, 0.115), (0.9, 0.1), (1, 0.13)], piedra, lados=16, uv=(2, 1))
for k in range(8):          # estrías de la columna
    a_ = 2 * np.pi * k / 8; dx, dz = np.cos(a_) * 0.103, np.sin(a_) * 0.103
    P.caja((PX_ + dx - 0.008, 10.68, PZ_ + dz - 0.008), (PX_ + dx + 0.008, 11.08, PZ_ + dz + 0.008), alb, 0.2)
P.caja((PX_ - 0.21, 11.2, PZ_ - 0.21), (PX_ + 0.21, 11.32, PZ_ + 0.21), talla, 0.3)          # capitel
P.caja((PX_ - 0.25, 11.32, PZ_ - 0.25), (PX_ + 0.25, 11.38, PZ_ + 0.25), alb, 0.3)          # ábaco
P.caja((PX_ - 0.17, 11.38, PZ_ - 0.13), (PX_ + 0.17, 11.44, PZ_ + 0.13), dam, 0.3)          # cojín
for dx, dz in ((-0.22, -0.22), (0.22, -0.22), (0.22, 0.22), (-0.22, 0.22)):          # templete de forja
    P.caja((PX_ + dx - 0.012, 11.38, PZ_ + dz - 0.012), (PX_ + dx + 0.012, 11.86, PZ_ + dz + 0.012), hierro_f, 0.2)
for k in range(4):
    a0, a1 = np.pi / 2 * k + np.pi / 4, np.pi / 2 * (k + 1) + np.pi / 4
    p0 = (PX_ + 0.311 * np.cos(a0), PZ_ + 0.311 * np.sin(a0)); p1 = (PX_ + 0.311 * np.cos(a1), PZ_ + 0.311 * np.sin(a1))
    P.quad(hierro_f, [(p0[0], 11.86, p0[1]), (p1[0], 11.86, p1[1]), (PX_, 12.12, PZ_), (PX_, 12.12, PZ_)], [[0, 0], [1, 0], [0.5, 1], [0.5, 1]], dos=True)
P.torneado((PX_, 12.12, PZ_), 0.12, [(0, 0.02), (0.5, 0.035), (1, 0.0)], hierro_f, lados=6)
CAJAS.append((PX_ - 0.42, PX_ + 0.42, PZ_ - 0.42, PZ_ + 0.42, 9.98, 12.2))
macetero_uc(P, -4.95, 9.97, -9.95, 0.8); CAJAS.append((-5.4, -4.5, -10.4, -9.5, 9.97, 10.9))

# ---------------- suelo del cementerio y del jardín (césped) fuera del paseo, y bosque en capas hasta la niebla
MAU = (-11.8, -1.5, -30.6, -25.0)          # foso de la bajada + monumento + losa apartada (sin tumbas)
FOSO_A = (-6.99, -6.10, -28.2, -25.06)          # boca del foso: ninguna celda de césped la pisa
MONU = (-10.90, -2.30, -30.20, -28.20)            # planta del monumento: fuera solo las celdas enteras dentro (sin rendijas)
def libre_suelo(cx, cz):
    x0, z0 = cx - 0.25, cz - 0.25
    if x0 < FOSO_A[1] and x0 + 0.5 > FOSO_A[0] and z0 < FOSO_A[3] and z0 + 0.5 > FOSO_A[2]: return False
    if x0 >= MONU[0] and x0 + 0.5 <= MONU[1] and z0 >= MONU[2] and z0 + 0.5 <= MONU[3]: return False
    if GX0 - 0.05 < cx < GX1 + 0.1 and GZ - 0.05 < cz < ZF + 0.1: return False          # bajo la galería
    if -3.62 < cx < -2.48 and ZV < cz < GZ: return False          # losas del jardín
    d_, k_ = kd.query([cx, cz])
    if d_ < 0.2 and FLc[k_, 1] < 10.25: return False          # bajo los tramos de la escalera sí hay césped (se veía el vacío)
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
# árboles de verdad (RE4) que cierran el cementerio por los lados y el fondo; ninguno encima de la cripta
# (x -13..7, z < -32.5), donde se colaban al dibujarse a través del suelo
def fuera_cripta(x, z, r=3.5): return not (-13 - r < x < 7 + r and z < -32.5 + r * 0.3 and z > -47 - r)
ARB = [(-14.2, -9.0), (-16.6, -17.0), (-15.2, -26.0), (-12.5, -31.8), (5.5, -31.8), (8.8, -12.5), (12.0, -21.0), (-18.5, -5.5)]
NA = 0
for k, (x, z) in enumerate(ARB):
    if not fuera_cripta(x, z) and z < -31.5: continue
    m_ = ('r108_357', 'r108_377')[k % 2]
    importar_obj(P, f'{RP}/{m_}/pieza.obj', (x + rng.uniform(-0.5, 0.5), 9.9, z + rng.uniform(-0.5, 0.5)), giro=rng.uniform(0, 360), escala=rng.uniform(1.15, 1.6), prefijo='re4'); NA += 1
# matorrales (matas del cementerio de RE4) por fuera del paseo: a los pies de las verjas, entre tumbas y bajo los árboles
MAT_ = []
for k in range(70):
    x, z = rng.uniform(-18.5, 13.5), rng.uniform(-33.0, -8.0)
    if kd.query([x, z])[0] < 1.0: continue
    if MAU[0] - 0.4 < x < MAU[1] + 0.4 and MAU[2] - 0.4 < z < MAU[3] + 0.4: continue
    if GX0 - 0.3 < x < GX1 + 0.3 and z > GZ - 0.3: continue
    if -6.8 < x < -0.6 and -12.3 < z < -9.2: continue          # jardín de la máscara (se pasea)
    if any(np.hypot(x - a, z - b) < 1.3 for a, b in MAT_): continue
    MAT_.append((x, z))
    importar_obj(P, f'{RP}/{("r108_1", "r108_6")[k % 2]}/pieza.obj', (x, 9.95, z), giro=rng.uniform(0, 360), escala=rng.uniform(0.6, 1.0), prefijo='re4')
    if len(MAT_) >= 24: break
# ruinas por el camino: columnas rotas, tambores caídos y sillares sueltos (piedra del patio)
def columna_rota(x, z, alto, giro_):
    P.caja((x - 0.3, 9.96, z - 0.3), (x + 0.3, 10.2, z + 0.3), alb, 0.4)
    P.torneado((x, 10.2, z), alto, [(0, 0.22), (0.06, 0.19), (0.12, 0.18), (1, 0.165)], piedra, lados=10, uv=(1, 2))
    g = np.radians(giro_); yt = 10.2 + alto          # rotura en bisel en lo alto
    for k in range(10):
        a0, a1 = 2 * np.pi * k / 10, 2 * np.pi * (k + 1) / 10
        p0 = (x + 0.166 * np.cos(a0), z + 0.166 * np.sin(a0)); p1 = (x + 0.166 * np.cos(a1), z + 0.166 * np.sin(a1))
        h0 = yt + 0.12 * np.cos(a0 - g) + rng.uniform(-0.03, 0.03); h1 = yt + 0.12 * np.cos(a1 - g) + rng.uniform(-0.03, 0.03)
        P.tri(alb, [(x, yt + 0.02, z), (p0[0], h0, p0[1]), (p1[0], h1, p1[1])], [[0.5, 0.5], [0, 0], [1, 0]], dos=True)
        P.quad(piedra, [(p0[0], yt, p0[1]), (p1[0], yt, p1[1]), (p1[0], h1, p1[1]), (p0[0], h0, p0[1])], [[0, 0], [0.1, 0], [0.1, 0.05], [0, 0.05]], dos=True)
    CAJAS.append((x - 0.32, x + 0.32, z - 0.32, z + 0.32, 9.96, 10.2 + alto))
def tambor(x, z, giro_):
    g = np.radians(giro_); d = np.array([np.cos(g), np.sin(g)])
    for k in range(10):
        a0, a1 = 2 * np.pi * k / 10, 2 * np.pi * (k + 1) / 10
        for t0, t1 in ((-0.35, 0.35),):
            pts = []
            for a in (a0, a1):
                n = np.array([-d[1], d[0]]) * 0.18 * np.cos(a); yy = 10.13 + 0.18 * np.sin(a)
                pts.append((n, yy))
            (n0, y0), (n1, y1) = pts
            P.quad(piedra, [(x + d[0] * t0 + n0[0], y0, z + d[1] * t0 + n0[1]), (x + d[0] * t1 + n0[0], y0, z + d[1] * t1 + n0[1]), (x + d[0] * t1 + n1[0], y1, z + d[1] * t1 + n1[1]), (x + d[0] * t0 + n1[0], y1, z + d[1] * t0 + n1[1])], [[0, k / 10], [0.3, k / 10], [0.3, (k + 1) / 10], [0, (k + 1) / 10]], dos=True)
    for t_ in (-0.35, 0.35):
        for k in range(10):
            a0, a1 = 2 * np.pi * k / 10, 2 * np.pi * (k + 1) / 10
            c = np.array([x + d[0] * t_, z + d[1] * t_]); nn = np.array([-d[1], d[0]])
            q0 = c + nn * 0.18 * np.cos(a0); q1 = c + nn * 0.18 * np.cos(a1)
            P.tri(alb, [(c[0], 10.13, c[1]), (q0[0], 10.13 + 0.18 * np.sin(a0), q0[1]), (q1[0], 10.13 + 0.18 * np.sin(a1), q1[1])], [[0.5, 0.5], [0, 0], [1, 0]], dos=True)
def sillar(x, z, giro_, t=0.35):
    g = np.radians(giro_); c, s_ = np.cos(g), np.sin(g)
    pts = [(-t, -t * 0.6), (t, -t * 0.6), (t, t * 0.6), (-t, t * 0.6)]
    w = [(x + a * c - b * s_, z + a * s_ + b * c) for a, b in pts]
    h = 9.96 + t * 0.7
    for i in range(4):
        a_, b_ = w[i], w[(i + 1) % 4]
        Q(piedra, (a_[0], 9.96, a_[1]), (b_[0], 9.96, b_[1]), (b_[0], h, b_[1]), (a_[0], h, a_[1]), [[0, 0], [0.3, 0], [0.3, 0.2], [0, 0.2]])
    Q(alb, (w[0][0], h, w[0][1]), (w[1][0], h, w[1][1]), (w[2][0], h, w[2][1]), (w[3][0], h, w[3][1]), [[0, 0], [0.5, 0], [0.5, 0.3], [0, 0.3]])
RUINAS = [('col', -8.15, -15.2, 1.6), ('col', -4.85, -17.6, 2.3), ('tam', -8.4, -17.0, 30), ('sil', -8.2, -19.6, 20), ('col', -8.1, -21.8, 1.1),
          ('sil', -4.6, -21.0, -15), ('tam', -4.7, -23.2, 75), ('col', -4.75, -24.6, 2.0), ('sil', -8.3, -24.2, 50), ('sil', -0.4, -14.6, 10)]
for tipo, x, z, v in RUINAS:
    if kd.query([x, z])[0] < 0.35: continue
    if tipo == 'col': columna_rota(x, z, v, rng.uniform(0, 360))
    elif tipo == 'tam': tambor(x, z, v)
    else: sillar(x, z, v)
print('árboles', NA, 'matorrales', len(MAT_))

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
mos = P.mat('mn_relieve_angel', f'{M}/relieve_angel.png', OSC * 0.95)          # relieve tallado en mármol (tex/relieve.py)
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
ATT = 0.85          # ático con inscripción entre la cornisa y el frontón
P.caja((MX0 + 0.05, YTOP + 0.28, ZB + 0.05), (MX1 - 0.05, YTOP + 0.28 + ATT, ZM + 0.42), piedra, 0.6)
Q(ins, (MC_X - 1.25, YTOP + 0.4, ZM + 0.424), (MC_X + 1.25, YTOP + 0.4, ZM + 0.424), (MC_X + 1.25, YTOP + 1.0, ZM + 0.424), (MC_X - 1.25, YTOP + 1.0, ZM + 0.424), [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
P.caja((MX0 - 0.02, YTOP + 0.28 + ATT, ZB), (MX1 + 0.02, YTOP + 0.28 + ATT + 0.16, ZM + 0.55), alb, 0.4)
for xp_ in (MX0 + 0.25, MX1 - 0.25):          # pilastrillas del ático
    P.caja((xp_ - 0.14, YTOP + 0.28, ZM + 0.42), (xp_ + 0.14, YTOP + 0.28 + ATT, ZM + 0.5), talla, 0.4)
yb_, yc_ = YTOP + 0.28 + ATT + 0.16, YTOP + 1.6 + ATT
P.tri(piedra, [(MX0 - 0.05, yb_, ZM + 0.5), (MX1 + 0.05, yb_, ZM + 0.5), (MC_X, yc_, ZM + 0.5)], [[0, 0], [1.5, 0], [0.75, 0.4]], dos=True)
P.tri(piedra, [(MX0 - 0.05, yb_, ZB - 0.05), (MX1 + 0.05, yb_, ZB - 0.05), (MC_X, yc_, ZB - 0.05)], [[0, 0], [1.5, 0], [0.75, 0.4]], dos=True)
for s_ in (-1, 1):
    xe = MX0 - 0.15 if s_ < 0 else MX1 + 0.15; Lr = (ZM + 0.6) - (ZB - 0.15)
    Q(tejado, (xe, yb_ - 0.04, ZM + 0.62), (MC_X, yc_ + 0.06, ZM + 0.62), (MC_X, yc_ + 0.06, ZB - 0.15), (xe, yb_ - 0.04, ZB - 0.15), [[0, 0], [1.3, 0], [1.3, Lr / 1.2], [0, Lr / 1.2]])
P.caja((MC_X - 0.05, yc_, ZM + 0.45), (MC_X + 0.05, yc_ + 0.75, ZM + 0.55), alb, 0.3)
P.caja((MC_X - 0.25, yc_ + 0.42, ZM + 0.45), (MC_X + 0.25, yc_ + 0.52, ZM + 0.55), alb, 0.3)
# ---- alas laterales con nicho y estatua de mármol, obeliscos en las esquinas y gradas: que imponga desde el paseo
YW = YTOP - 0.6          # altura de las alas (más bajas que el cuerpo central)
for s_, (xa, xb) in ((-1, (MX0 - 2.5, MX0)), (1, (MX1, MX1 + 2.5))):
    zf = ZM - 0.25          # fachada de las alas, un poco más atrás que el cuerpo central
    P.caja((xa, YB - 0.05, ZB + 0.2), (xb, YB + 0.5, zf + 0.15), piedra, 0.6)          # zócalo
    P.caja((xa - 0.06, YB + 0.5, ZB + 0.14), (xb, YB + 0.62, zf + 0.21), alb, 0.4)
    for a_, b_ in (((xa, zf), (xa, ZB + 0.2)), ((xb, zf), (xb, ZB + 0.2)), ((xa, ZB + 0.2), (xb, ZB + 0.2))):          # el frente va por piezas (nicho)
        muro(piedra, a_, b_, YB + 0.62, YW, 2.5)
    Q(piedra, (xa, YW, zf), (xb, YW, zf), (xb, YW, ZB + 0.2), (xa, YW, ZB + 0.2), [[0, 0], [1, 0], [1, 1], [0, 1]])
    P.caja((xa - 0.12, YW - 0.05, ZB + 0.08), (xb, YW + 0.25, zf + 0.14), alb, 0.4)          # cornisa de las alas
    # nicho de medio punto con la estatua (UC) sobre peana
    nx = (xa + xb) / 2; nw = 0.62; ny0 = YB + 0.95; ny1 = ny0 + 2.2
    zn = zf - 0.45
    Q(negro, (nx - nw, ny0, zn), (nx + nw, ny0, zn), (nx + nw, ny1, zn), (nx - nw, ny1, zn), [[0, 0], [1, 0], [1, 1], [0, 1]])
    for k in range(12):
        a0, a1 = np.pi * k / 12, np.pi * (k + 1) / 12
        p0 = (nx + nw * np.cos(a0), ny1 + nw * np.sin(a0)); p1 = (nx + nw * np.cos(a1), ny1 + nw * np.sin(a1))
        P.quad(piedra, [(p0[0], p0[1], zf), (p1[0], p1[1], zf), (p1[0], p1[1], zn), (p0[0], p0[1], zn)], [[k / 6, 0], [(k + 1) / 6, 0], [(k + 1) / 6, 0.2], [k / 6, 0.2]], dos=True)
        P.tri(negro, [(nx, ny1, zn), (p0[0], p0[1], zn), (p1[0], p1[1], zn)], [[0.5, 0], [0, 1], [1, 1]], dos=True)
        P.quad(piedra, [(p0[0], p0[1], zf + 0.005), (p1[0], p1[1], zf + 0.005), (p1[0], YW - 0.06, zf + 0.005), (p0[0], YW - 0.06, zf + 0.005)], [[p0[0] / 2.5, p0[1] / 2.5], [p1[0] / 2.5, p1[1] / 2.5], [p1[0] / 2.5, (YW - 0.06) / 2.5], [p0[0] / 2.5, (YW - 0.06) / 2.5]], dos=True)
    for xn in (nx - nw, nx + nw):
        P.quad(piedra, [(xn, ny0, zf), (xn, ny1, zf), (xn, ny1, zn), (xn, ny0, zn)], [[0, 0], [0.9, 0], [0.9, 0.2], [0, 0.2]], dos=True)
    P.quad(piedra, [(nx - nw, ny0, zf), (nx + nw, ny0, zf), (nx + nw, ny0, zn), (nx - nw, ny0, zn)], [[0, 0], [0.5, 0], [0.5, 0.2], [0, 0.2]], dos=True)
    # tapa del frente del ala alrededor del nicho (el muro de fachada tiene el hueco: se rehace por piezas)
    for x0_, x1_ in ((xa, nx - nw), (nx + nw, xb)):
        Q(piedra, (x0_, YB + 0.62, zf + 0.004), (x1_, YB + 0.62, zf + 0.004), (x1_, YW, zf + 0.004), (x0_, YW, zf + 0.004), [[x0_ / 2.5, 0], [x1_ / 2.5, 0], [x1_ / 2.5, 1.5], [x0_ / 2.5, 1.5]])
    Q(piedra, (nx - nw, YB + 0.62, zf + 0.004), (nx + nw, YB + 0.62, zf + 0.004), (nx + nw, ny0, zf + 0.004), (nx - nw, ny0, zf + 0.004), [[0, 0], [0.5, 0], [0.5, 0.13], [0, 0.13]])
    P.caja((nx - 0.32, ny0, zn), (nx + 0.32, ny0 + 0.35, zn + 0.42), alb, 0.4)          # peana
    importar_obj(P, '/home/claude/re1gc/modelos/uc_estatua/props.obj', (nx, ny0 + 0.35, zn + 0.22), giro=0, escala=1.25, prefijo='est', tinte=(0.62, 0.58, 0.53))          # mismo tono de mármol que el mural
    # obelisco en la esquina
    ox = xa - 0.55 if s_ < 0 else xb + 0.55; oz = zf + 0.2
    P.caja((ox - 0.5, YB - 0.05, oz - 0.5), (ox + 0.5, YB + 0.35, oz + 0.5), alb, 0.4)
    P.caja((ox - 0.4, YB + 0.35, oz - 0.4), (ox + 0.4, YB + 1.45, oz + 0.4), piedra, 0.6)
    P.caja((ox - 0.46, YB + 1.45, oz - 0.46), (ox + 0.46, YB + 1.6, oz + 0.46), alb, 0.4)
    h0, h1, w0, w1 = YB + 1.6, YB + 5.4, 0.3, 0.17
    for (dx0, dz0), (dx1, dz1) in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1))):
        Q(piedra, (ox + dx0 * w0, h0, oz + dz0 * w0), (ox + dx1 * w0, h0, oz + dz1 * w0), (ox + dx1 * w1, h1, oz + dz1 * w1), (ox + dx0 * w1, h1, oz + dz0 * w1), [[0, 0], [0.3, 0], [0.25, 1.5], [0.05, 1.5]])
        P.tri(alb, [(ox + dx0 * w1, h1, oz + dz0 * w1), (ox + dx1 * w1, h1, oz + dz1 * w1), (ox, h1 + 0.35, oz)], [[0, 0], [1, 0], [0.5, 1]], dos=True)
    CAJAS.append((ox - 0.5, ox + 0.5, oz - 0.5, oz + 0.5, YB, YB + 2.0))
# gradas delante de las alas (dos peldaños), a los lados del foso
for x0_, x1_ in ((MX0 - 3.1, -7.32), (-5.77, MX1 + 3.1)):
    P.caja((x0_, YB - 0.05, ZM - 0.0), (x1_, YB + 0.14, ZM + 0.55), alb, 0.5)
    P.caja((x0_, YB + 0.14, ZM - 0.3), (x1_, YB + 0.28, ZM + 0.25), alb, 0.5)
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
_mj = json.load(open(f'{M}/relieve_angel.json'))          # el medallón donde cae la punta de la flecha del relieve
pm = medallon((MC_X - 1.0 + _mj['medallon_x'], YP + _mj['medallon_y'], ZR + 0.004))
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
cr = P.mat('cr_piedra', f'{M}/cas_roca_pared.png', OSC * 0.7); crb = P.mat('cr_sillar', f'{C}/r22a_01_071.png', OSC * 0.6)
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

# ---- toque de cueva: rocas que asoman del muro y del suelo, raíces que cuelgan de la bóveda, telarañas y charcos
roca = P.mat('cr_roca', f'{M}/cas_roca_pared.png', OSC * 0.75); raiz = P.mat('cr_raiz', f'{C}/r22a_01_071.png', 0.18)
def roca_irregular(cx, cy, cz, rx, ry, rz, sem):
    r_ = np.random.default_rng(sem); nl, nm = 7, 5
    def pt(i, j):
        a_ = 2 * np.pi * i / nl; b_ = np.pi * (j / nm - 0.5); k_ = 1 + r_.uniform(-0.25, 0.2)
        return (cx + rx * k_ * np.cos(b_) * np.cos(a_), cy + ry * k_ * np.sin(b_), cz + rz * k_ * np.cos(b_) * np.sin(a_))
    G = [[pt(i, j) for j in range(nm + 1)] for i in range(nl)]
    for i in range(nl):
        for j in range(nm):
            q_ = [G[i][j], G[(i + 1) % nl][j], G[(i + 1) % nl][j + 1], G[i][j + 1]]
            P.quad(roca, q_, [[i / nl * 2, j / nm], [(i + 1) / nl * 2, j / nm], [(i + 1) / nl * 2, (j + 1) / nm], [i / nl * 2, (j + 1) / nm]], dos=True)
_rr = np.random.default_rng(21)
for k in range(16):          # al pie de los muros norte y sur y en las esquinas, sin tapar el paso
    lado = k % 3
    if lado == 0: x, z = _rr.uniform(-4.5, 3.3), XN - 0.15
    elif lado == 1: x, z = _rr.uniform(-2.8, 3.3), XS + 0.15
    else: x, z = (3.45, _rr.uniform(-43.5, -39.5))
    if abs(x + 6.52) < 1.3 and z < -43: continue          # delante del horno no
    if abs(x - (-0.3)) < 1.4 and z < -43: continue
    rx_, ry_, rz_ = _rr.uniform(0.25, 0.5), _rr.uniform(0.2, 0.45), _rr.uniform(0.18, 0.32)
    roca_irregular(x, 0.05, z, rx_, ry_, rz_, 100 + k)
    CAJAS.append((x - rx_, x + rx_, z - rz_, z + rz_, 0.0, 0.05 + ry_))
for k in range(22):          # raíces que cuelgan (finas, retorcidas)
    x, z = _rr.uniform(-9.0, 3.2), _rr.uniform(-43.4, -39.6)
    L = _rr.uniform(0.4, 1.1); p_ = np.array([x, 3.36, z]); w = 0.025
    for j in range(5):
        q_ = p_ + np.array([_rr.normal(0, 0.06), -L / 5, _rr.normal(0, 0.06)])
        for g_ in (0, 90):
            d_ = np.array([np.cos(np.radians(g_)), 0, np.sin(np.radians(g_))]) * w * (1 - j / 6)
            P.quad(raiz, [tuple(p_ - d_), tuple(p_ + d_), tuple(q_ + d_ * 0.8), tuple(q_ - d_ * 0.8)], [[0, 0], [0.1, 0], [0.1, 0.3], [0, 0.3]], dos=True)
        p_ = q_
from PIL import Image as _I3
for _k in ('kumo011', 'kumo04', 'r115_kumo02'):
    _p = [x for x in (f'{U}/r123/{_k}.png', f'{U}/r115/{_k}.png') if os.path.exists(x)][0]
    P.mat('m_' + _k, _p, 0.7)
for k, (cx, cz, da, db) in enumerate(((-9.45, XN, (1, 0), (0, -1)), (-9.45, XS, (1, 0), (0, 1)), (XE, XN, (-1, 0), (0, -1)), (XE, XS, (-1, 0), (0, 1)), (-2.9, XN, (1, 0), (0, -1)), (0.8, XS, (-1, 0), (0, 1)))):
    m_ = 'm_' + ('kumo011', 'kumo04', 'r115_kumo02')[k % 3]; L = 0.8 + 0.3 * (k % 2); YTc = 3.3
    A = (cx + da[0] * L, YTc, cz + da[1] * L); B = (cx + db[0] * L, YTc, cz + db[1] * L)
    A2 = (cx + da[0] * 0.05, YTc - L * 1.1, cz + da[1] * 0.05); B2 = (cx + db[0] * 0.05, YTc - L * 1.1, cz + db[1] * 0.05)
    P.quad(m_, [A2, B2, B, A], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
charco = P.mat('cr_charco', f'{C}/r22a_01_071.png', 0.12)
for x, z, r_ in ((-3.6, -42.6, 0.55), (1.8, -40.2, 0.4), (-7.8, -40.6, 0.35)):
    pts = [(x + r_ * np.cos(a_) * (1 + 0.2 * np.sin(3 * a_)), z + r_ * 0.7 * np.sin(a_)) for a_ in np.linspace(0, 2 * np.pi, 13)]
    for i in range(12): P.tri(charco, [(x, 0.012, z), (pts[i][0], 0.012, pts[i][1]), (pts[i + 1][0], 0.012, pts[i + 1][1])], [[0.5, 0.5], [0, 0], [1, 0]], dos=False)

# ---- llamas fijas (tarjetas cruzadas con una llama propia con alfa): sin el humo negro del efecto, que manchaba
import PIL.Image as _I2
_h, _w = 128, 64; _yy, _xx = np.mgrid[0:_h, 0:_w] / np.array([_h, _w])[:, None, None]
_t = 1 - _yy; _cx = np.abs(_xx - 0.5) * 2
_ruido = np.random.default_rng(5).normal(0, 1, (_h, _w)); from scipy.ndimage import gaussian_filter as _gf; _ruido = _gf(_ruido, 3)
_forma = np.clip(1 - _cx / (0.15 + 0.85 * np.sin(np.clip(_t, 0, 1) * np.pi * 0.9) ** 0.7 * (1 - _t) ** 0.4 + 0.08 * _ruido), 0, 1) * np.clip(_t * 6, 0, 1)
_a = np.clip(_forma * 1.6, 0, 1); _c = np.clip(_forma * 1.3, 0, 1)
_img = np.dstack([255 * np.ones_like(_c), 120 + 135 * _c ** 1.5, 30 + 170 * _c ** 3, 255 * _a]).astype(np.uint8)
llama_m = P.mat('cr_llama', f'{C}/r22a_01_071.png', 1.0); _I2.fromarray(_img, 'RGBA').save(f'{P.out}/{llama_m}.png')
def llama(x, y, z, h=0.45, w=0.28):
    for g_ in (0, 60, 120):
        d_ = np.array([np.cos(np.radians(g_)), np.sin(np.radians(g_))]) * w / 2
        P.quad(llama_m, [(x - d_[0], y, z - d_[1]), (x + d_[0], y, z + d_[1]), (x + d_[0], y + h, z + d_[1]), (x - d_[0], y + h, z - d_[1])], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)

# chapa de hierro labrado del castillo de RE4 (r20f_01_077: paneles con roleos y remaches), dos paneles por 0.6 m
ataud_m = P.mat('cr_ataud_hierro', f'{M}/ataud_hierro_re4.png', OSC * 1.15)
# ---- horno crematorio excavado en la roca (muro sur, enfrente de la escalera, boca al norte): cuerpo de sillares
# toscos ennegrecidos por el hollín, boca en arco de ladrillo con dovelas, puertas de hierro fundido entreabiertas,
# raíles para la vagoneta del féretro, campana de piedra que sube a un tiro en la roca y fuego real dentro.
from PIL import Image as _Ih
def _tono(src, dst, f, hollin=0.0):
    a = np.asarray(_Ih.open(src).convert('RGB'), np.float32) * np.array(f)
    if hollin:
        yy = np.linspace(0, 1, a.shape[0])[:, None, None]; a *= 1 - hollin * (1 - yy) ** 1.5          # hollín arriba
    _Ih.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst); return dst
sil = P.mat('cr_horno_sillar', _tono(f'{C}/r200_01_021.png', '/tmp/_horno_sillar.png', (0.95, 0.9, 0.85), 0.55), OSC * 1.2)
lad = P.mat('cr_horno_ladrillo', _tono(f'{C}/r202_01_028.png', '/tmp/_horno_ladrillo.png', (0.8, 0.62, 0.5), 0.3), OSC * 1.1)
HX = -6.52; HW = 1.05; HD = 1.10; HH = 1.75
hz0 = XS + HD          # cara de la boca (z)
# cuerpo: zócalo saliente, dos estribos y el muro de la boca, todo en sillar tosco
P.caja((HX - HW - 0.12, 0.0, XS), (HX + HW + 0.12, 0.22, hz0 + 0.12), sil, 0.6)
P.caja((HX - HW, 0.22, XS), (HX - 0.48, HH, hz0), sil, 0.6)
P.caja((HX + 0.48, 0.22, XS), (HX + HW, HH, hz0), sil, 0.6)
for sx in (-1, 1):          # estribos inclinados a los lados
    xo = HX + sx * (HW + 0.0); xi_ = HX + sx * (HW + 0.22)
    P.quad(sil, [(xo, 0.22, hz0), (xi_, 0.22, hz0 - 0.1), (xi_, 0.22, XS), (xo, 0.22, XS)], [[0, 0], [0.3, 0], [0.3, 1], [0, 1]], dos=True)
    P.quad(sil, [(xi_, 0.22, hz0 - 0.1), (xo, HH * 0.8, hz0 - 0.05), (xo, HH * 0.8, XS), (xi_, 0.22, XS)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
yb0, rb = 0.95, 0.48          # boca en medio punto
P.caja((HX - 0.48, yb0 + rb, XS), (HX + 0.48, HH, hz0), sil, 0.6, caras=['+z', '+y', '-z'])
for k in range(12):           # tímpano sobre el arco y dovelas de ladrillo que sobresalen
    a0, a1 = np.pi * k / 12, np.pi * (k + 1) / 12
    p0 = (HX + rb * np.cos(a0), yb0 + rb * np.sin(a0)); p1 = (HX + rb * np.cos(a1), yb0 + rb * np.sin(a1))
    P.quad(sil, [(p0[0], p0[1], hz0), (p1[0], p1[1], hz0), (p1[0], yb0 + rb, hz0), (p0[0], yb0 + rb, hz0)], [[0, 0], [0.2, 0], [0.2, 0.2], [0, 0.2]], dos=True)
    r2 = rb + 0.2; q0 = (HX + r2 * np.cos(a0), yb0 + r2 * np.sin(a0)); q1 = (HX + r2 * np.cos(a1), yb0 + r2 * np.sin(a1))
    zf_ = hz0 + 0.06
    P.quad(lad, [(p0[0], p0[1], zf_), (q0[0], q0[1], zf_), (q1[0], q1[1], zf_), (p1[0], p1[1], zf_)], [[0, 0], [0.4, 0], [0.4, 0.15], [0, 0.15]], dos=True)
    P.quad(lad, [(q0[0], q0[1], hz0), (q0[0], q0[1], zf_), (q1[0], q1[1], zf_), (q1[0], q1[1], hz0)], [[0, 0], [0.1, 0], [0.1, 0.15], [0, 0.15]], dos=True)
    # intradós y cámara de ladrillo al rojo por dentro
    P.quad(brasa, [(p0[0], p0[1], hz0), (p1[0], p1[1], hz0), (p1[0], p1[1], XS + 0.1), (p0[0], p0[1], XS + 0.1)], [[0, k / 6], [0, (k + 1) / 6], [1, (k + 1) / 6], [1, k / 6]], dos=True)
for x_ in (HX - rb, HX + rb):
    P.quad(brasa, [(x_, 0.22, hz0), (x_, yb0, hz0), (x_, yb0, XS + 0.1), (x_, 0.22, XS + 0.1)], [[0, 0], [0.5, 0], [0.5, 1], [0, 1]], dos=True)
    P.caja((x_ - 0.1 if x_ < HX else x_, 0.22, hz0), (x_ if x_ < HX else x_ + 0.1, yb0, hz0 + 0.06), lad, 0.3)          # jambas de ladrillo
P.quad(lad, [(HX - rb, 0.22, hz0), (HX + rb, 0.22, hz0), (HX + rb, 0.22, XS + 0.1), (HX - rb, 0.22, XS + 0.1)], [[0, 0], [1, 0], [1, 1.2], [0, 1.2]], dos=True)
P.quad(negro, [(HX - rb, 0.22, XS + 0.1), (HX + rb, 0.22, XS + 0.1), (HX + rb, yb0 + rb, XS + 0.1), (HX - rb, yb0 + rb, XS + 0.1)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
# raíles de hierro de la vagoneta, saliendo de la boca hacia la sala
for xr in (HX - 0.28, HX + 0.28):
    P.caja((xr - 0.025, 0.03, XS + 0.15), (xr + 0.025, 0.08, hz0 + 1.3), hierro, 0.3)
for k in range(6): P.caja((HX - 0.4, 0.0, hz0 + 0.1 + k * 0.22), (HX + 0.4, 0.03, hz0 + 0.16 + k * 0.22), hierro, 0.2)          # traviesas
# puertas de hierro fundido, de dos hojas, abiertas hacia fuera unos 60 grados, con cuarterones y remaches
for sx in (-1, 1):
    eje = np.array([HX + sx * (rb + 0.02), hz0 + 0.07]); ang = np.radians(60)
    d_ = np.array([-sx * np.cos(ang), np.sin(ang)]) * (rb - 0.02)
    a_ = eje; b_ = eje + d_
    for (y0_, y1_) in ((0.24, yb0 + rb * 0.75),):
        P.quad(ataud_m, [(a_[0], y0_, a_[1]), (b_[0], y0_, b_[1]), (b_[0], y1_, b_[1]), (a_[0], y1_, a_[1])], [[0, 0], [0.8, 0], [0.8, 1.6], [0, 1.6]], dos=True)
    for yy_ in (0.4, 0.8, 1.2):          # bisagras
        P.caja((a_[0] - 0.04, yy_, a_[1] - 0.04), (a_[0] + 0.04, yy_ + 0.08, a_[1] + 0.04), hierro, 0.1)
    P.caja((b_[0] - 0.02, 0.75, b_[1] - 0.02), (b_[0] + 0.02, 0.95, b_[1] + 0.02), hierro, 0.1)          # tirador
# campana de piedra sobre la boca que sube hasta un tiro en la roca, ennegrecida
yc0, yc1 = HH, 3.39; w0, w1 = HW + 0.1, 0.42; d0, d1 = HD + 0.1, 0.5
P.caja((HX - HW - 0.12, HH - 0.02, XS), (HX + HW + 0.12, HH + 0.14, hz0 + 0.14), sil, 0.5)          # repisa de la campana
for xa_, xb_ in ((HX - w0, HX - w1), (HX + w0, HX + w1)):
    P.quad(sil, [(xa_, yc0 + 0.14, XS + d0), (xa_, yc0 + 0.14, XS), (xb_, yc1, XS), (xb_, yc1, XS + d1)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
P.quad(sil, [(HX - w0, yc0 + 0.14, XS + d0), (HX + w0, yc0 + 0.14, XS + d0), (HX + w1, yc1, XS + d1), (HX - w1, yc1, XS + d1)], [[0, 0], [1.4, 0], [1.4, 1.2], [0, 1.2]], dos=True)
# fuego real del motor dentro de la cámara
for dx in (-0.2, 0.0, 0.2): LLAMAS.append([HX + dx, 0.30, XS + 0.5])
LUZ.append([HX, 0.9, hz0 + 0.6]); LUZ.append([HX, 0.5, hz0 + 0.3])
CAJAS.append((HX - HW - 0.3, HX + HW + 0.3, XS, hz0 + 0.15, 0.0, HH + 0.15))
# braseros de hierro en el suelo a los lados del horno (fuego real), en vez de las rejillas de mármol
for xc_ in (-8.25, -3.95):
    zc_ = XS + 0.55
    P.torneado((xc_, 0.0, zc_), 0.62, [(0, 0.14), (0.15, 0.05), (0.7, 0.04), (0.78, 0.2), (0.92, 0.26), (1, 0.27)], hierro, lados=10)
    P.cilindro((xc_, zc_), 0.24, 0.58, 0.62, brasa, lados=10)
    for dx in (-0.08, 0.08): LLAMAS.append([xc_ + dx, 0.66, zc_])
    LUZ.append([xc_, 1.1, zc_ + 0.3])
    CAJAS.append((xc_ - 0.3, xc_ + 0.3, zc_ - 0.3, zc_ + 0.3, 0.0, 0.7))

# ---- las cuatro caras de piedra de las máscaras: a la izquierda al bajar (muro oeste), empotradas en el muro y
# mirando a la sala (+x). Cada una con el hueco de lo que le falta a su máscara: sin ojos, sin nariz, sin boca y sin
# nada (la cara arrancada). Malla desplazada con el mapa de alturas del relieve (tex/relieve.py), diseño propio.
XW = -9.45
def cara_muro(zc, yc, falta, ancho=0.56, alto=0.8, saliente=0.16, relieve=0.09, nu=22, nv=30, xw=None):
    XW_ = XW if xw is None else xw
    Hm = np.load(f'{M}/rostro_{falta}_h.npy'); hh, ww = Hm.shape          # las caras de la imagen de referencia (tex/desde_referencias.py)
    rm = P.mat(f'cr_cara_{falta}', f'{M}/rostro_{falta}.png', OSC * 1.9)
    def punto(u, v):
        eu, ev = (u - 0.5) / 0.48, (v - 0.625) / 0.6
        r2 = eu * eu + ev * ev
        base = saliente * np.sqrt(max(0.0, 1 - min(1.0, r2))) if r2 < 1 else 0.0
        h = Hm[int(np.clip((1 - v / 1.25) * (hh - 1), 0, hh - 1)), int(np.clip(u * (ww - 1), 0, ww - 1))]
        d = base + h * relieve * (1.0 if r2 < 1 else 0.0)
        return (XW_ + 0.01 + d, yc + (v - 0.625) * alto / 1.25, zc + (0.5 - u) * ancho)
    for i in range(nu):
        for j in range(nv):
            u0, u1 = i / nu, (i + 1) / nu; v0, v1 = 1.25 * j / nv, 1.25 * (j + 1) / nv
            cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
            if ((cu - 0.5) / 0.48) ** 2 + ((cv - 0.625) / 0.6) ** 2 > 1: continue
            P.quad(rm, [punto(u0, v0), punto(u1, v0), punto(u1, v1), punto(u0, v1)], [[u0, v0 / 1.25], [u1, v0 / 1.25], [u1, v1 / 1.25], [u0, v1 / 1.25]], dos=True)
# el muro oeste de la cripta solo es recto entre z -42.59 y -39.98 (las esquinas van en chaflán) y hace una V suave:
# las cuatro caras se reparten en ese tramo y cada tablero se apoya en el punto más saliente del muro bajo él
_mw = [(-42.59, -9.24), (-41.08, -9.58), (-39.98, -9.11)]
def x_muro(z): return float(np.interp(z, [a for a, b in _mw], [b for a, b in _mw]))
for k, (zb, falta, num) in enumerate(((-40.33, '1', 'I'), (-40.97, '2', 'II'), (-41.61, '3', 'III'), (-42.25, '4', 'IV'))):
    # solo la cara, saliendo de la roca (sin tablero, repisa ni número)
    xw = max(x_muro(zb - 0.17), x_muro(zb), x_muro(zb + 0.17)) + 0.005
    cara_muro(zb, 1.45, falta, ancho=0.34, alto=0.50, saliente=0.09, relieve=0.055, nu=16, nv=22, xw=xw)
    CAJAS.append((xw - 0.2, xw + 0.15, zb - 0.2, zb + 0.2, 0.0, 2.0))
LUZ.append([-8.0, 2.2, -41.3])

# ---- el ataúd de hierro colgado de cuatro cadenas, a la derecha al bajar (este), colgado libre
AX_, AZ_ = -0.3, -41.5; AL, AW, AH = 2.1, 0.78, 0.6; AY0 = 1.95
bron = P.mat('cr_bronce', f'{RP}/r210_41/r210_t20.png', OSC * 1.0)
def ataud(cx, cz, y0):
    """ataúd de seis lados (más ancho a los hombros): caja de hierro con zócalo y cornisa, flejes, asas de bronce, tapa
    a dos aguas con paneles, cantoneras y una cruz en relieve"""
    perf = np.array([[-AL / 2, -AW * 0.34], [-AL / 2 + 0.6, -AW / 2], [AL / 2, -AW * 0.38], [AL / 2, AW * 0.38], [-AL / 2 + 0.6, AW / 2], [-AL / 2, AW * 0.34]])
    def anillo(esc, y): return [(cx + a * esc, y, cz + b * esc) for a, b in perf]
    def banda(r0, r1, m, uvh=0.3):
        for i in range(6):
            a, b, c, d = r0[i], r0[(i + 1) % 6], r1[(i + 1) % 6], r1[i]
            L = np.hypot(b[0] - a[0], b[2] - a[2])
            P.quad(m, [a, b, c, d], [[0, 0], [L / 0.6, 0], [L / 0.6, uvh], [0, uvh]], dos=True)
    z0 = anillo(1.04, y0); z1 = anillo(1.04, y0 + 0.08); c0 = anillo(1.0, y0 + 0.08); c1 = anillo(1.0, y0 + AH - 0.08)
    k0 = anillo(1.05, y0 + AH - 0.08); k1 = anillo(1.05, y0 + AH)
    banda(z0, z1, bron, 0.1); banda(z1, c0, bron, 0.05); banda(c0, c1, ataud_m, 1.0); banda(c1, k0, bron, 0.05); banda(k0, k1, bron, 0.1)
    for i in range(1, 5): P.tri(ataud_m, [z0[0], z0[i], z0[i + 1]], [[0, 0], [1, 0], [1, 1]], dos=True)
    # tapa: faldón y dos aguas hasta la cumbrera
    t0 = anillo(1.0, y0 + AH); t1 = anillo(0.82, y0 + AH + 0.1); cum = [(cx + a * 0.25, y0 + AH + 0.2, cz) for a, b in perf]
    banda(t0, t1, ataud_m, 0.3)
    for i in range(6):
        a, b = t1[i], t1[(i + 1) % 6]; ca, cb = cum[i], cum[(i + 1) % 6]
        P.quad(ataud_m, [a, b, cb, ca], [[0, 0], [np.hypot(b[0] - a[0], b[2] - a[2]) / 0.6, 0], [np.hypot(b[0] - a[0], b[2] - a[2]) / 0.6, 0.6], [0, 0.6]], dos=True)
    yc = y0 + AH + 0.2
    P.caja((cx - 0.62, yc - 0.01, cz - 0.035), (cx + 0.72, yc + 0.05, cz + 0.035), bron, 0.2)          # cruz
    P.caja((cx - 0.38, yc - 0.01, cz - 0.24), (cx - 0.28, yc + 0.05, cz + 0.24), bron, 0.2)
    for p in (c0[0], c0[2], c0[3], c0[5]):          # cantoneras
        P.caja((p[0] - 0.05, y0 + 0.06, p[2] - 0.05), (p[0] + 0.05, y0 + AH, p[2] + 0.05), bron, 0.2)
    for sz in (-1, 1):          # asas a los lados largos
        for ax in (-0.45, 0.4):
            zz = cz + sz * (AW / 2 + 0.03)
            P.caja((cx + ax - 0.12, y0 + AH * 0.5 - 0.02, zz - 0.012), (cx + ax + 0.12, y0 + AH * 0.5 + 0.02, zz + 0.012), bron, 0.2)
    # paneles en relieve con marco de bronce en las seis caras, remaches en zócalo y cornisa, crestería en la
    # cumbrera, argollas en la cabecera y los pies y cerrojo con candado
    for i in range(6):
        a_, b_ = np.array(c0[i]), np.array(c0[(i + 1) % 6]); d_ = b_ - a_; L_ = np.hypot(d_[0], d_[2])
        if L_ < 0.3: continue
        n_ = np.array([d_[2], 0, -d_[0]]) / L_
        if n_ @ (np.array([(a_[0] + b_[0]) / 2 - cx, 0, (a_[2] + b_[2]) / 2 - cz])) < 0: n_ = -n_
        nr = int(L_ / 0.14)
        for k in range(nr):          # remaches
            for yr in (y0 + 0.04, y0 + AH - 0.04):
                q = a_ + d_ * (k + 0.5) / nr + n_ * 0.045
                P.caja((q[0] - 0.012, yr - 0.012, q[2] - 0.012), (q[0] + 0.012, yr + 0.012, q[2] + 0.012), hierro, 0.1)
    for k in range(9):          # crestería de bronce sobre la cumbrera
        xk = cx - AL * 0.25 * 0.95 + k * (AL * 0.5 * 0.95) / 8
        P.caja((xk - 0.012, yc + 0.05, cz - 0.012), (xk + 0.012, yc + 0.13, cz + 0.012), bron, 0.1)
        P.torneado((xk, yc + 0.11, cz), 0.06, [(0, 0.02), (0.5, 0.03), (1, 0.0)], bron, lados=6)
    for ex in (-1, 1):          # argollas en los extremos
        xe = cx + ex * (AL / 2 + 0.03)
        for t in range(8):
            a0, a1 = 2 * np.pi * t / 8, 2 * np.pi * (t + 1) / 8
            P.caja((xe - 0.01, y0 + AH * 0.5 + 0.08 * np.sin(a0) - 0.01, cz + 0.08 * np.cos(a0) - 0.01), (xe + 0.01, y0 + AH * 0.5 + 0.08 * np.sin(a0) + 0.01, cz + 0.08 * np.cos(a0) + 0.01), bron, 0.1)
    xc_ = cx + AL / 2 + 0.035          # cerrojo y candado en los pies
    P.caja((xc_ - 0.01, y0 + AH - 0.2, cz - 0.05), (xc_ + 0.02, y0 + AH + 0.08, cz + 0.05), hierro, 0.2)
    P.caja((xc_ + 0.01, y0 + AH - 0.32, cz - 0.06), (xc_ + 0.05, y0 + AH - 0.2, cz + 0.06), bron, 0.2)
ataud(AX_, AZ_, AY0)
def cadena(a, b, esl=0.09):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L
    v1 = np.cross(u, [0, 0, 1.0]); v1 = v1 / (np.linalg.norm(v1) + 1e-9) if np.linalg.norm(v1) > 1e-3 else np.array([1.0, 0, 0]); v2 = np.cross(u, v1)
    n_ = int(L / (esl * 0.78))
    for k in range(n_):
        c = a + u * (k + 0.5) * L / n_; w = v1 if k % 2 == 0 else v2
        ring = [c + u * esl / 2 * np.cos(t) + w * esl * 0.32 * np.sin(t) for t in np.linspace(0, 2 * np.pi, 9)]
        for i in range(8):
            p0, p1 = ring[i], ring[i + 1]; o0 = p0 + np.cross(w, u) * 0.014; o1 = p1 + np.cross(w, u) * 0.014
            P.quad(hierro, [tuple(p0), tuple(p1), tuple(o1), tuple(o0)], [[0, 0], [1, 0], [1, 0.1], [0, 0.1]], dos=True)
ytecho = 3.36
for dx, dz in ((-AL / 2 + 0.25, -AW * 0.34), (AL / 2 - 0.2, -AW * 0.36), (AL / 2 - 0.2, AW * 0.36), (-AL / 2 + 0.25, AW * 0.34)):
    a = (AX_ + dx, AY0 + AH - 0.02, AZ_ + dz); b = (AX_ + dx * 1.3, ytecho, AZ_ + dz * 1.9)
    P.caja((a[0] - 0.045, a[1] - 0.03, a[2] - 0.045), (a[0] + 0.045, a[1] + 0.06, a[2] + 0.045), bron, 0.2)
    cadena(a, b)
    P.caja((b[0] - 0.09, ytecho - 0.03, b[2] - 0.09), (b[0] + 0.09, ytecho + 0.04, b[2] + 0.09), hierro, 0.2)
# sin atril debajo: el ataúd cuelga libre (caerá al poner las máscaras); la colisión solo a su altura
CAJAS.append((AX_ - AL / 2 - 0.08, AX_ + AL / 2 + 0.08, AZ_ - AW / 2 - 0.08, AZ_ + AW / 2 + 0.08, AY0 - 0.05, AY0 + AH + 0.25))
LUZ.append([AX_, 2.9, AZ_ + 1.0])
# antorchas en los muros y a media bajada
for x, z, nx, nz in ((-5.95, XN, 0, -1), (-2.0, XS, 0, 1), (2.0, XN, 0, -1), (XE, -41.5, -1, 0)):
    LUZ.append(antorcha_re4(P, x if x != XE else XE, 1.9, z, nx, nz, 2.0))
LUZ.append(antorcha_re4(P, -6.1, ys(-6.1, -32.0, 5) + 2.0, -32.0, -1, 0, 2.0))          # a media bajada

print('verjas', NV[0], 'tumbas', NT)
P.escribir('piezas')
# texturas grandes que no lo necesitan, a 256 (la sala va justa de memoria: TPL)
from PIL import Image as _I4
for _n in ('pt_balaustre', 'es_piedra', 'es_medallon', 'es_hueco', 'pt_losas', 're4_r108_t57', 'pt_ventana', 'cr_cara_1', 'cr_cara_2', 'cr_cara_3', 'cr_cara_4', 'es_inscripcion'):
    _f = f'{P.out}/{_n}.png'
    if os.path.exists(_f):
        _im = _I4.open(_f)
        if max(_im.size) > 256: _im.resize((max(1, _im.size[0] * 256 // max(_im.size)), max(1, _im.size[1] * 256 // max(_im.size))), _I4.LANCZOS).save(_f)
json.dump({'intensidad': 0.26, 'apliques': LUZ, 'lamparas': [], 'llamas': LLAMAS}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
json.dump(CAJAS, open(f'{sys.argv[1]}/cajas_colision.json', 'w'))
