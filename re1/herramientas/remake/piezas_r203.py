"""piezas_r203.py: terraza exterior del piso de arriba (r203), entre el vestíbulo y r101, siguiendo los fondos del REmake:
pasarela a +4 m pegada a la fachada, mirador semicircular a +3 m con escaleras a los lados y jardinera en medio,
barandillas de hierro forjado sobre pretil de piedra, columnas con farol, ventanas en la fachada, macetas y plantas,
y el bosque de noche alrededor."""
import sys, json
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
U = '/home/claude/uc/m'
P = Piezas(sys.argv[1])
reja = P.mat('ex_reja', f'{U}/r111/r111_a_01_saku_b.png'); piedra = P.mat('ex_piedra', f'{U}/r111/r111_ue_ishi.png')
pret = P.mat('ex_pretil', f'{U}/r111/r111_stone06.png'); hierro = P.mat('ex_hierro', f'{U}/r111/r111_rust_c.png', 0.7)
ventana = P.mat('ex_ventana', f'{U}/r111/r111_wakuwindow.png', 0.55); bosque = P.mat('ex_bosque', f'{U}/r111/r111_alfa_forest_m.png', 0.6)
rama = P.mat('ex_planta', f'{U}/r111/r111_eda_01.png'); maceta = P.mat('ex_maceta', f'{U}/r111/r111_pot_ue_new.png')
tierra = P.mat('ex_tierra', f'{U}/r111/r111_ground_tuchi.png', 0.6); faro = P.mat('ex_farol', f'{U}/r111/r111_glass_01_light.png')
LAMP = []
muro = P.mat('ex_muro', f'{U}/r111/r111_wall_b.png', 0.6)

def barandilla(a, b, y, alto=1.0, yb=None):
    """pretil de piedra (0.35) + reja de forja + pasamanos; yb: altura en b (tramo inclinado junto a la escalera)"""
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L; nn = np.array([-t[1], t[0]]) * 0.09
    ya = y; yb = y if yb is None else yb
    def Q(m, o, h0, h1, uv, oo=None):
        pa = a + nn * o; pb = b + nn * o
        P.quad(m, [(pa[0], ya + h0, pa[1]), (pb[0], yb + h0, pb[1]), (pb[0], yb + h1, pb[1]), (pa[0], ya + h1, pa[1])], uv, dos=True)
    pa_, pb_ = a + nn, b + nn          # faldón de muro hasta el jardín (la terraza no flota)
    P.quad(muro, [(pa_[0], 0.0, pa_[1]), (pb_[0], 0.0, pb_[1]), (pb_[0], yb, pb_[1]), (pa_[0], ya, pa_[1])], [[0, 0], [L / 2.5, 0], [L / 2.5, yb / 2.5], [0, ya / 2.5]], dos=True)
    for s_ in (1, -1): Q(pret, s_, 0, 0.35, [[0, 0], [L / 0.8, 0], [L / 0.8, 0.35 / 0.8], [0, 0.35 / 0.8]])
    pa, pb, pc, pd = a + nn, b + nn, b - nn, a - nn
    P.quad(piedra, [(pa[0], ya + 0.35, pa[1]), (pb[0], yb + 0.35, pb[1]), (pc[0], yb + 0.35, pc[1]), (pd[0], ya + 0.35, pd[1])], [[0, 0], [L, 0], [L, 0.2], [0, 0.2]], dos=True)
    Q(reja, 0, 0.35, alto, [[0, 0], [L / 0.7, 0], [L / 0.7, 1], [0, 1]])
    e = nn * 0.5
    for dy in (alto - 0.02, alto + 0.03):
        pa, pb, pc, pd = a + e, b + e, b - e, a - e
        P.quad(hierro, [(pa[0], ya + dy, pa[1]), (pb[0], yb + dy, pb[1]), (pc[0], yb + dy, pc[1]), (pd[0], ya + dy, pd[1])], [[0, 0], [1, 0], [1, L], [0, L]], dos=True)
    n = int(L / 2.2) + 1
    for k in range(n + 1):          # pilares de piedra cada ~2 m
        f = k / n; c = a + (b - a) * f; yy = ya + (yb - ya) * f
        P.caja((c[0] - 0.13, min(ya, yb) if 0 < f < 1 else yy, c[1] - 0.13), (c[0] + 0.13, yy + alto + 0.08, c[1] + 0.13), piedra, 0.5)

