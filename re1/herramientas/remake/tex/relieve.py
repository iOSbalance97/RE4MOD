"""relieve.py: talla en mármol horneada en textura (diseño propio).
Se dibuja un mapa de alturas con formas redondeadas (cada forma se suaviza y se suma con su altura), se sacan las
normales y se ilumina con una luz rasante de arriba a la izquierda, más oclusión en los rehundidos; el resultado se
multiplica sobre mármol con vetas. Así el relieve se ve tallado sin geometría extra (RE4 no ilumina por píxel).

Salidas en /home/claude/uc/m/m10b/:
- relieve_angel.png (512x1024, panel de 2.0 x 4.0 m con remate de medio punto): querubín en vuelo (pose de la foto
  de referencia del usuario, tallado a mano aquí) con un arco tensado hacia abajo; la flecha baja vertical y su punta
  toca el medallón (x 1.0, y 1.0 m).
- rostro_ojos/_nariz/_boca/_todo.png (256x256): caras de piedra de los cuatro bustos de la cripta, cada una con el
  hueco de lo que le falta a su máscara (ojos, nariz, boca, o la cara entera lisa y rehundida)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
rng = np.random.default_rng(11)
OUT = '/home/claude/uc/m/m10b'

def marmol(w, h, base=(214, 210, 200), sem=1):
    r = np.random.default_rng(sem); y, x = np.mgrid[0:h, 0:w] / max(w, h)
    t = gaussian_filter(r.normal(0, 1, (h, w)), 18); t = (t - t.min()) / (np.ptp(t) + 1e-9)
    v = np.clip(1 - np.abs(np.sin((x * 4 + y * 2.5 + t * 3) * np.pi)) / 0.05, 0, 1)
    m = np.ones((h, w, 3)) * np.array(base, float) * (0.92 + 0.1 * t[..., None])
    return m * (1 - 0.12 * v[..., None]) + np.array([170, 165, 155]) * 0.12 * v[..., None]

class Alturas:
    """lienzo de alturas: cada forma se pinta en una capa, se suaviza (bordes redondeados) y se suma o se fija"""
    def __init__(s, w, h, K): s.w, s.h, s.K = w, h, K; s.H = np.zeros((h, w), np.float32)
    def px(s, x, y): return (x * s.K, s.h - y * s.K)
    def capa(s, dibujo, alto, suave=6, modo='max'):
        im = Image.new('L', (s.w, s.h), 0); d = ImageDraw.Draw(im); dibujo(d, s.px)
        a = np.asarray(im, np.float32) / 255
        if suave: a = gaussian_filter(a, suave); a = np.clip(a * 1.6, 0, 1) ** 0.8          # canto redondeado
        if modo == 'max': s.H = np.maximum(s.H, a * alto)
        elif modo == 'suma': s.H += a * alto
        elif modo == 'resta': s.H -= a * alto
        return a
def hornear(H, base, luz=(-0.55, 0.65, 0.52), escala=6.0, ao=0.55):
    gy, gx = np.gradient(H * escala)
    n = np.dstack([-gx, gy, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array(luz); L = L / np.linalg.norm(L)
    dif = np.clip(n @ L, 0, 1)
    occ = np.clip((gaussian_filter(H, 14) - H) * 2.2, 0, 1)          # lo hundido respecto a su entorno, más oscuro
    sh = 0.38 + 0.78 * dif - ao * occ
    return np.clip(base * sh[..., None], 0, 255)

# ================= relieve del ángel caído
K = 256; W, Hh = 2 * K, 4 * K
A = Alturas(W, Hh, K)
P = lambda *p: A.px(*p)
# marco: listel liso en el borde del medio punto, fondo rehundido
def marco(d, px):
    d.rectangle([0, 0, W, Hh], fill=255)
A.capa(marco, 0.55, suave=0)
def hueco(d, px):
    pts = [px(1.0 + 0.86 * np.cos(a), 3.0 + 0.86 * np.sin(a)) for a in np.linspace(0, np.pi, 60)]
    d.polygon(pts + [px(0.14, 0.12), px(1.86, 0.12)], fill=255)
A.capa(hueco, 0.55, suave=3, modo='resta')
# nubes bajas del fondo (relieve muy plano)
def nubes(d, px):
    for _ in range(14):
        x, y, r = rng.uniform(0.2, 1.8), rng.uniform(0.25, 0.9), rng.uniform(0.12, 0.25)
        a, b = px(x - r, y + r * 0.5), px(x + r, y - r * 0.5); d.ellipse([a[0], a[1], b[0], b[1]], fill=255)
A.capa(nubes, 0.1, suave=8, modo='suma')
# querubín en vuelo hacia la izquierda, de cuerpo rollizo, con las alas alzadas a la espalda; con la mano izquierda
# sostiene el arco por debajo y con la derecha tira de la cuerda: la flecha baja vertical hasta el medallón
def ala(d, px, base, plumas, s_=1):
    for j, (ang, L, w) in enumerate(plumas):
        a_ = np.radians(ang); tip = base + L * np.array([np.cos(a_), np.sin(a_)]); v = tip - base; u = v / L; nn = np.array([-u[1], u[0]])
        prof = lambda t: w * (np.sin(np.pi * min(1, t * 0.95)) ** 0.5) * (1 - 0.2 * t)
        pts = [base + u * L * t + nn * prof(t) for t in np.linspace(0, 1, 12)] + [base + u * L * t - nn * prof(t) for t in np.linspace(1, 0, 12)]
        d.polygon([px(*p) for p in pts], fill=255)
for capa_, (base, plumas, alto) in enumerate((
        (np.array([1.22, 2.18]), [(40 + 10 * k, 0.75 - 0.05 * k, 0.06) for k in range(8)], 0.3),          # ala de detrás
        (np.array([1.12, 2.2]), [(55 + 11 * k, 0.62 - 0.05 * k, 0.065) for k in range(7)], 0.42))):          # ala de delante
    for j, pl_ in enumerate(plumas):
        A.capa(lambda d, px, b=base, p=pl_: ala(d, px, b, [p]), alto - 0.01 * j, suave=3, modo='max')
    def cob(d, px, b=base): d.ellipse([*px(b[0] - 0.1, b[1] + 0.22), *px(b[0] + 0.25, b[1] - 0.02)], fill=255)
    A.capa(cob, alto + 0.04, suave=6, modo='max')
def piernas(d, px):
    d.line([px(1.3, 2.0), px(1.55, 2.06), px(1.68, 1.96)], fill=255, width=int(0.12 * K), joint='curve')
    d.line([px(1.28, 1.92), px(1.5, 1.86), px(1.62, 1.78)], fill=255, width=int(0.11 * K), joint='curve')
A.capa(piernas, 0.55, suave=8)
def cuerpo(d, px): d.ellipse([*px(0.9, 2.18), *px(1.38, 1.84)], fill=255)
A.capa(cuerpo, 0.72, suave=12)
def tripa(d, px): d.ellipse([*px(1.02, 2.04), *px(1.26, 1.86)], fill=255)
A.capa(tripa, 0.06, suave=8, modo='suma')
def cabeza(d, px): d.ellipse([*px(0.68, 2.24), *px(0.94, 1.96)], fill=255)
A.capa(cabeza, 0.8, suave=8)
def rizos(d, px):
    for k in range(16):
        a_ = np.radians(30 + 150 * k / 15); c = (0.81 + 0.13 * np.cos(a_), 2.1 + 0.13 * np.sin(a_))
        d.ellipse([*px(c[0] - 0.035, c[1] + 0.035), *px(c[0] + 0.035, c[1] - 0.035)], fill=255)
A.capa(rizos, 0.86, suave=2.5, modo='max')
def mejilla(d, px): d.ellipse([*px(0.7, 2.06), *px(0.8, 1.98)], fill=255)
A.capa(mejilla, 0.04, suave=5, modo='suma')
def ojos(d, px): d.ellipse([*px(0.725, 2.11), *px(0.765, 2.09)], fill=255)
A.capa(ojos, 0.1, suave=1.5, modo='resta')
def nariz(d, px): d.ellipse([*px(0.68, 2.08), *px(0.71, 2.05)], fill=255)
A.capa(nariz, 0.05, suave=1.5, modo='suma')
mano_arco = np.array([0.82, 1.6]); mano_cuerda = np.array([1.0, 1.98])
def brazos(d, px):
    d.line([px(0.95, 2.02), px(0.86, 1.82), px(*mano_arco)], fill=255, width=int(0.075 * K), joint='curve')
    d.line([px(1.08, 2.05), px(1.06, 2.0), px(*mano_cuerda)], fill=255, width=int(0.072 * K), joint='curve')
A.capa(brazos, 0.74, suave=6)
def manos(d, px):
    for m in (mano_arco, mano_cuerda): d.ellipse([*px(m[0] - 0.04, m[1] + 0.035), *px(m[0] + 0.04, m[1] - 0.035)], fill=255)
A.capa(manos, 0.78, suave=4)
arco_pts = [(0.82 + 0.62 * np.sin(a) * 0.95, 1.6 + 0.18 * (1 - np.cos(a))) for a in np.linspace(-1.15, 1.15, 40)]
def arco(d, px): d.line([px(*p) for p in arco_pts], fill=255, width=int(0.04 * K), joint='curve')
A.capa(arco, 0.62, suave=2.5)
def cuerda(d, px): d.line([px(*arco_pts[0]), px(*mano_cuerda), px(*arco_pts[-1])], fill=255, width=2)
A.capa(cuerda, 0.5, suave=0.8)
def flecha(d, px):
    d.line([px(1.0, 2.0), px(1.0, 1.38)], fill=255, width=7)
    d.polygon([px(0.955, 1.42), px(1.045, 1.42), px(1.0, 1.31)], fill=255)
    for s_ in (-1, 1): d.polygon([px(1.0, 2.02), px(1.0 + s_ * 0.035, 2.08), px(1.0, 1.96)], fill=255)
A.capa(flecha, 0.64, suave=1.2)
# medallón: rebaje circular donde va la piedra
def med(d, px): d.ellipse([*px(0.70, 1.30), *px(1.30, 0.70)], fill=255)
A.capa(med, 0.25, suave=2, modo='resta')
# desgaste: picado fino de la piedra
A.H += gaussian_filter(rng.normal(0, 1, A.H.shape), 1.2).astype(np.float32) * 0.012
base = marmol(W, Hh, sem=4)
img = hornear(A.H, base)
# fuera del medio punto: piedra del monumento (se ve el listel)
Y = (Hh - np.mgrid[0:Hh, 0:W][0]) / K; X = np.mgrid[0:Hh, 0:W][1] / K
fuera = (Y > 3.0) & (np.hypot(X - 1.0, Y - 3.0) > 1.0)
img[fuera] = img[fuera] * 0.7
# suciedad: chorreones oscuros desde arriba y verdín abajo
g = np.clip(1 - Y / 0.9, 0, 1)[..., None]
img = img * (1 - 0.3 * g) + np.array([60, 70, 50]) * 0.3 * g
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{OUT}/relieve_angel.png')

# ================= caras de piedra de la cripta (diseño propio): rostros grandes empotrados en el muro, viejos y
# agrietados, cada uno con el hueco de lo que le falta a su máscara (ojos, nariz, boca o la cara entera, hundida).
# Se guarda la textura horneada y el mapa de alturas (rostro_X_h.npy) para desplazar la malla de la cara.
def rostro(falta):
    R = Alturas(256, 320, 256)          # 1.0 de ancho x 1.25 de alto (u, v)
    def capa(f, alto, suave=4, modo='max'): return R.capa(f, alto, suave, modo)
    capa(lambda d, px: d.ellipse([*px(0.1, 1.2), *px(0.9, 0.05)], fill=255), 0.35, 20)          # volumen de la cara
    def frente(d, px): d.ellipse([*px(0.18, 1.18), *px(0.82, 0.72)], fill=255)
    capa(frente, 0.08, 14, 'suma')
    if falta == 'todo':
        capa(lambda d, px: d.ellipse([*px(0.24, 0.98), *px(0.76, 0.22)], fill=255), 0.45, 8, 'resta')          # cara arrancada
    else:
        def cuencas(d, px):
            for s_ in (-1, 1): d.ellipse([*px(0.5 + s_ * 0.17 - 0.11, 0.8), *px(0.5 + s_ * 0.17 + 0.11, 0.66)], fill=255)
        capa(cuencas, 0.12, 6, 'resta')
        if falta == 'ojos':
            def huecos(d, px):
                for s_ in (-1, 1): d.ellipse([*px(0.5 + s_ * 0.17 - 0.08, 0.78), *px(0.5 + s_ * 0.17 + 0.08, 0.68)], fill=255)
            capa(huecos, 0.5, 2, 'resta')
        else:
            def parpados(d, px):
                for s_ in (-1, 1): d.ellipse([*px(0.5 + s_ * 0.17 - 0.075, 0.765), *px(0.5 + s_ * 0.17 + 0.075, 0.7)], fill=255)
            capa(parpados, 0.07, 3, 'suma')
        nz = lambda d, px: d.polygon([px(0.45, 0.72), px(0.55, 0.72), px(0.6, 0.46), px(0.4, 0.46)], fill=255)
        if falta == 'nariz': capa(nz, 0.45, 2, 'resta')
        else:
            capa(nz, 0.18, 5, 'suma')
            capa(lambda d, px: [d.ellipse([*px(0.5 + s_ * 0.05 - 0.03, 0.49), *px(0.5 + s_ * 0.05 + 0.03, 0.46)], fill=255) for s_ in (-1, 1)], 0.05, 1.5, 'resta')
        bo = lambda d, px: d.ellipse([*px(0.34, 0.36), *px(0.66, 0.2)], fill=255)
        if falta == 'boca': capa(bo, 0.5, 2, 'resta')
        else:
            capa(lambda d, px: d.ellipse([*px(0.36, 0.35), *px(0.64, 0.25)], fill=255), 0.05, 4, 'suma')
            capa(lambda d, px: d.line([px(0.37, 0.3), px(0.5, 0.29), px(0.63, 0.3)], fill=255, width=4), 0.06, 1, 'resta')
        capa(lambda d, px: [d.line([px(0.5 + s_ * 0.27, 0.62), px(0.5 + s_ * 0.2, 0.3)], fill=255, width=6) for s_ in (-1, 1)], 0.03, 3, 'resta')          # surcos de las mejillas
    # grietas
    def grietas(d, px):
        for _ in range(6):
            p = np.array([rng.uniform(0.15, 0.85), rng.uniform(0.2, 1.15)]); pts = [p.copy()]
            for k in range(rng.integers(5, 10)): p = p + np.array([rng.normal(0, 0.03), rng.normal(-0.02, 0.04)]); pts.append(p.copy())
            d.line([px(*q) for q in pts], fill=255, width=2)
    capa(grietas, 0.05, 0.8, 'resta')
    R.H += gaussian_filter(rng.normal(0, 1, R.H.shape), 1.5).astype(np.float32) * 0.015
    b_ = marmol(256, 320, base=(150, 128, 100), sem=9)
    im = hornear(R.H, b_, escala=5.0, ao=0.9)
    hueco = np.clip((gaussian_filter(R.H, 3) - R.H) * 6, 0, 1)
    im = im * (1 - 0.75 * hueco[..., None])
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(f'{OUT}/rostro_{falta}.png')
    np.save(f'{OUT}/rostro_{falta}_h.npy', R.H.astype(np.float32))
for f in ('ojos', 'nariz', 'boca', 'todo'): rostro(f)
print('relieve_angel.png y rostros')
