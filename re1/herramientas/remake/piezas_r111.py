"""piezas_r111.py: muebles de la sala del globo (r111, planta baja, al este del vestíbulo) siguiendo los fondos del REmake:
globo terráqueo sobre peana con aros de latón y alfombra, aparador con columnas salomónicas que separa la sala del pasillo,
aparador del muro norte con jarrón y candelabro, retratos, mesita con jarrón, alfombra de pasillo, cuadro grande,
apliques, mesita con lámpara al fondo del pasillo, y en la sala del fondo cortinas de terciopelo, librería, alfombra y araña."""
import sys, json
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
U = '/home/claude/uc/m'
P = Piezas(sys.argv[1])
madera = P.mat('m_madera', f'{U}/r103/cas_armario.png'); madera_o = P.mat('m_madera_osc', f'{U}/r103/cas_armario_osc.png')
panel = P.mat('m_panel', f'{U}/r103/cas_zocalo.png'); listel = P.mat('m_listel', f'{U}/r103/cas_listel.png')
laton = P.mat('m_laton', f'{U}/r101/cas_laton.png'); bronce = P.mat('m_bronce', f'{U}/r103/cas_hierro.png', 0.55)
globo = P.mat('m_globo', f'{U}/m111/cas_globo.png'); pantalla = P.mat('m_pantalla', f'{U}/r101/EO_dentou1b.png')
marco = P.mat('m_marco', f'{U}/r101/EO_gakubuchi1.png'); velo = P.mat('m_terciopelo', f'{U}/r103/cas_terciopelo.png', 0.8)
alf1 = P.mat('m_alfombra1', f'{U}/r112/r112_jutan01.png'); alf2 = P.mat('m_alfombra2', f'{U}/r112/r112_jutan02.png'); alf3 = P.mat('m_alfombra3', f'{U}/r112/r112_jutan06.png')
puerta_a = P.mat('m_puerta_armario', f'{U}/r103/cas_puerta.png')
from PIL import Image
im = Image.open(f'{U}/r106/r106_gaku_kaiga_01.png').convert('RGB'); w_, h_ = im.size
im.crop((int(w_ * 0.02), int(h_ * 0.55), int(w_ * 0.98), int(h_ * 0.98))).resize((256, 256)).save(f'{sys.argv[1]}/_retrato.png')
retrato = P.mat('m_retrato', f'{sys.argv[1]}/_retrato.png'); mito = P.mat('m_cuadro_mito', f'{U}/r101/EO_kaiga01.png'); puerto = P.mat('m_cuadro_puerto', f'{U}/r101/EO_kaiga02.png')
# ---- globo terráqueo (REmake: esfera sobre una peana oscura, con aros de latón), centro de la colisión octogonal
gx, gz = -2.26, -4.76
P.torneado((gx, 0.0, gz), 1.0, [(0.0, 0.48), (0.08, 0.48), (0.10, 0.40), (0.22, 0.30), (0.40, 0.17), (0.70, 0.13), (0.85, 0.16), (0.95, 0.22), (1.0, 0.22)], bronce, lados=18, uv=(3, 2))
P.esfera((gx, 1.42, gz), 0.40, globo)
P.anillo((gx, 1.42, gz), 0.47, 0.025, laton, eje='y')                      # horizonte
P.anillo((gx, 1.42, gz), 0.44, 0.015, laton, eje='z', inclin=0.41)          # meridiano inclinado
P.cilindro((gx, gz), 0.03, 1.0, 1.05, laton, lados=8)
P.alfombra((gx, gz), 3.0, 3.0, 0.012, alf1)
# ---- aparador del muro norte (colisión x -3..-0.29, z -3.41..-2.76): frente hacia la sala (-z)
P.caja((-2.98, 0.0, -3.40), (-0.32, 0.92, -2.78), madera, 0.5, m_frente=panel, frente='-z', uv_frente=[[0, 0], [0, 1], [3, 1], [3, 0]])
P.caja((-3.02, 0.92, -3.45), (-0.28, 0.97, -2.76), madera_o, 0.5)
# ---- aparador-tabique con columnas salomónicas entre la sala y el pasillo (colisión x -4.75..-1, z -7..-6.5)
P.caja((-4.75, 0.0, -6.96), (-1.02, 0.92, -6.54), madera, 0.5, caras=['+z', '-x', '+x', '+y', '-y'], m_frente=panel, frente='+z', uv_frente=[[0, 0], [0, 1], [4, 1], [4, 0]])
P.caja((-4.75, 0.0, -6.96), (-1.02, 0.92, -6.54), madera, 0.5, caras=['-z'], m_frente=panel, frente='-z', uv_frente=[[0, 0], [0, 1], [4, 1], [4, 0]])
P.caja((-4.75, 0.92, -7.0), (-0.98, 0.98, -6.5), madera_o, 0.5)
for x in (-4.6, -3.65, -2.75, -1.9, -1.1):
    P.salomonica((x, 0.98, -6.75), 2.32, 0.075, madera_o)
