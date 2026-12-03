"""galeria_tex.py OUT: texturas propias del pasillo de los cuadros (r117): boiserie de nogal oscuro con paneles
moldurados (pared), friso bajo, suelo de mármol a cuadros blanco y negro con taco en rombo, techo de yeso oscuro."""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
OUT = sys.argv[1]; U = '/home/claude/uc/m'; rng = np.random.default_rng(17)
mad = np.asarray(Image.open(f'{U}/re5/madera_castillo_osc.png').convert('RGB'), np.float32)
def tile(t, h, w):
    reps = [t, t[::-1], t[:, ::-1], t[::-1, ::-1]]          # espejos alternos: menos repetición visible
    filas = []
    for i in range(h // t.shape[0] + 1):
        filas.append(np.concatenate([reps[(i * 2 + j) % 4] for j in range(w // t.shape[1] + 1)], 1))
    return np.concatenate(filas, 0)[:h, :w]
def panel(h, w, marcos, osc=0.75):
    """madera con paneles: marcos = [(x0,y0,x1,y1)] en fracción; moldura en bisel con luz arriba-izquierda"""
    img = tile(mad, h, w) * osc
    hgt = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    for (x0, y0, x1, y1) in marcos:
        dx = np.minimum(xx - x0, x1 - xx) * w; dy = np.minimum(yy - y0, y1 - yy) * h; d = np.minimum(dx, dy)
        dentro = (d > 0)
        hgt += np.where(dentro, np.clip(d / 6, 0, 1) * 0.6 - np.clip((d - 10) / 6, 0, 1) * 0.9 + np.clip((d - 18) / 8, 0, 1) * 0.6, 0)
    hgt = gaussian_filter(hgt, 0.8); gy, gx = np.gradient(hgt)
    luz = np.clip(1 + (-gx - gy) * 4.0, 0.35, 2.0)
    return img * luz[..., None]
# pared (papel): dos paneles altos por módulo, 512x1024 para 1.2 x 2.4 m aprox.
p = panel(1024, 512, [(0.06, 0.04, 0.47, 0.96), (0.53, 0.04, 0.94, 0.96)])
Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).resize((256, 512), Image.LANCZOS).save(f'{OUT}/cas_papel.png')
# zócalo: paneles bajos apaisados
z = panel(256, 512, [(0.05, 0.12, 0.47, 0.88), (0.53, 0.12, 0.95, 0.88)], 0.45)
Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).resize((256, 128), Image.LANCZOS).save(f'{OUT}/cas_zocalo.png')
# suelo: baldosas de 0.5 m a cuadros (2x2 por textura) con taco en rombo en las esquinas
mar = np.asarray(Image.open(f'{U}/m10b/marmol_vetas.png').convert('RGB'), np.float32)
N = 512; m = tile(mar, N, N)
yy, xx = np.mgrid[0:N, 0:N]; c = ((xx // 256) + (yy // 256)) % 2
blanco = np.clip(m * 1.0 + 60, 0, 255); negro = (255 - m) * 0.12 + 14
img = np.where(c[..., None] == 0, blanco, negro)
for cx in (0, 256, 512):
    for cy in (0, 256, 512):
        rom = (np.abs(xx - cx) + np.abs(yy - cy)) < 46
        img[rom] = negro[rom] if (cx // 256 + cy // 256) % 2 == 0 else blanco[rom] * 0.9
junta = ((xx % 256) < 2) | ((yy % 256) < 2)
img[junta] *= 0.4
img *= (1 + 0.06 * gaussian_filter(rng.standard_normal((N, N)), 20))[..., None] * 1.0
m_ = gaussian_filter(rng.standard_normal((N, N)), 28); img *= (0.78 + 0.18 * np.clip(m_ * 3, -1, 1))[..., None]          # suciedad
img = img * np.array([1.0, 0.96, 0.88]) * 0.78          # mármol viejo y amarillento
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS).save(f'{OUT}/cas_suelo.png')
# techo: tablazón de nogal muy oscura
t = np.concatenate([mad, mad[::-1]], 0) * 0.6
Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)).resize((256, 256)).save(f'{OUT}/cas_techo.png')
print('texturas galería')
