"""piezas_r117.py: pasillo de los cuadros (galería en U de la planta baja) con el ambiente del REmake: boiserie de
nogal oscuro, suelo de mármol a cuadros, tuberías por el techo, apliques y luces bajas. Ocho cuadros de diseño propio
(tex/cuadros_galeria.py) con la lógica del puzle: las edades de la vida en orden a lo largo del recorrido, cada uno
con su placa de latón y su interruptor debajo, y el cuadro del final, más grande, en el fondo de la sala del oeste.
Cuervos posados en las tuberías (modelo propio). El jardín de las máscaras es del patio (r10b): aquí solo el pasillo."""
import sys, os, json, subprocess
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas, aplique_re4
from PIL import Image, ImageDraw, ImageFont
U = '/home/claude/uc/m'; W117 = '/home/claude/uc/m/m117'
P = Piezas(sys.argv[1]); OUT = sys.argv[1]
LUZ = []; CAJAS = []
subprocess.run(['python3', '/home/claude/re1gc/work/tex/cuadros_galeria.py', OUT], check=True)
laton = P.mat('g_laton', f'{U}/r101/cas_laton.png', 0.9)
madera = P.mat('g_madera', f'{U}/re5/madera_castillo_osc.png', 0.55)
hierro = P.mat('g_hierro', f'{U}/r103/cas_hierro.png', 0.5)
oro = P.mat('g_oro', f'{U}/re5/marco_cuadro_tira.png', 0.8)
# plumaje del cuervo: negro azulado con brillo
_r = np.random.default_rng(2); _p = 18 + 14 * _r.random((64, 64)); _p = np.stack([_p, _p * 1.05, _p * 1.3], -1)
Image.fromarray(np.clip(_p, 0, 255).astype(np.uint8)).save(f'{OUT}/_pluma.png'); pluma = P.mat('g_pluma', f'{OUT}/_pluma.png', 1.0)
Image.fromarray(np.full((8, 8, 3), (255, 236, 190), np.uint8)).save(f'{OUT}/_luzbaja.png'); luzb = P.mat('g_luz_baja', f'{OUT}/_luzbaja.png', 1.0)
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 30)
def placa(k, texto):
    im = Image.open(f'{U}/r101/cas_laton.png').convert('RGB').resize((256, 64)); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 252, 60], outline=(60, 40, 15), width=3)
    w = d.textlength(texto, font=fnt); d.text(((256 - w) / 2 + 1, 15), texto, font=fnt, fill=(240, 215, 150)); d.text(((256 - w) / 2, 14), texto, font=fnt, fill=(45, 30, 10))
    im.save(f'{OUT}/_placa_{k}.png'); return P.mat(f'g_placa_{k}', f'{OUT}/_placa_{k}.png', 0.9)
TIT = {1: 'LA CUNA', 2: 'EL BEBÉ', 3: 'EL NIÑO', 4: 'EL JOVEN', 5: 'EL HOMBRE', 6: 'LA MADUREZ', 7: 'EL ANCIANO', 8: 'EL FINAL'}
def en_pared(c, nrm, u, y, d=0.0):
    nrm = np.array([nrm[0], 0, nrm[1]], float); t = np.array([-nrm[2], 0, nrm[0]])
    return tuple(np.array([c[0], y, c[1]]) + t * u + nrm * d)
