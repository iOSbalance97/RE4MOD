"""piezas_r117.py: pasillo de los cuadros, rehecho como galería lujosa del castillo: pared blanca con dibujos y
cenefas doradas, techo de casetones (sala de los pinchos), alfombra roja, pilastras talladas y telas rojas. Las
vidrieras son las del usuario (refs/vidrieras_usuario.jpg), a tamaño de cuadro: el Niño, el Anciano y el Caballero
sobre pedestales delante de las telas, cada uno con su lámpara del puzle encima, y la Dama en el arco del fondo de
la sala oeste (la pared que se abrirá al patio). Barandilla alta con cuervos. El jardín de las máscaras es de r10b."""
import sys, os, json
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
from PIL import Image, ImageFilter
U = '/home/claude/uc/m'; C = '/home/claude/re1gc/castillo'; REF = '/home/claude/re1gc/refs/vidrieras_usuario.jpg'
P = Piezas(sys.argv[1]); OUT = sys.argv[1]
LUZ = []; CAJAS = []
def tex_c(nombre, src, osc, giro=0, recorte=None, espejo_v=False):
    im = Image.open(f'{C}/{src}.png').convert('RGB')
    if giro: im = im.rotate(giro)
    if recorte: im = im.crop(recorte)
    im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 120, 2))          # nitidez
    if espejo_v:          # repetir en vertical sin cortes: la talla y su reflejo seguidos
        im2 = Image.new('RGB', (im.size[0], im.size[1] * 2)); im2.paste(im, (0, 0)); im2.paste(im.transpose(Image.FLIP_TOP_BOTTOM), (0, im.size[1])); im = im2
    im.save(f'{OUT}/_{nombre}.png'); return P.mat(nombre, f'{OUT}/_{nombre}.png', osc)
_al = Image.open(f'{C}/r20c_01_002.png').convert('RGB')          # cuarto de alfombra: cenefa arriba e izquierda
_t = _al.crop((0, 100, 128, 256)); _tira = Image.new('RGB', (256, 156)); _tira.paste(_t, (0, 0)); _tira.paste(_t.transpose(Image.FLIP_LEFT_RIGHT), (128, 0))
_tira.save(f'{OUT}/_g_alfombra.png'); alfombra = P.mat('g_alfombra', f'{OUT}/_g_alfombra.png', 0.8)          # ancho = alfombra; 0.67 m por repetición
pilastra = tex_c('g_pilastra', 'r20c_01_003', 0.8, espejo_v=True)
tela = tex_c('g_tela_roja', 'r20c_01_020', 0.9)
marmol = tex_c('g_marmol_verde', 'r20c_01_047', 0.8)
dorado = tex_c('g_cenefa', 'r20c_01_053', 0.8)
laton = P.mat('g_laton', f'{U}/r101/cas_laton.png', 0.8)
hierro = P.mat('g_hierro', f'{U}/r103/cas_hierro.png', 0.45)
madera = P.mat('g_madera', f'{U}/re5/madera_castillo_osc.png', 0.4)
_r = np.random.default_rng(2); _p = 18 + 14 * _r.random((64, 64)); _p = np.stack([_p, _p * 1.05, _p * 1.3], -1)
Image.fromarray(np.clip(_p, 0, 255).astype(np.uint8)).save(f'{OUT}/_pluma.png'); pluma = P.mat('g_pluma', f'{OUT}/_pluma.png', 1.0)
Image.fromarray(np.full((8, 8, 3), (255, 248, 225), np.uint8)).save(f'{OUT}/_tubo.png'); tubo_luz = P.mat('g_lampara', f'{OUT}/_tubo.png', 1.0)
# vidrieras del usuario: cada panel con su marco de madera tal cual viene en la imagen
_ref = Image.open(REF).convert('RGB')
CAJ = {'dama': (92, 118, 346, 632), 'nino': (414, 118, 668, 632), 'anciano': (739, 118, 994, 632), 'caballero': (1062, 118, 1317, 632)}
VID = {}
for k, b in CAJ.items():
    _ref.crop(b).resize((256, 512), Image.LANCZOS).save(f'{OUT}/_vidriera_{k}.png'); VID[k] = P.mat(f'g_vidriera_{k}', f'{OUT}/_vidriera_{k}.png', 1.0)
