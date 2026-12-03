"""piezas_r111.py: muebles de la sala del globo (r111, planta baja, al este del vestíbulo) siguiendo los fondos del REmake:
globo terráqueo sobre peana con aros de latón y alfombra, aparador con columnas salomónicas que separa la sala del pasillo,
aparador del muro norte con jarrón y candelabro, retratos, mesita con jarrón, alfombra de pasillo, cuadro grande,
apliques, mesita con lámpara al fondo del pasillo, y en la sala del fondo cortinas de terciopelo, librería, alfombra y araña."""
import sys, json
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
U = '/home/claude/uc/m'
P = Piezas(sys.argv[1])
madera = P.mat('m_madera', f'{U}/re5/madera_castillo.png'); madera_o = P.mat('m_madera_osc', f'{U}/re5/madera_castillo_osc.png')
moldura = P.mat('m_moldura', f'{U}/re5/moldura_castillo.png'); madera_v = P.mat('m_madera_vert', f'{U}/re5/madera_castillo_vert.png')
panel = P.mat('m_panel', f'{U}/m111r5/cas_zocalo.png'); listel = P.mat('m_listel', f'{U}/m111r5/cas_listel.png')
laton = P.mat('m_laton', f'{U}/r101/cas_laton.png'); bronce = P.mat('m_bronce', f'{U}/r103/cas_hierro.png', 0.55)
globo = P.mat('m_globo', f'{U}/m111/cas_globo.png'); pantalla = P.mat('m_pantalla', f'{U}/r101/EO_dentou1b.png')
marco = P.mat('m_marco', f'{U}/r101/EO_gakubuchi1.png'); velo = P.mat('m_terciopelo', f'{U}/r103/cas_terciopelo.png', 0.8); damasco = P.mat('m_damasco', f'{U}/re5/re5_damasco_tela.png', 0.8)
alf1 = P.mat('m_alfombra1', f'{U}/re5/re5_alfombra.png'); alf2 = P.mat('m_alfombra2', f'{U}/r112/r112_jutan02.png'); alf3 = P.mat('m_alfombra3', f'{U}/r112/r112_jutan06.png')
puerta_a = P.mat('m_puerta_armario', f'{U}/r103/cas_puerta.png')
from PIL import Image
im = Image.open(f'{U}/r106/r106_gaku_kaiga_01.png').convert('RGB'); w_, h_ = im.size
im.crop((int(w_ * 0.02), int(h_ * 0.55), int(w_ * 0.98), int(h_ * 0.98))).resize((256, 256)).rotate(90).save(f'{sys.argv[1]}/_retrato.png')
retrato = P.mat('m_retrato', f'{sys.argv[1]}/_retrato.png'); spencer = P.mat('m_spencer', f'{U}/re5/spencer.png'); mito = P.mat('m_cuadro_mito', f'{U}/r101/EO_kaiga01.png'); puerto = P.mat('m_cuadro_puerto', f'{U}/r101/EO_kaiga02.png')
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
    P.torneado((x, 0.98, -6.75), 2.32, [(0, 0.11), (0.03, 0.11), (0.045, 0.085), (0.07, 0.075), (0.93, 0.065), (0.95, 0.085), (0.975, 0.11), (1, 0.11)], madera_v, lados=12, uv=(1, 3))
