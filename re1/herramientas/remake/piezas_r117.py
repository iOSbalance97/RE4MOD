"""piezas_r117.py: pasillo de los cuadros (galería en U de la planta baja): galería antigua y tétrica, todo en
madera oscura (boiserie con pilastras, cornisa, vigas en el techo), suelo de mármol a cuadros envejecido, tuberías
y la barandilla alta de hierro donde se posan los cuervos. Las cuatro vidrieras del puzle son de diseño propio
(tex/vidrieras_galeria.py), cada una con su lámpara encima (la luz del puzle), su placa y su interruptor; los demás
cuadros son de relleno, del castillo de RE4. El jardín de las máscaras es del patio (r10b): aquí solo el pasillo."""
import sys, os, json, subprocess
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
from PIL import Image, ImageDraw, ImageFont
U = '/home/claude/uc/m'; C = '/home/claude/re1gc/castillo'
P = Piezas(sys.argv[1]); OUT = sys.argv[1]
LUZ = []; CAJAS = []
subprocess.run(['python3', '/home/claude/re1gc/work/tex/vidrieras_galeria.py', OUT], check=True)
laton = P.mat('g_laton', f'{U}/r101/cas_laton.png', 0.7)
madera = P.mat('g_madera', f'{U}/re5/madera_castillo_osc.png', 0.45)
moldura = P.mat('g_moldura', f'{U}/re5/moldura_castillo.png', 0.4)
hierro = P.mat('g_hierro', f'{U}/r103/cas_hierro.png', 0.45)
marco_osc = P.mat('g_marco_osc_tira', f'{U}/re5/marco_cuadro_tira.png', 0.32)          # marco tallado oscuro
marco_oro = P.mat('g_marco_oro_tira', f'{U}/re5/marco_cuadro_tira.png', 0.6)
_r = np.random.default_rng(2); _p = 18 + 14 * _r.random((64, 64)); _p = np.stack([_p, _p * 1.05, _p * 1.3], -1)
Image.fromarray(np.clip(_p, 0, 255).astype(np.uint8)).save(f'{OUT}/_pluma.png'); pluma = P.mat('g_pluma', f'{OUT}/_pluma.png', 1.0)
Image.fromarray(np.full((8, 8, 3), (255, 236, 190), np.uint8)).save(f'{OUT}/_luzbaja.png'); luzb = P.mat('g_luz_baja', f'{OUT}/_luzbaja.png', 1.0)
Image.fromarray(np.full((8, 8, 3), (255, 248, 225), np.uint8)).save(f'{OUT}/_tubo.png'); tubo_luz = P.mat('g_lampara_techo', f'{OUT}/_tubo.png', 1.0)
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 26)
def placa(k, texto):
    im = Image.open(f'{U}/r101/cas_laton.png').convert('RGB').resize((256, 64)); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 252, 60], outline=(60, 40, 15), width=3)
    w = d.textlength(texto, font=fnt); d.text(((256 - w) / 2 + 1, 17), texto, font=fnt, fill=(240, 215, 150)); d.text(((256 - w) / 2, 16), texto, font=fnt, fill=(45, 30, 10))
    im.save(f'{OUT}/_placa_{k}.png'); return P.mat(f'g_placa_{k}', f'{OUT}/_placa_{k}.png', 0.6)
def en_pared(c, nrm, u, y, d=0.0):
    nrm = np.array([nrm[0], 0, nrm[1]], float); t = np.array([-nrm[2], 0, nrm[0]])
    return tuple(np.array([c[0], y, c[1]]) + t * u + nrm * d)