def en(c, n, u, y, d=0.0):
    n = np.array([n[0], 0, n[1]], float); t = np.array([-n[2], 0, n[0]])
    return tuple(np.array([c[0], y, c[1]]) + t * u + n * d)
def rect(m, c, n, u0, u1, y0, y1, d, uv=(1, 1)):
    P.quad(m, [en(c, n, u1, y0, d), en(c, n, u0, y0, d), en(c, n, u0, y1, d), en(c, n, u1, y1, d)], [[0, 0], [uv[0], 0], [uv[0], uv[1]], [0, uv[1]]], dos=False)
def caja(m, c, n, u0, u1, y0, y1, d0, d1, esc=0.4):
    a = np.array(en(c, n, u0, y0, d0)); b = np.array(en(c, n, u1, y1, d1))
    P.caja(tuple(np.minimum(a, b)), tuple(np.maximum(a, b)), m, esc)
def cortina(c, n, ancho, alto, d=0.06, pliegues=7, y0=0.0):
    """tela roja colgada con pliegues (onda en profundidad) y una barra de latón arriba"""
    N = pliegues * 4
    for i in range(N):
        u0, u1 = -ancho / 2 + ancho * i / N, -ancho / 2 + ancho * (i + 1) / N
        d0 = d + 0.07 * (1 + np.sin(2 * np.pi * pliegues * i / N)); d1 = d + 0.07 * (1 + np.sin(2 * np.pi * pliegues * (i + 1) / N))
        P.quad(tela, [en(c, n, u1, y0, d1), en(c, n, u0, y0, d0), en(c, n, u0, y0 + alto, d0), en(c, n, u1, y0 + alto, d1)],
               [[(i + 1) / N * 2, 0], [i / N * 2, 0], [i / N * 2, 0.98], [(i + 1) / N * 2, 0.98]], dos=True)
    caja(laton, c, n, -ancho / 2 - 0.05, ancho / 2 + 0.05, y0 + alto - 0.02, y0 + alto + 0.03, 0.1, 0.15, 0.2)
    for s in (-1, 1): caja(laton, c, n, s * ancho / 2 - 0.03, s * ancho / 2 + 0.03, y0 + alto - 0.05, y0 + alto + 0.06, 0.0, 0.16, 0.1)