def rect(m, c, nrm, u0, u1, y0, y1, d, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    P.quad(m, [en_pared(c, nrm, u1, y0, d), en_pared(c, nrm, u0, y0, d), en_pared(c, nrm, u0, y1, d), en_pared(c, nrm, u1, y1, d)], [list(uv[0]), list(uv[1]), list(uv[2]), list(uv[3])], dos=False)
def cuadro(k, c, nrm, ancho=0.88, alto=1.10, yc=1.85):
    # P.cuadro pone u de derecha a izquierda vista de frente: se le da la pintura en espejo para que se vea derecha
    Image.open(f'{OUT}/galeria_cuadro_{k}.png').transpose(Image.FLIP_LEFT_RIGHT).save(f'{OUT}/_lienzo_{k}.png')
    lz = P.mat(f'g_cuadro_{k}', f'{OUT}/_lienzo_{k}.png', 1.0)
    P.cuadro((c[0] + nrm[0] * 0.01, yc, c[1] + nrm[1] * 0.01), ancho, alto, nrm, lz, oro, marco=0.08, hondo=0.04)
    pl = placa(k, TIT[k])          # placa de latón bajo el cuadro
    rect(pl, c, nrm, -0.24, 0.24, yc - alto / 2 - 0.22, yc - alto / 2 - 0.10, 0.025)
    # interruptor: platina de latón con botón, bajo la placa
    yb = yc - alto / 2 - 0.42
    rect(laton, c, nrm, -0.07, 0.07, yb - 0.07, yb + 0.07, 0.015)
    q = en_pared(c, nrm, 0, yb, 0.015)
    P.caja((q[0] - 0.03 + nrm[0] * 0.01, yb - 0.03, q[2] - 0.03 + nrm[1] * 0.01), (q[0] + 0.03 + nrm[0] * 0.03, yb + 0.03, q[2] + 0.03 + nrm[1] * 0.03), laton, 0.1)
    # luz de cuadro: barra de latón encima
    yl = yc + alto / 2 + 0.16
    a, b = en_pared(c, nrm, -0.3, yl, 0.16), en_pared(c, nrm, 0.3, yl, 0.16)
    P.caja((min(a[0], b[0]) - 0.03, yl - 0.03, min(a[2], b[2]) - 0.03), (max(a[0], b[0]) + 0.03, yl + 0.03, max(a[2], b[2]) + 0.03), laton, 0.1)
    for s in (-0.2, 0.2):
        p0 = en_pared(c, nrm, s, yl + 0.06, 0.0); p1 = en_pared(c, nrm, s, yl, 0.16)
        P.caja((min(p0[0], p1[0]) - 0.01, yl - 0.01, min(p0[2], p1[2]) - 0.01), (max(p0[0], p1[0]) + 0.01, yl + 0.07, max(p0[2], p1[2]) + 0.01), laton, 0.1)
    LUZ.append(list(en_pared(c, nrm, 0, yc + 0.3, 0.6)))
# ---- recorrido: entrada desde el comedor (r10a) por el oeste del pasillo norte, hacia el este; vuelta por el sur
# hacia el oeste; el final en la sala alta del oeste. Pasillo norte: z -2.27..-0.44; sur: 0.35..2.21; sala oeste x<-6.67
for k, x in zip((1, 2, 3, 4), (-3.4, -0.9, 1.6, 4.0)):
    cuadro(k, (x, -0.44), (0, -1))          # muro del centro, a la derecha según se avanza
for k, x in zip((5, 6, 7), (3.4, 0.6, -2.2)):
    cuadro(k, (x, 0.35), (0, 1))            # muro del centro, a la derecha según se vuelve
cuadro(8, (-9.89, -0.3), (1, 0), ancho=1.36, alto=1.70, yc=2.45)          # el final, al fondo de la sala oeste
# ---- apliques en los muros de enfrente, entre cuadro y cuadro, y luces bajas en el zócalo
for x in (-4.6, -2.1, 0.4, 2.8):
    LUZ.append(aplique_re4(P, x, 2.55, -2.27, 0, 1, 1.6))
for x in (2.0, -0.8, -3.6, -5.8):
    LUZ.append(aplique_re4(P, x, 2.55, 2.21, 0, -1, 1.6))
LUZ.append(aplique_re4(P, -7.4, 3.0, -2.42, 0, 1, 1.8)); LUZ.append(aplique_re4(P, -7.6, 3.0, 1.85, 0, -1, 1.8))
for (x, z, nz) in [(x, -2.27, 1) for x in (-3.4, -0.9, 1.6, 4.0)] + [(x, 2.21, -1) for x in (3.4, 0.6, -2.2)] + [(5.5, 2.21, -1), (5.5, -1.3, 1)]:
    P.caja((x - 0.06, 0.22, z if nz > 0 else z - 0.02), (x + 0.06, 0.3, z + 0.02 if nz > 0 else z), luzb, 0.1)
# ---- tuberías por el techo (a lo largo de los dos pasillos y la vuelta), con abrazaderas
def tubo(a, b, r=0.045, y=3.72):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L
    if abs(d[0]) > 0.5: P.caja((min(a[0], b[0]), y - r, a[1] - r), (max(a[0], b[0]), y + r, a[1] + r), hierro, 0.6)
    else: P.caja((a[0] - r, y - r, min(a[1], b[1])), (a[0] + r, y + r, max(a[1], b[1])), hierro, 0.6)
    for k in range(int(L / 1.5) + 1):
        p = a + d * min(L, k * 1.5)
        P.caja((p[0] - 0.02 - (0.04 if abs(d[1]) > 0.5 else 0), y - r - 0.02, p[1] - 0.02 - (0.04 if abs(d[0]) > 0.5 else 0)), (p[0] + 0.02 + (0.04 if abs(d[1]) > 0.5 else 0), 3.99, p[1] + 0.02 + (0.04 if abs(d[0]) > 0.5 else 0)), hierro, 0.2)
tubo((-6.0, -1.95), (6.1, -1.95)); tubo((-6.0, -1.8), (6.1, -1.8), r=0.03, y=3.62)
tubo((6.1, -1.95), (6.1, 1.9)); tubo((6.1, 1.9), (-6.6, 1.9)); tubo((5.95, 1.75), (-6.6, 1.75), r=0.03, y=3.62)
# ---- cuervos posados en las tuberías (modelo propio de baja poligonización)
def elipsoide(c, r, m, n=8, f=6):
    c = np.array(c, float)
    for i in range(n):
        for j in range(f):
            def pt(i_, j_):
                a = 2 * np.pi * i_ / n; b = np.pi * (j_ / f - 0.5)
                return tuple(c + np.array([r[0] * np.cos(b) * np.cos(a), r[1] * np.sin(b), r[2] * np.cos(b) * np.sin(a)]))
            P.quad(m, [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)], [[0, 0], [0, 1], [1, 1], [1, 0]], dos=False)
