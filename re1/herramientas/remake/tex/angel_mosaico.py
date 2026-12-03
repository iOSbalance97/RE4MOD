"""angel_mosaico.py: mosaico del ángel del monumento de la cripta (diseño propio).
Panel de remate en medio punto, 2.0 x 4.0 m (256 px/m -> 512x1024). Un ángel de pie, de frente, con las alas
alzadas siguiendo el arco y un halo dorado, que sostiene con las dos manos el medallón de piedra (la geometría del
medallón con el hueco de la punta de flecha va encima, en el centro de las manos: x 1.0, y 1.0 m del panel).
Fondo de teselas azul noche con estrellas de oro, cenefa dorada y roja siguiendo el arco, y desgaste: teselas
caídas, mugre que sube del suelo, verdín en las esquinas y grietas.
Salida: /home/claude/uc/m/m10b/angel_mosaico.png"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng = np.random.default_rng(7)
K = 512                                    # px por metro al dibujar (2x); la textura final es 256 px/m
W, H = 2 * K, 4 * K
def px(x, y): return (x * K, H - y * K)          # metros del panel (y hacia arriba) -> píxel
img = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
# ---- fondo: azul noche con degradado y estrellas
yy, xx = np.mgrid[0:H, 0:W]
fondo = np.zeros((H, W, 3)); t = yy / H
fondo[..., 0] = 22 + 10 * t; fondo[..., 1] = 34 + 14 * t; fondo[..., 2] = 70 + 30 * t
img = Image.fromarray(fondo.astype(np.uint8)); d = ImageDraw.Draw(img)
for _ in range(90):
    x, y = rng.uniform(0.15, 1.85), rng.uniform(0.3, 3.7); r = rng.uniform(0.018, 0.035)
    c = px(x, y); pts = []
    for k in range(10):
        a = np.pi / 2 + k * np.pi / 5; rr = r * K * (1 if k % 2 == 0 else 0.42); pts.append((c[0] + rr * np.cos(a), c[1] - rr * np.sin(a)))
    d.polygon(pts, fill=(200, 160, 70))
# ---- alas (detrás de la figura): tres filas de plumas por ala, de la más larga y oscura a la más corta y clara
def pluma(base, tip, ancho, col, borde):
    b = np.array(base, float); t_ = np.array(tip, float); v = t_ - b; L = np.linalg.norm(v); u = v / L; n = np.array([-u[1], u[0]])
    pts = []
    for s in np.linspace(0, 1, 14):
        w = ancho * np.sin(np.pi * min(1, s * 1.15) ** 0.8) * (1 - 0.35 * s)
        pts.append(b + u * L * s + n * w)
    for s in np.linspace(1, 0, 14):
        w = ancho * np.sin(np.pi * min(1, s * 1.15) ** 0.8) * (1 - 0.35 * s)
        pts.append(b + u * L * s - n * w)
    P_ = [px(*p) for p in pts]
    d.polygon(P_, fill=col, outline=borde)
    d.line([px(*b), px(*(b + u * L * 0.92))], fill=borde, width=3)          # raquis
for s in (-1, 1):
    # ala de ángel clásica: brazo del ala desde el hombro hacia arriba y afuera hasta el ápice; remeras que cuelgan
    # hacia abajo y afuera (las de dentro más largas, hasta las rodillas), luego secundarias y cobertoras más cortas
    A = lambda t: np.array([1.0 + s * (0.20 + 0.58 * t), 2.0 + 1.30 * np.sin(t * np.pi / 2)])
    def punta(t, f):          # f: 1 = largo entero de la remera, menos = filas más cortas
        lo = np.array([1.0 + s * (0.60 + 0.30 * t ** 1.5), 0.95 + 1.55 * t ** 1.3])
        return A(t) + (lo - A(t)) * f
    for (f, ancho, col, borde, n_) in ((1.0, 0.07, (150, 142, 125), (80, 62, 38), 14), (0.72, 0.068, (200, 192, 170), (140, 110, 50), 13),
                                       (0.45, 0.06, (228, 220, 198), (175, 138, 58), 12), (0.22, 0.055, (240, 234, 215), (190, 150, 62), 10)):
        for j in range(n_):
            t = 0.18 + 0.82 * j / (n_ - 1)
            base = A(t); tip = punta(t, f)
            tip[0] = np.clip(tip[0], 0.1, 1.9)
            pluma(base, tip, ancho, col, borde)
    # borde de ataque del ala: cordón dorado
    d.line([px(*A(t)) for t in np.linspace(0, 1, 30)], fill=(190, 150, 70), width=14)
# ---- túnica: campana desde los hombros a los pies, con pliegues
hy, py_ = 2.02, 0.16
tun = [px(0.74, hy - 0.02), px(1.26, hy - 0.02), px(1.36, 1.1), px(1.47, py_), px(0.53, py_), px(0.64, 1.1)]
d.polygon(tun, fill=(196, 200, 210))
for k, xf in enumerate(np.linspace(0.62, 1.38, 9)):          # pliegues: sombras verticales que se abren hacia abajo
    xt = 1.0 + (xf - 1.0) * 0.55
    d.line([px(xt, hy - 0.1), px(xf, py_ + 0.02)], fill=(120, 126, 145), width=9)
    d.line([px(xt + 0.025, hy - 0.1), px(xf + 0.03, py_ + 0.02)], fill=(225, 228, 235), width=4)
d.rectangle([px(0.53, py_ + 0.09), px(1.47, py_)], fill=(170, 130, 60))          # orla dorada del bajo
d.line([px(0.53, py_ + 0.045), px(1.47, py_ + 0.045)], fill=(120, 40, 35), width=8)
# manto rojo que cae de los hombros por detrás de los brazos
d.polygon([px(0.72, hy), px(0.60, 1.25), px(0.68, 0.55), px(0.80, 1.3), px(0.86, hy - 0.1)], fill=(120, 30, 32))
d.polygon([px(1.28, hy), px(1.40, 1.25), px(1.32, 0.55), px(1.20, 1.3), px(1.14, hy - 0.1)], fill=(120, 30, 32))
# pies
for s in (-1, 1): d.ellipse([px(1.0 + s * 0.12 - 0.07, py_ + 0.02), px(1.0 + s * 0.12 + 0.07, py_ - 0.06)], fill=(190, 150, 120))
# brazos: de los hombros a las manos, que sujetan el medallón por los lados (manos en x 1.0 +- 0.27, y 1.0)
for s in (-1, 1):
    sh = np.array([1.0 + s * 0.24, 1.96]); co = np.array([1.0 + s * 0.36, 1.45]); ma = np.array([1.0 + s * 0.27, 1.02])
    for a_, b_, w_ in ((sh, co, 0.085), (co, ma, 0.075)):
        d.line([px(*a_), px(*b_)], fill=(95, 100, 125), width=int(w_ * 2 * K) + 10)
        d.line([px(*a_), px(*b_)], fill=(172, 180, 205), width=int(w_ * 2 * K))
        d.line([px(*(a_ + [s * 0.05, 0])), px(*(b_ + [s * 0.05, 0]))], fill=(130, 135, 155), width=6)
    d.line([px(*(ma + (co - ma) * 0.12 + [-0.06, 0])), px(*(ma + (co - ma) * 0.12 + [0.06, 0]))], fill=(175, 135, 60), width=16)          # puño dorado
    d.ellipse([px(ma[0] - 0.055, ma[1] + 0.07), px(ma[0] + 0.055, ma[1] - 0.07)], fill=(198, 158, 125))          # mano
# escote y cuello
d.polygon([px(0.86, hy + 0.0), px(1.14, hy + 0.0), px(1.0, hy - 0.16)], fill=(170, 130, 60))
d.rectangle([px(0.95, hy + 0.12), px(1.05, hy - 0.01)], fill=(192, 152, 122))
# halo y cabeza
hc = np.array([1.0, 2.30])
d.ellipse([px(hc[0] - 0.21, hc[1] + 0.21), px(hc[0] + 0.21, hc[1] - 0.21)], fill=(205, 165, 70), outline=(140, 100, 40), width=10)
d.ellipse([px(hc[0] - 0.17, hc[1] + 0.17), px(hc[0] + 0.17, hc[1] - 0.17)], outline=(235, 200, 110), width=6)
d.ellipse([px(hc[0] - 0.14, hc[1] + 0.18), px(hc[0] + 0.14, hc[1] - 0.16)], fill=(110, 75, 45))          # pelo
d.ellipse([px(hc[0] - 0.105, hc[1] + 0.13), px(hc[0] + 0.105, hc[1] - 0.15)], fill=(200, 160, 128))          # rostro
for s in (-1, 1):
    d.line([px(hc[0] + s * 0.06, hc[1] + 0.01), px(hc[0] + s * 0.025, hc[1] + 0.0)], fill=(60, 40, 35), width=6)          # ojos entornados
d.line([px(hc[0], hc[1] - 0.0), px(hc[0] - 0.008, hc[1] - 0.06)], fill=(150, 110, 90), width=4)          # nariz
d.line([px(hc[0] - 0.025, hc[1] - 0.09), px(hc[0] + 0.025, hc[1] - 0.09)], fill=(120, 60, 55), width=5)          # boca
# hueco del medallón: anillo dorado que lo enmarca (la piedra va encima)
mc = np.array([1.0, 1.0])
d.ellipse([px(mc[0] - 0.30, mc[1] + 0.30), px(mc[0] + 0.30, mc[1] - 0.30)], fill=(150, 110, 45))
d.ellipse([px(mc[0] - 0.26, mc[1] + 0.26), px(mc[0] + 0.26, mc[1] - 0.26)], fill=(70, 60, 50))
# suelo: franja de tierra y lirios a los pies
d.rectangle([px(0.0, 0.12), px(2.0, 0.0)], fill=(60, 52, 40))
for x in np.linspace(0.2, 1.8, 7):
    if abs(x - 1.0) < 0.3: continue
    d.line([px(x, 0.1), px(x, 0.42)], fill=(50, 90, 50), width=8)
    for s in (-1, 1): d.polygon([px(x, 0.42), px(x + s * 0.06, 0.52), px(x, 0.48)], fill=(225, 222, 210))
# ---- cenefa siguiendo el arco y los lados: oro, rojo y oro
arc_c = np.array([1.0, 3.0])
def borde(r_in, ancho, col):
    pts_o = []; pts_i = []
    for a in np.linspace(0, np.pi, 80):
        pts_o.append(arc_c + (r_in + ancho) * np.array([np.cos(a), np.sin(a)])); pts_i.append(arc_c + r_in * np.array([np.cos(a), np.sin(a)]))
    # lados rectos hasta abajo
    poly = [np.array([1.0 + r_in + ancho, 0.0])] + pts_o + [np.array([1.0 - r_in - ancho, 0.0]), np.array([1.0 - r_in, 0.0])] + pts_i[::-1] + [np.array([1.0 + r_in, 0.0])]
    d.polygon([px(*p) for p in poly], fill=col)
borde(0.90, 0.10, (175, 135, 60)); borde(0.93, 0.04, (125, 35, 35))
# fuera de la cenefa: piedra (se recorta con la forma del panel)
img_a = np.asarray(img, np.float32).copy()
Y = (H - yy) / K; X = xx / K
fuera = ((Y > 3.0) & (np.hypot(X - 1.0, Y - 3.0) > 1.0)) | (X < 0.0) | (X > 2.0)
img_a[fuera] = (60, 58, 54)
# ---- teselado: rejilla de teselas (~2 cm) con hiladas desplazadas, color medio de cada tesela con variación y llagas
src = Image.fromarray(img_a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
S = np.asarray(src, np.float32)
T = 9                                   # px por tesela a 2x
out = np.zeros_like(S); llaga = np.array([38, 34, 30], np.float32)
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
        out[ya:ya + 1, xa:xb] *= 1.12; out[yb - 1:yb, xa:xb] *= 0.82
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
gr.save('/home/claude/uc/m/m10b/angel_mosaico.png')
print('angel_mosaico.png', gr.size)