def telon(c, n, ancho, alto, d, y0=0.25):
    """telón semiabierto: dos paños recogidos a los lados (más estrechos abajo, atados) y bambalina arriba"""
    for s_ in (-1, 1):
        N_ = 24
        for i in range(N_):
            f0, f1 = i / N_, (i + 1) / N_
            def pt(f, y):
                t = (y - y0) / alto          # 0 abajo .. 1 arriba
                cin = np.exp(-((t - 0.44) / 0.09) ** 2)          # recogido en el alzapaño
                ab = (0.34 + 0.12 * t) * (1 - 0.45 * cin) + 0.06 * (1 - t) ** 2          # se abre arriba y hace vuelo abajo
                u = s_ * (ancho / 2 - ab * ancho / 2 * (1 - f))
                dd = d + (0.06 + 0.03 * (1 - t)) * np.sin(np.pi * 9 * f + 1.3 * s_) * (1 - 0.6 * cin) + 0.02 * np.sin(np.pi * 23 * f)
                return en(c, n, u, y, dd)
            ys_ = np.linspace(y0, y0 + alto, 11)
            for j in range(10):
                P.quad(tela, [pt(f0, ys_[j]), pt(f1, ys_[j]), pt(f1, ys_[j + 1]), pt(f0, ys_[j + 1])], [[f0 * 1.5, j / 10], [f1 * 1.5, j / 10], [f1 * 1.5, (j + 1) / 10], [f0 * 1.5, (j + 1) / 10]], dos=True)
        ut = s_ * ancho * 0.39          # alzapaño: cordón dorado con borla
        caja(dorado, c, n, ut - 0.08, ut + 0.08, y0 + alto * 0.43, y0 + alto * 0.46, d - 0.05, d + 0.1, 0.1)
        P.torneado(en(c, n, ut, y0 + alto * 0.43 - 0.22, d + 0.08), 0.2, [(0, 0.05), (0.5, 0.035), (0.85, 0.02), (1, 0.03)], dorado, lados=8)
    for i in range(16):          # bambalina con ondas
        u0, u1 = -ancho / 2 + ancho * i / 16, -ancho / 2 + ancho * (i + 1) / 16; yb = y0 + alto - 0.45 - 0.08 * np.sin(np.pi * i / 2) ** 2
        P.quad(tela, [en(c, n, u1, yb, d + 0.02), en(c, n, u0, yb, d + 0.02), en(c, n, u0, y0 + alto, d + 0.02), en(c, n, u1, y0 + alto, d + 0.02)], [[(i + 1) / 16, 0], [i / 16, 0], [i / 16, 0.3], [(i + 1) / 16, 0.3]], dos=True)
    for i in range(16):          # fleco dorado bajo la bambalina
        u0, u1 = -ancho / 2 + ancho * i / 16, -ancho / 2 + ancho * (i + 1) / 16; yb = y0 + alto - 0.45 - 0.08 * np.sin(np.pi * i / 2) ** 2
        P.quad(dorado, [en(c, n, u1, yb - 0.07, d + 0.025), en(c, n, u0, yb - 0.07, d + 0.025), en(c, n, u0, yb, d + 0.025), en(c, n, u1, yb, d + 0.025)], [[(i + 1) / 16, 0], [i / 16, 0], [i / 16, 0.1], [(i + 1) / 16, 0.1]], dos=True)
    caja(laton, c, n, -ancho / 2 - 0.05, ancho / 2 + 0.05, y0 + alto - 0.02, y0 + alto + 0.03, d - 0.02, d + 0.05, 0.2)
    for s_ in (-1, 1): caja(laton, c, n, s_ * ancho / 2 - 0.02, s_ * ancho / 2 + 0.02, y0 + alto - 0.02, y0 + alto + 0.03, 0.0, d, 0.1)
def lampara_puzle(c, n, d, y=3.45):
    caja(laton, c, n, -0.35, 0.35, y, y + 0.07, d - 0.12, d + 0.12, 0.2)
    caja(tubo_luz, c, n, -0.31, 0.31, y - 0.02, y, d - 0.08, d + 0.08, 0.2)
    for s in (-0.25, 0.25): caja(hierro, c, n, s - 0.01, s + 0.01, y + 0.07, 3.98, d - 0.01, d + 0.01, 0.1)
