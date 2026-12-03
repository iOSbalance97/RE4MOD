"""piezas_r212.py: pasillos del ala este del piso de arriba (r212), siguiendo los fondos del REmake:
pasillo oeste con ventanales góticos entre pilastras (puerta al vestíbulo), saloncito con farol colgante, columna y
mesa redonda, pasillo largo con ventanas, bajada a la galería (bancos, macetas, ventana con hiedra) y pasillo del fondo."""
import sys, json, os
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
U = '/home/claude/uc/m'
P = Piezas(sys.argv[1])
ventana = P.mat('m_ventana', f'{U}/r111/r111_wakuwindow.png', 0.5)
alf = P.mat('m_alfombra', f'{U}/re5/re5_alfombra.png'); alf2 = P.mat('m_alfombra2', f'{U}/r112/r112_jutan06.png', 0.8)
hasira = P.mat('m_columna', f'{U}/r108/r108_hasira01.png'); madera_o = P.mat('m_madera_osc', f'{U}/re5/madera_castillo_osc.png')
laton = P.mat('m_laton', f'{U}/r101/cas_laton.png'); hierro = P.mat('m_hierro', f'{U}/r103/cas_hierro.png', 0.55)
faro = P.mat('m_farol', f'{U}/r111/r111_glass_01_light.png'); pantalla = P.mat('m_pantalla', f'{U}/r101/EO_dentou1b.png')
marco = P.mat('m_marco', f'{U}/r101/EO_gakubuchi1.png'); c1 = P.mat('m_cuadro1', f'{U}/re5/re5_castillo.png'); c2 = P.mat('m_cuadro2', f'{U}/r108/r108_kaiga06.png')
c3 = P.mat('m_cuadro3', f'{U}/re5/re5_ovalo.png')
maceta = P.mat('m_maceta', f'{U}/r111/r111_pot_ue_new.png'); tierra = P.mat('m_tierra', f'{U}/r111/r111_ground_tuchi.png', 0.6)
rama = P.mat('m_planta', f'{U}/r111/r111_eda_01.png'); hiedra = P.mat('m_hiedra', f'{U}/r111/r111_eda_01.png', 0.8)
ALTO = 3.2
LAMP = []; APL = []
rng = np.random.default_rng(5)

def farol(x, y_suelo, z):
    """farol colgante del techo: cadena, tapa de hierro y cristal iluminado"""
    yt = y_suelo + ALTO
    P.cilindro((x, z), 0.012, yt - 0.7, yt, hierro, lados=6, tapa=False)
    P.torneado((x, yt - 1.15, z), 0.45, [(0, 0.05), (0.15, 0.17), (0.8, 0.2), (0.9, 0.24), (1, 0.06)], faro, lados=6, uv=(3, 1))
    P.torneado((x, yt - 0.72, z), 0.04, [(0, 0.25), (1, 0.08)], hierro, lados=6)
    P.torneado((x, yt - 1.2, z), 0.06, [(0, 0.02), (1, 0.08)], hierro, lados=6)
    LAMP.append([x, yt - 0.95, z])

def aplique(x, y, z, nx, nz):
    P.caja((x - 0.06 * abs(nz) - 0.005 * abs(nx), y - 0.12, z - 0.06 * abs(nx) - 0.005 * abs(nz)), (x + 0.06 * abs(nz) + 0.02 * abs(nx) * (nx > 0), y + 0.04, z + 0.06 * abs(nx) + 0.02 * abs(nz) * (nz > 0)), laton, 0.2)
    ax, az = x + nx * 0.16, z + nz * 0.16
    P.caja((min(x, ax) - 0.015, y - 0.05, min(z, az) - 0.015), (max(x, ax) + 0.015, y - 0.02, max(z, az) + 0.015), laton, 0.2)
    P.torneado((ax, y - 0.02, az), 0.20, [(0, 0.035), (0.3, 0.08), (0.8, 0.09), (1.0, 0.06)], pantalla, lados=12)
    APL.append([ax, y + 0.05, az])

