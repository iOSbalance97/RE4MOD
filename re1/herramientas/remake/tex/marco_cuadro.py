"""marco_cuadro.py: tira de moldura dorada para los marcos de los cuadros, sacada del larguero izquierdo de
EO_gakubuchi1 (esquina de marco con el centro negro). Se recorta solo la moldura (sin el hueco negro), cuatro
periodos exactos de las cuentas para que se repita sin costura a lo largo de cada larguero.
Salida: /home/claude/uc/m/re5/marco_cuadro_tira.png (u: de fuera a dentro, v: a lo largo)"""
import numpy as np
from PIL import Image
a = np.asarray(Image.open('/home/claude/uc/m/r101/EO_gakubuchi1.png').convert('RGB'), float)
tira = a[53:83, 0:34].copy()          # un periodo exacto (fila 53 ~ fila 83: diferencia mínima)
tira = np.concatenate([tira] * 4, 0)
im = Image.fromarray(np.clip(tira, 0, 255).astype(np.uint8)).resize((64, 256), Image.LANCZOS)
im.save('/home/claude/uc/m/re5/marco_cuadro_tira.png')
q = np.asarray(im, float); print('costura', round(abs(q[0] - q[-1]).mean(), 1), 'negro', round(float((q.max(2) < 30).mean()), 3))