def pedestal(k, c, n):
    """telón rojo en la pared, pedestal de mármol verde con molduras doradas y la vidriera encima, iluminada"""
    cortina(c, n, 1.5, 3.5, y0=0.25)          # fondo rojo
    telon(c, n, 1.5, 3.5, 0.78)          # telón semiabierto: el pedestal queda dentro, pegado a la pared
    pc = en(c, n, 0, 0, 0.42)          # centro del pedestal
    P.caja((pc[0] - 0.27, 0.0, pc[2] - 0.27), (pc[0] + 0.27, 0.14, pc[2] + 0.27), marmol, 0.5)
    P.caja((pc[0] - 0.23, 0.14, pc[2] - 0.23), (pc[0] + 0.23, 0.2, pc[2] + 0.23), dorado, 0.3)
    P.torneado((pc[0], 0.2, pc[2]), 0.85, [(0, 0.17), (0.08, 0.13), (0.5, 0.11), (0.9, 0.13), (1, 0.19)], marmol, lados=12)
    P.caja((pc[0] - 0.26, 1.05, pc[2] - 0.26), (pc[0] + 0.26, 1.13, pc[2] + 0.26), dorado, 0.3)
    # la vidriera: tabla con su marco (cara delantera con la imagen, el resto en madera), algo inclinada hacia atrás
    W, H, y0 = 0.56, 1.12, 1.13
    rect(VID[k], (pc[0], pc[2]), n, -W / 2, W / 2, y0, y0 + H, 0.03)
    caja(madera, (pc[0], pc[2]), n, -W / 2, W / 2, y0, y0 + H, -0.03, 0.028, 0.3)
    for s in (-1, 1): caja(laton, (pc[0], pc[2]), n, s * 0.18 - 0.03, s * 0.18 + 0.03, y0 - 0.02, y0 + 0.12, 0.03, 0.08, 0.1)          # garras
    lampara_puzle((pc[0], pc[2]), n, 0.35)
    LUZ.append(list(en((pc[0], pc[2]), n, 0, 2.2, 0.8)))
    a_ = np.array(en(c, n, -0.8, 0, 0.0)); b_ = np.array(en(c, n, 0.8, 0, 0.85))          # telón + pedestal: no se atraviesan
    CAJAS.append((min(a_[0], b_[0]), max(a_[0], b_[0]), min(a_[2], b_[2]), max(a_[2], b_[2]), 0.0, 3.8))
def pilastra_f(c, n, y0, y1, w=0.14, d=0.06):
    """pilastra con la talla entera a lo ancho, repetida cada 4w de alto; costados con la cenefa"""
    rect(pilastra, c, n, -w, w, y0, y1, d, uv=(1, (y1 - y0) / (8 * w)))          # textura doble (talla + reflejo)
    for s_ in (-1, 1):
        a, b = en(c, n, s_ * w, y0, 0), en(c, n, s_ * w, y0, d); a2, b2 = en(c, n, s_ * w, y1, 0), en(c, n, s_ * w, y1, d)
        P.quad(dorado, [a, b, b2, a2], [[0, 0], [0.1, 0], [0.1, (y1 - y0) / 1.0], [0, (y1 - y0) / 1.0]], dos=True)
# ---- geometría de la sala (r117): pasillo norte z -2.27..-0.44 (x -6.0..5.51), sur z 0.35..2.21 (x -6.67..6.47),
# vuelta este x 4.57..6.47, sala oeste x -9.89..-6.67, z -2.42..1.85 y techo a 5.42
pedestal('nino', (6.47, 0.0), (-1, 0))          # al fondo de la vuelta, delante según se llega por el norte
pedestal('anciano', (-8.28, -2.42), (0, 1))     # sala oeste, a los lados del arco
pedestal('caballero', (-8.28, 1.85), (0, -1))
# ---- el arco del fondo (muro oeste): la Dama, grande, en un arco de medio punto tallado con telas a los lados
AC, AN = (-9.89, -0.3), (1, 0)
rect(VID['dama'], AC, AN, -0.6, 0.6, 1.0, 3.4, 0.03)
caja(madera, AC, AN, -0.62, 0.62, 0.98, 3.42, 0.0, 0.028, 0.3)
R_ = 0.95; YA = 3.0
for s in (-1, 1): pilastra_f(en(AC, AN, s * R_, 0, 0)[0::2], AN, 0.0, YA, d=0.14)          # jambas
for k in range(14):          # rosca del arco
    a0, a1 = np.pi * k / 14, np.pi * (k + 1) / 14
    for (r0, r1, d) in ((R_ - 0.14, R_ + 0.14, 0.14),):
        p = [en(AC, AN, r0 * np.cos(a0), YA + r0 * np.sin(a0), d), en(AC, AN, r1 * np.cos(a0), YA + r1 * np.sin(a0), d),
             en(AC, AN, r1 * np.cos(a1), YA + r1 * np.sin(a1), d), en(AC, AN, r0 * np.cos(a1), YA + r0 * np.sin(a1), d)]
        P.quad(dorado, p, [[k * 0.5, 0.05], [k * 0.5, 0.95], [(k + 1) * 0.5, 0.95], [(k + 1) * 0.5, 0.05]], dos=True)
        P.quad(dorado, [en(AC, AN, r1 * np.cos(a0), YA + r1 * np.sin(a0), 0), en(AC, AN, r1 * np.cos(a1), YA + r1 * np.sin(a1), 0),
                          en(AC, AN, r1 * np.cos(a1), YA + r1 * np.sin(a1), d), en(AC, AN, r1 * np.cos(a0), YA + r1 * np.sin(a0), d)], [[0, 0], [1, 0], [1, 0.1], [0, 0.1]], dos=True)