P.caja((-4.75, 3.30, -7.0), (-0.98, 3.42, -6.5), madera_o, 0.5)
# rincón (colisión x -4.75..-3.99, z -6.51..-5.84): mesita redonda con jarrón
P.cilindro((-4.37, -6.17), 0.30, 0.70, 0.74, madera_o, lados=20); P.torneado((-4.37, 0.0, -6.17), 0.70, [(0, 0.16), (0.1, 0.05), (0.5, 0.04), (0.9, 0.06), (1, 0.08)], madera_o, lados=10)
P.caja((-4.76, 0.0, -6.52), (-4.0, 0.68, -5.84), madera_o, 0.5, m_frente=panel, frente='+x', uv_frente=[[0, 0], [0, 1], [1, 1], [1, 0]])          # cómoda bajo la mesita (tapa la colisión del rincón)
P.caja((-4.76, 0.0, -7.12), (-4.21, 0.98, -6.98), madera_o, 0.5)          # remate entre el aparador y la mesita del fondo
# ---- cuadros
P.cuadro((-3.75, 1.85, -2.76), 0.85, 1.30, (0, -1), retrato, marco)
P.cuadro((-1.65, 2.05, -2.76), 1.50, 0.95, (0, -1), mito, marco)
P.cuadro((-4.75, 1.85, -5.55), 0.90, 1.25, (1, 0), spencer, marco)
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
# escritorio con un cajón (frente hacia el pasillo, +x); el cajón tendrá un objeto
P.caja((-4.74, 0.72, -8.20), (-4.20, 0.77, -7.10), madera_o, 0.5)          # tablero
P.caja((-4.70, 0.52, -8.14), (-4.24, 0.72, -7.16), madera, 0.5, caras=['+y', '-y', '+z', '-z', '-x'])          # cuerpo del cajón
P.caja((-4.25, 0.53, -8.12), (-4.23, 0.71, -7.18), madera_o, 0.5)          # frente del cajón
P.caja((-4.23, 0.535, -8.12), (-4.215, 0.555, -7.18), moldura, 0.3); P.caja((-4.23, 0.685, -8.12), (-4.215, 0.705, -7.18), moldura, 0.3)
P.torneado((-4.215, 0.62, -7.65), 0.0, [(0, 0.0)], laton, lados=4) if False else P.caja((-4.215, 0.605, -7.70), (-4.19, 0.635, -7.60), laton, 0.2)          # tirador
for xx in (-4.68, -4.26):
    for zz in (-8.12, -7.18): P.torneado((xx, 0.0, zz), 0.52, [(0, 0.022), (0.1, 0.03), (0.2, 0.024), (0.85, 0.032), (1, 0.035)], madera_o, lados=8)
P.torneado((-4.47, 0.77, -7.65), 0.32, [(0, 0.08), (0.1, 0.05), (0.8, 0.03), (1, 0.03)], laton, lados=10)
P.torneado((-4.47, 1.07, -7.65), 0.26, [(0, 0.17), (1, 0.09)], pantalla, lados=14)
# lámpara como la del fondo del pasillo sobre el aparador del muro norte, a la izquierda al entrar (en vez del candelabro)
P.torneado((-0.85, 0.97, -3.1), 0.32, [(0, 0.08), (0.1, 0.05), (0.8, 0.03), (1, 0.03)], laton, lados=10)
P.torneado((-0.85, 1.27, -3.1), 0.26, [(0, 0.17), (1, 0.09)], pantalla, lados=14)
# ---- sala del fondo (x 8.8..14.27, z -8.12..-3.57): sala de arte con estatua
from piezas import importar_obj
P.alfombra((11.6, -5.85), 3.4, 3.6, 0.012, alf1)
P.cortina((13.82, -8.1), (13.82, -3.6), 0.0, 3.35, damasco, normal=(-1, 0), fondo=0.10)
P.cuadro((11.9, 1.8, -3.57), 2.40, 1.80, (0, -1), P.mat('m_cuadro_umbrella', f'{U}/re5/cuadro_umbrella.png'), P.mat('m_marco_oro', f'{U}/r101/EO_gakubuchi1.png'))          # segundo cuadro del emblema, en el muro lateral
P.caja((13.70, 3.25, -8.12), (14.27, 3.40, -3.57), madera_o, 0.5)          # galería de la cortina
P.caja((8.8, 3.25, -8.12), (13.75, 3.40, -7.98), madera_o, 0.5)          # cornisa del muro norte
# cuadro nuevo (muro norte): el emblema tallado en un pedestal, en la montaña nevada
cuadro_u = P.mat('m_cuadro_umbrella', f'{U}/re5/cuadro_umbrella.png'); oro = P.mat('m_marco_oro', f'{U}/r101/EO_gakubuchi1.png')
P.cuadro((11.9, 1.8, -8.12), 2.40, 1.80, (0, 1), cuadro_u, oro)
foto1 = P.mat('m_foto1', f'{U}/re5/re5_foto1.png')
P.quad(foto1, [(9.25, 1.45, -8.10), (9.95, 1.45, -8.10), (9.95, 1.97, -8.10), (9.25, 1.97, -8.10)], [[0, 0], [1, 0], [1, 1], [0, 1]])
# estatua de mármol (UC) sobre pedestal; colisión en eat_cajas (r111)
marmol = P.mat('m_marmol', f'{U}/re5/re5_yeso.png')
for SX, SZ, G in ((10.95, -5.85, 90), (12.95, -5.85, -90)):          # dos estatuas, una frente a otra
    P.caja((SX - 0.38, 0.0, SZ - 0.38), (SX + 0.38, 0.12, SZ + 0.38), marmol, 0.6)
    P.caja((SX - 0.29, 0.12, SZ - 0.29), (SX + 0.29, 0.80, SZ + 0.29), marmol, 0.6)
    P.caja((SX - 0.36, 0.80, SZ - 0.36), (SX + 0.36, 0.90, SZ + 0.36), marmol, 0.6)
    importar_obj(P, '/home/claude/re1gc/modelos/uc_estatua/props.obj', (SX, 0.90, SZ), giro=G, escala=0.95, prefijo='est')
