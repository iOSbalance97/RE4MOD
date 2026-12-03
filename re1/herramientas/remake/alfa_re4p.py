"""alfa_re4p.py: devuelve el alfa a las texturas de las piezas de RE4 ya volcadas (modelos/re4p/<sala>_<w>/).
En RE4 el alfa va en una textura I4 aparte (Part.flags bit 2, Part.alpha_tex); pieza2obj solo guardaba el color, y
lo transparente salía negro (mantel de la mesa, cristales y llamas de lámparas, etc.). Se mezcla en el PNG como canal A."""
import sys, struct, os, glob, re
sys.path.insert(0, '/home/claude/tools'); sys.path.insert(0, '/home/claude/re4src/tools'); sys.path.insert(0, '/home/claude/re4src/tools/motion')
import numpy as np
import re4inject as RI, drs, meshbin, gxtex
from PIL import Image
RP = '/home/claude/re1gc/modelos/re4p'
CACHE = {}
def sala_smd(sala):
    if sala in CACHE: return CACHE[sala]
    das = glob.glob(f'/home/claude/disc/ext1/files/St*/{sala}.das')[0]
    sig, sr, snd, body, c = RI.read_das(das); e, _ = RI.parse_body(body)
    smd = [d for t, d in e if drs.tag_name(t) == 'SMD'][0]
    ver, flag, nw, bt, tt, mt = struct.unpack_from('>BBHIII', smd, 0)
    tpl_o = tt + struct.unpack_from('>I', smd, tt)[0]; tx = gxtex.parse_tpl(smd[tpl_o:])
    nbin = max(smd[0x10 + 0x48 * w + 0x24] for w in range(nw)) + 1
    offs = [bt + struct.unpack_from('>I', smd, bt + 4 * i)[0] for i in range(nbin)] + [tpl_o]
    CACHE[sala] = (smd, tx, offs); return CACHE[sala]
def pares(sala, w):
    smd, tx, offs = sala_smd(sala)
    b = smd[0x10 + 0x48 * w + 0x24]; m = meshbin.parse(smd[offs[b]:offs[b + 1]])
    return {p.tex_id: p.alpha_tex for p in m.parts if p.flags & 4}, tx
ORIGEN = {'candelero': ('r210', 41)}
n = 0
for d in sorted(glob.glob(f'{RP}/*')):
    nom = os.path.basename(d)
    mm = re.match(r'^(r[0-9a-f]{3})_(\d+)$', nom)
    if nom in ORIGEN: sala, w = ORIGEN[nom]
    elif mm: sala, w = mm.group(1), int(mm.group(2))
    else: continue
    try: pa, tx = pares(sala, w)
    except Exception as ex: print(nom, 'sin SMD', ex); continue
    for t, a in pa.items():
        f = f'{d}/{sala}_t{t}.png'
        if not os.path.exists(f): continue
        col = Image.open(f).convert('RGBA'); al = Image.fromarray(tx[a].decode()).convert('L').resize(col.size, Image.BILINEAR)
        arr = np.asarray(col).copy(); arr[..., 3] = np.asarray(al)
        Image.fromarray(arr).save(f); n += 1
        print(nom, f'{sala}_t{t}', '<- alfa', a, 'transparente', round(float((arr[..., 3] < 128).mean()), 2))
print(n, 'texturas con alfa')
