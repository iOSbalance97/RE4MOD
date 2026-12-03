"""colision_r10b.py: colisión del patio (r10b) con el jardín de la máscara transitable.
Parte de salas/r10b/colision_orig.obj (la del remake de fans) y:
 - abre el hueco de la verja en el muro z -12.1 (x -3.95..-2.13): ahora es una puerta de verja abierta que se cruza
   andando (antes era la puerta a la galería r117);
 - cierra el jardín con prismas delgados: fachada de la galería (z -9.4), testero de la galería junto al parterre
   (x -5.8) y la tapia baja entre el parterre y el jardín;
Escribe salas/r10b/colision.obj (lo usan sala_mansion, el relleno y re4room/eat_columnas)."""
import os, shutil
import numpy as np
S = '/home/claude/re1gc/salas/r10b'
if not os.path.exists(f'{S}/colision_orig.obj'): shutil.copy(f'{S}/colision.obj', f'{S}/colision_orig.obj')
V = []; F = []
for l in open(f'{S}/colision_orig.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('f '): F.append([int(t.split('/')[0]) - 1 for t in l.split()[1:4]])
V = np.array(V); T = [V[f] for f in F]
def es_muro_verja(t):
    c = t.mean(0); n = np.cross(t[1] - t[0], t[2] - t[0])
    return abs(n[1]) < 1e-3 and abs(c[2] + 12.1) < 0.05 and t[:, 0].min() < -4.2 and t[:, 0].max() > 1.0
nuevo = [t for t in T if not es_muro_verja(t)]
quitados = len(T) - len(nuevo)
def muro(x0, x1, z, y0=9.0, y1=19.0, nz=-1.0):
    a, b, c, d = [x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]
    q = [np.array([a, b, c]), np.array([a, c, d])]
    if nz < 0: q = [t[::-1] for t in q]          # misma cara que el muro original (normal -z)
    return q
for x0, x1 in ((-4.29, -3.95), (-2.13, 1.09)): nuevo += muro(x0, x1, -12.1)          # el muro original, con el hueco
def prisma(x0, x1, z0, z1, y0=9.0, y1=19.0):
    p = lambda x, y, z: np.array([x, y, z], float)
    caras = [((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))]
    out = []
    for (ax, az), (bx, bz) in caras:          # caras hacia fuera
        A, B, C, D = p(ax, y0, az), p(bx, y0, bz), p(bx, y1, bz), p(ax, y1, az)
        out += [np.array([A, C, B]), np.array([A, D, C])]
    return out
PRISMAS = [(-5.82, -0.78, -9.46, -9.34),          # fachada sur de la galería
           (-5.86, -5.74, -9.40, -8.45),          # testero de la galería hacia el parterre
           (-6.66, -6.36, -10.26, -9.98), (-6.40, -6.10, -10.00, -9.72), (-6.14, -5.80, -9.74, -9.40)]          # tapia (en diente de sierra)
for pr in PRISMAS: nuevo += prisma(*pr)
with open(f'{S}/colision.obj', 'w') as f:
    for t in nuevo:
        for v in t: f.write(f'v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n')
    for k in range(len(nuevo)): f.write(f'f {3*k+1} {3*k+2} {3*k+3}\n')
print('colisión r10b:', len(T), '->', len(nuevo), 'triángulos; muro de la verja partido', quitados)
