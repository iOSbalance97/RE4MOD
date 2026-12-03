"""marco_continuo.py: texturas del marco de puerta sin cortes ni manchas.
- marco_perfil.png (64x512): la pilastra tallada del castillo (r20c_01_056) con la luz igualada a lo largo (quitaba
  zonas claras y oscuras) y recortada a 8 motivos exactos, así se repite sin costura en jambas y cabezal.
- marco_cornisa.png: la cornisa tallada (r20a_01_078) igualada a lo ancho, cerrada sin costura y con el tono del perfil."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
D = '/home/claude/uc/m/re5'
a = np.asarray(Image.open(f'{D}/marco_jamba.png').convert('RGB'), float)
def plano(a, eje, s=40):
    L = a.mean(2).mean(1 - eje); r = gaussian_filter1d(L, s, mode='nearest')
    sh = [1, 1, 1]; sh[eje] = -1
    return a / (r.reshape(sh) / r.mean())
def periodo(g, lo, hi):
    g = g - g.mean(); ac = np.array([(g[:-k] * g[k:]).mean() for k in range(lo, hi)])
    return lo + int(np.argmax(ac))
f = plano(a, 0)
p1 = periodo(f.mean(2)[:, 20:44].mean(1), 40, 80)
# periodo fino: el máximo de autocorrelación en torno a 8 periodos
g = f.mean(2)[:, 20:44].mean(1); g -= g.mean()
c = [(k, (g[:-k] * g[k:]).mean()) for k in range(8 * p1 - 12, 8 * p1 + 12) if k < len(g) - 20]
p8 = max(c, key=lambda t: t[1])[0] if c else 8 * p1
y0 = 20; blk = f[y0:y0 + p8]
# fundido de 6 px en la junta para que no quede escalón
n = 6
for i in range(n):
    t = (i + 1) / (n + 1); blk[i] = blk[i] * t + f[y0 + p8 + i] * (1 - t) if y0 + p8 + i < len(f) else blk[i]
im = Image.fromarray(np.clip(blk, 0, 255).astype(np.uint8)).resize((64, 512), Image.LANCZOS)
im.save(f'{D}/marco_perfil.png')
pr = np.asarray(im, float)
print('perfil: periodo', p1, '8 periodos', p8, 'luz por tramos', np.round(pr.mean(2).mean(1).reshape(8, 64).mean(1)), 'costura', abs(pr[0] - pr[-1]).mean())
# cornisa: el friso de volutas sin la costilla del borde, igualado y en espejo (panel + panel volteado): sin cortes en
# ninguna junta y simétrico en el eje de la puerta
d = np.asarray(Image.open(f'{D}/marco_dintel.png').convert('RGB'), float)
fd = plano(d[:, 4:220], 1, 60)
blk = np.concatenate([fd, fd[:, ::-1]], 1)
blk = blk * (pr.reshape(-1, 3).mean(0) / blk.reshape(-1, 3).mean(0))          # mismo tono que el perfil
Image.fromarray(np.clip(blk, 0, 255).astype(np.uint8)).resize((512, 256), Image.LANCZOS).save(f'{D}/marco_cornisa.png')
q = np.asarray(Image.open(f'{D}/marco_cornisa.png'), float)
print('cornisa: luz', np.round(q.mean(2).mean(0).reshape(8, 64).mean(1)), 'costura', abs(q[:, 0] - q[:, -1]).mean())