def cuervo(x, y, z, giro):
    g = np.radians(giro); R = np.array([[np.cos(g), -np.sin(g)], [np.sin(g), np.cos(g)]])
    def w(dx, dy, dz): q = R @ np.array([dx, dz]); return (x + q[0], y + dy, z + q[1])
    def eli(dx, dy, dz, r):          # el elipsoide se gira con el pájaro (largo en x local)
        c = np.array(w(dx, dy, dz)); n, f = 8, 6
        for i in range(n):
            for j in range(f):
                def pt(i_, j_):
                    a = 2 * np.pi * i_ / n; b = np.pi * (j_ / f - 0.5)
                    l = np.array([r[0] * np.cos(b) * np.cos(a), r[2] * np.cos(b) * np.sin(a)]); q = R @ l
                    return (c[0] + q[0], c[1] + r[1] * np.sin(b), c[2] + q[1])
                P.quad(pluma, [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)], [[0, 0], [0, 1], [1, 1], [1, 0]], dos=False)
    eli(0, 0.13, 0, (0.15, 0.09, 0.08))          # cuerpo
    eli(0.15, 0.23, 0, (0.06, 0.055, 0.05))     # cabeza
    P.tri(pluma, [w(0.19, 0.25, 0.022), w(0.30, 0.215, 0), w(0.19, 0.20, -0.022)], [[0, 0], [1, 0.5], [0, 1]], dos=True)          # pico
    P.tri(pluma, [w(0.19, 0.25, -0.022), w(0.30, 0.215, 0), w(0.19, 0.20, 0.022)], [[0, 0], [1, 0.5], [0, 1]], dos=True)
    P.quad(pluma, [w(-0.12, 0.15, 0.05), w(-0.34, 0.06, 0.07), w(-0.34, 0.04, -0.07), w(-0.12, 0.11, -0.05)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)          # cola
    for s in (1, -1):          # alas plegadas
        P.quad(pluma, [w(0.08, 0.2, s * 0.08), w(-0.2, 0.17, s * 0.09), w(-0.26, 0.09, s * 0.085), w(0.02, 0.07, s * 0.082)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
        P.caja(tuple(np.array(w(0.0, 0.0, s * 0.03)) - 0.008), tuple(np.array(w(0.0, 0.0, s * 0.03)) + np.array([0.008, 0.05, 0.008])), hierro, 0.1)          # patas
for (x, z, g) in ((-2.2, -1.95, 200), (2.9, -1.95, 340), (6.1, 0.2, 100), (1.2, 1.9, 160), (-4.4, 1.9, 20)):
    cuervo(x, 3.72 + 0.045, z, g)
P.escribir('piezas')
json.dump({'intensidad': 0.5, 'apliques': LUZ, 'lamparas': [], 'llamas': []}, open(f'{OUT}/luces_piezas.json', 'w'))
json.dump(CAJAS, open(f'{OUT}/cajas_colision.json', 'w'))
