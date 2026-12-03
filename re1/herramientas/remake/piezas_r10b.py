"""piezas_r10b.py: patio y cementerio (r10b) al que se sale desde el vestíbulo, y la cripta de abajo.
Arriba: rellano y escalera en U junto a la fachada, paseo con verjas de forja del cementerio de RE4 (r108) a los dos
lados, campo de tumbas y árboles secos, rincón con la estela de la punta de flecha, y el mausoleo con la bajada a la
cripta. Abajo: cripta de piedra con arcos fajones, sarcófagos tallados y antorchas."""
import sys, json, os
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work'); sys.path.insert(0, '/home/claude/tools')
from piezas import Piezas, importar_obj, antorcha_re4, candelero_re4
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

# ---------------- muros de piedra del jardín y fachadas de la mansión por encima (los muros bajos los pone sala_mansion)
EDIF = lambda c: (c[1] > -7.6) or (c[0] < -11.3) or (-10.5 < c[1] < -8.4 and c[0] > -9.8) or (-12.2 < c[1] < -10.2 and c[0] > -6.7 and c[0] < -0.9)
ALTO = 3.4
for (a, b), nrm in SEG.items():
    if es_verja(a, b): continue
    c = (np.array(a) + np.array(b)) / 2
    if abs(c[0] + 0.8) < 0.05 and c[1] < -12: continue
    a_, b_ = np.array(a), np.array(b); dd_ = (b_ - a_) / max(np.linalg.norm(b_ - a_), 1e-6); nin = np.array([-dd_[1], dd_[0]]); mm_ = (a_ + b_) / 2
    if kd.query(mm_ + nin * 0.4)[0] > kd.query(mm_ - nin * 0.4)[0]: nin = -nin          # hacia el paseo
    fa = ys(*(a_ + nin * 0.3 + dd_ * 0.05), 11) or 10.0; fb = ys(*(b_ + nin * 0.3 - dd_ * 0.05), 11) or 10.0
    if max(fa, fb) > 10.1:          # zócalo por fuera hasta el césped (el paseo va más alto que el campo)
        oa = a_ - nin * 0.025; ob = b_ - nin * 0.025
        muro(zoc, oa, ob, 9.95, (fa + 0.05, fb + 0.05), 0.95)
    y0a = 10.0 + ALTO; y0b = 10.0 + ALTO
    a, b = tuple(a_ - nin * 0.03), tuple(b_ - nin * 0.03)          # fachada 3 cm por detrás del muro de sala_mansion (sin huecos ni parpadeo)
    nrm = -nin
    if EDIF(c):          # fachada de piedra con impostas, ventanas y cornisa
        top = 23.0 if (c[1] > -7.6 or c[0] < -11.3) else 17.5
        muro(piedra, a, b, (y0a, y0b), top, 2.5)
        L = np.linalg.norm(np.array(b) - np.array(a)); dd = (np.array(b) - np.array(a)) / max(L, 1e-6); o = nin * 0.012
        for yy in (top - 0.45, max(y0a, y0b) + 1.2):
            pa = np.array(a) + o * 1; pb = np.array(b) + o * 1
            P.caja(tuple(np.minimum([pa[0], yy, pa[1]], [pb[0] + nin[0] * 0.18, yy + 0.3, pb[1] + nin[1] * 0.18])), tuple(np.maximum([pa[0], yy, pa[1]], [pb[0] + nin[0] * 0.18, yy + 0.3, pb[1] + nin[1] * 0.18])), alb, 0.4)
        for k in range(int(L / 2.6)):
            q = np.array(a) + dd * (1.3 + 2.6 * k) + nin * 0.02
            for yv in np.arange(max(y0a, y0b) + 2.0, top - 2.6, 3.6):
                Q(ventana, (q[0] - dd[0] * 0.55, yv, q[1] - dd[1] * 0.55), (q[0] + dd[0] * 0.55, yv, q[1] + dd[1] * 0.55), (q[0] + dd[0] * 0.55, yv + 2.0, q[1] + dd[1] * 0.55), (q[0] - dd[0] * 0.55, yv + 2.0, q[1] - dd[1] * 0.55), [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
        roof = np.array(a) + nrm * 4.0, np.array(b) + nrm * 4.0          # faldón de tejado hacia atrás
        Q(tejado, (a[0], top, a[1]), (b[0], top, b[1]), (roof[1][0], top + 2.2, roof[1][1]), (roof[0][0], top + 2.2, roof[0][1]), [[0, 0], [L / 1.5, 0], [L / 1.5, 3], [0, 3]])
    else:          # muro del jardín: albardilla encima
        pa = np.array(a); pb = np.array(b)
        lo = np.minimum(pa, pb) - 0.13; hi = np.maximum(pa, pb) + 0.13
        P.caja((lo[0], min(y0a, y0b), lo[1]), (hi[0], max(y0a, y0b) + 0.14, hi[1]), alb, 0.4)

# ---------------- suelo del cementerio (césped) fuera del paseo, y bosque alrededor
MAU = (-7.65, -5.45, -29.9, -25.06)
for x0 in np.arange(-24.0, 14.0, 0.5):
    for z0 in np.arange(-38.0, -12.9, 0.5):
        if np.hypot(max(0, abs(x0 + 5) - 8), max(0, abs(z0 + 20) - 6)) > 0.01 and (x0 + z0) % 1.0 != 0 and False: pass
        cx, cz = x0 + 0.25, z0 + 0.25
        if MAU[0] - 0.05 < cx < MAU[1] + 0.05 and MAU[2] < cz < MAU[3] + 0.05: continue
        if kd.query([cx, cz])[0] < 0.2: continue
        if (z0 > -12.2 and -9.8 < x0 < -0.8) or z0 > -7.3: continue          # bajo la mansión / el anexo
        Q(cesped, (x0, 9.97, z0), (x0, 9.97, z0 + 0.5), (x0 + 0.5, 9.97, z0 + 0.5), (x0 + 0.5, 9.97, z0), [[x0 / 2, z0 / 2], [x0 / 2, (z0 + .5) / 2], [(x0 + .5) / 2, (z0 + .5) / 2], [(x0 + .5) / 2, z0 / 2]], dos=False)
for a, b in (((-24, -38), (14, -38)), ((-24, -38), (-24, -6)), ((14, -38), (14, -6))):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a)
    Q(bosque, (a[0], 9.9, a[1]), (b[0], 9.9, b[1]), (b[0], 26.0, b[1]), (a[0], 26.0, a[1]), [[0, 0], [L / 12, 0], [L / 12, 1], [0, 1]])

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
        if rng.random() < 0.25 or NT >= 22: continue
        m_ = TUMBAS[NT % len(TUMBAS)] if rng.random() > 0.15 else 'r108_330'; NT += 1
        importar_obj(P, f'{RP}/{m_}/pieza.obj', (xx, 9.96 - rng.uniform(0, 0.08), zz), giro=rng.uniform(-14, 14) + (180 if rng.random() < 0.5 else 0), escala=rng.uniform(0.85, 1.05), prefijo='re4')
for x, z, m_, e in ((4.5, -21.5, 'r108_344', 0.8), (-13.8, -26.0, 'r108_365', 0.85), (2.0, -30.0, 'r108_365', 0.9)):
    importar_obj(P, f'{RP}/{m_}/pieza.obj', (x, 9.9, z), giro=rng.uniform(0, 360), escala=e, prefijo='re4')

# ---------------- mausoleo sobre la bajada a la cripta (frente en z -25.06, puerta x -6.99..-6.1)
x0, x1, zf, zb = MAU[0], MAU[1], -25.06, MAU[2]; yb = 9.97; ycor = 14.3; ycum = 15.6
DX0, DX1, DH = -6.99, -6.10, 12.45
zf2 = zf + 0.005
muro(piedra, (x0, zf2), (DX0, zf2), yb, ycor); muro(piedra, (DX1, zf2), (x1, zf2), yb, ycor)
muro(piedra, (DX0, zf2), (DX1, zf2), DH, ycor)
for a, b in (((x0, zf), (x0, zb)), ((x1, zf), (x1, zb)), ((x0, zb), (x1, zb))): muro(piedra, a, b, yb - 0.6, ycor)
# frontón
cx = (x0 + x1) / 2
P.tri(piedra, [(x0 - 0.1, ycor, zf + 0.02), (x1 + 0.1, ycor, zf + 0.02), (cx, ycum, zf + 0.02)], [[0, 0], [0.9, 0], [0.45, 0.5]], dos=True)
P.tri(talla, [(cx - 0.55, ycor + 0.15, zf + 0.03), (cx + 0.55, ycor + 0.15, zf + 0.03), (cx, ycor + 0.85, zf + 0.03)], [[0, 0], [1, 0], [0.5, 1]], dos=True)
P.tri(piedra, [(x0 - 0.1, ycor, zb), (x1 + 0.1, ycor, zb), (cx, ycum, zb)], [[0, 0], [0.9, 0], [0.45, 0.5]], dos=True)
for s_ in (-1, 1):          # faldones del tejado
    xe = x0 - 0.15 if s_ < 0 else x1 + 0.15; L = zf + 0.2 - (zb - 0.2)
    Q(tejado, (xe, ycor - 0.12, zf + 0.25), (cx, ycum + 0.08, zf + 0.25), (cx, ycum + 0.08, zb - 0.25), (xe, ycor - 0.12, zb - 0.25), [[0, 0], [1.2, 0], [1.2, L / 1.2], [0, L / 1.2]])
P.caja((x0 - 0.12, ycor - 0.25, zf - 0.02), (x1 + 0.12, ycor, zf + 0.16), alb, 0.4)          # cornisa
for xp in (x0 - 0.06, DX0 - 0.32, DX1 + 0.04, x1 - 0.22):          # pilastras
    P.caja((xp, yb, zf), (xp + 0.28, ycor - 0.25, zf + 0.12), zoc, 0.5)
# jambas y arquivolta de la puerta
for xp in (DX0 - 0.06, DX1 - 0.06): P.caja((xp, yb, zf - 0.02), (xp + 0.12, DH, zf + 0.10), alb, 0.3)
P.caja((DX0 - 0.18, DH, zf - 0.02), (DX1 + 0.18, DH + 0.32, zf + 0.12), alb, 0.3)
P.quad(talla, [(DX1 + 0.12, DH + 0.36, zf + 0.125), (DX0 - 0.12, DH + 0.36, zf + 0.125), (DX0 - 0.12, DH + 1.05, zf + 0.125), (DX1 + 0.12, DH + 1.05, zf + 0.125)][::-1], [[0, 0], [1, 0], [1, 1], [0, 1]])
for s_, xa in ((-1, x0 - 0.25), (1, x1 + 0.05)):          # escalón de entrada a los lados (bordillo)
    pass
LUZ.append(antorcha_re4(P, x0 + 0.15, 12.5, zf + 0.12, 0, 1, 2.0)); LUZ.append(antorcha_re4(P, x1 - 0.15, 12.5, zf + 0.12, 0, 1, 2.0))

# ---------------- la estela de la punta de flecha (rincón del cementerio, contra el muro diagonal del fondo)
def estela(cx, cz, giro):
    """estela gótica de caliza: basa de dos escalones, cuerpo con remate apuntado y moldura, inscripción grabada y un
    medallón tallado con el hueco exacto de la punta de flecha (bisel, fondo y paredes)"""
    est = P.mat('es_piedra', f'{M}/estela_piedra.png', OSC * 1.1); med = P.mat('es_medallon', f'{M}/estela_medallon.png', OSC * 1.1)
    hue = P.mat('es_hueco', f'{M}/estela_hueco.png', OSC * 0.55); ins = P.mat('es_inscripcion', f'{M}/estela_inscripcion.png', OSC * 1.1)
    g = np.radians(giro); R = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]])
    y0 = ys(cx, cz, 10.0) or 10.0; O = np.array([cx, y0, cz])
    W_ = lambda p: tuple(R @ np.array(p, float) + O)
    def caja(a, b, m, esc=0.5):
        pts = [W_((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
        p = np.array(pts).reshape(2, 2, 2, 3)
        caras = [((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
                 ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)), ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0))]
        for cara in caras:
            q = [p[i, j, k] for i, j, k in cara]; e1 = np.linalg.norm(q[1] - q[0]); e2 = np.linalg.norm(q[3] - q[0])
            P.quad(m, q, [[0, 0], [e1 / esc, 0], [e1 / esc, e2 / esc], [0, e2 / esc]])
    caja((-0.52, 0.0, -0.30), (0.52, 0.16, 0.30), est, 0.6)          # basa
    caja((-0.44, 0.16, -0.25), (0.44, 0.28, 0.25), est, 0.6)
    caja((-0.40, 0.28, -0.21), (0.40, 0.31, 0.21), est, 0.6)          # bocel
    # cuerpo: perfil con remate apuntado, extruido (frente z = +0.14, dorso z = -0.14)
    w, yt, ya, zf_, zb_ = 0.36, 1.50, 1.92, 0.14, -0.14
    prof = [(-w, 0.31), (w, 0.31), (w, yt)]
    for k in range(1, 9):          # arco apuntado: dos arcos de radio 2w centrados en los lados opuestos
        t = k / 9; ang = t * np.arccos(0.5 * 0 + (1 - (ya - yt) ** 2 / (2 * w) ** 2 * 0)) if False else None
    rr = 2 * w; h_ = np.sqrt(rr ** 2 - w ** 2)
    for k in range(1, 10):
        a_ = np.arctan2(h_, w) * k / 10; prof.append((w - rr + rr * np.cos(a_), yt + rr * np.sin(a_) * (ya - yt) / h_))
    prof.append((0.0, ya))
    for k in range(9, 0, -1):
        a_ = np.arctan2(h_, w) * k / 10; prof.append((-(w - rr + rr * np.cos(a_)), yt + rr * np.sin(a_) * (ya - yt) / h_))
    prof.append((-w, yt))
    pr = np.array(prof); cen = pr.mean(0)
    for zz, sg in ((zf_, 1), (zb_, -1)):
        for i in range(len(pr)):
            a_, b_ = pr[i], pr[(i + 1) % len(pr)]
            tri = [W_((cen[0], cen[1], zz)), W_((a_[0], a_[1], zz)), W_((b_[0], b_[1], zz))]
            uv = [[(cen[0] + w) / 0.8, cen[1] / 0.8], [(a_[0] + w) / 0.8, a_[1] / 0.8], [(b_[0] + w) / 0.8, b_[1] / 0.8]]
            P.tri(est, tri if sg < 0 else tri[::-1], uv if sg < 0 else uv[::-1])
    acc = 0
    for i in range(len(pr)):
        a_, b_ = pr[i], pr[(i + 1) % len(pr)]; L = np.linalg.norm(b_ - a_)
        P.quad(est, [W_((a_[0], a_[1], zb_)), W_((b_[0], b_[1], zb_)), W_((b_[0], b_[1], zf_)), W_((a_[0], a_[1], zf_))][::-1], [[acc, 0], [acc + L / 0.6, 0], [acc + L / 0.6, 0.47], [acc, 0.47]][::-1]); acc += L / 0.6
    # moldura del frente (junquillo a 3.5 cm del borde, 1.5 cm de saliente)
    zm = zf_ + 0.015; m_ = 0.045
    inner = np.array([(np.sign(x) * max(abs(x) - m_, 0), y) for x, y in pr])
    inner[:, 1] = np.clip(inner[:, 1], 0.31 + m_, None); inner[-1][1] = yt; inner[2][1] = yt
    for i in range(len(inner)):
        a_, b_ = inner[i], inner[(i + 1) % len(inner)]
        if i == 0: continue
        d = b_ - a_; L = np.linalg.norm(d)
        if L < 1e-4: continue
        nr = np.array([-d[1], d[0]]) / L * 0.018
        P.quad(est, [W_((*(a_ - nr), zf_)), W_((*(b_ - nr), zf_)), W_((*(b_ - nr), zm)), W_((*(a_ - nr), zm))], [[0, 0], [L / .3, 0], [L / .3, .05], [0, .05]], dos=True)
        P.quad(est, [W_((*(a_ - nr), zm)), W_((*(b_ - nr), zm)), W_((*(b_ + nr), zm)), W_((*(a_ + nr), zm))], [[0, 0], [L / .3, 0], [L / .3, .06], [0, .06]], dos=True)
    # inscripción grabada
    P.quad(ins, [W_((-0.28, 0.46, zf_ + 0.002)), W_((0.28, 0.46, zf_ + 0.002)), W_((0.28, 0.60, zf_ + 0.002)), W_((-0.28, 0.60, zf_ + 0.002))], [[0, 0], [1, 0], [1, 1], [0, 1]])
    # medallón con el hueco de la punta de flecha
    MC = np.array([0.0, 1.08]); MR = 0.255; zd = zf_ + 0.022; prof_h = 0.04
    hz = np.array([(0, 1.0), (0.48, -0.30), (0.40, -0.52), (0.14, -0.28), (0.14, -0.85), (0.0, -0.92), (-0.14, -0.85), (-0.14, -0.28), (-0.40, -0.52), (-0.48, -0.30)])
    ES = MR * 0.37 / 1.0
    pts = []; per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([hz, hz[:1]]), axis=0), axis=1))]
    for k in range(len(hz)):
        a_, b_ = hz[k], hz[(k + 1) % len(hz)]; ns = max(2, int(np.linalg.norm(b_ - a_) / 0.04))
        for s in range(ns): pts.append(a_ + (b_ - a_) * s / ns)
    pts = np.array(pts) * ES; ang = np.arctan2(pts[:, 1], pts[:, 0])
    out = np.c_[np.cos(ang), np.sin(ang)] * MR
    uvm = lambda p: [0.5 + p[0] / (2 * MR) * 0.99, 0.5 + p[1] / (2 * MR) * 0.99]
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        A, B, Cc, D = out[i], out[j], pts[j], pts[i]
        P.quad(med, [W_((*(MC + A), zd)), W_((*(MC + B), zd)), W_((*(MC + Cc), zd)), W_((*(MC + D), zd))][::-1], [uvm(A), uvm(B), uvm(Cc), uvm(D)][::-1])
    # canto del medallón
    for i in range(48):
        a0, a1 = 2 * np.pi * i / 48, 2 * np.pi * (i + 1) / 48
        A = MC + MR * np.array([np.cos(a0), np.sin(a0)]); B = MC + MR * np.array([np.cos(a1), np.sin(a1)])
        P.quad(est, [W_((*A, zf_)), W_((*B, zf_)), W_((*B, zd)), W_((*A, zd))][::-1], [[i / 12, 0], [(i + 1) / 12, 0], [(i + 1) / 12, .03], [i / 12, .03]][::-1])
    # bisel de 6 mm, paredes del hueco y fondo
    bis = pts * 0.93; zfondo = zd - prof_h
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        P.quad(hue, [W_((*(MC + pts[i]), zd)), W_((*(MC + pts[j]), zd)), W_((*(MC + bis[j]), zd - 0.006)), W_((*(MC + bis[i]), zd - 0.006))], [[i / 20, 0], [(i + 1) / 20, 0], [(i + 1) / 20, .05], [i / 20, .05]])
        P.quad(hue, [W_((*(MC + bis[i]), zd - 0.006)), W_((*(MC + bis[j]), zd - 0.006)), W_((*(MC + bis[j] * 0.97), zfondo)), W_((*(MC + bis[i] * 0.97), zfondo))], [[i / 20, .05], [(i + 1) / 20, .05], [(i + 1) / 20, .3], [i / 20, .3]])
        P.tri(hue, [W_((*MC, zfondo)), W_((*(MC + bis[i] * 0.97), zfondo)), W_((*(MC + bis[j] * 0.97), zfondo))][::-1], [[0.5, 0.5], [0.5 + bis[i][0], 0.5 + bis[i][1]], [0.5 + bis[j][0], 0.5 + bis[j][1]]][::-1])
    # remate: pináculo con bola en la punta
    tp = W_((0, ya - 0.02, 0)); P.torneado(tp, 0.16, [(0, 0.05), (0.3, 0.035), (0.6, 0.055), (0.85, 0.05), (1, 0.0)], est, lados=10)
    cb = R @ np.array([0.62, 0, 0.42]); CAJAS.append((cx - abs(cb[0]), cx + abs(cb[0]), cz - abs(cb[2]), cz + abs(cb[2]), y0, y0 + 2.1))
    return W_((0, 1.08, zd + 0.05))