# tímpano del arco (dentro de la rosca, encima de la vidriera): pared clara
for k in range(14):
    a0, a1 = np.pi * k / 14, np.pi * (k + 1) / 14; r = R_ - 0.14
    P.tri(dorado, [en(AC, AN, 0, YA, 0.01), en(AC, AN, r * np.cos(a0), YA + r * np.sin(a0), 0.01), en(AC, AN, r * np.cos(a1), YA + r * np.sin(a1), 0.01)], [[0.5, 0], [0, 1], [1, 1]], dos=False)
for s in (-1, 1): cortina(en(AC, AN, s * 1.45, 0, 0)[0::2], AN, 0.8, 4.4, pliegues=4, y0=0.2)
CAJAS.append((-9.89, -9.5, -0.3 - 1.9, -0.3 + 1.9, 0.0, 4.6))          # arco, Dama y telas laterales
lampara_puzle(AC, AN, 0.7, y=4.6); LUZ.append(list(en(AC, AN, 0, 2.6, 1.0)))
# ---- alfombra roja por el centro del recorrido
def alfombra_tramo(x0, z0, x1, z1):
    L = max(abs(x1 - x0), abs(z1 - z0))
    if abs(x1 - x0) > abs(z1 - z0):
        P.quad(alfombra, [(x0, 0.06, z0 - 0.55), (x1, 0.06, z0 - 0.55), (x1, 0.06, z0 + 0.55), (x0, 0.06, z0 + 0.55)], [[0, 0], [0, L / 0.67], [1, L / 0.67], [1, 0]], dos=True)
    else:
        P.quad(alfombra, [(x0 - 0.55, 0.06, z0), (x0 + 0.55, 0.06, z0), (x0 + 0.55, 0.06, z1), (x0 - 0.55, 0.06, z1)], [[0, 0], [1, 0], [1, L / 0.67], [0, L / 0.67]], dos=True)
alfombra_tramo(-5.9, -1.355, 5.0, -1.355); alfombra_tramo(-9.4, 1.28, 6.0, 1.28); alfombra_tramo(5.52, -1.9, 5.52, 1.9); alfombra_tramo(-8.28, -1.9, -8.28, 1.3)
# ---- pilastras talladas cada ~1.6 m en los muros largos
MUROS = [((-6.0, -2.27), (5.51, -2.27), (0, 1)), ((-6.0, -0.44), (4.57, -0.44), (0, -1)), ((-6.67, 0.35), (4.57, 0.35), (0, 1)), ((-6.67, 2.21), (6.47, 2.21), (0, -1))]
for a, b, n in MUROS:
    a = np.array(a); b = np.array(b); L = np.linalg.norm(b - a); t = (b - a) / L
    for k in range(int(L / 1.6) + 1):
        p = a + t * min(L - 0.2, max(0.2, k * 1.6)); c = (p[0], p[1])
        pilastra_f(c, n, 0.0, 3.9)
