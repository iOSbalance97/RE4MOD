"""piedra caliza envejecida para pasamanos, balaustres y machones del cementerio: grano fino, poros, vetas de
suciedad que bajan con la lluvia, liquen y musgo en manchas, y desconchones. Repetible (tileable), 512x512."""
import numpy as np, sys
from PIL import Image
N = 512; rng = np.random.default_rng(7)
def ruido(oct_, base, pers=0.55):
    out = np.zeros((N, N)); amp = 1; tot = 0
    for o in range(oct_):
        f = base * 2 ** o
        g = rng.standard_normal((f, f))
        G = np.fft.fft2(g); # interpolación periódica por FFT
        P = np.zeros((N, N), complex); h = f // 2
        P[:h, :h] = G[:h, :h]; P[:h, -h:] = G[:h, -h:]; P[-h:, :h] = G[-h:, :h]; P[-h:, -h:] = G[-h:, -h:]
        r = np.real(np.fft.ifft2(P)); r = (r - r.mean()) / (r.std() + 1e-9)
        out += r * amp; tot += amp; amp *= pers
    return out / tot
def norm(a): return (a - a.min()) / (a.max() - a.min())
base = norm(ruido(6, 4))
grano = rng.standard_normal((N, N)) * 0.5 + np.roll(rng.standard_normal((N, N)), 1, 0) * 0.5
# churretes de suciedad verticales (v hacia abajo): ruido estirado en y
s = rng.standard_normal((N, 64)); s = np.repeat(s, N // 64, 1)
S = np.fft.fft2(s); fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
churr = norm(np.real(np.fft.ifft2(S * np.exp(-(fy / 0.004) ** 2 - (fx / 0.05) ** 2))))
liq = norm(ruido(5, 8)); musgo = norm(ruido(5, 4))
g2 = norm(ruido(3, 64)) - 0.5
L = 0.60 + 0.26 * (base - 0.5) + 0.05 * grano + 0.12 * g2
L -= 0.20 * np.clip(churr - 0.45, 0, 1) * 2
col = np.stack([L * 1.00, L * 0.96, L * 0.87], -1)          # caliza gris cálida
m = np.clip((musgo - 0.68) * 5, 0, 1)[..., None]                # musgo verde oscuro en manchas
col = col * (1 - m * 0.75) + np.array([0.20, 0.25, 0.12]) * m * 0.75
l = np.clip((liq - 0.70) * 5, 0, 1)[..., None]                  # liquen claro y amarillento
col = col * (1 - l * 0.5) + np.array([0.72, 0.70, 0.52]) * l * 0.5
por = (rng.random((N, N)) < 0.0015)                              # poros
for d in ((0, 1), (1, 0), (1, 1)): por |= np.roll(por, d, (0, 1)) & (rng.random((N, N)) < 0.5)
col[por] *= 0.45
desc = np.clip((norm(ruido(4, 6)) - 0.80) * 8, 0, 1)[..., None]  # desconchones: piedra más clara y limpia
col = col * (1 - desc * 0.35) + np.array([0.74, 0.71, 0.64]) * desc * 0.35
# grietas finas: caminos aleatorios oscuros
for _ in range(7):
    y, x = rng.integers(0, N, 2); a = rng.uniform(0, 2 * np.pi)
    for _ in range(rng.integers(60, 200)):
        a += rng.normal(0, 0.13); y = (y + np.sin(a) * 1.5) % N; x = (x + np.cos(a) * 1.5) % N
        col[int(y), int(x)] *= 0.5; col[int(y + 1) % N, int(x)] *= 0.8
img = (np.clip(col, 0, 1) * 255).astype(np.uint8)
Image.fromarray(img).save(sys.argv[1])
