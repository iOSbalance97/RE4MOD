"""cripta_tex.py: texturas propias de la cripta (sin costura, 256x256):
- marmol_vetas.png: mármol gris oscuro con vetas blancas y ocres (ruido turbulento), para el horno y las estatuas
- hierro_remachado.png: chapa de hierro con óxido, flejes y remaches, para el ataúd y las cadenas"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
rng = np.random.default_rng(3); N = 512
def ruido(oct_=6, sem=0):
    r = np.random.default_rng(sem); out = np.zeros((N, N))
    for o in range(oct_):
        f = 2 ** o * 4; g = r.normal(0, 1, (f, f))
        up = np.kron(g, np.ones((N // f, N // f))) if N % f == 0 else np.resize(g, (N, N))
        out += gaussian_filter(np.pad(up, N // f, mode='wrap'), N / f / 2)[N // f:-(N // f), N // f:-(N // f)] / 2 ** o
    return (out - out.min()) / (np.ptp(out) + 1e-9)
y, x = np.mgrid[0:N, 0:N] / N
t = ruido(6, 1); t2 = ruido(5, 2)
v = np.abs(np.sin((x * 3 + y * 1.5 + t * 2.8) * np.pi * 2))          # vetas
vet = np.clip(1 - v / 0.06, 0, 1) ** 1.5; vet2 = np.clip(1 - np.abs(np.sin((x * 1.2 - y * 2.2 + t2 * 3.5) * np.pi * 2)) / 0.03, 0, 1)
base = np.stack([62 + 20 * t, 64 + 20 * t, 66 + 18 * t], -1)
m = base * (1 - vet[..., None] * 0.9) + np.array([205, 200, 190]) * vet[..., None] * 0.9
m = m * (1 - vet2[..., None] * 0.6) + np.array([160, 130, 80]) * vet2[..., None] * 0.6
Image.fromarray(np.clip(m, 0, 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS).save('/home/claude/uc/m/m10b/marmol_vetas.png')
o = ruido(6, 5); o2 = ruido(4, 6)
h = np.stack([48 + 25 * o, 44 + 18 * o, 42 + 12 * o], -1)
oxido = np.clip((o2 - 0.6) * 3, 0, 1)[..., None] * 0.6
h = h * (1 - oxido) + np.array([110, 58, 30]) * oxido
for k in range(4):          # flejes horizontales y remaches
    yb = int((k + 0.5) * N / 4)
    h[yb - 10:yb + 10] *= 0.75; h[yb - 10:yb - 8] *= 1.25
    for xr in range(16, N, 64):
        yy, xx = np.ogrid[-yb:N - yb, -xr:N - xr]; d = np.hypot(yy, xx)
        h[d < 6] = h[d < 6] * 0.6 + 70; h[(d < 6) & (yy < -2)] += 25
Image.fromarray(np.clip(h, 0, 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS).save('/home/claude/uc/m/m10b/hierro_remachado.png')
print('ok')