def rect(m, c, nrm, u0, u1, y0, y1, d):
    P.quad(m, [en_pared(c, nrm, u1, y0, d), en_pared(c, nrm, u0, y0, d), en_pared(c, nrm, u0, y1, d), en_pared(c, nrm, u1, y1, d)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
def caja_pared(m, c, nrm, u0, u1, y0, y1, d0, d1, esc=0.4):
    a = np.array(en_pared(c, nrm, u0, y0, d0)); b = np.array(en_pared(c, nrm, u1, y1, d1))
    P.caja(tuple(np.minimum(a, b)), tuple(np.maximum(a, b)), m, esc)
def lienzo_png(k, png, recorte=None, giro=0):
    im = Image.open(png).convert('RGB')
    if giro: im = im.rotate(giro)
    if recorte: im = im.crop(recorte)
    im.transpose(Image.FLIP_LEFT_RIGHT).save(f'{OUT}/_lienzo_{k}.png')          # P.cuadro pone u en espejo
    return P.mat(f'g_lienzo_{k}', f'{OUT}/_lienzo_{k}.png', 0.75)
def cuadro(k, c, nrm, lz, ancho, alto, yc, marco, clave=False, titulo=None):
    P.cuadro((c[0] + nrm[0] * 0.01, yc, c[1] + nrm[1] * 0.01), ancho, alto, nrm, lz, marco, marco=0.10 if clave else 0.07, hondo=0.05)
    if not clave: return
    pl = placa(k, titulo)
    rect(pl, c, nrm, -0.22, 0.22, yc - alto / 2 - 0.26, yc - alto / 2 - 0.14, 0.025)
    yb = yc - alto / 2 - 0.46          # interruptor
    rect(laton, c, nrm, -0.07, 0.07, yb - 0.07, yb + 0.07, 0.015)
    caja_pared(laton, c, nrm, -0.03, 0.03, yb - 0.03, yb + 0.03, 0.015, 0.04, 0.1)
    # la lámpara del puzle: pantalla de latón colgada del techo delante del cuadro, con su tubo de luz
    yl = 3.30
    caja_pared(laton, c, nrm, -0.42, 0.42, yl, yl + 0.08, 0.35, 0.6, 0.2)
    caja_pared(tubo_luz, c, nrm, -0.38, 0.38, yl - 0.02, yl, 0.4, 0.55, 0.2)
    for s in (-0.3, 0.3): caja_pared(hierro, c, nrm, s - 0.01, s + 0.01, yl + 0.08, 3.98, 0.47, 0.49, 0.1)
    LUZ.append(list(en_pared(c, nrm, 0, yc + 0.4, 0.7)))
    caja_pared(luzb, c, nrm, -0.06, 0.06, 0.24, 0.32, 0.0, 0.03, 0.1)          # luz baja en el zócalo
# ---- recorrido: entrada desde el comedor (r10a) por el oeste del pasillo norte, hacia el este; vuelta por el sur
# hacia el oeste; al fondo, la sala alta del oeste. Pasillo norte: z -2.27..-0.44; sur: 0.35..2.21; sala oeste x<-6.67
for k in (1, 2, 3, 4):          # en espejo (P.cuadro)
    Image.open(f'{OUT}/vidriera_{k}.png').transpose(Image.FLIP_LEFT_RIGHT).save(f'{OUT}/_vidriera_{k}.png')
V = {k: P.mat(f'g_vidriera_{k}', f'{OUT}/_vidriera_{k}.png', 1.0) for k in (1, 2, 3, 4)}
cuadro(1, (-2.6, -0.44), (0, -1), V[1], 0.80, 1.00, 1.85, marco_osc, True, 'I')
cuadro(2, (1.0, -0.44), (0, -1), V[2], 0.80, 1.00, 1.85, marco_osc, True, 'II')
cuadro(3, (3.4, 0.35), (0, 1), V[3], 0.80, 1.00, 1.85, marco_osc, True, 'III')
cuadro(4, (-9.89, -0.3), (1, 0), V[4], 1.10, 1.40, 2.25, marco_osc, True, 'IV')
# relleno: cuadros del castillo de RE4
F = [('a', 'r211_02_056', (91, 0, 256, 256), 0.62, 0.96), ('b', 'r209_01_099', (6, 8, 248, 188), 1.30, 0.97),
     ('c', 'r209_01_082', (172, 166, 256, 256), 0.55, 0.62), ('d', 'r209_01_082', (172, 0, 256, 128), 0.55, 0.84),
     ('e', 'r211_02_057', (77, 362, 256, 512), 1.10, 0.92)]
LZ = {k: (lienzo_png(k, f'{C}/{f}.png', rc, 180), w, h) for k, f, rc, w, h in F}
for (k, c, n, yc) in (('c', (-4.6, -0.44), (0, -1), 1.75), ('b', (-0.8, -2.27), (0, 1), 1.85), ('a', (3.2, -2.27), (0, 1), 1.9),
                      ('d', (5.5, 2.21), (0, -1), 1.8), ('e', (1.0, 2.21), (0, -1), 1.85), ('c', (-2.8, 2.21), (0, -1), 1.75),
                      ('a', (-1.2, 0.35), (0, 1), 1.9), ('d', (-8.3, 1.85), (0, -1), 1.9), ('b', (-8.3, -2.42), (0, 1), 1.95)):
    lz, w, h = LZ[k]; cuadro('f' + k, c, n, lz, w, h, yc, marco_oro)
# ---- boiserie: pilastras cada ~1.25 m, moldura de cuadros (2.75 m), chambrana y cornisa, en todos los muros
MUROS = [((-6.0, -2.27), (5.51, -2.27), (0, 1)), ((-6.0, -0.44), (4.57, -0.44), (0, -1)), ((-6.67, 0.35), (4.57, 0.35), (0, 1)),
         ((-6.67, 2.21), (6.47, 2.21), (0, -1)), ((6.47, -1.3), (6.47, 2.2), (-1, 0)), ((4.57, -0.44), (4.57, 0.35), (1, 0)),
         ((-9.89, -2.42), (-9.89, 1.75), (1, 0)), ((-9.89, -2.42), (-7.27, -2.42), (0, 1)), ((-9.89, 1.75), (-7.4, 1.85), (0, -1))]
for a, b, n in MUROS:
    a = np.array(a); b = np.array(b); L = np.linalg.norm(b - a); t = (b - a) / L; ytop = 3.95 if a[0] > -6.7 else 5.35
    for k in range(int(L / 1.25) + 1):          # pilastras
        p = a + t * min(L - 0.12, max(0.12, k * 1.25)); c = (p[0], p[1])
        caja_pared(madera, c, n, -0.08, 0.08, 0.0, ytop - 0.25, 0.0, 0.05, 0.5)
        caja_pared(moldura, c, n, -0.11, 0.11, 0.0, 0.22, 0.0, 0.07, 0.3)          # basa
        caja_pared(moldura, c, n, -0.1, 0.1, ytop - 0.35, ytop - 0.25, 0.0, 0.07, 0.3)          # capitel
    m = (a + b) / 2; c = (m[0], m[1])
    for (y0, y1, d) in ((ytop - 0.25, ytop, 0.12), (2.72, 2.78, 0.04), (0.92, 0.98, 0.05)):
        caja_pared(moldura, c, n, -L / 2, L / 2, y0, y1, 0.0, d, 0.4)
# ---- techo: vigas de madera cruzadas cada 1.4 m
for x in np.arange(-5.8, 4.5, 1.4):
    P.caja((x - 0.09, 3.78, -2.27), (x + 0.09, 4.0, -0.44), madera, 0.5); P.caja((x - 0.09, 3.78, 0.35), (x + 0.09, 4.0, 2.21), madera, 0.5)
for z in np.arange(-1.2, 2.2, 1.4): P.caja((4.57, 3.78, z - 0.09), (6.47, 4.0, z + 0.09), madera, 0.5)
# ---- barandilla alta de hierro donde se posan los cuervos, sobre palomillas, a lo largo de los pasillos
def barandilla(a, b, n, y=3.15):
    a = np.array(a, float); b = np.array(b, float); n = np.array(n, float); off = n * 0.32
    pa, pb = a + off, b + off
    P.caja((min(pa[0], pb[0]) - 0.022, y - 0.022, min(pa[1], pb[1]) - 0.022), (max(pa[0], pb[0]) + 0.022, y + 0.022, max(pa[1], pb[1]) + 0.022), hierro, 0.5)
    L = np.linalg.norm(b - a)
    for k in range(int(L / 1.5) + 1):
        p = a + (b - a) / L * min(L, k * 1.5); q = p + off
        P.caja((min(p[0], q[0]) - 0.015, y - 0.015, min(p[1], q[1]) - 0.015), (max(p[0], q[0]) + 0.015, y + 0.015, max(p[1], q[1]) + 0.015), hierro, 0.2)
        r_ = p + n * 0.02          # tornapunta inclinada (en dos tramos)
        P.caja((min(r_[0], q[0]) - 0.012, y - 0.32, min(r_[1], q[1]) - 0.012), (max(r_[0], q[0] - n[0] * 0.2) + 0.012, y - 0.29, max(r_[1], q[1] - n[1] * 0.2) + 0.012), hierro, 0.2)
barandilla((-5.9, -2.27), (5.4, -2.27), (0, 1)); barandilla((-6.6, 2.21), (6.4, 2.21), (0, -1)); barandilla((6.47, -1.2), (6.47, 2.1), (-1, 0))
# ---- tuberías por el techo
def tubo(a, b, r=0.045, y=3.70):
    a = np.array(a, float); b = np.array(b, float)
    P.caja((min(a[0], b[0]) - r, y - r, min(a[1], b[1]) - r), (max(a[0], b[0]) + r, y + r, max(a[1], b[1]) + r), hierro, 0.6)
tubo((-6.0, -1.3), (6.1, -1.3)); tubo((6.1, -1.3), (6.1, 1.3)); tubo((6.1, 1.3), (-6.6, 1.3)); tubo((-6.0, -1.15), (6.0, -1.15), r=0.03, y=3.62)
# ---- cuervos posados en la barandilla (modelo propio de baja poligonización)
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
for (x, z, g) in ((-3.8, -1.95, 200), (-0.2, -1.95, 340), (2.3, -1.95, 160), (6.15, 0.4, 100), (2.0, 1.89, 20), (-1.9, 1.89, 200), (-5.2, 1.89, 340)):
    cuervo(x, 3.15 + 0.02, z, g)
P.escribir('piezas')
json.dump({'intensidad': 0.32, 'apliques': LUZ, 'lamparas': [], 'llamas': []}, open(f'{OUT}/luces_piezas.json', 'w'))
json.dump(CAJAS, open(f'{OUT}/cajas_colision.json', 'w'))
