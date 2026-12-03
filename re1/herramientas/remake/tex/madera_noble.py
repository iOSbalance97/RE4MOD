"""madera_noble.py: madera de nogal pulida, sin costuras (vetas a lo largo de x), para encimeras, marcos y molduras"""
import numpy as np
from PIL import Image, ImageFilter
def ruido(w, h, seed, cx, cy):          # ruido periódico (sin costuras) sumando senos de frecuencias enteras
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    a = np.zeros((h, w))
    for k in range(40):
        fx = r.integers(0, cx + 1); fy = r.integers(1, cy + 1); ph = r.uniform(0, 2 * np.pi)
        a += np.sin(2 * np.pi * (fx * xx + fy * yy) + ph) / (1 + 0.3 * (fx + fy))
    return (a - a.min()) / (a.max() - a.min())
def madera(w, h, seed, base, oscuro, tablas=0):
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    d = ruido(w, h, seed, 2, 3) * 0.12
    vet = np.sin(2 * np.pi * (yy * 26 + d * 9 + 0.6 * ruido(w, h, seed + 1, 1, 2))) * 0.5 + 0.5
    vet = vet ** 3
    fino = ruido(w, h, seed + 2, 6, 60)
    poro = np.random.default_rng(seed + 3).random((h, w)); poro = np.asarray(Image.fromarray((poro * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(0)), float) / 255
    t = 0.55 + 0.25 * (1 - vet) + 0.12 * fino + 0.05 * (poro - 0.5)
    if tablas:
        for k in range(tablas): t[int(h * k / tablas)] *= 0.35
    c = np.array(base)[None, None, :] * t[..., None] + np.array(oscuro)[None, None, :] * (1 - t[..., None])
    brillo = 0.08 * np.exp(-((yy - 0.35) ** 2) / 0.02)[..., None]          # barniz
    return Image.fromarray(np.clip((c + brillo) * 255, 0, 255).astype(np.uint8))
O = '/home/claude/uc/m/re5/'
madera(256, 256, 4, (0.46, 0.30, 0.18), (0.16, 0.09, 0.05)).save(O + 'madera_noble.png')
madera(256, 256, 9, (0.36, 0.22, 0.13), (0.10, 0.06, 0.03)).save(O + 'madera_noble_osc.png')
# moldura: madera oscura con dos junquillos (para listel y marcos)
im = np.asarray(madera(256, 64, 7, (0.38, 0.24, 0.14), (0.11, 0.06, 0.035)), float)
for y0, y1, f in ((0, 6, 1.25), (6, 9, 0.6), (26, 34, 1.2), (34, 37, 0.55), (55, 58, 0.6), (58, 64, 1.25)): im[y0:y1] *= f
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(O + 'moldura_noble.png')