# contra el muro de (-11.16,-22.37) a (-9.15,-22.64): normal hacia el rincón (0.13, 0.99)
pe = estela(-10.12, -22.12, np.degrees(np.arctan2(0.13, 0.99)))
LUZ.append([pe[0], pe[1] + 1.3, pe[2] + 0.6])          # luz tenue sobre la estela

# ---------------- antorchas del patio
for x, z, nx, nz in ((-8.3, -7.16, 0, -1), (-4.6, -12.12, 0, -1), (-11.48, -10.8, 1, 0)):
    yb_ = ys(x + nx * 0.4, z + nz * 0.4, 11) or 10.0
    LUZ.append(antorcha_re4(P, x, yb_ + 2.1, z, nx, nz, 2.2))

# ---------------- cripta (y 0): arcos fajones, pilastras, sarcófagos, antorchas
cr = P.mat('cr_piedra', f'{M}/cas_papel.png', OSC * 0.9); crb = P.mat('cr_sillar', f'{C}/r22a_01_071.png', OSC * 0.8)
for xa in (-7.6, -5.0, -2.9, -1.2, 0.8, 2.6):
    za, zb2 = -39.23, -43.83
    if xa in (-2.9, -1.2): za = -39.23
    for zz, sg in ((za, -1), (zb2, 1)):
        P.caja((xa - 0.22, 0.0, zz + (0 if sg > 0 else -0.25)), (xa + 0.22, 2.35, zz + (0.25 if sg > 0 else 0)), crb, 0.5)
    # arco apuntado de piedra de za a zb2, intradós a 2.35..3.38
    nseg = 12; zc = (za + zb2) / 2; hw = (za - zb2) / 2
    for k in range(nseg):
        t0, t1 = k / nseg, (k + 1) / nseg
        def ptz(t): return zb2 + (za - zb2) * t
        def pty(t): return 2.35 + 1.0 * (1 - abs(2 * t - 1) ** 1.6)
        z0_, z1_ = ptz(t0), ptz(t1); y0_, y1_ = pty(t0), pty(t1)
        for xx in (xa - 0.2, xa + 0.2):
            Q(crb, (xx, y0_, z0_), (xx, y1_, z1_), (xx, min(3.39, y1_ + 0.35), z1_), (xx, min(3.39, y0_ + 0.35), z0_), [[t0 * 3, 0], [t1 * 3, 0], [t1 * 3, .3], [t0 * 3, .3]])
        Q(crb, (xa - 0.2, y0_, z0_), (xa + 0.2, y0_, z0_), (xa + 0.2, y1_, z1_), (xa - 0.2, y1_, z1_), [[0, t0 * 3], [.4, t0 * 3], [.4, t1 * 3], [0, t1 * 3]])