def ventanal(c, ancho, y0, alto, normal):
    """ventana gótica de hierro pegada a la pared (normal hacia dentro)"""
    nx, nz = normal; t = np.array([-nz, nx], float); o = np.array([c[0] + nx * 0.02, c[1] + nz * 0.02])
    a = o - t * ancho / 2; b = o + t * ancho / 2
    P.quad(ventana, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + alto, b[1]), (a[0], y0 + alto, a[1])], [[0, 0], [1, 0], [1, 1], [0, 1]])
    a2 = o - t * (ancho / 2 + 0.06); b2 = o + t * (ancho / 2 + 0.06)          # alféizar
    P.caja((min(a2[0], b2[0]) - 0.0, y0 - 0.06, min(a2[1], b2[1])), (max(a2[0], b2[0]), y0, max(a2[1], b2[1])), madera_o, 0.3) if nx == 0 else \
        P.caja((o[0] - 0.12 if nx > 0 else o[0], y0 - 0.06, a2[1]), (o[0] if nx > 0 else o[0] + 0.12, y0, b2[1]), madera_o, 0.3)

def mata(cx, y, cz, alto=1.0, ancho=0.8, n=3, m=None):
    for k in range(n):
        g = np.pi * k / n + rng.uniform(0, 0.4); dx, dz = np.cos(g) * ancho / 2, np.sin(g) * ancho / 2
        P.quad(m or rama, [(cx - dx, y, cz - dz), (cx + dx, y, cz + dz), (cx + dx, y + alto, cz + dz), (cx - dx, y + alto, cz - dz)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)

def macetero(x, y, z):
    P.torneado((x, y, z), 0.5, [(0, 0.17), (0.15, 0.24), (0.85, 0.27), (1, 0.3)], maceta, lados=12, uv=(2, 1))
    P.cilindro((x, z), 0.27, y + 0.45, y + 0.46, tierra, lados=12, tapa=True)
    mata(x, y + 0.45, z, 0.9, 0.8)

# ---- pasillo oeste (x -13.4..-12.1, z -4.56..3.64, y 4): ventanales en el muro exterior entre pilastras
# (sin ventanas: este muro da al vestíbulo)
P.alfombra_tira((-12.75, -4.3), (-12.75, 3.4), 0.75, 4.012, alf)
for z in (-2.25, 0.75): aplique(-12.1, 5.85, z, -1, 0)
farol(-12.75, 4.0, -1.5)
# ---- saloncito (x -11.9..-8.4, z -4.75..1.44): columna, mesa redonda, farol, cuadro sobre el machón
P.caja((-9.7, 4.0, -1.8), (-9.2, 4.0 + ALTO, -1.2), hasira, 0.6)
P.caja((-9.76, 4.0, -1.86), (-9.14, 4.25, -1.14), madera_o, 0.3); P.caja((-9.76, 4.0 + ALTO - 0.2, -1.86), (-9.14, 4.0 + ALTO, -1.14), madera_o, 0.3)
tx, tz = -9.99, -4.22          # mesa en el rincón del sur (donde estaba la silla); el paso desde la entrada queda libre
P.alfombra((-9.75, -4.0), 1.7, 1.4, 4.012, alf2)
P.cilindro((tx, tz), 0.45, 4.72, 4.76, madera_o, lados=24); P.torneado((tx, 4.0, tz), 0.72, [(0, 0.22), (0.08, 0.06), (0.5, 0.05), (0.9, 0.07), (1, 0.1)], madera_o, lados=10)
farol(-10.6, 4.0, -2.6)
P.cuadro((-11.2, 5.9, -1.6), 0.8, 1.0, (0, -1), c1, marco)
# ---- pasillo largo (z 2.6..4.0, x -9.4..-1): ventanas al norte y apliques al sur
for x in (-7.5, -5.0, -2.5): ventanal((x, 4.0), 0.85, 4.75, 2.0, (0, -1))
for x in (-6.25, -3.75): aplique(x, 5.85, 2.6, 0, 1)
P.alfombra_tira((-9.0, 3.3), (-1.3, 3.3), 0.75, 4.012, alf)
P.cuadro((-8.4, 5.7, 0.0), 0.7, 0.9, (1, 0), c3, marco)
# ---- balcón exterior (desde la bajada al final del pasillo largo): como la terraza grande, con las texturas de UC
#      fachada de piedra con ventanas al sur y al oeste del tramo del fondo, barandilla de forja sobre pretil al norte y
#      al este, cielo abierto, jardín y bosque abajo; la puerta acristalada del pasillo (x -0.98) queda abierta hacia dentro
sys.path.insert(0, '/home/claude/tools'); from hmap import floors, heights
TF = floors('/home/claude/re1gc/salas4/r212/colision.obj')
def ys(x, z):
    h = [v for v in heights(TF, x, z) if 2.5 < v < 4.5]
    return max(h) if h else None
U1 = f'{U}/r111'
fach = P.mat('ex_fachada', f'{U1}/r111_wall_b.png', 0.42); zocp = P.mat('ex_zocalo', f'{U1}/r111_stone06.png', 0.45)
piedra = P.mat('ex_piedra', f'{U1}/r111_ue_ishi.png', 0.42); reja = P.mat('ex_reja', f'{U1}/r111_a_01_saku_b.png')
hierro2 = P.mat('ex_hierro', f'{U1}/r111_rust_c.png', 0.45); vent = P.mat('ex_ventana', f'{U1}/r111_wakuwindow.png', 0.45)
bosque = P.mat('ex_bosque', f'{U1}/r111_alfa_forest_m.png', 0.55); jardin = P.mat('ex_jardin', f'{U1}/r111_ground_tuchi.png', 0.45)
balaus = P.mat('ex_balaustre', f'{U1}/r111_stone06.png', 0.38)
suelo_ex = P.mat('ex_suelo', f'{U1}/r111_ground_yuka.png', 0.55)
puerta_v = P.mat('m_puerta_vidriera', f'{U}/re5/re5_puerta.png')
YTOP = 9.0
def tramo_y(a, b, n=6):
    """alturas del suelo a lo largo de un tramo (escaleras y rampa): lista de (punto, y)"""
    out = []
    for k in range(n + 1):
        q = a + (b - a) * k / n; y = ys(*(q + (np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)) * 0.25 * 0)) 
        out.append((q, y))
    return out