# ---- barandilla alta de hierro donde se posan los cuervos
def barandilla(a, b, n, y=3.15):
    a = np.array(a, float); b = np.array(b, float); n = np.array(n, float); off = n * 0.32; pa, pb = a + off, b + off
    P.caja((min(pa[0], pb[0]) - 0.022, y - 0.022, min(pa[1], pb[1]) - 0.022), (max(pa[0], pb[0]) + 0.022, y + 0.022, max(pa[1], pb[1]) + 0.022), hierro, 0.5)
    L = np.linalg.norm(b - a)
    for k in range(int(L / 1.6) + 1):
        p = a + (b - a) / L * min(L, k * 1.6); q = p + off
        P.caja((min(p[0], q[0]) - 0.015, y - 0.015, min(p[1], q[1]) - 0.015), (max(p[0], q[0]) + 0.015, y + 0.015, max(p[1], q[1]) + 0.015), hierro, 0.2)
barandilla((-5.9, -2.27), (5.4, -2.27), (0, 1)); barandilla((-6.6, 2.21), (6.4, 2.21), (0, -1))
def cuervo(x, y, z, giro):
    g = np.radians(giro); R = np.array([[np.cos(g), -np.sin(g)], [np.sin(g), np.cos(g)]])
    def w(dx, dy, dz): q = R @ np.array([dx, dz]); return (x + q[0], y + dy, z + q[1])
    def eli(dx, dy, dz, r):
        c = np.array(w(dx, dy, dz)); n, f = 8, 6
        for i in range(n):
            for j in range(f):
                def pt(i_, j_):
                    a = 2 * np.pi * i_ / n; b = np.pi * (j_ / f - 0.5)
                    l = np.array([r[0] * np.cos(b) * np.cos(a), r[2] * np.cos(b) * np.sin(a)]); q = R @ l
                    return (c[0] + q[0], c[1] + r[1] * np.sin(b), c[2] + q[1])
                P.quad(pluma, [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)], [[0, 0], [0, 1], [1, 1], [1, 0]], dos=False)
    eli(0, 0.13, 0, (0.15, 0.09, 0.08)); eli(0.15, 0.23, 0, (0.06, 0.055, 0.05))
    P.tri(pluma, [w(0.19, 0.25, 0.022), w(0.30, 0.215, 0), w(0.19, 0.20, -0.022)], [[0, 0], [1, 0.5], [0, 1]], dos=True)
    P.tri(pluma, [w(0.19, 0.25, -0.022), w(0.30, 0.215, 0), w(0.19, 0.20, 0.022)], [[0, 0], [1, 0.5], [0, 1]], dos=True)
    P.quad(pluma, [w(-0.12, 0.15, 0.05), w(-0.34, 0.06, 0.07), w(-0.34, 0.04, -0.07), w(-0.12, 0.11, -0.05)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
    for s in (1, -1):
        P.quad(pluma, [w(0.08, 0.2, s * 0.08), w(-0.2, 0.17, s * 0.09), w(-0.26, 0.09, s * 0.085), w(0.02, 0.07, s * 0.082)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
for (x, z, g) in ((-3.8, -1.95, 200), (-0.2, -1.95, 340), (2.3, -1.95, 160), (2.0, 1.89, 20), (-1.9, 1.89, 200), (-5.2, 1.89, 340)):
    cuervo(x, 3.17, z, g)
# luces de ambiente a lo largo de los pasillos (pocas: galería en penumbra, los cuadros iluminados)
for x in (-4.0, 0.0, 4.0): LUZ.append([x, 3.2, -1.35]); LUZ.append([x, 3.2, 1.28])
P.escribir('piezas')
json.dump({'intensidad': 0.36, 'apliques': LUZ, 'lamparas': [], 'llamas': []}, open(f'{OUT}/luces_piezas.json', 'w'))
json.dump(CAJAS, open(f'{OUT}/cajas_colision.json', 'w'))
