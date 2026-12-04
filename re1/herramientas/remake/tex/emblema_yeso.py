"""emblema_yeso.py PARED OUT: emblema propio tallado en el yeso, sin color (solo luz y sombra del relieve): orla de
laurel, anillo con perlas y una rosa de ocho pétalos en el centro. Se hornea sobre el yeso liso de la pared."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
pared, out = sys.argv[1], sys.argv[2]; N = 256
base = np.asarray(Image.open(pared).convert('RGB'), np.float32)
h0 = base.shape[0]; base = base[int(h0 * 0.32):int(h0 * 0.68)]          # zona lisa del yeso
base = np.asarray(Image.fromarray(base.astype(np.uint8)).resize((N, N), Image.LANCZOS), np.float32)
yy, xx = (np.mgrid[0:N, 0:N] - N / 2) / (N / 2); r = np.hypot(xx, yy); a = np.arctan2(yy, xx)
h = np.zeros((N, N))
h += np.clip(1 - np.abs(r - 0.92) / 0.04, 0, 1) * 0.8                      # filete exterior
for k in range(28):                                                         # orla de hojas de laurel
    t = 2 * np.pi * k / 28; cx, cy = 0.80 * np.cos(t), 0.80 * np.sin(t)
    dx, dy = xx - cx, yy - cy; u = dx * np.cos(t + 0.9) + dy * np.sin(t + 0.9); v = -dx * np.sin(t + 0.9) + dy * np.cos(t + 0.9)
    h = np.maximum(h, np.clip(1 - (u / 0.1) ** 2 - (v / 0.04) ** 2, 0, 1) ** 0.5)
h += np.clip(1 - np.abs(r - 0.66) / 0.025, 0, 1) * 0.6                     # anillo
for k in range(24):                                                         # perlas
    t = 2 * np.pi * k / 24; h = np.maximum(h, np.clip(1 - np.hypot(xx - 0.6 * np.cos(t), yy - 0.6 * np.sin(t)) / 0.035, 0, 1) ** 0.5 * 0.9)
pet = np.clip(1 - r / (0.45 * (0.55 + 0.45 * np.abs(np.cos(4 * a)))), 0, 1)  # rosa de ocho pétalos
h = np.maximum(h, pet ** 0.6 * 0.9); h += np.clip(1 - r / 0.1, 0, 1) * 0.6
h = gaussian_filter(h, 1.2) * (r < 0.97)
gy, gx = np.gradient(h); luz = np.clip(1 + (-gx * 0.7 - gy * 1.0) * 14, 0.45, 1.5)
img = base * luz[..., None]
alfa = (r < 0.97)
img = np.where(alfa[..., None], img, base)
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out)
