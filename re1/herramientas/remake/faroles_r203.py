"""faroles_r203.py: farolillos de pared muy tenues a lo largo de la terraza oeste (r203, modelo de UC)"""
import sys, json
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
U = '/home/claude/uc/m/r111'
P = Piezas(sys.argv[1])
hierro = P.mat('r111_rust_c', f'{U}/r111_rust_c.png'); faro = P.mat('r111_glass_01_light', f'{U}/r111_glass_01_light.png')
L = []
from piezas import antorcha_re4
def farol(x, z, nx, nz, y=5.9):
    """antorcha de pared con jaula del castillo de RE4"""
    L.append(antorcha_re4(P, x, y, z, nx, nz, 2.2))
for x, z in ((-3.0, 0.6), (-8.0, 0.54), (-13.5, 0.46), (-18.5, 0.40)): farol(x, z, 0, 1)
for x, z in ((-19.96, -3.0), (-20.13, -5.5)): farol(x, z, -1, 0)
P.escribir('faroles')
json.dump(L, open(f'{sys.argv[1]}/puntos.json', 'w'))