FACH = [((-0.98, 2.6), (-0.34, 2.6)), ((-0.34, 2.6), (-0.16, 2.82)), ((-0.16, 2.82), (0.46, 2.82)), ((0.46, 2.82), (0.65, 2.98)), ((0.65, 2.98), (0.92, 2.98)),
        ((0.92, 2.98), (1.06, 2.81)), ((1.06, 2.81), (1.06, 2.5)), ((1.06, 2.5), (2.48, 2.5)), ((2.48, 2.5), (2.48, 3.22)), ((2.48, 3.22), (4.52, 3.22)),
        ((4.52, 3.22), (4.52, 2.43)), ((4.52, 2.43), (6.3, 2.43)), ((6.3, 2.43), (6.3, 2.82)), ((6.3, 2.82), (6.92, 2.82)), ((6.92, 2.82), (7.14, 2.6)),
        ((7.14, 2.6), (8.0, 2.6)), ((8.0, 2.6), (9.85, 2.6)), ((9.85, 2.6), (9.85, -7.01))]
for a, b in FACH:          # fachada de piedra desde el jardín hasta arriba, con zócalo de piedra a la altura del suelo del balcón
    a = np.array(a); b = np.array(b); L = np.linalg.norm(b - a)
    ya = ys(*(a + (b - a) * 0.02)) or 3.0; yb = ys(*(b - (b - a) * 0.02)) or 3.0
    P.quad(fach, [(a[0], 0.0, a[1]), (b[0], 0.0, b[1]), (b[0], YTOP, b[1]), (a[0], YTOP, a[1])], [[0, 0], [L / 2.5, 0], [L / 2.5, YTOP / 2.5], [0, YTOP / 2.5]], dos=True)
    _nz = np.array([-(b - a)[1], (b - a)[0]]) / L * 0.015
    for _o in (_nz, -_nz):          # zócalo a 1.5 cm de la piedra por los dos lados (antes coincidía con ella y parpadeaba)
        P.quad(zocp, [(a[0] + _o[0], ya - 0.02, a[1] + _o[1]), (b[0] + _o[0], yb - 0.02, b[1] + _o[1]), (b[0] + _o[0], yb + 0.5, b[1] + _o[1]), (a[0] + _o[0], ya + 0.5, a[1] + _o[1])], [[0, 0], [L / 0.8, 0], [L / 0.8, 0.6], [0, 0.6]], dos=True)