P.caja((-4.75, 3.30, -7.0), (-0.98, 3.42, -6.5), madera_o, 0.5)
# rincón (colisión x -4.75..-3.99, z -6.51..-5.84): mesita redonda con jarrón
P.cilindro((-4.37, -6.17), 0.30, 0.70, 0.74, madera_o, lados=20); P.torneado((-4.37, 0.0, -6.17), 0.70, [(0, 0.16), (0.1, 0.05), (0.5, 0.04), (0.9, 0.06), (1, 0.08)], madera_o, lados=10)
P.caja((-4.76, 0.0, -6.52), (-4.0, 0.68, -5.84), madera_o, 0.5, m_frente=panel, frente='+x', uv_frente=[[0, 0], [0, 1], [1, 1], [1, 0]])          # cómoda bajo la mesita (tapa la colisión del rincón)
P.caja((-4.76, 0.0, -7.12), (-4.21, 0.98, -6.98), madera_o, 0.5)          # remate entre el aparador y la mesita del fondo
# ---- cuadros
P.cuadro((-3.75, 1.85, -2.76), 0.85, 1.30, (0, -1), retrato, marco)
P.cuadro((-1.65, 2.05, -2.76), 1.50, 0.95, (0, -1), mito, marco)
P.cuadro((-4.75, 1.85, -5.55), 0.85, 1.30, (1, 0), retrato, marco)
P.cuadro((3.2, 1.75, -8.27), 2.10, 1.35, (0, 1), puerto, marco)
# ---- pasillo: alfombra larga
P.alfombra_tira((-3.9, -7.64), (8.6, -7.64), 0.85, 0.012, alf2)
# ---- apliques (brazo de latón y pantalla ámbar): (x, y, z, normal x, normal z)
APL = [(-4.75, 1.85, -4.95, 1, 0), (-0.29, 1.85, -4.70, -1, 0), (1.2, 1.85, -7.0, 0, -1), (5.2, 1.85, -7.0, 0, -1), (8.8, 1.85, -4.3, 1, 0)]
for x, y, z, nx, nz in APL:
    P.caja((x - 0.06 * abs(nz) - 0.005 * abs(nx), y - 0.12, z - 0.06 * abs(nx) - 0.005 * abs(nz)), (x + 0.06 * abs(nz) + 0.02 * abs(nx) * (nx > 0), y + 0.04, z + 0.06 * abs(nx) + 0.02 * abs(nz) * (nz > 0)), laton, 0.2)
    ax, az = x + nx * 0.16, z + nz * 0.16
    P.caja((min(x, ax) - 0.015, y - 0.05, min(z, az) - 0.015), (max(x, ax) + 0.015, y - 0.02, max(z, az) + 0.015), laton, 0.2)
    P.torneado((ax, y - 0.02, az), 0.20, [(0, 0.035), (0.3, 0.08), (0.8, 0.09), (1.0, 0.06)], pantalla, lados=12)