def sarcofago(cx, cz, giro=0):
    g = giro; L, Wd, H = 2.05, 0.85, 0.80
    dx, dz = (L / 2, Wd / 2) if g == 0 else (Wd / 2, L / 2)
    P.caja((cx - dx - 0.06, 0.0, cz - dz - 0.06), (cx + dx + 0.06, 0.12, cz + dz + 0.06), crb, 0.5)
    P.caja((cx - dx, 0.12, cz - dz), (cx + dx, H, cz + dz), cr, 0.5, m_frente=talla, frente='+z' if g == 0 else '+x', uv_frente=[[0, 0], [0, 1], [2.4, 1], [2.4, 0]])
    P.caja((cx - dx - 0.05, H, cz - dz - 0.05), (cx + dx + 0.05, H + 0.08, cz + dz + 0.05), crb, 0.4)
    P.caja((cx - dx + 0.06, H + 0.08, cz - dz + 0.06), (cx + dx - 0.06, H + 0.2, cz + dz - 0.06), crb, 0.4)
    # cruz en relieve sobre la tapa
    if g == 0:
        P.caja((cx - dx + 0.25, H + 0.2, cz - 0.05), (cx + dx - 0.25, H + 0.24, cz + 0.05), crb, 0.3); P.caja((cx - dx + 0.55, H + 0.2, cz - 0.25), (cx - dx + 0.65, H + 0.24, cz + 0.25), crb, 0.3)
    CAJAS.append((cx - dx - 0.06, cx + dx + 0.06, cz - dz - 0.06, cz + dz + 0.06, 0.0, H + 0.25))
    return H + 0.2
hs = sarcofago(-4.9, -43.3); LLAMAS.append(candelero_re4(P, -5.75, hs, -43.3, 0.35, P.mat('cr_cera', f'{U}/r112/r112_candl01.png')))
hs = sarcofago(1.0, -43.3); LLAMAS.append(candelero_re4(P, 1.85, hs, -43.3, 0.35, P.mat('cr_cera', f'{U}/r112/r112_candl01.png')))
for x, z, nx, nz in ((-4.0, -39.24, 0, -1), (1.6, -39.24, 0, -1), (-3.0, -43.82, 0, 1)):
    LUZ.append(antorcha_re4(P, x, 1.9, z, nx, nz, 2.0))
LUZ.append(antorcha_re4(P, -6.1, ys(-6.1, -32.0, 5) + 2.0, -32.0, -1, 0, 2.0))          # a media bajada

print('verjas', NV[0], 'tumbas', NT)
P.escribir('piezas')
json.dump({'intensidad': 0.4, 'apliques': LUZ, 'lamparas': [], 'llamas': LLAMAS}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
json.dump(CAJAS, open(f'{sys.argv[1]}/cajas_colision.json', 'w'))