# ---- barandillas (los muros de colisión que no son fachada)
B4 = [((-21.34, 1.86), (-15.48, 1.86)), ((-5.45, 1.86), (-1.29, 1.86)), ((-1.29, 1.86), (-1.29, 3.26)), ((-1.29, 3.26), (-0.25, 3.26)),
      ((-21.34, -7.44), (-21.34, 1.86)), ((-26.12, -7.44), (-21.34, -7.44)), ((-26.12, -10.02), (-26.12, -7.44)), ((-26.12, -10.02), (-20.02, -10.02))]
for a, b in B4: barandilla(a, b, 4.0)
ARCO = [(-15.48, 1.86), (-15.48, 5.23), (-14.45, 5.66), (-13.41, 5.93), (-12.33, 6.12), (-11.31, 6.21), (-10.31, 6.24), (-9.31, 6.18), (-8.32, 6.08), (-7.33, 5.95), (-6.35, 5.7), (-5.45, 5.24), (-5.45, 1.86)]
for a, b in zip(ARCO[1:-2], ARCO[2:-1]): barandilla(a, b, 3.0)
for x in (-15.48, -5.45):          # lados de las escaleras: tramo inclinado (4 -> 3) y tramo llano
    barandilla((x, 1.86), (x, 3.51), 4.0, yb=3.0); barandilla((x, 3.51), (x, 5.24), 3.0)
# jardinera central (x -13.43..-7.37, z 1.86..3.51): murete de piedra y plantas
for a, b in (((-13.43, 1.86), (-13.43, 3.51)), ((-7.37, 1.86), (-7.37, 3.51)), ((-13.43, 3.51), (-7.37, 3.51)), ((-13.43, 1.86), (-7.37, 1.86))):
    a = np.array(a); b = np.array(b); L = np.linalg.norm(b - a)
    y0 = 3.0 if a[1] > 3 and b[1] > 3 else 3.0
    P.quad(piedra, [(a[0], 3.0, a[1]), (b[0], 3.0, b[1]), (b[0], 4.35, b[1]), (a[0], 4.35, a[1])], [[0, 0], [L / 0.8, 0], [L / 0.8, 1.35 / 0.8], [0, 1.35 / 0.8]], dos=True)
P.quad(tierra, [(-13.4, 4.25, 1.9), (-7.4, 4.25, 1.9), (-7.4, 4.25, 3.48), (-13.4, 4.25, 3.48)], [[0, 0], [3, 0], [3, 1], [0, 1]], dos=True)
P.quad(piedra, [(-13.5, 4.35, 1.8), (-7.3, 4.35, 1.8), (-7.3, 4.35, 1.92), (-13.5, 4.35, 1.92)], [[0, 0], [6, 0], [6, 0.2], [0, 0.2]], dos=True)
P.quad(piedra, [(-13.5, 4.35, 3.45), (-7.3, 4.35, 3.45), (-7.3, 4.35, 3.57), (-13.5, 4.35, 3.57)], [[0, 0], [6, 0], [6, 0.2], [0, 0.2]], dos=True)
rng = np.random.default_rng(3)

