"""cuadros_galeria.py OUT: los ocho cuadros de la galería (r117), diseño propio al óleo oscuro. Siguen la lógica del
puzle (las edades de la vida, de la cuna a la muerte) con un objeto-símbolo por edad, fácil de leer en la penumbra:
 1 cuna (recién nacido) 2 sonajero (bebé) 3 peonza y aro (niño) 4 libro y pluma (joven) 5 espada y laurel (adulto)
 6 reloj de arena a medias (madurez) 7 bastón y anteojos (anciano) 8 calavera con un cuervo (el final)"""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter
OUT = sys.argv[1]; W, H = 256, 320; rng = np.random.default_rng(3)
def fondo(c0, c1):
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    luz = np.exp(-(((xx - 0.38) / 0.55) ** 2 + ((yy - 0.35) / 0.6) ** 2))
    t = luz[..., None]; img = np.array(c0) * (1 - t) + np.array(c1) * t
    img *= (1 + 0.10 * gaussian_filter(rng.standard_normal((H, W)), 6)[..., None] * 3)
    pinc = gaussian_filter(rng.standard_normal((H, W)), (1, 5))          # pinceladas horizontales
    return img * (1 + 0.05 * pinc[..., None])
def volumen(img, mask, col, luzdir=(-0.6, -0.8), brillo=1.0):
    m = np.asarray(mask, np.float32) / 255; d = distance_transform_edt(m > 0.5); d = gaussian_filter(np.minimum(d, 14) / 14, 1.5)
    gy, gx = np.gradient(d); sh = np.clip(0.55 + 0.45 * d + (gx * luzdir[0] + gy * luzdir[1]) * -6, 0.15, 1.3) * brillo
    c = np.array(col)[None, None] * sh[..., None]
    m3 = gaussian_filter(m, 0.7)[..., None]
    return img * (1 - m3) + c * m3
def capa(): im = Image.new('L', (W, H), 0); return im, ImageDraw.Draw(im)
def sombra(img, mask, dx=6, dy=8):
    m = gaussian_filter(np.asarray(mask, np.float32) / 255, 6); m = np.roll(np.roll(m, dy, 0), dx, 1)
    return img * (1 - 0.6 * m[..., None])