for c, nrm, w in (((3.5, 3.22), (0, 1), 1.4), ((5.4, 2.43), (0, 1), 1.2), ((1.77, 2.5), (0, 1), 1.0), ((9.85, -1.0), (1, 0), 1.0), ((9.85, -5.0), (1, 0), 1.0)):
    yb_ = ys(c[0] + nrm[0] * 0.3, c[1] + nrm[1] * 0.3) or 3.0          # ventanas de las salas que dan al balcón (oscuras)
    ventanal(c, w, yb_ + 0.9, 2.0, nrm)
def barandilla(a, b, ya, yb, alto=1.0):
    """balaustrada de piedra vieja: pretil bajo, balaustres torneados, albardilla y machones cada ~2 m"""
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L; nn = np.array([-t[1], t[0]]) * 0.10
    P.quad(fach, [(a[0] + nn[0], 0.0, a[1] + nn[1]), (b[0] + nn[0], 0.0, b[1] + nn[1]), (b[0] + nn[0], yb, b[1] + nn[1]), (a[0] + nn[0], ya, a[1] + nn[1])], [[0, 0], [L / 2.5, 0], [L / 2.5, yb / 2.5], [0, ya / 2.5]], dos=True)
    def losa(y0, y1, e):          # prisma a lo largo del tramo, ancho 2*e*|nn|, de y0 a y1 (sobre el suelo del tramo)
        pa, pb, pc, pd = a + nn * e, b + nn * e, b - nn * e, a - nn * e
        for (p0, h0), (p1, h1) in (((pa, ya), (pb, yb)), ((pc, yb), (pd, ya))):
            P.quad(piedra, [(p0[0], h0 + y0, p0[1]), (p1[0], h1 + y0, p1[1]), (p1[0], h1 + y1, p1[1]), (p0[0], h0 + y1, p0[1])], [[0, 0], [L / 0.8, 0], [L / 0.8, (y1 - y0) / 0.8], [0, (y1 - y0) / 0.8]], dos=True)
        for yy_ in (y0, y1):
            P.quad(piedra, [(pa[0], ya + yy_, pa[1]), (pb[0], yb + yy_, pb[1]), (pc[0], yb + yy_, pc[1]), (pd[0], ya + yy_, pd[1])], [[0, 0], [L, 0], [L, 0.25], [0, 0.25]], dos=True)
    losa(0.0, 0.16, 1.15)                    # pretil (un poco separado de la fachada: sin caras coincidentes)
    losa(alto - 0.12, alto, 1.45)           # albardilla
    nb = max(1, int(L / 0.19))
    for k in range(nb):
        f = (k + 0.5) / nb; c = a + (b - a) * f; yy = ya + (yb - ya) * f
        P.torneado((c[0], yy + 0.16, c[1]), alto - 0.28, [(0, 0.045), (0.08, 0.035), (0.30, 0.07), (0.55, 0.05), (0.75, 0.028), (0.9, 0.035), (1, 0.045)], balaus, lados=6, uv=(1, 1))
    n_ = int(L / 2.0) + 1
    for k in range(n_ + 1):
        f = k / n_; c = a + (b - a) * f; yy = ya + (yb - ya) * f
        P.caja((c[0] - 0.13, min(ya, yb) if 0 < f < 1 else yy, c[1] - 0.13), (c[0] + 0.13, yy + alto + 0.1, c[1] + 0.13), piedra, 0.5)
BAR = [((-0.98, 4.0), (-0.3, 4.0)), ((-0.3, 4.0), (-0.19, 3.83)), ((-0.19, 3.83), (0.39, 3.83)), ((0.39, 3.83), (0.39, 4.18)), ((0.39, 4.18), (2.93, 4.18)),
       ((2.93, 4.18), (2.93, 4.53)), ((2.93, 4.53), (5.53, 4.53)), ((5.53, 4.53), (5.82, 3.94)), ((5.82, 3.94), (6.41, 3.84)), ((6.41, 3.84), (6.92, 3.84)),
       ((6.92, 3.84), (7.19, 4.24)), ((7.19, 4.24), (8.0, 4.24)), ((8.0, 4.24), (9.5, 4.24)), ((9.5, 4.24), (11.28, 4.24)), ((11.28, 4.24), (11.28, -7.01)), ((11.28, -7.01), (9.85, -7.01))]
