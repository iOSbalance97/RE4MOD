"""estela.py: texturas de la estela de la punta de flecha (r10b): piedra caliza vieja con musgo, medallón tallado con
anillos y rayos alrededor del hueco, interior del hueco, y la inscripción en latín"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
C = '/home/claude/re1gc/castillo/'; O = '/home/claude/uc/m/m10b/'
rng = np.random.default_rng(7)
def ruido(n, esc, seed):
    r = np.random.default_rng(seed); a = np.zeros((n, n)); amp = 1
    for o in range(5):
        m = r.random((max(2, n * 2 ** o // esc), max(2, n * 2 ** o // esc)))
        a += amp * np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), float) / 255; amp *= 0.5
    return (a - a.min()) / (a.max() - a.min())
# piedra base: zona lisa de una lápida del castillo, a tono gris cálido, con manchas de líquen y musgo en la base
base = np.asarray(Image.open(C + 'r209_01_085.png').convert('RGB').crop((70, 70, 186, 186)).resize((512, 512), Image.LANCZOS), float)
base = base * 0.55 + np.asarray(Image.open(C + 'r21a_01_057.png').convert('RGB').crop((0, 0, 256, 128)).resize((512, 512), Image.LANCZOS), float) * 0.45
g = base.mean(-1, keepdims=True); base = g * np.array([1.02, 0.98, 0.90]) * 1.05
n = ruido(512, 64, 1)[..., None]; base *= 0.85 + 0.25 * n
mus = np.clip((ruido(512, 32, 2) - 0.55) * 4, 0, 1)[..., None] * np.linspace(0.2, 1, 512)[:, None, None]
base = base * (1 - 0.55 * mus) + mus * 0.55 * np.array([58, 70, 38])
liq = np.clip((ruido(512, 16, 3) - 0.7) * 6, 0, 1)[..., None]; base = base * (1 - 0.3 * liq) + liq * 0.3 * np.array([150, 140, 100])
piedra = np.clip(base, 0, 255)
Image.fromarray(piedra.astype(np.uint8)).save(O + 'estela_piedra.png')
# medallón: relieve tallado (anillos concéntricos, 16 rayos, cordón) iluminado desde arriba a la izquierda
N = 512; yy, xx = (np.mgrid[0:N, 0:N] - N / 2 + 0.5) / (N / 2); r = np.hypot(xx, yy); th = np.arctan2(yy, xx)
alt = np.zeros((N, N))
alt += np.where(r > 0.93, 0.0, 0.0) + 0.6 * np.exp(-((r - 0.90) / 0.025) ** 2)          # bocel exterior
alt -= 0.5 * np.exp(-((r - 0.84) / 0.015) ** 2)                                     # ranura
cord = 0.5 + 0.5 * np.sin(th * 48 + (r - 0.78) * 60)
alt += 0.35 * np.exp(-((r - 0.78) / 0.03) ** 2) * cord                              # cordón trenzado
ray = 0.5 + 0.5 * np.cos(th * 16)
alt += np.where((r > 0.40) & (r < 0.70), 0.30 * ray ** 6 * np.clip((0.70 - r) / 0.3, 0, 1) * 1.0, 0)  # rayos
alt += 0.4 * np.exp(-((r - 0.72) / 0.02) ** 2) - 0.3 * np.exp(-((r - 0.36) / 0.02) ** 2)
alt = np.asarray(Image.fromarray(np.clip(alt * 120 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), float) / 120
gx = np.gradient(alt, axis=1); gy = np.gradient(alt, axis=0)
luz = np.clip(1.0 - (gx * 1.0 + gy * 1.4) * 14, 0.35, 1.7)
pm = np.asarray(Image.fromarray(piedra.astype(np.uint8)).resize((N, N)), float)
ao = np.clip(1 - 0.35 * (alt.min() - alt + 0.0) * 0, 0.6, 1)
med = pm * luz[..., None] * (0.92 + 0.1 * (alt - alt.mean())[..., None])
sucio = np.exp(-((r - 0.84) / 0.03) ** 2)[..., None]; med = med * (1 - 0.35 * sucio) + sucio * 0.35 * np.array([40, 45, 28])     # musgo en la ranura
Image.fromarray(np.clip(med, 0, 255).astype(np.uint8)).save(O + 'estela_medallon.png')
# hueco: piedra más oscura, polvo y bordes gastados
h = pm * 0.42 * (0.8 + 0.3 * ruido(512, 32, 9)[..., None]) * np.array([0.95, 0.95, 1.0])
Image.fromarray(np.clip(h, 0, 255).astype(np.uint8)).save(O + 'estela_hueco.png')
# inscripción grabada (latín capital): 'DONDE DESCANSA LA FLECHA, SE ABRIRÁ LA PUERTA'
W, H = 768, 192; im = Image.new('L', (W, H), 128); d = ImageDraw.Draw(im)
try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 40); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 32)
except Exception: f = f2 = ImageFont.load_default()
for txt, y, ff in (('VBI · SAGITTA · QVIESCIT', 30, f), ('PORTA · MORTVORVM · PATEBIT', 100, f2)):
    w = d.textlength(txt, font=ff); d.text(((W - w) / 2, y), txt, fill=40, font=ff)
a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)), float) / 128
gx = np.gradient(a, axis=1); gy = np.gradient(a, axis=0); l = np.clip(1 + (gx + gy * 1.3) * 4, 0.4, 1.5)
pi = np.asarray(Image.fromarray(piedra.astype(np.uint8)).resize((768, 768)).crop((0, 240, 768, 432)), float)
ins = pi * l[..., None] * (0.55 + 0.45 * np.clip(a, 0, 1))[..., None]
Image.fromarray(np.clip(ins, 0, 255).astype(np.uint8)).save(O + 'estela_inscripcion.png')
print('ok')
