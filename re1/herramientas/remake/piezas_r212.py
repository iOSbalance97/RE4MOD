"""piezas_r212.py: pasillos del ala este del piso de arriba (r212), siguiendo los fondos del REmake:
pasillo oeste con ventanales góticos entre pilastras (puerta al vestíbulo), saloncito con farol colgante, columna y
mesa redonda, pasillo largo con ventanas, bajada a la galería (bancos, macetas, ventana con hiedra) y pasillo del fondo."""
import sys, json
import numpy as np
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
U = '/home/claude/uc/m'
P = Piezas(sys.argv[1])
ventana = P.mat('m_ventana', f'{U}/r111/r111_wakuwindow.png', 0.5)
alf = P.mat('m_alfombra', f'{U}/r112/r112_jutan02.png', 0.8); alf2 = P.mat('m_alfombra2', f'{U}/r112/r112_jutan06.png', 0.8)
hasira = P.mat('m_columna', f'{U}/r108/r108_hasira01.png'); madera_o = P.mat('m_madera_osc', f'{U}/r103/cas_armario_osc.png')
laton = P.mat('m_laton', f'{U}/r101/cas_laton.png'); hierro = P.mat('m_hierro', f'{U}/r103/cas_hierro.png', 0.55)
faro = P.mat('m_farol', f'{U}/r111/r111_glass_01_light.png'); pantalla = P.mat('m_pantalla', f'{U}/r101/EO_dentou1b.png')
marco = P.mat('m_marco', f'{U}/r101/EO_gakubuchi1.png'); c1 = P.mat('m_cuadro1', f'{U}/r108/r108_kaiga05.png'); c2 = P.mat('m_cuadro2', f'{U}/r108/r108_kaiga06.png')
c3 = P.mat('m_cuadro3', f'{U}/r108/r108_kaiga07.png')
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
for z in (-3.75, -2.25, -0.75, 0.75):
    ventanal((-13.4, z), 0.85, 4.75, 2.0, (1, 0))
P.alfombra_tira((-12.75, -4.3), (-12.75, 3.4), 0.75, 4.012, alf)
for z in (-2.25, 0.75): aplique(-12.1, 5.85, z, -1, 0)
farol(-12.75, 4.0, -1.5)
# ---- saloncito (x -11.9..-8.4, z -4.75..1.44): columna, mesa redonda, farol, cuadro sobre el machón
P.caja((-9.7, 4.0, -1.8), (-9.2, 4.0 + ALTO, -1.2), hasira, 0.6)
P.caja((-9.76, 4.0, -1.86), (-9.14, 4.25, -1.14), madera_o, 0.3); P.caja((-9.76, 4.0 + ALTO - 0.2, -1.86), (-9.14, 4.0 + ALTO, -1.14), madera_o, 0.3)
tx, tz = -10.6, -3.75
P.alfombra((tx, tz), 2.2, 1.8, 4.012, alf2)
P.cilindro((tx, tz), 0.5, 4.72, 4.76, madera_o, lados=24); P.torneado((tx, 4.0, tz), 0.72, [(0, 0.22), (0.08, 0.06), (0.5, 0.05), (0.9, 0.07), (1, 0.1)], madera_o, lados=10)
farol(-10.3, 4.0, -3.2)
P.cuadro((-11.2, 5.9, -1.6), 0.8, 1.0, (0, -1), c1, marco)
# ---- pasillo largo (z 2.6..4.0, x -9.4..-1): ventanas al norte y apliques al sur
for x in (-7.5, -5.0, -2.5): ventanal((x, 4.0), 0.85, 4.75, 2.0, (0, -1))
for x in (-6.25, -3.75): aplique(x, 5.85, 2.6, 0, 1)
P.alfombra_tira((-9.0, 3.3), (-1.3, 3.3), 0.75, 4.012, alf)
P.cuadro((-8.4, 5.7, 0.0), 0.7, 0.9, (1, 0), c3, marco)
# ---- galería acristalada de abajo (y 3, x 0.5..8; REmake: mirador medio exterior con ventanales de hierro al sur,
#      paneles de madera al norte, suelo de mosaico, techo de tablas, bancos y macetas)
mosaico = P.mat('m_mosaico', '/home/claude/re1gc/modelos/mosaico_r212.png')
vidrio = P.mat('m_ventanal', '/home/claude/re1gc/modelos/ventanal_r212.png')
P.quad(mosaico, [(0.5, 3.006, 2.35), (0.5, 3.006, 4.55), (8.0, 3.006, 4.55), (8.0, 3.006, 2.35)], [[0.5, 2.35], [0.5, 4.55], [8.0, 4.55], [8.0, 2.35]])
SUR = [((1.1, 2.5), (2.5, 2.5)), ((4.5, 2.4), (6.3, 2.4)), ((2.5, 3.2), (4.5, 3.2))]          # muros quitados a sala_mansion (EXCLUIR_PAREDES)
zoc = P.mat('m_zocalo', f'{U}/r108/r108_habaki01.png')
for (x0, z0), (x1, _) in SUR:          # zócalo, alféizar, ventanal de hierro y friso hasta el techo
    x0 -= 0.08; x1 += 0.08; L = x1 - x0; nr = max(1, round(L / 1.4))
    P.quad(zoc, [(x0, 3.0, z0), (x1, 3.0, z0), (x1, 3.79, z0), (x0, 3.79, z0)], [[0, 0], [L / 0.95, 0], [L / 0.95, 0.83], [0, 0.83]], dos=True)
    P.quad(vidrio, [(x0, 3.79, z0), (x1, 3.79, z0), (x1, 5.98, z0), (x0, 5.98, z0)], [[0, 0], [nr, 0], [nr, 1], [0, 1]], dos=True)
    P.caja((x0, 5.98, z0 - 0.02), (x1, 6.3, z0 + 0.06), madera_o, 0.3)
    P.caja((x0, 3.75, z0 - 0.02), (x1, 3.81, z0 + 0.18), madera_o, 0.3)          # alféizar
    for k in range(3): mata(x0 + 0.3 + (L - 0.6) * rng.uniform(0, 1), 3.81, z0 + 0.1, 0.45 + rng.uniform(0, 0.25), 0.35, 2)