# armario (RE4) contra el muro oeste del fondo, de frente a la sala; muro empapelado detrás (allí la colisión no tiene muro)
importar_obj(P, '/home/claude/re1gc/modelos/re4/o_et0500/et0500.obj', (9.22, 0.0, -5.94), giro=90, escala=1.0, prefijo='arm', tinte=(0.95, 0.78, 0.6))
# suelo y techo sobre los huecos que dejan los muebles en la colisión (allí no hay suelo de colisión: sala_mansion no los pone)
suelo_t = P.mat('pz_suelo', f'{U}/m111r5/cas_artesonado.png'); techo_t = P.mat('pz_techo', f'{U}/m111r5/cas_techo_cas.png')
for x0, x1, z0, z1 in ((-2.81, -1.71, -5.31, -4.21), (-3.0, -0.29, -3.41, -2.76), (-4.75, -1.0, -7.0, -6.5), (-4.75, -3.99, -6.51, -5.84),
                       (-4.76, -4.21, -8.27, -7.08), (8.8, 10.0, -7.0, -4.88), (13.82, 14.27, -8.27, -3.5)):
    P.quad(suelo_t, [(x0, 0.0, z0), (x0, 0.0, z1), (x1, 0.0, z1), (x1, 0.0, z0)], [[x0 / 1.4, z0 / 1.4], [x0 / 1.4, z1 / 1.4], [x1 / 1.4, z1 / 1.4], [x1 / 1.4, z0 / 1.4]])
    P.quad(techo_t, [(x0, 3.4, z0), (x1, 3.4, z0), (x1, 3.4, z1), (x0, 3.4, z1)], [[x0, z0], [x1, z0], [x1, z1], [x0, z1]])
papel_t = P.mat('pz_papel', f'{U}/m111r5/cas_papel.png')
P.quad(papel_t, [(-4.75, 0.9, -7.0), (-4.75, 0.9, -6.5), (-4.75, 3.38, -6.5), (-4.75, 3.38, -7.0)], [[-7.0 / 1.5, 0.9 / 1.5], [-6.5 / 1.5, 0.9 / 1.5], [-6.5 / 1.5, 3.38 / 1.5], [-7.0 / 1.5, 3.38 / 1.5]], dos=True)
zoc_t = P.mat('pz_zocalo', f'{U}/m111r5/cas_zocalo.png')
P.quad(zoc_t, [(8.805, 0.0, -4.85), (8.805, 0.0, -7.08), (8.805, 0.95, -7.08), (8.805, 0.95, -4.85)], [[0, 0], [2.26, 0], [2.26, 1], [0, 1]], dos=True)
P.quad(papel_t, [(8.805, 0.95, -4.85), (8.805, 0.95, -7.08), (8.805, 3.4, -7.08), (8.805, 3.4, -4.85)], [[0, 0.63], [1.43, 0.63], [1.43, 2.25], [0, 2.25]], dos=True)
cera = P.mat('m_cera', f'{U}/r112/r112_candl01.png')
LLAMAS = []
for cx, y0, cz in ((-2.32, 1.47, -6.75),):
    for dx, dz, yb in ((0.19, 0, y0), (-0.19, 0, y0), (0, 0.19, y0), (0, -0.19, y0), (0, 0, 1.58 + (y0 - 1.46))):
        P.cilindro((cx + dx, cz + dz), 0.018, yb, yb + 0.14, cera, lados=8); LLAMAS.append([cx + dx, yb + 0.15, cz + dz])
P.quad(papel_t, [(-4.755, 0.68, -6.52), (-4.755, 0.68, -5.84), (-4.755, 3.38, -5.84), (-4.755, 3.38, -6.52)], [[-6.52 / 1.5, 0.68 / 1.5], [-5.84 / 1.5, 0.68 / 1.5], [-5.84 / 1.5, 3.38 / 1.5], [-6.52 / 1.5, 3.38 / 1.5]], dos=True)
P.escribir('piezas')
json.dump({'intensidad': 0.55, 'llamas': LLAMAS, 'lamparas': [[10.9, 2.9, -4.7]], 'apliques': [[x + nx * 0.16, y + 0.05, z + nz * 0.16] for x, y, z, nx, nz in APL] + [[-4.47, 1.2, -7.65], [-0.85, 1.41, -3.1]]}, open(f'{sys.argv[1]}/luces_piezas.json', 'w'))
