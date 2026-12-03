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
# tímpano de piedra sobre el marco (tapa los restos de la pintura troceada de UC y los huecos negros de las esquinas)
pie = P.mat('piedra_timpano_r106', '/home/claude/re1gc/salas_uc5/r106/yg_wall04__L10.png', 1.0)
P.quad(pie, [(-1.12, 7.955, -6.955), (1.12, 7.955, -6.955), (1.12, 8.53, -6.955), (-1.12, 8.53, -6.955)], [[0, 0], [2.24 / 1.5, 0], [2.24 / 1.5, 0.575 / 1.5], [0, 0.575 / 1.5]], dos=False)
P.caja((-1.14, 7.93, -6.99), (1.14, 7.975, -6.94), m, 0.3)          # junquillo dorado entre el marco y el tímpano
P.geo.pop(dummy); P.tex.pop(dummy); P.escribir()
