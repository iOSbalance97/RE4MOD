"""vidrieras_galeria.py OUT: las cuatro vidrieras del pasillo de los cuadros (r117), diseño propio: retratos en vidrio
emplomado (celdas de Voronoi, plomo negro, vidrio con grano y luz por detrás), cada una con un color dominante para el
puzle de las luces: 1 ámbar (el joven), 2 rojo (el anciano), 3 violeta (la dama de la rosa), 4 azul verdoso (la niña)."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
OUT = sys.argv[1]; W, H = 256, 320
def regiones(dibujo):
    """dibujo(d) pinta índices de región (0 fondo) en una imagen L"""
    im = Image.new('L', (W, H), 0); dibujo(ImageDraw.Draw(im)); return np.asarray(im)
def vidriera(reg, pal, sem, ncel=150, lineas=()):
    rng = np.random.default_rng(sem)
    pts = np.c_[rng.uniform(0, W, ncel), rng.uniform(0, H, ncel)]
    # más celdas pequeñas dentro de la figura
    fig = np.argwhere(reg > 1)
    if len(fig): pts = np.r_[pts, fig[rng.integers(0, len(fig), 140)][:, ::-1] + rng.normal(0, 1, (140, 2))]
    yy, xx = np.mgrid[0:H, 0:W]
    d = (xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2
    cel = d.argmin(2)
    lab = cel * 16 + reg                     # una pieza de vidrio = celda x región
    lab = np.where(reg == 1, 1, lab)          # la cara en una sola pieza (solo el plomo de los rasgos)
    img = np.zeros((H, W, 3), np.float32)
    for v in np.unique(lab):
        m = lab == v; c = np.array(pal[1 if v == 1 else v % 16], np.float32)
        img[m] = c * rng.uniform(0.78, 1.12) + rng.normal(0, 6, 3)
    # grano del vidrio y luz por detrás (más clara en el centro)
    img *= (1 + 0.08 * gaussian_filter(rng.standard_normal((H, W)), 2))[..., None]
    img *= (0.75 + 0.35 * np.exp(-(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)))[..., None]
    plomo = (maximum_filter(lab, 3) != minimum_filter(lab, 3))
    pl = Image.fromarray((plomo * 255).astype(np.uint8)); d2 = ImageDraw.Draw(pl)
    for ln in lineas: d2.line(ln[0], fill=255, width=ln[1])
    plomo = np.asarray(pl.filter(ImageFilter.MaxFilter(3)), np.float32) / 255
    img = img * (1 - plomo[..., None]) + 12 * plomo[..., None]
    borde = np.zeros((H, W), bool); borde[:6] = borde[-6:] = True; borde[:, :6] = borde[:, -6:] = True
    img[borde] = 15
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
def busto(d, cx, cy, cara=1, pelo=2, ropa=3, pelo_largo=False, barba=False, extra=None):
    d.pieslice([cx - 95, cy + 70, cx + 95, cy + 280], 180, 360, fill=ropa)          # hombros
    d.rectangle([cx - 95, cy + 175, cx + 95, H], fill=ropa)
    if pelo_largo: d.ellipse([cx - 58, cy - 62, cx + 58, cy + 150], fill=pelo)
    d.ellipse([cx - 50, cy - 66, cx + 50, cy + 40], fill=pelo)
    d.rectangle([cx - 16, cy + 40, cx + 16, cy + 85], fill=cara)                   # cuello
    d.ellipse([cx - 37, cy - 42, cx + 37, cy + 58], fill=cara)
    if barba: d.chord([cx - 38, cy - 5, cx + 38, cy + 92], 0, 180, fill=pelo)
    if extra: extra(d)
def rasgos(cx, cy, w=3):          # ojos, cejas, nariz y boca en plomo
    return [([(cx - 24, cy - 6), (cx - 9, cy - 8)], w), ([(cx + 9, cy - 8), (cx + 24, cy - 6)], w),
            ([(cx - 20, cy + 3), (cx - 12, cy + 3)], w + 1), ([(cx + 12, cy + 3), (cx + 20, cy + 3)], w + 1),
            ([(cx, cy), (cx - 5, cy + 20), (cx + 2, cy + 22)], w), ([(cx - 11, cy + 34), (cx + 11, cy + 34)], w)]
cx, cy = 128, 120
P1 = {0: (215, 160, 40), 1: (240, 205, 150), 2: (110, 70, 30), 3: (120, 150, 70), 4: (230, 230, 200)}
r1 = regiones(lambda d: busto(d, cx, cy, extra=lambda d: d.ellipse([cx + 50, cy + 150, cx + 100, cy + 200], fill=4)))
vidriera(r1, P1, 1, lineas=rasgos(cx, cy)).save(f'{OUT}/vidriera_1.png')
P2 = {0: (185, 35, 30), 1: (235, 180, 150), 2: (215, 215, 205), 3: (90, 30, 60), 4: (200, 160, 60)}
r2 = regiones(lambda d: busto(d, cx, cy, barba=True, extra=lambda d: d.rectangle([cx + 70, cy + 40, cx + 80, H], fill=4)))
vidriera(r2, P2, 2, lineas=rasgos(cx, cy - 6)).save(f'{OUT}/vidriera_2.png')
P3 = {0: (120, 90, 150), 1: (235, 210, 195), 2: (45, 30, 30), 3: (60, 80, 160), 4: (200, 30, 40), 5: (60, 140, 60)}
def _r3(d):
    busto(d, cx, cy, pelo_largo=True)
    d.ellipse([cx - 30, cy + 170, cx + 10, cy + 210], fill=4); d.polygon([(cx - 10, cy + 205), (cx - 40, cy + 260), (cx - 30, cy + 262)], fill=5)
vidriera(regiones(_r3), P3, 3, lineas=rasgos(cx, cy)).save(f'{OUT}/vidriera_3.png')
P4 = {0: (40, 130, 140), 1: (240, 215, 190), 2: (150, 100, 50), 3: (225, 225, 230), 4: (170, 40, 70)}
def _r4(d):
    busto(d, cx, cy + 20, pelo_largo=True)
    d.polygon([(cx - 60, cy - 40), (cx - 30, cy - 70), (cx - 40, cy - 30)], fill=4)          # lazo
vidriera(regiones(_r4), P4, 4, lineas=rasgos(cx, cy + 20)).save(f'{OUT}/vidriera_4.png')
print('vidrieras 4')