for a, b in BAR:
    a_ = np.array(a); b_ = np.array(b); d_ = (b_ - a_) / np.linalg.norm(b_ - a_); nrm = np.array([d_[1], -d_[0]])
    ya = ys(*(a_ + d_ * 0.05 + nrm * 0.3)) or ys(*(a_ + d_ * 0.05 - nrm * 0.3)) or 3.0
    yb = ys(*(b_ - d_ * 0.05 + nrm * 0.3)) or ys(*(b_ - d_ * 0.05 - nrm * 0.3)) or 3.0
    barandilla(a, b, ya, yb)
# suelo de losas del balcón (encima del de sala_mansion en lo llano) y del tramo del fondo
P.quad(suelo_ex, [(0.4, 3.006, 2.3), (0.4, 3.006, 4.6), (8.0, 3.006, 4.6), (8.0, 3.006, 2.3)], [[0.4 / 1.4, 2.3 / 1.4], [0.4 / 1.4, 4.6 / 1.4], [8.0 / 1.4, 4.6 / 1.4], [8.0 / 1.4, 2.3 / 1.4]])
P.quad(suelo_ex, [(9.5, 4.006, -7.05), (9.5, 4.006, 4.3), (11.3, 4.006, 4.3), (11.3, 4.006, -7.05)], [[9.5 / 1.4, -7.05 / 1.4], [9.5 / 1.4, 4.3 / 1.4], [11.3 / 1.4, 4.3 / 1.4], [11.3 / 1.4, -7.05 / 1.4]])
# muro con la puerta acristalada entre el pasillo y el balcón (x -0.98): papel por dentro, piedra por fuera
PX = -0.98; Z0, Z1 = 2.6, 4.0; YP0, YP1 = 4.0, 6.45
papel_i = P.mat('m_papel_i', f'{U}/m212r5/cas_papel.png')
P.quad(papel_i, [(PX - 0.01, YP1, Z1), (PX - 0.01, YP1, Z0), (PX - 0.01, 7.25, Z0), (PX - 0.01, 7.25, Z1)], [[0, 0], [1, 0], [1, 0.6], [0, 0.6]])
P.quad(fach, [(PX + 0.01, YP1, Z0), (PX + 0.01, YP1, Z1), (PX + 0.01, YTOP, Z1), (PX + 0.01, YTOP, Z0)], [[0, YP1 / 2.5], [0.56, YP1 / 2.5], [0.56, YTOP / 2.5], [0, YTOP / 2.5]])
P.caja((PX - 0.08, YP1, Z0 + 0.003), (PX + 0.08, YP1 + 0.14, Z1 - 0.003), madera_o, 0.3, caras=['+x', '-x', '+y', '-y'])          # dintel
for z_ in (Z0, Z1 - 0.1):
    P.caja((PX - 0.08, YP0, z_ + 0.003), (PX + 0.08, YP1 - 0.002, z_ + 0.097), madera_o, 0.3, caras=['+x', '-x', '+z' if z_ == Z0 else '-z'])          # jambas
P.caja((PX - 0.1, 3.99, Z0 + 0.003), (PX + 0.1, 4.03, Z1 - 0.003), piedra, 0.3, caras=['+x', '-x', '+y'])          # umbral
for z_, s_ in ((Z0 + 0.1, 1), (Z1 - 0.1, -1)):          # hojas acristaladas abiertas hacia el pasillo, pegadas a sus muros
    P.quad(puerta_v, [(PX - 0.02, YP0 + 0.02, z_ + 0.02 * s_), (PX - 0.62, YP0 + 0.02, z_ + 0.02 * s_), (PX - 0.62, YP1 - 0.02, z_ + 0.02 * s_), (PX - 0.02, YP1 - 0.02, z_ + 0.02 * s_)],
           [[0.5, 0], [0, 0], [0, 1], [0.5, 1]] if s_ > 0 else [[0.5, 0], [1, 0], [1, 1], [0.5, 1]], dos=True)
