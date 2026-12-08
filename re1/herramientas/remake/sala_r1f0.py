"""sala_r1f0.py: el santuario bajo la cripta (r1f0): cueva con un pozo de fuego y, por encima, pasarelas de piedra
de castillo con balaustrada. Se entra por una puerta en lo alto y se baja una escalera hasta la pasarela central;
arriba se abre en T: a cada lado un brazo que acaba en una escalerilla que baja a un altar con su cara (izquierda la 4,
derecha la 3) y en el centro una plataforma con otra escalerilla al altar de las caras 1 y 2. En los extremos del
travesaño, colgados sobre el fuego, dos ataúdes. Fuego del motor en el pozo. Diseño propio con texturas del castillo.
Escribe: salas_man/r1f0 (modelo), salas/r1f0 y re4/re_r1f0/col (colisión), salas4/r1f0/luces.json."""
import sys, os, json
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter
R1 = '/home/claude/re1gc'; M = '/home/claude/uc/m/m10b'; C = f'{R1}/castillo'; RP = f'{R1}/modelos/re4p'
OUT = f'{R1}/salas_man/r1f0'; os.makedirs(OUT, exist_ok=True)
P = Piezas(OUT); OSC = 0.6
LUZ = []; LLAMAS = []; CAJAS = []
rng = np.random.default_rng(11)
def tex_c(nombre, src, osc, f=(1, 1, 1)):
    im = Image.open(f'{C}/{src}.png').convert('RGB'); im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))          # sin ruido: el motor ya filtra
    a = np.asarray(im, np.float32) * np.array(f); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{OUT}/_{nombre}.png')
    return P.mat(nombre, f'{OUT}/_{nombre}.png', osc)