# ---- fondo del pasillo (colisión x -4.76..-4.21, z -8.27..-7.08): mesita con lámpara
P.caja((-4.72, 0.72, -8.15), (-4.22, 0.76, -7.15), madera_o, 0.5)
for xx in (-4.68, -4.27):
    for zz in (-8.1, -7.2): P.caja((xx - 0.02, 0.0, zz - 0.02), (xx + 0.02, 0.72, zz + 0.02), madera_o, 0.5)
P.torneado((-4.47, 0.76, -7.65), 0.32, [(0, 0.08), (0.1, 0.05), (0.8, 0.03), (1, 0.03)], laton, lados=10)
P.torneado((-4.47, 1.06, -7.65), 0.26, [(0, 0.17), (1, 0.09)], pantalla, lados=14)
# ---- sala del fondo (x 8.8..14.27, z -8.12..-3.57)
P.alfombra((11.3, -5.85), 3.2, 3.6, 0.012, alf3)
P.cortina((13.82, -8.1), (13.82, -3.6), 0.0, 3.35, velo, normal=(-1, 0), fondo=0.10)
P.cortina((10.05, -3.57), (13.8, -3.57), 0.0, 3.35, velo, normal=(0, -1), fondo=0.10)
P.caja((13.70, 3.25, -8.12), (14.27, 3.40, -3.57), madera_o, 0.5)          # galería de la cortina
# muro norte de la sala del fondo: paneles grises de arriba abajo y el espejo grande con marco dorado (REmake)
import numpy as _np, os as _os
_g = _np.asarray(Image.open(f'{U}/r103/cas_zocalo.png').convert('RGB'), _np.float32); _l = _g @ _np.array([0.3, 0.59, 0.11])
Image.fromarray(_np.clip(_np.stack([_l * 0.78, _l * 0.80, _l * 0.84], -1), 0, 255).astype(_np.uint8)).save(f'{sys.argv[1]}/_panel_gris.png')
gris = P.mat('m_panel_gris', f'{sys.argv[1]}/_panel_gris.png')
for y0 in (0.0, 1.13, 2.26):
    P.quad(gris, [(13.75, y0, -8.10), (8.8, y0, -8.10), (8.8, y0 + 1.13, -8.10), (13.75, y0 + 1.13, -8.10)], [[13.75 / 0.95, 0], [8.8 / 0.95, 0], [8.8 / 0.95, 1], [13.75 / 0.95, 1]])
for y0 in (1.12, 2.25):
    P.caja((8.8, y0 - 0.03, -8.12), (13.75, y0 + 0.03, -8.06), madera_o, 0.3)
P.caja((8.8, 3.25, -8.12), (13.75, 3.40, -7.98), madera_o, 0.5)          # cornisa
EX0, EX1, EY0, EY1 = 10.25, 13.25, 0.12, 3.0
_esp = '/home/claude/re1gc/modelos/espejo_r111.png'
if not _os.path.exists(_esp): Image.new('RGB', (256, 256), (40, 42, 48)).save(_esp)
espejo = P.mat('m_espejo', _esp)
P.quad(espejo, [(EX1, EY0, -8.07), (EX0, EY0, -8.07), (EX0, EY1, -8.07), (EX1, EY1, -8.07)], [[0, 0], [1, 0], [1, 1], [0, 1]])
for a, b in (((EX0 - 0.14, EY0 - 0.12), (EX1 + 0.14, EY0)), ((EX0 - 0.14, EY1), (EX1 + 0.14, EY1 + 0.16)), ((EX0 - 0.14, EY0), (EX0, EY1)), ((EX1, EY0), (EX1 + 0.14, EY1))):
    P.caja((a[0], a[1], -8.12), (b[0], b[1], -8.0), marco, 0.25)
P.caja((8.76, 0.0, -7.02), (9.98, 2.35, -4.86), madera_o, 0.5, caras=['-x', '+z', '-z', '+y', '-y'])
for z0, z1 in ((-6.98, -5.94), (-5.94, -4.9)):
    P.quad(puerta_a, [(9.985, 0.05, z0), (9.985, 0.05, z1), (9.985, 2.3, z1), (9.985, 2.3, z0)][::-1], [[1, 1], [0, 1], [0, 0], [1, 0]][::-1])
