"""sala_r1f0.py: sala nueva bajo la cripta del cementerio (r1f0): cueva con un pozo de fuego. Desde la puerta (sur)
sale una pasarela de roca hacia el norte; arriba se abre en T: a la izquierda la cara 4, en el centro una plataforma
con las caras 1 y 2, a la derecha la cara 3, y en los extremos del travesaño, colgados sobre el fuego, dos ataúdes
(caerán al poner las cuatro máscaras). Fuego del motor en el pozo, sin agobiar. Diseño propio.
Escribe: salas_man/r1f0 (modelo), salas/r1f0 y re4/re_r1f0/col (colisión), salas4/r1f0/luces.json."""
import sys, os, json
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas, antorcha_re4
from PIL import Image
R1 = '/home/claude/re1gc'; M = '/home/claude/uc/m/m10b'; C = f'{R1}/castillo'; RP = f'{R1}/modelos/re4p'
OUT = f'{R1}/salas_man/r1f0'; os.makedirs(OUT, exist_ok=True)
P = Piezas(OUT); OSC = 0.6
LUZ = []; LLAMAS = []; CAJAS = []
rng = np.random.default_rng(11)
# ---------------- materiales
roca = P.mat('cv_roca', f'{M}/cas_roca_pared.png', OSC * 0.75)
roca_s = P.mat('cv_roca_suelo', f'{M}/cas_roca_suelo.png', OSC * 0.85)
techo = P.mat('cv_techo', f'{M}/cas_roca_techo.png', OSC * 0.55)
borde = P.mat('cv_borde_rojo', f'{M}/cas_roca_pared.png', 1.0)          # roca del borde, enrojecida por el fuego
_a = np.asarray(Image.open(f'{M}/cas_roca_pared.png').convert('RGB'), np.float32)
_g = np.linspace(1.0, 0.35, _a.shape[0])[:, None, None]
Image.fromarray(np.clip(_a * OSC * 0.8 * np.array([1.0, 0.75, 0.6]) * (0.6 + 0.9 * _g), 0, 255).astype(np.uint8)).save(f'{OUT}/{borde}.png')
# lava: costra oscura con grietas al rojo (procedural)
N = 256; _n = np.zeros((N, N))
for o in range(5):
    f = 4 * 2 ** o; g = rng.standard_normal((f, f)); _n += np.kron(g, np.ones((N // f, N // f))) / 2 ** o
from scipy.ndimage import gaussian_filter
_n = gaussian_filter(_n, 3); _n = (_n - _n.min()) / (_n.max() - _n.min())
gr = np.exp(-((_n - 0.5) / 0.05) ** 2)
lav = np.stack([22 + 200 * gr + 40 * _n, 8 + 95 * gr ** 1.5, 4 + 20 * gr ** 3], -1) * 0.85          # costra casi negra, grietas al rojo
lava = P.mat('cv_lava', f'{M}/cas_roca_suelo.png', 1.0); Image.fromarray(np.clip(lav, 0, 255).astype(np.uint8)).save(f'{OUT}/{lava}.png')
hierro = P.mat('cv_hierro', f'{M}/hierro_remachado.png', OSC * 0.95)
bron = P.mat('cv_bronce', f'{RP}/r210_41/r210_t20.png', OSC * 1.0)
ataud_m = P.mat('cv_ataud_hierro', f'{M}/ataud_hierro_re4.png', OSC * 1.15)
puerta = P.mat('cv_puerta', f'{M}/cas_puerta.png', OSC * 0.8)
sillar = P.mat('cv_sillar', f'{C}/r200_01_021.png', OSC * 0.9)
# ---------------- planta: pasarelas (rectángulos x0, x1, z0, z1) a y = 0; el resto es el pozo de fuego
PAS = [(-1.1, 1.1, -1.0, 13.0), (-7.6, 7.6, 13.0, 15.2), (-6.6, -4.4, 15.2, 20.6), (4.4, 6.6, 15.2, 20.6), (-2.3, 2.3, 15.2, 19.8)]
XA, XB, ZA, ZB = -11.5, 11.5, -1.0, 23.0          # contorno de la cueva
YP, YT = -2.6, 8.0                                  # fondo del pozo y techo medio
D = 0.1
gx = np.arange(XA, XB, D) + D / 2; gz = np.arange(ZA, ZB, D) + D / 2
W = np.zeros((len(gz), len(gx)), bool)
for x0, x1, z0, z1 in PAS: W |= ((gx[None] > x0) & (gx[None] < x1) & (gz[:, None] > z0) & (gz[:, None] < z1))
# ---------------- colisión: suelo de las pasarelas y pretiles invisibles en sus bordes (no se cae al fuego)
CV, CF = [], []
def cq(a, b, c, d):
    k = len(CV); CV.extend([a, b, c, d]); CF.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
for x0, x1, z0, z1 in PAS: cq((x0, 0, z0), (x0, 0, z1), (x1, 0, z1), (x1, 0, z0))
def tramos(lin, fijo, eje, lado):
    """une celdas de borde contiguas en tramos de muro"""
    i = 0
    while i < len(lin):
        if not lin[i]: i += 1; continue
        j = i
        while j < len(lin) and lin[j]: j += 1
        a, b = (gx if eje == 'x' else gz)[i] - D / 2, (gx if eje == 'x' else gz)[j - 1] + D / 2
        if eje == 'x': p0, p1 = (a, fijo), (b, fijo)
        else: p0, p1 = (fijo, a), (fijo, b)
        if lado < 0: p0, p1 = p1, p0
        cq((p0[0], 0, p0[1]), (p1[0], 0, p1[1]), (p1[0], 2.2, p1[1]), (p0[0], 2.2, p0[1]))
        i = j
for r in range(len(gz)):          # bordes norte/sur de cada fila
    up = W[r] & ~(W[r + 1] if r + 1 < len(gz) else np.zeros_like(W[r])); dn = W[r] & ~(W[r - 1] if r > 0 else np.zeros_like(W[r]))
    tramos(up, gz[r] + D / 2, 'x', 1); tramos(dn, gz[r] - D / 2, 'x', -1)
for c in range(len(gx)):
    ri = W[:, c] & ~(W[:, c + 1] if c + 1 < len(gx) else np.zeros_like(W[:, c])); le = W[:, c] & ~(W[:, c - 1] if c > 0 else np.zeros_like(W[:, c]))
    tramos(ri, gx[c] + D / 2, 'z', -1); tramos(le, gx[c] - D / 2, 'z', 1)
for d in (f'{R1}/salas/r1f0', f'{R1}/re4/re_r1f0/col', f'{R1}/re4/re_r1f0/v2'): os.makedirs(d, exist_ok=True)
with open(f'{R1}/salas/r1f0/colision.obj', 'w') as f:
    for v in CV: f.write('v %.3f %.3f %.3f\n' % v)
    for a, b, c in CF: f.write(f'f {a+1} {b+1} {c+1}\n')
# ---------------- pasarelas visibles: losa de roca con cara superior y laterales que bajan al pozo, borde irregular
def caja_roca(x0, x1, z0, z1):
    P.quad(roca_s, [(x0, 0, z0), (x0, 0, z1), (x1, 0, z1), (x1, 0, z0)], [[0, 0], [0, (z1 - z0) / 2], [(x1 - x0) / 2, (z1 - z0) / 2], [(x1 - x0) / 2, 0]], dos=False)
for x0, x1, z0, z1 in PAS: caja_roca(x0, x1, z0, z1)
# laterales: por cada tramo de borde, una pared irregular hasta el pozo (el borde, enrojecido abajo)
def lateral(p0, p1, n):
    L = np.hypot(p1[0] - p0[0], p1[1] - p0[1]); k = max(1, int(L / 0.6))
    for i in range(k):
        a = np.array(p0) + (np.array(p1) - np.array(p0)) * i / k; b = np.array(p0) + (np.array(p1) - np.array(p0)) * (i + 1) / k
        sa, sb = rng.uniform(0.15, 0.5), rng.uniform(0.15, 0.5)
        P.quad(borde, [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0] + n[0] * sb, YP, b[1] + n[1] * sb), (a[0] + n[0] * sa, YP, a[1] + n[1] * sa)],
               [[i / k * L / 2, 0], [(i + 1) / k * L / 2, 0], [(i + 1) / k * L / 2, 1.3], [i / k * L / 2, 1.3]], dos=True)
for r in range(len(gz)):
    for sgn, line in ((1, W[r] & ~(W[r + 1] if r + 1 < len(gz) else np.zeros_like(W[r]))), (-1, W[r] & ~(W[r - 1] if r > 0 else np.zeros_like(W[r])))):
        i = 0
        while i < len(gx):
            if not line[i]: i += 1; continue
            j = i
            while j < len(gx) and line[j]: j += 1
            z = gz[r] + sgn * D / 2
            if not (z <= ZA + 0.05): lateral((gx[i] - D / 2, z), (gx[j - 1] + D / 2, z), (0, sgn))
            i = j
for c in range(len(gx)):
    for sgn, line in ((1, W[:, c] & ~(W[:, c + 1] if c + 1 < len(gx) else np.zeros_like(W[:, c]))), (-1, W[:, c] & ~(W[:, c - 1] if c > 0 else np.zeros_like(W[:, c])))):
        i = 0
        while i < len(gz):
            if not line[i]: i += 1; continue
            j = i
            while j < len(gz) and line[j]: j += 1
            x = gx[c] + sgn * D / 2
            lateral((x, gz[i] - D / 2), (x, gz[j - 1] + D / 2), (sgn, 0))
            i = j
# ---------------- pozo: lava al fondo, en losas de 2 m (cada quad < 32 m)
for x in np.arange(XA, XB, 2.0):
    for z in np.arange(ZA, ZB, 2.0):
        u0, v0 = rng.uniform(0, 1, 2)          # desplazamiento al azar: sin repetición visible
        P.quad(lava, [(x, YP, z), (x, YP, z + 2), (x + 2, YP, z + 2), (x + 2, YP, z)], [[u0, v0], [u0, v0 + 0.6], [u0 + 0.6, v0 + 0.6], [u0 + 0.6, v0]], dos=False)
# ---------------- muros de la cueva: anillo irregular desde el pozo al techo, y bóveda con bultos
per = []          # contorno (sentido horario visto desde arriba) con desplazamientos
def lado(a, b, n):
    L = np.hypot(b[0] - a[0], b[1] - a[1]); k = int(L / 1.0)
    for i in range(k): per.append(((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k), n))
lado((XA, ZA), (XA, ZB), (1, 0)); lado((XA, ZB), (XB, ZB), (0, -1)); lado((XB, ZB), (XB, ZA), (-1, 0)); lado((XB, ZA), (XA, ZA), (0, 1))
ys = np.linspace(YP, YT, 9); ruido = rng.uniform(-0.5, 0.5, (len(per), len(ys)))
ruido = gaussian_filter(ruido, (1.0, 0.8), mode='wrap')
def pw(i, j):
    (x, z), n = per[i % len(per)]; d = ruido[i % len(per), j] * 3.0 + 0.5 * np.sin(ys[j] * 0.7 + i * 0.6)
    return (x + n[0] * d, ys[j], z + n[1] * d)
puerta_x = (-0.75, 0.75)
for i in range(len(per)):
    for j in range(len(ys) - 1):
        a, b, c, d = pw(i, j), pw(i + 1, j), pw(i + 1, j + 1), pw(i, j + 1)
        cx_ = (a[0] + b[0]) / 2; cz_ = (a[2] + b[2]) / 2
        if abs(cz_ - ZA) < 0.8 and puerta_x[0] - 0.4 < cx_ < puerta_x[1] + 0.4 and ys[j] < 2.6 and ys[j] >= -0.01: continue          # hueco de la puerta
        P.quad(roca if ys[j] >= 0 else borde, [a, b, c, d], [[i * 0.33, ys[j] / 3], [(i + 1) * 0.33, ys[j] / 3], [(i + 1) * 0.33, ys[j + 1] / 3], [i * 0.33, ys[j + 1] / 3]], dos=True)
# bóveda: rejilla de 2 m con altura irregular
tx = np.arange(XA, XB + 0.01, 2.0); tz = np.arange(ZA, ZB + 0.01, 2.0); TH = YT + rng.uniform(-1.2, 1.2, (len(tz), len(tx)))
for i in range(len(tz) - 1):
    for j in range(len(tx) - 1):
        P.quad(techo, [(tx[j], TH[i, j], tz[i]), (tx[j + 1], TH[i, j + 1], tz[i]), (tx[j + 1], TH[i + 1, j + 1], tz[i + 1]), (tx[j], TH[i + 1, j], tz[i + 1])], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
# ---------------- la puerta de entrada (sur): marco de sillares y hoja de madera cerrada
P.caja((-1.25, 0, ZA - 0.3), (-0.75, 2.7, ZA + 0.15), sillar, 0.6); P.caja((0.75, 0, ZA - 0.3), (1.25, 2.7, ZA + 0.15), sillar, 0.6)
P.caja((-1.25, 2.3, ZA - 0.3), (1.25, 2.85, ZA + 0.15), sillar, 0.6)
P.quad(puerta, [(0.75, 0, ZA - 0.1), (-0.75, 0, ZA - 0.1), (-0.75, 2.3, ZA - 0.1), (0.75, 2.3, ZA - 0.1)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
P.caja((-1.25, -0.1, ZA - 0.3), (1.25, 2.85, ZA - 0.25), roca, 0.5)          # trasdós
# ---------------- las cuatro caras (de la imagen del usuario) en estelas de roca al final de cada brazo
def cara(xc, zw, yc, falta, ancho=0.34, alto=0.5, saliente=0.09, relieve=0.055, nu=16, nv=22):
    """cara mirando al sur (-z), sobre el plano z = zw"""
    Hm = np.load(f'{M}/rostro_{falta}_h.npy'); hh, ww = Hm.shape
    rm = P.mat(f'cv_cara_{falta}', f'{M}/rostro_{falta}.png', OSC * 1.9)
    def punto(u, v):
        eu, ev = (u - 0.5) / 0.48, (v - 0.625) / 0.6; r2 = eu * eu + ev * ev
        base = saliente * np.sqrt(max(0.0, 1 - min(1.0, r2))) if r2 < 1 else 0.0
        h = Hm[int(np.clip((1 - v / 1.25) * (hh - 1), 0, hh - 1)), int(np.clip(u * (ww - 1), 0, ww - 1))]
        d = base + h * relieve * (1.0 if r2 < 1 else 0.0)
        return (xc + (u - 0.5) * ancho, yc + (v - 0.625) * alto / 1.25, zw - 0.01 - d)
    for i in range(nu):
        for j in range(nv):
            u0, u1 = i / nu, (i + 1) / nu; v0, v1 = 1.25 * j / nv, 1.25 * (j + 1) / nv
            if (((u0 + u1) / 2 - 0.5) / 0.48) ** 2 + (((v0 + v1) / 2 - 0.625) / 0.6) ** 2 > 1: continue
            P.quad(rm, [punto(u0, v0), punto(u1, v0), punto(u1, v1), punto(u0, v1)], [[u0, v0 / 1.25], [u1, v0 / 1.25], [u1, v1 / 1.25], [u0, v1 / 1.25]], dos=True)
def estela(xc, z0, ancho):
    """bloque de roca tosca al fondo de un brazo, del pozo hasta 3 m"""
    P.caja((xc - ancho / 2, YP, z0), (xc + ancho / 2, 3.0, z0 + 0.8), roca, 0.8)
    for k in range(5):
        x_ = xc + rng.uniform(-ancho / 2, ancho / 2); y_ = rng.uniform(2.6, 3.4)
        P.caja((x_ - 0.25, y_ - 0.3, z0 + 0.1), (x_ + 0.25, y_ + 0.25, z0 + 0.7), roca, 0.6)
    CAJAS.append((xc - ancho / 2, xc + ancho / 2, z0, z0 + 0.8, 0.0, 3.0))
estela(-5.5, 20.6, 2.6); cara(-5.5, 20.6, 1.5, '4'); LUZ.append([-5.5, 2.4, 19.2])
estela(5.5, 20.6, 2.6); cara(5.5, 20.6, 1.5, '3'); LUZ.append([5.5, 2.4, 19.2])
estela(0.0, 19.8, 4.8); cara(-0.8, 19.8, 1.5, '1'); cara(0.8, 19.8, 1.5, '2'); LUZ.append([0.0, 2.4, 18.4])
# ---------------- los dos ataúdes colgados sobre el fuego, en los extremos del travesaño
AL, AW, AH = 2.1, 0.78, 0.6
def ataud(cx, cz, y0):
    perf = np.array([[-AL / 2, -AW * 0.34], [-AL / 2 + 0.6, -AW / 2], [AL / 2, -AW * 0.38], [AL / 2, AW * 0.38], [-AL / 2 + 0.6, AW / 2], [-AL / 2, AW * 0.34]])
    def anillo(esc, y): return [(cx + b * esc, y, cz + a * esc) for a, b in perf]          # largo a lo largo de z
    def banda(r0, r1, m, uvh=0.3):
        for i in range(6):
            a, b, c, d = r0[i], r0[(i + 1) % 6], r1[(i + 1) % 6], r1[i]; L = np.hypot(b[0] - a[0], b[2] - a[2])
            P.quad(m, [a, b, c, d], [[0, 0], [L / 0.6, 0], [L / 0.6, uvh], [0, uvh]], dos=True)
    z0 = anillo(1.04, y0); z1 = anillo(1.04, y0 + 0.08); c0 = anillo(1.0, y0 + 0.08); c1 = anillo(1.0, y0 + AH - 0.08)
    k0 = anillo(1.05, y0 + AH - 0.08); k1 = anillo(1.05, y0 + AH)
    banda(z0, z1, bron, 0.1); banda(z1, c0, bron, 0.05); banda(c0, c1, ataud_m, 1.0); banda(c1, k0, bron, 0.05); banda(k0, k1, bron, 0.1)
    for i in range(1, 5): P.tri(ataud_m, [z0[0], z0[i], z0[i + 1]], [[0, 0], [1, 0], [1, 1]], dos=True)
    t0 = anillo(1.0, y0 + AH); t1 = anillo(0.82, y0 + AH + 0.1); cum = [(cx, y0 + AH + 0.2, cz + a * 0.25) for a, b in perf]
    banda(t0, t1, ataud_m, 0.3)
    for i in range(6):
        a, b = t1[i], t1[(i + 1) % 6]; ca, cb = cum[i], cum[(i + 1) % 6]; L = np.hypot(b[0] - a[0], b[2] - a[2])
        P.quad(ataud_m, [a, b, cb, ca], [[0, 0], [L / 0.6, 0], [L / 0.6, 0.6], [0, 0.6]], dos=True)
    yc = y0 + AH + 0.2
    P.caja((cx - 0.035, yc - 0.01, cz - 0.62), (cx + 0.035, yc + 0.05, cz + 0.72), bron, 0.2)          # cruz
    P.caja((cx - 0.24, yc - 0.01, cz - 0.38), (cx + 0.24, yc + 0.05, cz - 0.28), bron, 0.2)
    for p in (c0[0], c0[2], c0[3], c0[5]): P.caja((p[0] - 0.05, y0 + 0.06, p[2] - 0.05), (p[0] + 0.05, y0 + AH, p[2] + 0.05), bron, 0.2)
def cadena(a, b, esl=0.09):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L
    v1 = np.cross(u, [0, 0, 1.0]); v1 = v1 / (np.linalg.norm(v1) + 1e-9) if np.linalg.norm(v1) > 1e-3 else np.array([1.0, 0, 0]); v2 = np.cross(u, v1)
    n_ = int(L / (esl * 0.78))
    for k in range(n_):
        c = a + u * (k + 0.5) * L / n_; w = v1 if k % 2 == 0 else v2
        ring = [c + u * esl / 2 * np.cos(t) + w * esl * 0.32 * np.sin(t) for t in np.linspace(0, 2 * np.pi, 7)]
        for i in range(6):
            p0, p1 = ring[i], ring[i + 1]; o0 = p0 + np.cross(w, u) * 0.014; o1 = p1 + np.cross(w, u) * 0.014
            P.quad(hierro, [tuple(p0), tuple(p1), tuple(o1), tuple(o0)], [[0, 0], [1, 0], [1, 0.1], [0, 0.1]], dos=True)
for sx in (-1, 1):
    ax, az, ay = sx * 9.0, 14.1, 1.4
    ataud(ax, az, ay)
    for dx, dz in ((-AW * 0.34, -AL / 2 + 0.25), (-AW * 0.36, AL / 2 - 0.2), (AW * 0.36, AL / 2 - 0.2), (AW * 0.34, -AL / 2 + 0.25)):
        a = (ax + dx, ay + AH - 0.02, az + dz); b = (ax + dx * 1.6, YT - 0.6, az + dz * 1.25)
        cadena(a, b)
    LUZ.append([ax, 2.6, az])
# ---------------- fuego del pozo (efecto del motor), repartido y sin agobiar, y luz roja baja
for (x, z) in ((-3.5, 3.0), (3.5, 6.0), (-3.0, 10.0), (3.2, 11.0), (-9.0, 11.5), (9.0, 16.5), (-9.0, 18.0), (0.0, 22.0), (-3.0, 18.0), (3.0, 18.0)):
    LLAMAS.append([x, YP + 0.35, z]); LUZ.append([x, -0.5, z])
LUZ.append([0.0, 2.6, 1.0]); LUZ.append([0.0, 2.6, 8.0])
P.escribir('sala')
json.dump({'fuentes': LUZ, 'llamas': LLAMAS, 'intensidad': 0.45}, open(f'{R1}/salas4/r1f0/luces.json', 'w') if os.makedirs(f'{R1}/salas4/r1f0', exist_ok=True) is None else None)
json.dump(CAJAS, open(f'{OUT}/cajas_colision.json', 'w'))
print('r1f0: colisión', len(CF), 'tri; luces', len(LUZ), 'llamas', len(LLAMAS))
