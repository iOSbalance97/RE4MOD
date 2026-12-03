"""cuadro-puerta del vestíbulo (r106) al patio: lienzo plano propio con la pintura de UC (el de UC iba troceado en
piezas a tres fondos para la animación y se veía duplicado y con picos) y marco dorado continuo ajustado entre las
dos vidrieras; la parte de arriba del lienzo queda bajo la cornisa de piedra, así que se recorta el cielo, sin estirar."""
import sys, shutil; sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
P = Piezas('/home/claude/re1gc/modelos/marco_r106')
X0, X1, Y0, Y1, Z = -1.05, 1.05, 5.66, 7.90, -7.12
# la hoja de la puerta va dibujada en el lienzo (junta, bisagras y pomo): tex/puerta_en_cuadro.py
import subprocess, os
os.makedirs(P.dir if hasattr(P, 'dir') else '/home/claude/re1gc/modelos/marco_r106', exist_ok=True)
subprocess.run(['python3', '/home/claude/re1gc/work/tex/puerta_en_cuadro.py', '/home/claude/re1gc/salas_uc5/r106/yg_portrate01__L14.png',
                '/home/claude/re1gc/modelos/puerta_cuadro_r106.png'], check=True)
lz = P.mat('cuadro_puerta_r106', '/home/claude/re1gc/modelos/puerta_cuadro_r106.png', 1.0)
v1 = (Y1 - Y0) / 2.71          # la pintura de UC ocupaba 2.71 m de alto para v 0..1
P.quad(lz, [(X0, Y0, Z), (X1, Y0, Z), (X1, Y1, Z), (X0, Y1, Z)], [[0, 0], [1, 0], [1, v1], [0, v1]], dos=False)
m = P.mat('m_oro', '/home/claude/uc/m/re5/marco_cuadro_tira.png', 0.8)
dummy = P.mat('nada', '/home/claude/uc/m/re5/marco_cuadro_tira.png')
P.cuadro((0.0, (Y0 + Y1) / 2, Z - 0.05), X1 - X0, Y1 - Y0, (0, 1), dummy, m, marco=0.06, hondo=0.04)
# encima del cuadro: el paño de mármol con las esquinas talladas (yg_wall05) que había a los lados, ahora de lado a
# lado, delante de los restos de la pintura troceada de UC (los cubre sin dejar hueco)
w5 = P.mat('marmol_sobre_cuadro_r106', '/home/claude/re1gc/salas_uc5/r106/yg_wall05__L14.png', 1.0)
P.quad(w5, [(-1.59, 7.96, -6.93), (1.59, 7.96, -6.93), (1.59, 8.51, -6.93), (-1.59, 8.51, -6.93)],
       [[0, 0.026], [1, 0.026], [1, 0.3158], [0, 0.3158]], dos=False)
P.geo.pop(dummy); P.tex.pop(dummy); P.escribir()
