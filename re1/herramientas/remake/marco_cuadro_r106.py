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
# sobre el paño, el medallón de la Virgen de la sala de los pinchos del castillo (r212_01_040, girado 180°): óvalo
# con su marco dorado, como un abanico de triángulos (sin transparencias)
from PIL import Image as _Iv
import numpy as _np
_v = _Iv.open('/home/claude/re1gc/castillo/r212_01_040.png').convert('RGB').rotate(180).crop((4, 110, 252, 410))
_v.save('/home/claude/re1gc/modelos/virgen_r106.png')
vm = P.mat('virgen_medallon_r106', '/home/claude/re1gc/modelos/virgen_r106.png', 1.0)
_cy, _ry, _rx, _z = 8.90, 0.84, 0.84 * 124 / 150, -6.912
_n = 32
for _k in range(_n):
    _a0, _a1 = 2 * _np.pi * _k / _n, 2 * _np.pi * (_k + 1) / _n
    _p = [(0.0, _cy, _z), (_rx * _np.cos(_a0), _cy + _ry * _np.sin(_a0), _z), (_rx * _np.cos(_a1), _cy + _ry * _np.sin(_a1), _z)]
    _uv = [[0.5, 0.5], [0.5 + 0.5 * _np.cos(_a0), 0.5 + 0.5 * _np.sin(_a0)], [0.5 + 0.5 * _np.cos(_a1), 0.5 + 0.5 * _np.sin(_a1)]]
    P.tri(vm, _p, _uv, dos=False)
# a los lados de la Virgen, un emblema propio tallado en el yeso, sin color (tex/emblema_yeso.py): tríptico
import subprocess as _sp
_sp.run(['python3', '/home/claude/re1gc/work/tex/emblema_yeso.py', '/home/claude/re1gc/salas_uc5/r106/yg_wall04__L10.png', '/home/claude/re1gc/modelos/emblema_r106.png'], check=True)
em = P.mat('emblema_yeso_r106', '/home/claude/re1gc/modelos/emblema_r106.png', 1.0)
for _sx in (-1.18, 1.18):
    for _k in range(_n):
        _a0, _a1 = 2 * _np.pi * _k / _n, 2 * _np.pi * (_k + 1) / _n; _r = 0.33
        P.tri(em, [(_sx, _cy, _z), (_sx + _r * _np.cos(_a0), _cy + _r * _np.sin(_a0), _z), (_sx + _r * _np.cos(_a1), _cy + _r * _np.sin(_a1), _z)],
              [[0.5, 0.5], [0.5 + 0.485 * _np.cos(_a0), 0.5 + 0.485 * _np.sin(_a0)], [0.5 + 0.485 * _np.cos(_a1), 0.5 + 0.485 * _np.sin(_a1)]], dos=False)
P.geo.pop(dummy); P.tex.pop(dummy); P.escribir()