NORTE = [((0.4, 4.2), (2.9, 4.2)), ((2.9, 4.5), (5.5, 4.5)), ((5.5, 4.5), (5.8, 3.9)), ((5.8, 3.85), (6.4, 3.85)), ((6.4, 3.8), (6.9, 3.8)), ((6.9, 3.8), (7.2, 4.2))]
for (x0, z0), (x1, z1) in NORTE:          # paneles de madera de arriba abajo
    L = np.hypot(x1 - x0, z1 - z0); ux, uz = (x1 - x0) / L * 0.08, (z1 - z0) / L * 0.08
    x0, z0, x1, z1 = x0 - ux, z0 - uz, x1 + ux, z1 + uz; L += 0.16
    for y0 in (3.0, 4.1, 5.2):
        P.quad(zoc, [(x0, y0, z0), (x1, y0, z1), (x1, y0 + 1.1, z1), (x0, y0 + 1.1, z0)], [[0, 0], [L / 1.1, 0], [L / 1.1, 1], [0, 1]], dos=True)
    P.quad(madera_o, [(x0, 6.3, z0), (x1, 6.3, z1), (x1, 6.3, z1), (x0, 6.3, z0)], [[0, 0], [1, 0], [1, 1], [0, 1]])
for x, z in ((1.8, 2.9), (6.6, 3.45), (0.9, 3.85)): macetero(x, 3.0, z)
farol(3.5, 3.0, 3.6); farol(6.9, 3.0, 3.3)
# ---- pasillo del fondo (x 9.85..11.28, z -7..4.24, y 4)
P.alfombra_tira((10.57, 2.2), (10.57, -6.7), 0.75, 4.012, alf)
P.cuadro((10.57, 5.75, -7.0), 0.9, 1.2, (0, 1), c2, marco)
farol(10.57, 4.0, -2.0)
for z in (-5.0, 0.5): aplique(11.28, 5.85, z, -1, 0)
P.escribir('piezas')
json.dump({'apliques': APL, 'lamparas': LAMP, 'llamas': []}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
