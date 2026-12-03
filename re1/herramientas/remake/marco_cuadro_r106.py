"""marco dorado propio para el cuadro-puerta del vestíbulo (r106) al patio: al quitar la madera que tapaba el paso se
iba también el marco de los lados; moldura dorada continua (piezas.cuadro sin lienzo) alrededor del lienzo de UC"""
import sys; sys.path.insert(0, '/home/claude/re1gc/work')
from piezas import Piezas
P = Piezas('/home/claude/re1gc/modelos/marco_r106')
lz = P.mat('nada', '/home/claude/uc/m/re5/marco_cuadro_tira.png'); m = P.mat('m_oro', '/home/claude/uc/m/re5/marco_cuadro_tira.png', 0.8)
P.cuadro((0.0, 7.035, -7.17), 2.10, 2.71, (0, 1), lz, m, marco=0.13, hondo=0.04)
P.geo.pop(lz); P.tex.pop(lz); P.escribir()
