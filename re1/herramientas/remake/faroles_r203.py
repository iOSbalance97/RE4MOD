"""faroles_r203.py: farolillos de pared muy tenues a lo largo de la terraza oeste (r203, modelo de UC)"""
import sys, json
sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
U = '/home/claude/uc/m/r111'
P = Piezas(sys.argv[1])
hierro = P.mat('r111_rust_c', f'{U}/r111_rust_c.png'); faro = P.mat('r111_glass_01_light', f'{U}/r111_glass_01_light.png')
L = []
def farol(x, z, nx, nz, y=6.15):
    """brazo de hierro desde la pared (x, z) hacia (nx, nz) y farolillo colgado"""
    ax, az = x + nx * 0.32, z + nz * 0.32
    P.caja((min(x, x + nx * 0.03) - 0.07 * abs(nz) - 0.02 * abs(nx), y - 0.12, min(z, z + nz * 0.03) - 0.07 * abs(nx) - 0.02 * abs(nz)),
           (max(x, x + nx * 0.03) + 0.07 * abs(nz) + 0.02 * abs(nx), y + 0.12, max(z, z + nz * 0.03) + 0.07 * abs(nx) + 0.02 * abs(nz)), hierro, 0.2)
    P.caja((min(x, ax) - 0.015, y + 0.05, min(z, az) - 0.015), (max(x, ax) + 0.015, y + 0.08, max(z, az) + 0.015), hierro, 0.2)
    P.cilindro((ax, az), 0.01, y - 0.08, y + 0.06, hierro, lados=6, tapa=False)
    P.torneado((ax, y - 0.42, az), 0.08, [(0, 0.03), (1, 0.09)], hierro, lados=6)
    P.torneado((ax, y - 0.34, az), 0.22, [(0, 0.07), (0.85, 0.08), (1, 0.04)], faro, lados=6)
    P.torneado((ax, y - 0.13, az), 0.07, [(0, 0.1), (1, 0.02)], hierro, lados=6)
    L.append([ax, y - 0.25, az])
for x, z in ((-3.0, 0.6), (-8.0, 0.54), (-13.5, 0.46), (-18.5, 0.40)): farol(x, z, 0, 1)
for x, z in ((-19.96, -3.0), (-20.13, -5.5)): farol(x, z, -1, 0)
P.escribir('faroles')
json.dump(L, open(f'{sys.argv[1]}/puntos.json', 'w'))