# jardín abajo y bosque alrededor
for x0 in np.arange(-18.0, 26.0, 4.0):
    for z0 in np.arange(-14.0, 22.0, 4.0):
        P.quad(jardin, [(x0, 0.0, z0), (x0, 0.0, z0 + 4), (x0 + 4, 0.0, z0 + 4), (x0 + 4, 0.0, z0)], [[0, 0], [0, 2], [2, 2], [2, 0]])
for a, b in (((-18.0, 22.0), (26.0, 22.0)), ((26.0, -14.0), (26.0, 22.0)), ((-18.0, -14.0), (26.0, -14.0)), ((-18.0, -14.0), (-18.0, 22.0))):
    a = np.array(a); b = np.array(b); L = np.linalg.norm(b - a)
    P.quad(bosque, [(a[0], 0.0, a[1]), (b[0], 0.0, b[1]), (b[0], 18.0, b[1]), (a[0], 18.0, a[1])], [[0, 0], [L / 12, 0], [L / 12, 1], [0, 1]], dos=True)
for x in np.arange(-4.0, 24.0, 2.4):
    for z in (8.5, 12.0): mata(x + rng.uniform(-0.6, 0.6), 0.0, z + rng.uniform(-0.6, 0.6), 2.2, 2.0, 4)
for z in np.arange(-12.0, 8.0, 2.4): mata(16.0 + rng.uniform(-0.6, 0.6), 0.0, z, 2.2, 2.0, 4)
# macetas y un farolillo muy tenue en la fachada
for x, z in ((1.8, 2.85), (10.25, -6.55), (10.88, -6.6)): macetero(x, ys(x, z) or 3.0, z)          # las dos del fondo, juntas (ahí irá la hierba verde)
for x, z, nx, nz in ((3.5, 3.22, 0, 1), (9.85, -2.0, 1, 0)):
    y_ = (ys(x + nx * 0.3, z + nz * 0.3) or 3.0) + 2.6
    P.caja((x - 0.05 * abs(nz) - 0.01 * abs(nx), y_ - 0.1, z - 0.05 * abs(nx) - 0.01 * abs(nz)), (x + 0.05 * abs(nz) + 0.03 * abs(nx), y_ + 0.1, z + 0.05 * abs(nx) + 0.03 * abs(nz)), hierro2, 0.2)
    P.torneado((x + nx * 0.25, y_ - 0.35, z + nz * 0.25), 0.3, [(0, 0.05), (0.2, 0.1), (0.85, 0.09), (1, 0.03)], faro, lados=6)
    APL.append([x + nx * 0.25, y_ - 0.2, z + nz * 0.25])
# ---- telarañas en las esquinas del techo (texturas de UC)
from PIL import Image as _I
for _k in ('kumo011', 'kumo04', 'r115_kumo02'):
    _p = [x for x in (f'{U}/r123/{_k}.png', f'{U}/r115/{_k}.png') if os.path.exists(x)][0]
    P.mat('m_' + _k, _p)
YT = 4.0 + ALTO - 0.02
for k, (cx, cz, da, db) in enumerate(((-13.38, -4.54, (1, 0), (0, 1)), (-12.12, -4.54, (-1, 0), (0, 1)), (-13.38, 3.62, (1, 0), (0, -1)),
                                      (-8.42, -3.62, (-1, 0), (0, 1)), (-11.86, -3.11, (1, 0), (0, 1)), (-8.42, 2.58, (-1, 0), (0, 1)))):
    m_ = 'm_' + ('kumo011', 'kumo04', 'r115_kumo02')[k % 3]; L = 0.85 + 0.25 * (k % 2)
    A = (cx + da[0] * L, YT, cz + da[1] * L); B = (cx + db[0] * L, YT, cz + db[1] * L)
    A2 = (cx + da[0] * 0.05, YT - L * 1.1, cz + da[1] * 0.05); B2 = (cx + db[0] * 0.05, YT - L * 1.1, cz + db[1] * 0.05)
    P.quad(m_, [A2, B2, B, A], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=True)
P.escribir('piezas')
json.dump({'intensidad': 0.6, 'apliques': APL, 'lamparas': LAMP, 'llamas': []}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