P.caja((8.78, 2.35, -7.02), (10.02, 2.45, -4.86), madera, 0.5)
P.caja((8.76, 2.45, -7.02), (9.98, 3.43, -4.86), madera_o, 0.5, caras=['+z', '-z', '-x', '+x'])
P.quad(panel, [(9.985, 2.5, -6.98), (9.985, 2.5, -4.9), (9.985, 3.33, -4.9), (9.985, 3.33, -6.98)], [[0, 0], [2, 0], [2, 1], [0, 1]], dos=True)
# suelo y techo sobre los huecos que dejan los muebles en la colisión (allí no hay suelo de colisión: sala_mansion no los pone)
suelo_t = P.mat('pz_suelo', f'{U}/m111/cas_artesonado.png', 0.85 / 0.9); techo_t = P.mat('pz_techo', f'{U}/m111/cas_techo_cas.png', 0.85 / 0.9)
for x0, x1, z0, z1 in ((-2.81, -1.71, -5.31, -4.21), (-3.0, -0.29, -3.41, -2.76), (-4.75, -1.0, -7.0, -6.5), (-4.75, -3.99, -6.51, -5.84),
                       (-4.76, -4.21, -8.27, -7.08), (8.8, 10.0, -7.0, -4.88), (13.82, 14.27, -8.27, -3.5)):
    P.quad(suelo_t, [(x0, 0.0, z0), (x0, 0.0, z1), (x1, 0.0, z1), (x1, 0.0, z0)], [[x0 / 1.4, z0 / 1.4], [x0 / 1.4, z1 / 1.4], [x1 / 1.4, z1 / 1.4], [x1 / 1.4, z0 / 1.4]])
    P.quad(techo_t, [(x0, 3.38, z0), (x1, 3.38, z0), (x1, 3.38, z1), (x0, 3.38, z1)], [[x0, z0], [x1, z0], [x1, z1], [x0, z1]])
papel_t = P.mat('pz_papel', f'{U}/m111/cas_papel.png', 0.85 / 0.9)
P.quad(papel_t, [(-4.75, 0.9, -7.0), (-4.75, 0.9, -6.5), (-4.75, 3.38, -6.5), (-4.75, 3.38, -7.0)], [[-7.0 / 0.9, 0.9 / 0.9], [-6.5 / 0.9, 0.9 / 0.9], [-6.5 / 0.9, 3.38 / 0.9], [-7.0 / 0.9, 3.38 / 0.9]], dos=True)
cera = P.mat('m_cera', f'{U}/r112/r112_candl01.png')
LLAMAS = []
for cx, y0, cz in ((-0.85, 1.46, -3.1), (-2.32, 1.47, -6.75)):
    for dx, dz, yb in ((0.19, 0, y0), (-0.19, 0, y0), (0, 0.19, y0), (0, -0.19, y0), (0, 0, 1.58 + (y0 - 1.46))):
        P.cilindro((cx + dx, cz + dz), 0.018, yb, yb + 0.14, cera, lados=8); LLAMAS.append([cx + dx, yb + 0.15, cz + dz])
P.quad(papel_t, [(-4.755, 0.68, -6.52), (-4.755, 0.68, -5.84), (-4.755, 3.38, -5.84), (-4.755, 3.38, -6.52)], [[-6.52 / 0.9, 0.68 / 0.9], [-5.84 / 0.9, 0.68 / 0.9], [-5.84 / 0.9, 3.38 / 0.9], [-6.52 / 0.9, 3.38 / 0.9]], dos=True)
P.escribir('piezas')
json.dump({'llamas': LLAMAS, 'lamparas': [[11.3, 2.9, -5.85]], 'apliques': [[x + nx * 0.16, y + 0.05, z + nz * 0.16] for x, y, z, nx, nz in APL] + [[-4.47, 1.2, -7.65]]}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
