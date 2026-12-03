"""desde_referencias.py: texturas a partir de las imágenes de referencia que pasó el usuario (refs/, fuera del repo):
- querubin_usuario.png -> relieve_angel.png: el querubín de mármol, girado para que la flecha baje vertical y con su
  punta justo encima del medallón (x 1.0, y 1.30 m del panel de 2.0 x 4.0), sobre fondo de mármol de la propia imagen,
  con el listel del medio punto alrededor.
- caras_usuario.jpg -> rostro_1..4.png + rostro_k_h.npy: las cuatro caras, recortadas con su óvalo; el mapa de alturas
  sale de la luz de la foto (claro = sale, oscuro = hueco) y desplaza la malla de cada cara en la cripta."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
REF = '/home/claude/re1gc/refs'; OUT = '/home/claude/uc/m/m10b'
# ---------------- querubín
q = Image.open(f'{REF}/querubin_usuario.png').convert('RGB')
W, H = q.size
cola, punta = np.array([385.0, 425.0]), np.array([160.0, 1185.0])          # astil de la flecha en la imagen
v = punta - cola; ang = np.degrees(np.arctan2(-v[0], v[1]))               # giro para dejarla vertical hacia abajo
qr = q.rotate(ang, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0))
# dónde queda la punta tras el giro: se gira también una marca en la punta y se busca
_mk = Image.new('L', q.size, 0); ImageDraw.Draw(_mk).ellipse([punta[0] - 6, punta[1] - 6, punta[0] + 6, punta[1] + 6], fill=255)
_mk = np.asarray(_mk.rotate(ang, resample=Image.BILINEAR, expand=True, fillcolor=0), np.float32)
_yy, _xx = np.nonzero(_mk > 100); pr = np.array([_xx.mean(), _yy.mean()])
mask = Image.new('L', q.size, 255).rotate(ang, resample=Image.BICUBIC, expand=True, fillcolor=0)
K = 256; PW, PH = 2 * K, 4 * K
esc = 0.80 * PW / W          # el querubín entero dentro del panel
qs = qr.resize((int(qr.size[0] * esc), int(qr.size[1] * esc)), Image.LANCZOS); ms = mask.resize(qs.size, Image.LANCZOS)
ms = ms.filter(ImageFilter.MinFilter(91)).filter(ImageFilter.GaussianBlur(34))          # borde muy difuminado: se funde con el mármol del fondo
# fondo: mármol de una zona lisa de la imagen, en espejo para cubrir el panel sin costuras
liso = np.asarray(q.crop((880, 900, 1240, 1240)), np.float32)
t = np.concatenate([liso, liso[:, ::-1]], 1); t = np.concatenate([t, t[::-1]], 0)
fondo = np.tile(t, (PH // t.shape[0] + 1, PW // t.shape[1] + 1, 1))[:PH, :PW]
panel = Image.fromarray(fondo.astype(np.uint8))
# el medallón va donde cae la punta: el querubín se centra en el panel y la punta marca el sitio del medallón
cx_img = qs.size[0] / 2; dst = np.array([PW / 2 - cx_img, PH - 1.30 * K - pr[1] * esc])
punta_m = ((dst[0] + pr[0] * esc) / K, 1.30)
import json; json.dump({'medallon_x': round(punta_m[0], 3), 'medallon_y': round(punta_m[1] - 0.30, 3)}, open(f'{OUT}/relieve_angel.json', 'w'))
panel.paste(qs, (int(dst[0]), int(dst[1])), ms)
p = np.asarray(panel, np.float32)
# listel del medio punto y fondo rehundido (sombra fina en el borde interior), fuera: piedra del monumento
yy, xx = np.mgrid[0:PH, 0:PW]; Y = (PH - yy) / K; X = xx / K
dist = np.where(Y > 3.0, 0.92 - np.hypot(X - 1.0, Y - 3.0), np.minimum(np.minimum(X - 0.08, 1.92 - X), Y - 0.08))
listel = (dist < 0.0) & (dist > -0.08)
p[listel] = p[listel] * 1.08
p[(dist >= 0) & (dist < 0.025)] *= 0.62
fuera = dist <= -0.08
p[fuera] = p[fuera] * 0.78
Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).save(f'{OUT}/relieve_angel.png')
print('relieve_angel.png: giro', round(ang, 1), 'punta (m)', np.round(punta_m, 2))
# ---------------- caras
c = Image.open(f'{REF}/caras_usuario.jpg').convert('RGB')
CAJAS = [(40, 105, 350, 580), (375, 105, 672, 580), (700, 105, 1000, 580), (1026, 105, 1336, 580)]
for k, (x0, y0, x1, y1) in enumerate(CAJAS, 1):
    im = c.crop((x0, y0, x1, y1)).resize((256, 384), Image.LANCZOS)
    a_ = np.asarray(im, np.float32)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([6, 6, 250, 378], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    L = a_.mean(2) / 255
    h = gaussian_filter(L, 3) * m
    h = (h - h[m > 0.5].min()) / (np.ptp(h[m > 0.5]) + 1e-6) * m
    Image.fromarray(np.clip(a_ * (0.25 + 0.75 * m[..., None]), 0, 255).astype(np.uint8)).save(f'{OUT}/rostro_{k}.png')
    np.save(f'{OUT}/rostro_{k}_h.npy', np.clip(h, 0, 1).astype(np.float32))
print('rostro_1..4')