def acabado(img):
    img = img * (np.array([1.0, 0.93, 0.78]))          # barniz amarillento
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    img *= np.clip(1.15 - 0.9 * (((xx - 0.5) / 0.7) ** 2 + ((yy - 0.45) / 0.75) ** 2), 0.25, 1)[..., None]
    cr = np.zeros((H, W))          # craquelado
    for _ in range(45):
        y, x = rng.uniform(0, H), rng.uniform(0, W); a = rng.uniform(0, np.pi * 2)
        for _ in range(int(rng.integers(10, 40))):
            a += rng.normal(0, 0.5); y += np.sin(a); x += np.cos(a)
            if 0 <= y < H and 0 <= x < W: cr[int(y), int(x)] = 1
    img *= (1 - 0.16 * cr[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
def mesa(img, y=238):          # repisa/mesa de madera oscura donde descansa el objeto
    m, d = capa(); d.rectangle([0, y, W, H], fill=255); img = volumen(img, m, (70, 45, 28), brillo=0.8)
    m2, d2 = capa(); d2.rectangle([0, y, W, y + 4], fill=255); return volumen(img, m2, (120, 85, 55))
cuadros = {}
# 1 cuna
img = fondo((22, 16, 12), (95, 70, 45)); img = mesa(img)
m, d = capa(); d.chord([48, 120, 208, 250], 0, 180, fill=255); d.rectangle([48, 150, 208, 186], fill=255)
d.pieslice([44, 104, 136, 196], 180, 270, fill=255)          # capota
img = sombra(img, m); img = volumen(img, m, (150, 105, 62))
m2, d2 = capa(); d2.arc([40, 222, 216, 262], 200, 340, fill=255, width=7); img = volumen(img, m2, (120, 80, 45))
m3, d3 = capa(); d3.ellipse([60, 140, 200, 168], fill=255); img = volumen(img, m3, (225, 215, 195))          # sábana
cuadros[1] = acabado(img)
# 2 sonajero
img = fondo((18, 18, 22), (85, 80, 70)); img = mesa(img)
m, d = capa(); d.ellipse([88, 70, 170, 150], fill=255); d.rectangle([123, 145, 135, 232], fill=255); d.ellipse([112, 222, 146, 244], fill=255)
img = sombra(img, m); img = volumen(img, m, (200, 165, 90))
m2, d2 = capa()
for a in np.linspace(0, 2 * np.pi, 9)[:-1]: d2.ellipse([129 + 40 * np.cos(a) - 7, 110 + 40 * np.sin(a) - 7, 129 + 40 * np.cos(a) + 7, 110 + 40 * np.sin(a) + 7], fill=255)
img = volumen(img, m2, (230, 200, 120)); m3, d3 = capa(); d3.polygon([(129, 150), (110, 168), (148, 168)], fill=255); img = volumen(img, m3, (170, 40, 40))
cuadros[2] = acabado(img)
# 3 peonza y aro
img = fondo((20, 15, 12), (100, 78, 55)); img = mesa(img)
m, d = capa(); d.polygon([(120, 236), (70, 170), (90, 140), (150, 140), (170, 170)], fill=255); d.rectangle([115, 112, 125, 142], fill=255)
img = sombra(img, m); img = volumen(img, m, (160, 50, 35))
mb, db = capa(); db.rectangle([70, 160, 170, 168], fill=255); img = volumen(img, mb, (220, 190, 110))
m2, d2 = capa(); d2.ellipse([150, 120, 238, 240], outline=255, width=8); img = volumen(img, m2, (150, 110, 70))
cuadros[3] = acabado(img)
# 4 libro y pluma
img = fondo((15, 15, 18), (90, 85, 72)); img = mesa(img)
m, d = capa(); d.polygon([(40, 236), (128, 218), (216, 236), (216, 226), (128, 206), (40, 226)], fill=255)
img = sombra(img, m); img = volumen(img, m, (90, 40, 30))
m2, d2 = capa(); d2.polygon([(46, 224), (128, 170), (128, 206)], fill=255); d2.polygon([(210, 224), (128, 170), (128, 206)], fill=255)
img = volumen(img, m2, (225, 210, 175))
m3, d3 = capa(); d3.polygon([(150, 200), (200, 60), (214, 70), (158, 204)], fill=255); img = volumen(img, m3, (235, 230, 220))
cuadros[4] = acabado(img)
# 5 espada y laurel
img = fondo((20, 16, 14), (105, 92, 75)); img = mesa(img)
m, d = capa(); d.polygon([(122, 40), (134, 40), (136, 205), (128, 222), (120, 205)], fill=255); d.rectangle([92, 200, 164, 212], fill=255); d.rectangle([123, 212, 133, 240], fill=255)
img = sombra(img, m); img = volumen(img, m, (190, 190, 200))
m2, d2 = capa()
for k in range(9):
    for s in (-1, 1):
        cx, cy = 128 + s * (48 - k * 2), 80 + k * 16; d2.ellipse([cx - 9, cy - 5, cx + 9, cy + 5], fill=255)
img = volumen(img, m2, (70, 110, 45))
cuadros[5] = acabado(img)
# 6 reloj de arena a medias
img = fondo((16, 14, 12), (95, 80, 60)); img = mesa(img)
m, d = capa(); d.rectangle([78, 56, 178, 68], fill=255); d.rectangle([78, 224, 178, 236], fill=255)
for x in (84, 166): d.rectangle([x, 68, x + 6, 224], fill=255)
img = sombra(img, m); img = volumen(img, m, (110, 70, 40))
mg, dg = capa(); dg.polygon([(98, 70), (158, 70), (130, 146), (158, 222), (98, 222), (126, 146)], fill=255); img = volumen(img, mg, (150, 160, 160), brillo=0.7)
ma, da = capa(); da.polygon([(112, 110), (144, 110), (130, 146), (126, 146)], fill=255); da.polygon([(110, 222), (146, 222), (128, 186)], fill=255); da.line([(128, 146), (128, 210)], fill=255, width=2)
img = volumen(img, ma, (210, 175, 110)); cuadros[6] = acabado(img)
# 7 bastón y anteojos
img = fondo((14, 13, 12), (80, 70, 58)); img = mesa(img)
m, d = capa(); d.line([(80, 236), (170, 70)], fill=255, width=10); d.arc([150, 46, 210, 100], 180, 360, fill=255, width=10)
img = sombra(img, m); img = volumen(img, m, (95, 60, 35))
m2, d2 = capa(); d2.ellipse([120, 214, 152, 236], outline=255, width=3); d2.ellipse([158, 214, 190, 236], outline=255, width=3); d2.line([(152, 222), (158, 222)], fill=255, width=3)
img = volumen(img, m2, (200, 180, 120)); cuadros[7] = acabado(img)
# 8 calavera con un cuervo
img = fondo((10, 10, 12), (60, 55, 50)); img = mesa(img)
m, d = capa(); d.ellipse([70, 130, 170, 220], fill=255); d.rectangle([92, 200, 150, 236], fill=255)
img = sombra(img, m); img = volumen(img, m, (215, 205, 180))
mo, do = capa(); do.ellipse([90, 165, 114, 190], fill=255); do.ellipse([126, 165, 150, 190], fill=255); do.polygon([(120, 196), (114, 208), (126, 208)], fill=255)
for x in range(98, 148, 9): do.rectangle([x, 220, x + 5, 234], fill=255)
img = volumen(img, mo, (25, 20, 18))
mc, dc = capa(); dc.ellipse([128, 92, 196, 136], fill=255); dc.ellipse([170, 72, 200, 100], fill=255); dc.polygon([(196, 82), (222, 88), (196, 94)], fill=255)
dc.polygon([(130, 112), (88, 130), (132, 124)], fill=255); dc.line([(150, 132), (146, 142)], fill=255, width=3); dc.line([(166, 132), (168, 142)], fill=255, width=3)
img = volumen(img, mc, (30, 30, 38)); cuadros[8] = acabado(img)
for k, im in cuadros.items(): im.save(f'{OUT}/galeria_cuadro_{k}.png')
print('cuadros', len(cuadros))