# ---------------- materiales
roca = P.mat('cv_roca', f'{M}/cas_roca_pared.png', OSC * 0.7)
techo = P.mat('cv_techo', f'{M}/cas_roca_techo.png', OSC * 0.5)
losa = tex_c('cv_losa', 'r20c_01_054', OSC * 1.0, (0.95, 0.9, 0.85))          # suelo de las pasarelas
sillar = tex_c('cv_sillar', 'r200_01_021', OSC * 0.95, (0.95, 0.88, 0.8))     # costados, estelas y aras
balu = tex_c('cv_balaustre', 'r228_01_047', OSC * 1.05, (0.92, 0.88, 0.8))      # balaustrada: piedra lisa del castillo
puerta = tex_c('cv_puerta', 'r20c_01_060', OSC * 0.9)
hierro = P.mat('cv_hierro', f'{M}/hierro_remachado.png', OSC * 0.95)
bron = P.mat('cv_bronce', f'{RP}/r210_41/r210_t20.png', OSC * 1.0)
ataud_m = P.mat('cv_ataud_hierro', f'{M}/ataud_hierro_re4.png', OSC * 1.15)
borde = P.mat('cv_borde_rojo', f'{M}/cas_roca_pared.png', 1.0)
_a = np.asarray(Image.open(f'{M}/cas_roca_pared.png').convert('RGB'), np.float32)
_g = np.linspace(1.0, 0.0, _a.shape[0])[:, None, None]
Image.fromarray(np.clip(_a * OSC * 0.7 * (1 + np.array([0.9, 0.3, 0.0]) * _g ** 2), 0, 255).astype(np.uint8)).save(f'{OUT}/{borde}.png')          # rojo del fuego abajo
N = 256; _n = np.zeros((N, N))
for o in range(5):
    f = 4 * 2 ** o; _n += np.kron(rng.standard_normal((f, f)), np.ones((N // f, N // f))) / 2 ** o
_n = gaussian_filter(_n, 3); _n = (_n - _n.min()) / (_n.max() - _n.min()); gr = np.exp(-((_n - 0.5) / 0.04) ** 2)
lava = P.mat('cv_lava', f'{M}/cas_roca_suelo.png', 1.0)
Image.fromarray(np.clip(np.stack([16 + 190 * gr + 25 * _n, 6 + 80 * gr ** 1.5, 3 + 15 * gr ** 3], -1) * 0.8, 0, 255).astype(np.uint8)).save(f'{OUT}/{lava}.png')
# ---------------- planta: zonas llanas (x0, x1, z0, z1, y) y escaleras (x0, x1, z0, z1, y_ini, y_fin), bajando hacia +z
Y0 = 0.0; YA = -0.8; YE = 1.4          # pasarela, altares y rellano de la entrada
LLANO = [(-1.6, 1.6, -1.0, 0.8, YE),                                  # rellano de la puerta
         (-1.1, 1.1, 3.0, 13.0, Y0), (-7.6, 7.6, 13.0, 15.2, Y0),      # pasarela central y travesaño
         (-6.6, -4.4, 15.2, 19.0, Y0), (4.4, 6.6, 15.2, 19.0, Y0), (-2.3, 2.3, 15.2, 19.0, Y0),
         (-6.8, -4.2, 21.0, 22.6, YA), (4.2, 6.8, 21.0, 22.6, YA), (-2.5, 2.5, 21.0, 22.6, YA)]          # altares
ESC = [(-1.1, 1.1, 0.8, 3.0, YE, Y0), (-6.6, -4.4, 19.0, 21.0, Y0, YA), (4.4, 6.6, 19.0, 21.0, Y0, YA), (-2.3, 2.3, 19.0, 21.0, Y0, YA)]
XA, XB, ZA, ZB = -11.5, 11.5, -1.0, 24.0; YP, YT = -2.8, 8.5
D = 0.1; gx = np.arange(XA, XB, D) + D / 2; gz = np.arange(ZA, ZB, D) + D / 2
H = np.full((len(gz), len(gx)), np.nan)
for x0, x1, z0, z1, y in LLANO: H[np.ix_((gz > z0) & (gz < z1), (gx > x0) & (gx < x1))] = y
for x0, x1, z0, z1, ya, yb in ESC:
    zi = (gz > z0) & (gz < z1); H[np.ix_(zi, (gx > x0) & (gx < x1))] = (ya + (yb - ya) * (gz[zi] - z0) / (z1 - z0))[:, None]
W = ~np.isnan(H)
# ---------------- colisión
CV, CF = [], []
def cq(a, b, c, d):
    k = len(CV); CV.extend([a, b, c, d]); CF.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
for x0, x1, z0, z1, y in LLANO: cq((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0))
for x0, x1, z0, z1, ya, yb in ESC: cq((x0, ya, z0), (x0, yb, z1), (x1, yb, z1), (x1, ya, z0))
def bordes():
    """tramos de borde de lo pisable junto al pozo: (p0, p1, normal hacia fuera, altura en p0, altura en p1);
    un tramo se corta donde cambia la pendiente (de llano a escalera)"""
    out = []
    for r in range(len(gz)):          # bordes norte/sur: a altura constante en la fila
        for sgn in (1, -1):
            vec = W[r] & ~(W[r + sgn] if 0 <= r + sgn < len(gz) else np.zeros_like(W[r]))
            i = 0
            while i < len(gx):
                if not vec[i]: i += 1; continue
                j = i
                while j < len(gx) and vec[j]: j += 1
                z = gz[r] + sgn * D / 2; out.append(((gx[i] - D / 2, z), (gx[j - 1] + D / 2, z), (0, sgn), H[r, i], H[r, j - 1])); i = j
    for c in range(len(gx)):          # bordes este/oeste: siguen la pendiente de las escaleras
        for sgn in (1, -1):
            vec = W[:, c] & ~(W[:, c + sgn] if 0 <= c + sgn < len(gx) else np.zeros_like(W[:, c]))
            i = 0
            while i < len(gz):
                if not vec[i]: i += 1; continue
                j = i + 1
                while j < len(gz) and vec[j] and (j - i < 2 or abs((H[j, c] - H[j - 1, c]) - (H[j - 1, c] - H[j - 2, c])) < 0.01): j += 1
                x = gx[c] + sgn * D / 2; out.append(((x, gz[i] - D / 2), (x, gz[j - 1] + D / 2), (sgn, 0), H[i, c], H[j - 1, c])); i = j
    return out
BOR = bordes()
for p0, p1, n, h0, h1 in BOR:
    if abs(p0[1] - ZA) < 0.06 and abs(p1[1] - ZA) < 0.06: continue          # muro de la puerta: lo pone la cueva
    a, b, ha, hb = p0, p1, h0, h1
    if (n[0] * (p1[1] - p0[1]) - n[1] * (p1[0] - p0[0])) < 0: a, b, ha, hb = p1, p0, h1, h0
    cq((a[0], ha - 0.5, a[1]), (b[0], hb - 0.5, b[1]), (b[0], hb + 1.6, b[1]), (a[0], ha + 1.6, a[1]))
for d in (f'{R1}/salas/r1f0', f'{R1}/re4/re_r1f0/col', f'{R1}/re4/re_r1f0/v2', f'{R1}/salas4/r1f0'): os.makedirs(d, exist_ok=True)
with open(f'{R1}/salas/r1f0/colision.obj', 'w') as f:
    for v in CV: f.write('v %.3f %.3f %.3f\n' % v)
    for a, b, c in CF: f.write(f'f {a+1} {b+1} {c+1}\n')
# ---------------- suelos de losa, escalones y costados de sillar hasta el pozo
for x0, x1, z0, z1, y in LLANO:
    P.quad(losa, [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], [[0, 0], [0, (z1 - z0) / 1.2], [(x1 - x0) / 1.2, (z1 - z0) / 1.2], [(x1 - x0) / 1.2, 0]], dos=False)
for x0, x1, z0, z1, ya, yb in ESC:
    n_ = max(3, int(round(abs(ya - yb) / 0.18))); dz = (z1 - z0) / n_; dy = (yb - ya) / n_
    for k in range(n_):
        yk = ya + dy * (k + 1); za, zb = z0 + dz * k, z0 + dz * (k + 1); yp = ya + dy * k
        P.quad(losa, [(x0, yk, za), (x0, yk, zb), (x1, yk, zb), (x1, yk, za)], [[0, 0], [0, dz], [(x1 - x0) / 1.2, dz], [(x1 - x0) / 1.2, 0]], dos=False)          # huella
        P.quad(sillar, [(x1, min(yp, yk), za), (x0, min(yp, yk), za), (x0, max(yp, yk), za), (x1, max(yp, yk), za)], [[0, 0], [x1 - x0, 0], [x1 - x0, 0.18], [0, 0.18]], dos=True)          # tabica
for p0, p1, n, h0, h1 in BOR:
    L = np.hypot(p1[0] - p0[0], p1[1] - p0[1])
    P.quad(sillar, [(p0[0], h0, p0[1]), (p1[0], h1, p1[1]), (p1[0], YP, p1[1]), (p0[0], YP, p0[1])], [[0, h0], [L, h1], [L, YP], [0, YP]], dos=True)
# ---------------- balaustrada de piedra en todos los bordes: pretil, balaustres torneados, albardilla y machones
def balaustrada(p0, p1, n, h0, h1):
    p0 = np.array(p0); p1 = np.array(p1); n = np.array(n, float); L = np.linalg.norm(p1 - p0)
    if L < 0.25: return
    q0, q1 = p0 - n * 0.13, p1 - n * 0.13          # hacia dentro de la pasarela
    def prisma(ya0, ya1, yb0, yb1, w):
        a0 = (q0 - n * w / 2, q0 + n * w / 2); a1 = (q1 - n * w / 2, q1 + n * w / 2)
        P.quad(balu, [(a0[0][0], ya1, a0[0][1]), (a1[0][0], yb1, a1[0][1]), (a1[1][0], yb1, a1[1][1]), (a0[1][0], ya1, a0[1][1])], [[0, 0], [L, 0], [L, w], [0, w]], dos=True)
        for s_ in (0, 1):
            P.quad(balu, [(a0[s_][0], ya0, a0[s_][1]), (a1[s_][0], yb0, a1[s_][1]), (a1[s_][0], yb1, a1[s_][1]), (a0[s_][0], ya1, a0[s_][1])], [[0, 0], [L, 0], [L, ya1 - ya0], [0, ya1 - ya0]], dos=True)
    prisma(h0, h0 + 0.18, h1, h1 + 0.18, 0.26)                     # pretil
    prisma(h0 + 0.84, h0 + 0.96, h1 + 0.84, h1 + 0.96, 0.28)       # albardilla
    k = max(1, int(L / 0.3))
    for i in range(k):
        f = (i + 0.5) / k; c = q0 + (q1 - q0) * f; hy = h0 + (h1 - h0) * f
        P.torneado((c[0], hy + 0.18, c[1]), 0.66, [(0, 0.07), (0.12, 0.05), (0.35, 0.085), (0.6, 0.06), (0.82, 0.045), (0.92, 0.06), (1, 0.07)], balu, lados=6)
    for c, hy in ((q0, h0), (q1, h1)):          # machones
        P.caja((c[0] - 0.16, hy, c[1] - 0.16), (c[0] + 0.16, hy + 1.02, c[1] + 0.16), balu, 0.4)
        P.torneado((c[0], hy + 1.02, c[1]), 0.22, [(0, 0.1), (0.4, 0.13), (1, 0.0)], balu, lados=8)
for p0, p1, n, h0, h1 in BOR:
    if abs(p0[1] - ZA) < 0.06 and abs(p1[1] - ZA) < 0.06: continue
    balaustrada(p0, p1, n, h0, h1)
# ---------------- pozo de lava (losas de 2 m)
for x in np.arange(XA, XB, 2.0):
    for z in np.arange(ZA, ZB, 2.0):
        u0, v0 = rng.uniform(0, 1, 2)
        P.quad(lava, [(x, YP, z), (x, YP, z + 2), (x + 2, YP, z + 2), (x + 2, YP, z)], [[u0, v0], [u0, v0 + 0.6], [u0 + 0.6, v0 + 0.6], [u0 + 0.6, v0]], dos=False)
# ---------------- muros y bóveda de la cueva
per = []
def lado(a, b, n):
    L = np.hypot(b[0] - a[0], b[1] - a[1]); k = int(L / 1.0)
    for i in range(k): per.append(((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k), n))
lado((XA, ZA), (XA, ZB), (1, 0)); lado((XA, ZB), (XB, ZB), (0, -1)); lado((XB, ZB), (XB, ZA), (-1, 0)); lado((XB, ZA), (XA, ZA), (0, 1))
ys = np.linspace(YP, YT, 10); ruido = gaussian_filter(rng.uniform(-0.5, 0.5, (len(per), len(ys))), (1.0, 0.8), mode='wrap')
def pw(i, j):
    (x, z), n = per[i % len(per)]; d = ruido[i % len(per), j] * 3.0 + 0.5 * np.sin(ys[j] * 0.7 + i * 0.6)
    if abs(z - ZA) < 0.01 and abs(x) < 3.0: d = 0.0          # el muro de la puerta, recto
    return (x + n[0] * d, ys[j], z + n[1] * d)
for i in range(len(per)):
    for j in range(len(ys) - 1):
        a, b, c, d = pw(i, j), pw(i + 1, j), pw(i + 1, j + 1), pw(i, j + 1)
        if abs((a[2] + b[2]) / 2 - ZA) < 0.3 and abs((a[0] + b[0]) / 2) < 1.7 and YE - 0.6 < (ys[j] + ys[j + 1]) / 2 < YE + 3.4: continue          # hueco de la portada
        P.quad(roca if ys[j] >= -0.5 else borde, [a, b, c, d], [[i * 0.33, ys[j] / 3], [(i + 1) * 0.33, ys[j] / 3], [(i + 1) * 0.33, ys[j + 1] / 3], [i * 0.33, ys[j + 1] / 3]], dos=True)
tx = np.arange(XA, XB + 0.01, 2.0); tz = np.arange(ZA, ZB + 0.01, 2.0); TH = YT + rng.uniform(-1.2, 1.2, (len(tz), len(tx)))
for i in range(len(tz) - 1):
    for j in range(len(tx) - 1):
        P.quad(techo, [(tx[j], TH[i, j], tz[i]), (tx[j + 1], TH[i, j + 1], tz[i]), (tx[j + 1], TH[i + 1, j + 1], tz[i + 1]), (tx[j], TH[i + 1, j], tz[i + 1])], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
# ---------------- portada de la entrada en lo alto: sillares con dintel y la puerta de doble hoja del castillo
P.caja((-1.7, YE - 0.6, ZA - 0.4), (-0.75, YE + 3.4, ZA + 0.25), sillar, 0.6); P.caja((0.75, YE - 0.6, ZA - 0.4), (1.7, YE + 3.4, ZA + 0.25), sillar, 0.6)
P.caja((-1.7, YE + 2.45, ZA - 0.4), (1.7, YE + 3.4, ZA + 0.3), sillar, 0.6)
P.quad(puerta, [(0.75, YE, ZA + 0.05), (-0.75, YE, ZA + 0.05), (-0.75, YE + 2.45, ZA + 0.05), (0.75, YE + 2.45, ZA + 0.05)], [[1, 0], [0, 0], [0, 1], [1, 1]], dos=False)
P.quad(puerta, [(-0.75, YE, ZA + 0.05), (0.75, YE, ZA + 0.05), (0.75, YE + 2.45, ZA + 0.05), (-0.75, YE + 2.45, ZA + 0.05)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
P.caja((-0.75, YE - 0.6, ZA - 0.4), (0.75, YE, ZA + 0.05), sillar, 0.6)          # bajo el umbral
LUZ.append([0.0, YE + 2.4, 0.6])
# ---------------- altares: estela de sillar con cornisa, la cara (de la imagen del usuario) y un ara para la máscara
def cara(xc, zw, yc, falta, ancho=0.34, alto=0.5, saliente=0.09, relieve=0.055, nu=16, nv=22):
    Hm = np.load(f'{M}/rostro_{falta}_h.npy'); hh, ww = Hm.shape
    rm = P.mat(f'cv_cara_{falta}', f'{M}/rostro_{falta}.png', OSC * 1.9)
    def punto(u, v):
        eu, ev = (u - 0.5) / 0.48, (v - 0.625) / 0.6; r2 = eu * eu + ev * ev
        base = saliente * np.sqrt(max(0.0, 1 - min(1.0, r2))) if r2 < 1 else 0.0
        h = Hm[int(np.clip((1 - v / 1.25) * (hh - 1), 0, hh - 1)), int(np.clip(u * (ww - 1), 0, ww - 1))]
        return (xc + (u - 0.5) * ancho, yc + (v - 0.625) * alto / 1.25, zw - 0.01 - (base + h * relieve * (1.0 if r2 < 1 else 0.0)))
    for i in range(nu):
        for j in range(nv):
            u0, u1 = i / nu, (i + 1) / nu; v0, v1 = 1.25 * j / nv, 1.25 * (j + 1) / nv
            if (((u0 + u1) / 2 - 0.5) / 0.48) ** 2 + (((v0 + v1) / 2 - 0.625) / 0.6) ** 2 > 1: continue
            P.quad(rm, [punto(u0, v0), punto(u1, v0), punto(u1, v1), punto(u0, v1)], [[u0, v0 / 1.25], [u1, v0 / 1.25], [u1, v1 / 1.25], [u0, v1 / 1.25]], dos=True)
def altar(xc, ancho, caras):
    z0 = 22.6
    P.caja((xc - ancho / 2, YP, z0), (xc + ancho / 2, YA + 3.0, z0 + 0.7), sillar, 0.7)          # estela
    P.caja((xc - ancho / 2 - 0.1, YA + 2.95, z0 - 0.1), (xc + ancho / 2 + 0.1, YA + 3.2, z0 + 0.8), sillar, 0.5)          # cornisa
    for (dx, f) in caras:
        cara(xc + dx, z0, YA + 1.55, f)
        P.caja((xc + dx - 0.3, YA, z0 - 0.55), (xc + dx + 0.3, YA + 0.85, z0 - 0.05), sillar, 0.5)          # ara: aquí va la máscara
        P.caja((xc + dx - 0.34, YA + 0.85, z0 - 0.59), (xc + dx + 0.34, YA + 0.93, z0 - 0.01), balu, 0.3)
        LUZ.append([xc + dx, YA + 2.2, z0 - 1.2])
    CAJAS.append((xc - ancho / 2, xc + ancho / 2, z0 - 0.6, z0 + 0.7, YA, YA + 3.2))
altar(-5.5, 2.6, [(0.0, '4')]); altar(5.5, 2.6, [(0.0, '3')]); altar(0.0, 4.8, [(-0.8, '1'), (0.8, '2')])
# ---------------- ataúdes colgados en los extremos del travesaño
AL, AW, AH = 2.1, 0.78, 0.6
def ataud(cx, cz, y0):
    perf = np.array([[-AL / 2, -AW * 0.34], [-AL / 2 + 0.6, -AW / 2], [AL / 2, -AW * 0.38], [AL / 2, AW * 0.38], [-AL / 2 + 0.6, AW / 2], [-AL / 2, AW * 0.34]])
    def anillo(esc, y): return [(cx + b * esc, y, cz + a * esc) for a, b in perf]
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
    P.caja((cx - 0.035, yc - 0.01, cz - 0.62), (cx + 0.035, yc + 0.05, cz + 0.72), bron, 0.2); P.caja((cx - 0.24, yc - 0.01, cz - 0.38), (cx + 0.24, yc + 0.05, cz - 0.28), bron, 0.2)
def cadena(a, b, esl=0.09):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L
    v1 = np.cross(u, [0, 0, 1.0]); v1 = v1 / np.linalg.norm(v1) if np.linalg.norm(v1) > 1e-3 else np.array([1.0, 0, 0]); v2 = np.cross(u, v1)
    n_ = int(L / (esl * 0.78))
    for k in range(n_):
        c = a + u * (k + 0.5) * L / n_; w = v1 if k % 2 == 0 else v2
        ring = [c + u * esl / 2 * np.cos(t) + w * esl * 0.32 * np.sin(t) for t in np.linspace(0, 2 * np.pi, 7)]
        for i in range(6):
            p0, p1 = ring[i], ring[i + 1]; o0 = p0 + np.cross(w, u) * 0.014; o1 = p1 + np.cross(w, u) * 0.014
            P.quad(hierro, [tuple(p0), tuple(p1), tuple(o1), tuple(o0)], [[0, 0], [1, 0], [1, 0.1], [0, 0.1]], dos=True)
for sx in (-1, 1):
    ax, az, ay = sx * 9.2, 14.1, 1.6
    ataud(ax, az, ay)
    for dx, dz in ((-AW * 0.34, -AL / 2 + 0.25), (-AW * 0.36, AL / 2 - 0.2), (AW * 0.36, AL / 2 - 0.2), (AW * 0.34, -AL / 2 + 0.25)):
        cadena((ax + dx, ay + AH - 0.02, az + dz), (ax + dx * 1.6, YT - 0.8, az + dz * 1.25))
    LUZ.append([ax, 2.8, az])
# ---------------- fuego del pozo: grupos de llamas del motor sobre la lava, a la vista desde las pasarelas
for (x, z) in ((-3.2, 2.5), (-2.6, 6.0), (2.8, 4.5), (3.4, 9.0), (-3.0, 10.8), (2.5, 11.8), (-9.0, 11.0), (9.0, 17.0),
               (-9.0, 18.5), (8.8, 11.2), (-3.4, 17.5), (3.4, 17.5), (0.0, 23.3), (-8.5, 22.0), (8.5, 22.0), (-0.5, 6.5)):
    LLAMAS.append([x, YP + 0.3, z])          # el motor admite 16 llamas por sala
    LUZ.append([x, -1.2, z])
P.escribir('sala')
json.dump({'fuentes': LUZ, 'llamas': LLAMAS, 'intensidad': 0.5}, open(f'{R1}/salas4/r1f0/luces.json', 'w'))
json.dump(CAJAS, open(f'{OUT}/cajas_colision.json', 'w'))
print('r1f0: colisión', len(CF), 'tri; luces', len(LUZ), 'llamas', len(LLAMAS))
