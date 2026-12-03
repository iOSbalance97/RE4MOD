"""angel_caido.py: mosaico del ángel caído del monumento de la cripta (diseño propio).
Panel de 2.0 x 4.0 m en medio punto (512x1024). Un ángel caído en picado, con las alas negras rotas y el halo
partido, tensa un arco hacia abajo: la flecha baja en vertical y su punta toca el medallón (x 1.0, y 1.0 m del
panel), donde va la piedra con el hueco de la punta de flecha. Noche roja que se hunde en negro, plumas cayendo y
zarzas y calaveras abajo; teselas, llagas y desgaste como el otro mosaico.
Salida: /home/claude/uc/m/m10b/angel_caido.png"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng = np.random.default_rng(7)
K = 512                                    # px por metro al dibujar (2x); la textura final es 256 px/m
W, H = 2 * K, 4 * K
def px(x, y): return (x * K, H - y * K)          # metros del panel (y hacia arriba) -> píxel
img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
# ---- fondo: noche roja que se hunde en negro hacia abajo, con estrellas mortecinas
yy, xx = np.mgrid[0:H, 0:W]; t = yy / H
fondo = np.zeros((H, W, 3)); fondo[..., 0] = 70 * (1 - t) + 14; fondo[..., 1] = 18 * (1 - t) + 8; fondo[..., 2] = 22 * (1 - t) + 10
img = Image.fromarray(fondo.astype(np.uint8)); d = ImageDraw.Draw(img)
for _ in range(45):
    x, y = rng.uniform(0.15, 1.85), rng.uniform(2.2, 3.8); r = rng.uniform(0.012, 0.025); c = px(x, y)
    d.ellipse([c[0] - r * K, c[1] - r * K, c[0] + r * K, c[1] + r * K], fill=(150, 120, 70))
def pluma(base, tip, ancho, col, borde, rota=0.0):
    b = np.array(base, float); t_ = np.array(tip, float); v = t_ - b; L = np.linalg.norm(v); u = v / L; n = np.array([-u[1], u[0]])
    pts = []
    for s in np.linspace(0, 1, 12):
        w = ancho * np.sin(np.pi * min(1, s * 1.15) ** 0.8) * (1 - 0.35 * s) * (1 + rota * rng.uniform(-0.6, 0.6))
        pts.append(b + u * L * s + n * w)
    for s in np.linspace(1, 0, 12):
        w = ancho * np.sin(np.pi * min(1, s * 1.15) ** 0.8) * (1 - 0.35 * s) * (1 + rota * rng.uniform(-0.6, 0.6))
        pts.append(b + u * L * s - n * w)
    d.polygon([px(*p) for p in pts], fill=col, outline=borde)
    d.line([px(*b), px(*(b + u * L * 0.9))], fill=borde, width=3)
# ---- alas negras, rotas y desplumadas, abiertas hacia arriba siguiendo el arco
for s in (-1, 1):
    A = lambda t: np.array([1.0 + s * (0.16 + 0.62 * t), 2.62 + 0.95 * np.sin(t * np.pi / 2)])
    for (f, ancho, col, borde, n_) in ((1.0, 0.07, (28, 24, 26), (70, 22, 22), 13), (0.68, 0.065, (45, 40, 42), (90, 30, 28), 12), (0.38, 0.06, (62, 56, 58), (110, 40, 34), 10)):
        for j in range(n_):
            if rng.random() < 0.18 and f > 0.5: continue          # plumas arrancadas
            t = 0.15 + 0.85 * j / (n_ - 1)
            base = A(t); lo = np.array([1.0 + s * (0.55 + 0.35 * t ** 1.4), 1.95 + 1.2 * t ** 1.2])
            tip = base + (lo - base) * f * rng.uniform(0.8, 1.05); tip[0] = np.clip(tip[0], 0.1, 1.9)
            pluma(base, tip, ancho, col, borde, rota=0.5)
    d.line([px(*A(t)) for t in np.linspace(0, 1, 30)], fill=(60, 40, 30), width=14)
# plumas que caen
for _ in range(14):
    x, y = rng.uniform(0.2, 1.8), rng.uniform(0.35, 2.0); a = rng.uniform(0, np.pi); L = rng.uniform(0.08, 0.16)
    pluma((x, y), (x + L * np.cos(a), y + L * np.sin(a)), 0.025, (40, 34, 36), (80, 28, 26))
# ---- túnica rasgada que ondea hacia arriba (cae en picado): gris pizarra con pliegues y borde iluminado de rojo
tun = [(0.80, 2.66), (1.20, 2.66), (1.24, 2.32), (1.62, 2.70), (1.50, 2.38), (1.74, 2.30), (1.38, 2.02), (1.0, 1.90), (0.62, 2.02),
       (0.26, 2.30), (0.50, 2.38), (0.38, 2.70), (0.76, 2.32)]
d.polygon([px(*p) for p in tun], fill=(62, 58, 72), outline=(150, 50, 40))
for xf in np.linspace(0.5, 1.5, 9):
    d.line([px(1.0 + (xf - 1.0) * 0.35, 2.6), px(xf, 2.08 + 0.18 * abs(xf - 1.0))], fill=(34, 30, 42), width=10)
    d.line([px(1.0 + (xf - 1.0) * 0.35 + 0.02, 2.6), px(xf + 0.025, 2.08 + 0.18 * abs(xf - 1.0))], fill=(96, 90, 108), width=4)
# torso con coraza oscura y cinturón
d.polygon([px(0.76, 2.76), px(1.24, 2.76), px(1.15, 2.34), px(0.85, 2.34)], fill=(70, 62, 70), outline=(150, 50, 40))
d.line([px(1.0, 2.74), px(1.0, 2.38)], fill=(40, 34, 40), width=8)
d.rectangle([px(0.85, 2.40), px(1.15, 2.34)], fill=(100, 70, 36))
# cabeza inclinada hacia abajo, pelo negro largo, halo partido y apagado
hc = np.array([1.0, 2.94])
for a0 in (15, 140, 250):
    d.arc([px(hc[0] - 0.22, hc[1] + 0.22), px(hc[0] + 0.22, hc[1] - 0.22)], a0, a0 + 80, fill=(140, 104, 46), width=16)
d.ellipse([px(hc[0] - 0.15, hc[1] + 0.14), px(hc[0] + 0.15, hc[1] - 0.2)], fill=(18, 12, 12))          # melena
for s_ in (-1, 1): d.polygon([px(hc[0] + s_ * 0.15, hc[1] - 0.02), px(hc[0] + s_ * 0.2, hc[1] - 0.3), px(hc[0] + s_ * 0.08, hc[1] - 0.16)], fill=(18, 12, 12))
d.ellipse([px(hc[0] - 0.105, hc[1] + 0.09), px(hc[0] + 0.105, hc[1] - 0.17)], fill=(170, 160, 154))
for s_ in (-1, 1):
    d.ellipse([px(hc[0] + s_ * 0.048 - 0.025, hc[1] - 0.025), px(hc[0] + s_ * 0.048 + 0.025, hc[1] - 0.06)], fill=(12, 6, 6))
d.line([px(hc[0], hc[1] - 0.05), px(hc[0] - 0.008, hc[1] - 0.11)], fill=(120, 110, 106), width=5)
d.line([px(hc[0] - 0.035, hc[1] - 0.135), px(hc[0] + 0.035, hc[1] - 0.135)], fill=(80, 20, 20), width=6)
# ---- arco tensado hacia abajo: el arco (madera oscura) en horizontal, la cuerda tirada hasta el pecho, flecha vertical
mano_arco = np.array([1.0, 1.66]); mano_cuerda = np.array([1.0, 2.36])
for s_, dst in ((-1, mano_arco), (1, mano_cuerda)):
    hom = np.array([1.0 + s_ * 0.2, 2.70]); codo = (hom + dst) / 2 + np.array([s_ * 0.24, 0.04])
    for a_, b_ in ((hom, codo), (codo, dst)):
        d.line([px(*a_), px(*b_)], fill=(30, 22, 26), width=70); d.line([px(*a_), px(*b_)], fill=(78, 70, 84), width=54)
    d.ellipse([px(dst[0] - 0.06, dst[1] + 0.055), px(dst[0] + 0.06, dst[1] - 0.055)], fill=(170, 160, 154), outline=(40, 30, 30))
pts_arco = [(1.0 + 0.62 * np.sin(a), 1.62 + 0.26 * (1 - np.cos(a))) for a in np.linspace(-1.25, 1.25, 40)]
d.line([px(*p) for p in pts_arco], fill=(20, 12, 10), width=34); d.line([px(*p) for p in pts_arco], fill=(110, 70, 36), width=20)
for p in (pts_arco[0], pts_arco[-1]): d.ellipse([px(p[0] - 0.03, p[1] + 0.03), px(p[0] + 0.03, p[1] - 0.03)], fill=(150, 110, 50))
d.line([px(*pts_arco[0]), px(*mano_cuerda), px(*pts_arco[-1])], fill=(190, 180, 160), width=3)
d.line([px(1.0, 2.42), px(1.0, 1.36)], fill=(30, 20, 14), width=16); d.line([px(1.0, 2.42), px(1.0, 1.36)], fill=(120, 84, 50), width=8)
for s_ in (-1, 1): d.polygon([px(1.0, 2.44), px(1.0 + s_ * 0.06, 2.53), px(1.0, 2.34)], fill=(130, 26, 24))
d.polygon([px(0.93, 1.42), px(1.07, 1.42), px(1.0, 1.30)], fill=(190, 150, 70), outline=(60, 40, 20))          # punta sobre el medallón
# ---- el medallón: aro de bronce oscuro donde va la piedra
mc = np.array([1.0, 1.0])
d.ellipse([px(mc[0] - 0.30, mc[1] + 0.30), px(mc[0] + 0.30, mc[1] - 0.30)], fill=(90, 60, 30))
d.ellipse([px(mc[0] - 0.26, mc[1] + 0.26), px(mc[0] + 0.26, mc[1] - 0.26)], fill=(30, 24, 22))
# ---- abajo: tierra negra, zarzas secas y calaveras
d.rectangle([px(0.0, 0.28), px(2.0, 0.0)], fill=(22, 16, 14))
for _ in range(9):
    x = rng.uniform(0.1, 1.9)
    if abs(x - 1.0) < 0.32: continue
    p = np.array([x, 0.25]); pts = [p.copy()]
    for k in range(6): p = p + np.array([rng.normal(0, 0.05), rng.uniform(0.05, 0.11)]); pts.append(p.copy())
    d.line([px(*q) for q in pts], fill=(40, 26, 20), width=7)
for x in (0.35, 1.65):
    c = px(x, 0.24); r = 0.07 * K
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r * 0.8], fill=(150, 140, 120))
    for s in (-1, 1): d.ellipse([c[0] + s * r * 0.4 - r * 0.22, c[1] - r * 0.1, c[0] + s * r * 0.4 + r * 0.22, c[1] + r * 0.3], fill=(15, 10, 10))
# ---- cenefa siguiendo el arco y los lados: oro, rojo y oro
arc_c = np.array([1.0, 3.0])
def borde(r_in, ancho, col):
    pts_o = []; pts_i = []
    for a in np.linspace(0, np.pi, 80):
        pts_o.append(arc_c + (r_in + ancho) * np.array([np.cos(a), np.sin(a)])); pts_i.append(arc_c + r_in * np.array([np.cos(a), np.sin(a)]))
    # lados rectos hasta abajo
    poly = [np.array([1.0 + r_in + ancho, 0.0])] + pts_o + [np.array([1.0 - r_in - ancho, 0.0]), np.array([1.0 - r_in, 0.0])] + pts_i[::-1] + [np.array([1.0 + r_in, 0.0])]
    d.polygon([px(*p) for p in poly], fill=col)
borde(0.90, 0.10, (120, 92, 45)); borde(0.93, 0.04, (70, 18, 18))
# fuera de la cenefa: piedra (se recorta con la forma del panel)
img_a = np.asarray(img, np.float32).copy()
Y = (H - yy) / K; X = xx / K
fuera = ((Y > 3.0) & (np.hypot(X - 1.0, Y - 3.0) > 1.0)) | (X < 0.0) | (X > 2.0)
img_a[fuera] = (46, 44, 42)
# ---- teselado: rejilla de teselas (~2 cm) con hiladas desplazadas, color medio de cada tesela con variación y llagas
src = Image.fromarray(img_a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
S = np.asarray(src, np.float32)
T = 8                                   # px por tesela a 2x
out = np.zeros_like(S); llaga = np.array([24, 18, 16], np.float32)
out[:] = llaga
for j in range(0, H, T):
    off = (j // T % 2) * (T // 2) + rng.integers(-2, 3)
    for i in range(-T, W, T):
        x0 = i + off + rng.integers(-1, 2); y0 = j + rng.integers(-1, 2)
        x1 = x0 + T - 2 - rng.integers(0, 2); y1 = y0 + T - 2 - rng.integers(0, 2)
        xa, xb, ya, yb = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
        if xb <= xa or yb <= ya: continue
        c = S[ya:yb, xa:xb].reshape(-1, 3).mean(0)
        if fuera[min(H - 1, (ya + yb) // 2), min(W - 1, (xa + xb) // 2)]: out[ya:yb, xa:xb] = c; continue
        c = c * rng.uniform(0.86, 1.12) + rng.normal(0, 5, 3)
        if rng.random() < 0.025: c = llaga * rng.uniform(0.8, 1.1)          # tesela caída
        out[ya:yb, xa:xb] = c
        # relieve de la tesela: borde superior más claro, inferior más oscuro
        out[ya:ya + 1, xa:xb] *= 1.05; out[yb - 1:yb, xa:xb] *= 0.92
# ---- desgaste: mugre que sube del suelo, manchas, verdín y grietas
g = np.clip(1.0 - (Y - 0.0) / 1.4, 0, 1) ** 1.6
out *= (1 - 0.35 * g)[..., None]
for _ in range(14):
    cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(60, 220)
    m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
    out *= (1 - 0.22 * m)[..., None]
for cx, cy in ((0, H), (W, H), (0, H * 0.55)):
    m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * 260.0 ** 2)))
    out = out * (1 - 0.5 * m[..., None]) + np.array([48, 62, 36]) * 0.5 * m[..., None]
gr = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); dg = ImageDraw.Draw(gr)
for _ in range(5):
    x, y = rng.uniform(0.1 * W, 0.9 * W), rng.uniform(0.3 * H, 0.95 * H); pts = [(x, y)]
    for k in range(rng.integers(8, 16)):
        x += rng.normal(0, 18); y -= rng.uniform(10, 30); pts.append((x, y))
    dg.line(pts, fill=(28, 25, 22), width=3)
gr = gr.resize((512, 1024), Image.LANCZOS)
gr.save('/home/claude/uc/m/m10b/angel_caido.png')
print('angel_caido.png', gr.size)
