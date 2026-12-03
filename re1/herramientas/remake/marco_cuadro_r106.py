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
# encima del cuadro, hasta la viga: paño liso del color de las paredes del vestíbulo (yeso yg_wall04)
w4 = P.mat('pared_sobre_cuadro_r106', '/home/claude/re1gc/salas_uc5/r106/yg_wall04__L10.png', 1.0)
P.quad(w4, [(-1.62, 7.96, -6.92), (1.62, 7.96, -6.92), (1.62, 9.85, -6.92), (-1.62, 9.85, -6.92)],
       [[0, 0.30], [1.6, 0.30], [1.6, 0.70], [0, 0.70]], dos=False)          # solo la parte lisa del yeso
P.geo.pop(dummy); P.tex.pop(dummy); P.escribir()
