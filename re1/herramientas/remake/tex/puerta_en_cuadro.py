"""Cuadro-puerta de r106: dibuja sobre la pintura de UC el contorno de la hoja de la puerta (junta hundida con
sombra y filo de luz, como una hoja cortada en el lienzo), con dos bisagras y un pomo pequeños. Escala x4."""
from PIL import Image, ImageDraw, ImageFilter
import sys
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); W0, H0 = im.size; K = 4
im = im.resize((W0 * K, H0 * K), Image.LANCZOS); W, H = im.size
# lienzo: u 0..1 = x -1.05..1.05; v 0..1 = 2.71 m desde el pie del cuadro (v=0 abajo)
def px(x, y): return ((x + 1.05) / 2.10 * W, (1 - y / 2.71) * H)
x0, x1, y1 = -0.56, 0.56, 2.02            # hoja de 1.12 x 2.02 m desde el pie del cuadro
a = px(x0, 0); b = px(x1, y1)
L, T, R, B = a[0], b[1], b[0], H + 4
sh = Image.new('L', (W, H), 0); d = ImageDraw.Draw(sh)
d.line([(L, B), (L, T), (R, T), (R, B)], fill=255, width=11, joint='curve')
sh = sh.filter(ImageFilter.GaussianBlur(2.0))
hi = Image.new('L', (W, H), 0); d = ImageDraw.Draw(hi)       # filo iluminado (luz de arriba-izquierda) dentro de la junta
d.line([(L + 8, B), (L + 8, T + 8), (R - 8, T + 8)], fill=150, width=3)
d.line([(R + 7, T + 7), (R + 7, B)], fill=90, width=3)
hi = hi.filter(ImageFilter.GaussianBlur(1.0))
osc = Image.new('RGB', (W, H), (10, 8, 6)); cla = Image.new('RGB', (W, H), (235, 215, 170))
im = Image.composite(osc, im, sh.point(lambda v: int(v * 0.92)))
im = Image.composite(cla, im, hi.point(lambda v: int(v * 0.55)))
d = ImageDraw.Draw(im)
for yy in (0.35, 1.67):                   # bisagras a la izquierda
    p, q = px(x0, yy), px(x0 + 0.035, yy + 0.16)
    d.rectangle([p[0] - 3, q[1], q[0], p[1]], fill=(70, 55, 30), outline=(20, 15, 8))
c = px(x1 - 0.09, 0.98); r = 0.028 / 2.10 * W  # pomo
d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(150, 115, 55), outline=(30, 22, 10))
d.ellipse([c[0] - r * 0.45 - r * 0.25, c[1] - r * 0.45 - r * 0.25, c[0] + r * 0.2, c[1] + r * 0.2], fill=(225, 195, 120))
im.save(dst)