def mata(cx, y, cz, alto=1.1, ancho=0.9, n=3):
    for k in range(n):
        g = np.pi * k / n + rng.uniform(0, 0.4); dx, dz = np.cos(g) * ancho / 2, np.sin(g) * ancho / 2
        P.quad(rama, [(cx - dx, y, cz - dz), (cx + dx, y, cz + dz), (cx + dx, y + alto, cz + dz), (cx - dx, y + alto, cz - dz)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)

for x in np.arange(-12.8, -7.6, 1.1): mata(x + rng.uniform(-0.2, 0.2), 4.25, 2.7 + rng.uniform(-0.3, 0.3), 1.2, 1.0)
# ---- columnas con farol en las esquinas del mirador (colisión octogonal en (-15.69, 1.72) y (-5.0, 1.72))
for cx in (-15.69, -5.0):
    P.torneado((cx, 4.0, 1.72), 2.2, [(0, 0.22), (0.06, 0.22), (0.08, 0.17), (0.9, 0.15), (0.93, 0.2), (1, 0.2)], piedra, lados=8, uv=(2, 3))
    P.torneado((cx, 6.2, 1.72), 0.12, [(0, 0.05), (1, 0.03)], hierro, lados=6)
    P.torneado((cx, 6.32, 1.72), 0.42, [(0, 0.08), (0.2, 0.15), (0.85, 0.13), (1, 0.03)], faro, lados=6)
    LAMP.append([cx, 6.5, 1.72])
# ---- macetas
for x, y, z in ((-19.5, 4.0, 1.4), (-16.6, 4.0, 1.45), (-4.3, 4.0, 1.4), (-2.0, 4.0, 1.45), (-20.7, 4.0, -3.0), (-20.7, 4.0, -6.2), (-14.8, 3.0, 4.6), (-6.1, 3.0, 4.6)):
    P.torneado((x, y, z), 0.5, [(0, 0.17), (0.15, 0.24), (0.85, 0.27), (1, 0.3)], maceta, lados=12, uv=(2, 1))
    P.cilindro((x, z), 0.27, y + 0.45, y + 0.46, tierra, lados=12, tapa=True)
    mata(x, y + 0.45, z, 0.9, 0.8)
# ---- ventanas de la fachada (z 0.47, mirando al norte) y faroles de pared
for x in (-18.0, -13.0, -8.0, -3.0):
    P.quad(ventana, [(x + 0.75, 4.35, 0.49), (x - 0.75, 4.35, 0.49), (x - 0.75, 7.3, 0.49), (x + 0.75, 7.3, 0.49)], [[1, 0], [0, 0], [0, 1], [1, 1]])
for x in (-15.5, -10.5, -5.5):
    P.caja((x - 0.06, 6.0, 0.47), (x + 0.06, 6.25, 0.55), hierro, 0.2); P.caja((x - 0.02, 6.1, 0.55), (x + 0.02, 6.14, 0.75), hierro, 0.2)
    P.torneado((x, 5.85, 0.75), 0.3, [(0, 0.05), (0.2, 0.11), (0.85, 0.1), (1, 0.03)], faro, lados=6); LAMP.append([x, 6.0, 0.75])
for z in (-2.5, -6.0):
    P.caja((-20.02, 6.0, z - 0.06), (-19.94, 6.25, z + 0.06), hierro, 0.2); P.caja((-19.94, 6.1, z - 0.02), (-19.74, 6.14, z + 0.02), hierro, 0.2)
    P.torneado((-19.74, 5.85, z), 0.3, [(0, 0.05), (0.2, 0.11), (0.85, 0.1), (1, 0.03)], faro, lados=6); LAMP.append([-19.74, 6.0, z])
# ---- bosque de noche alrededor (siluetas) y suelo del jardín
for a, b in (((-32.5, 15.0), (7.5, 15.0)), ((-32.5, -15.0), (-32.5, 15.0)), ((7.5, -15.0), (7.5, 15.0)), ((-32.5, -15.0), (7.5, -15.0))):
    a = np.array(a); b = np.array(b); L = np.linalg.norm(b - a)
    for o in (0.0, 2.5):
        c = (a + b) / 2; d = c * (1 - o / 20.0)
        aa = a + (d - c); bb = b + (d - c)
        P.quad(bosque, [(aa[0], 0.0, aa[1]), (bb[0], 0.0, bb[1]), (bb[0], 15.0, bb[1]), (aa[0], 15.0, aa[1])], [[0, 0], [L / 12, 0], [L / 12, 1], [0, 1]], dos=True)
suelo_j = P.mat('ex_jardin', f'{U}/r111/r111_ground_tuchi.png', 0.45)
for x0 in np.arange(-32.5, 7.5, 5.0):
    for z0 in np.arange(-15.0, 15.0, 5.0):
        P.quad(suelo_j, [(x0, 0.0, z0), (x0, 0.0, z0 + 5), (x0 + 5, 0.0, z0 + 5), (x0 + 5, 0.0, z0)], [[0, 0], [0, 2], [2, 2], [2, 0]])
for x in np.arange(-30.0, 6.0, 2.3):            # setos al pie de la terraza
    for z in (9.0, 12.5):
        mata(x + rng.uniform(-0.5, 0.5), 0.0, z + rng.uniform(-0.6, 0.6), 2.2, 2.0, 4)
P.escribir('piezas')
json.dump({'apliques': LAMP, 'llamas': []}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
