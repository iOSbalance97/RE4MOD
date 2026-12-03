"""cuadro-puerta del vestíbulo (r106) al patio: lienzo plano propio con la pintura de UC (el de UC iba troceado en
piezas a tres fondos para la animación y se veía duplicado y con picos) y marco dorado continuo ajustado entre las
dos vidrieras; la parte de arriba del lienzo queda bajo la cornisa de piedra, así que se recorta el cielo, sin estirar."""
import sys, shutil; sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
P = Piezas('/home/claude/re1gc/modelos/marco_r106')
X0, X1, Y0, Y1, Z = -1.05, 1.05, 5.66, 7.90, -7.12
lz = P.mat('cuadro_puerta_r106', '/home/claude/re1gc/salas_uc5/r106/yg_portrate01__L14.png', 1.0)
v1 = (Y1 - Y0) / 2.71          # la pintura de UC ocupaba 2.71 m de alto para v 0..1
P.quad(lz, [(X0, Y0, Z), (X1, Y0, Z), (X1, Y1, Z), (X0, Y1, Z)], [[0, 0], [1, 0], [1, v1], [0, v1]], dos=False)
m = P.mat('m_oro', '/home/claude/uc/m/re5/marco_cuadro_tira.png', 0.8)
dummy = P.mat('nada', '/home/claude/uc/m/re5/marco_cuadro_tira.png')
P.cuadro((0.0, (Y0 + Y1) / 2, Z - 0.05), X1 - X0, Y1 - Y0, (0, 1), dummy, m, marco=0.06, hondo=0.04)
# contorno de puerta: entablamento de madera tallada sobre el cuadro (friso, cornisa y ménsulas), jambas talladas a
# los lados del marco dorado, umbral de piedra y tirador de bronce: que se lea como una puerta, no solo un cuadro
mj = P.mat('puerta_jamba_r106', '/home/claude/uc/m/re5/marco_perfil.png', 0.55)
md = P.mat('puerta_cornisa_r106', '/home/claude/uc/m/re5/marco_cornisa.png', 0.55)
mad = P.mat('puerta_madera_r106', '/home/claude/uc/m/re5/madera_castillo_osc.png', 0.6)
pie = P.mat('piedra_umbral_r106', '/home/claude/re1gc/salas_uc5/r106/yg_wall04__L10.png', 0.9)
ZF = -6.90
# friso del entablamento
P.quad(md, [(-1.24, 7.93, ZF), (1.24, 7.93, ZF), (1.24, 8.28, ZF), (-1.24, 8.28, ZF)], [[0, 0], [5, 0], [5, 1], [0, 1]], dos=False)
P.caja((-1.24, 7.93, -7.2), (1.24, 8.28, ZF - 0.002), mad, 0.4)          # cuerpo (cierra por detrás y por los lados)
P.caja((-1.32, 8.28, -7.2), (1.32, 8.36, ZF + 0.08), mad, 0.3)          # cornisa
P.caja((-1.36, 8.36, -7.2), (1.36, 8.40, ZF + 0.11), mad, 0.3)
P.caja((-1.22, 7.88, -7.2), (1.22, 7.93, ZF + 0.03), mad, 0.3)          # filete bajo el friso
for sx in (-1, 1):          # ménsulas talladas en los extremos y jambas a los lados del lienzo
    P.caja((sx * 1.17 - 0.07, 7.62, ZF - 0.02), (sx * 1.17 + 0.07, 7.93, ZF + 0.07), md, 0.2)
    x0, x1 = (-1.17, -1.10) if sx < 0 else (1.10, 1.17)
    P.quad(mj, [(x0, 5.58, ZF - 0.08), (x1, 5.58, ZF - 0.08), (x1, 7.88, ZF - 0.08), (x0, 7.88, ZF - 0.08)], [[0, 0], [1, 0], [1, 2.3 / 0.56], [0, 2.3 / 0.56]], dos=False)
# umbral de piedra
P.caja((-1.24, 5.5, -7.2), (1.24, 5.6, ZF - 0.02), pie, 0.4)
# tirador de bronce en el marco (lado derecho, a la altura de la mano)
oro = m
P.caja((0.93, 6.45, -7.10), (0.97, 6.75, -7.04), oro, 0.1)
P.torneado((0.95, 6.52, -7.03), 0.12, [(0, 0.035), (0.5, 0.045), (1, 0.035)], oro, lados=8)
P.geo.pop(dummy); P.tex.pop(dummy); P.escribir()
