"""sala_mansion.py rNNN salida : sala de la mansión modelada desde la colisión del REmake, con las texturas del comedor de UC
(papel pintado, zócalo de cuarterones de madera, listel, cornisa y techo de casetones) y puertas de madera en cada puerta del REmake.
Paredes lisas de doble cara a la altura real (sin rendijas: siguen la colisión), rampas -> peldaños, techo a +3 m."""
import sys, os, json
import numpy as np
from collections import defaultdict
from PIL import Image
sys.path.insert(0, '/home/claude/tools'); from hmap import floors, heights
r, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
CAS = os.environ.get('CAS', '/home/claude/uc/m/r103')
OSC = float(os.environ.get('OSCURO', 0.8))
TEXF = {'cas_papel_verde': 0.62}
TEX = dict(papel='cas_papel_verde', zocalo='cas_zocalo', listel='cas_listel', techo='cas_techo_cas', suelo='cas_tablas',
           huella='cas_tablas', tabica='cas_listel', puerta='cas_puerta', marco='cas_listel', pomo='cas_pomo')
if os.environ.get('TEXJSON'): TEX.update(json.loads(os.environ['TEXJSON'])); TEXF = {}
# por debajo de Y_BAJO (cripta bajo un exterior) otras texturas: TEX_BAJO = {textura de arriba: textura de abajo}
TEX_BAJO = json.loads(os.environ.get('TEX_BAJO', '{}')); Y_BAJO = float(os.environ.get('Y_BAJO', -1e9))
for t in set(TEX.values()) | set(TEX_BAJO.values()):
    im = np.asarray(Image.open(f'{CAS}/{t}.png').convert('RGB'), np.float32) * OSC * TEXF.get(t, 1.0)
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(f'{out}/{t}.png')
col = f'/home/claude/re1gc/salas/{r}/colision.obj'
V = []; Fi = []
for l in open(col):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('f '): Fi.append([int(x.split('/')[0]) - 1 for x in l.split()[1:4]])
V = np.array(V); Fi = np.array(Fi); T = V[Fi]
if os.environ.get('CAJA'):
    _c = [float(v) for v in os.environ['CAJA'].split(',')]; _m = T.mean(1)
    _k = (_m[:, 0] >= _c[0]) & (_m[:, 0] <= _c[1]) & (_m[:, 1] >= _c[2]) & (_m[:, 1] <= _c[3]) & (_m[:, 2] >= _c[4]) & (_m[:, 2] <= _c[5])
    T = T[_k]
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1) / 2; n /= 2 * a[:, None] + 1e-12
TF = floors(col); ALTO = float(os.environ.get('ALTO', 3.0))
geo = defaultdict(list)
def tri(m, p, uv, dos=True):
    if TEX_BAJO and m in TEX_BAJO and np.mean(np.array(p, float)[:, 1]) < Y_BAJO: m = TEX_BAJO[m]
    geo[m].append((np.array(p, float), np.array(uv, float)))
    if dos: geo[m].append((np.array(p, float)[::-1], np.array(uv, float)[::-1]))
def quad(m, p, uv, dos=True):
    tri(m, [p[0], p[1], p[2]], [uv[0], uv[1], uv[2]], dos); tri(m, [p[0], p[2], p[3]], [uv[0], uv[2], uv[3]], dos)
def caja(p0, p1, m, esc=0.5):
    x0, y0, z0 = p0; x1, y1, z1 = p1
    P = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]
    for (i, j, k, l), ej in (((0, 1, 2, 3), (0, 1)), ((5, 4, 7, 6), (0, 1)), ((4, 0, 3, 7), (2, 1)), ((1, 5, 6, 2), (2, 1)), ((3, 2, 6, 7), (0, 2)), ((4, 5, 1, 0), (0, 2))):
        q = [np.array(P[i], float), np.array(P[j], float), np.array(P[k], float), np.array(P[l], float)]
        quad(m, q, [[q_[ej[0]] / esc, q_[ej[1]] / esc] for q_ in q], dos=False)
# marcos de puerta tallados (texturas del castillo de RE4, igualadas y sin costura: tex/marco_continuo.py):
# un solo arquitrabe cuyo dibujo corre seguido de la base de una jamba, por el cabezal, a la base de la otra
MJ, MD = 'cas_marco_jamba', 'cas_marco_dintel'
for _n, _f in ((MJ, 'marco_perfil'), (MD, 'marco_cornisa')):
    _im = np.asarray(Image.open(f'/home/claude/uc/m/re5/{_f}.png').convert('RGB'), np.float32) * OSC
    Image.fromarray(np.clip(_im, 0, 255).astype(np.uint8)).save(f'{out}/{_n}.png')
# marco de piedra tallada (exteriores): la misma talla continua, en el tono de la piedra de la sala
if os.environ.get('MARCO_PIEDRA') == '1':
    _st = np.asarray(Image.open(f'{CAS}/{TEX["listel"]}.png').convert('RGB'), np.float32).reshape(-1, 3).mean(0) * OSC * 0.62
    for _n in (MJ, MD):
        _im = np.asarray(Image.open(f'{out}/{_n}.png').convert('RGB'), np.float32); _L = _im.mean(2, keepdims=True)
        _im = _L / max(_L.mean(), 1) * _st
        Image.fromarray(np.clip(_im, 0, 255).astype(np.uint8)).save(f'{out}/{_n}.png')
    _pf = f'{out}/{TEX["puerta"]}.png'; _pu = np.asarray(Image.open(_pf).convert('RGB'), np.float32) * float(os.environ.get('PUERTA_OSC', 0.6))
    Image.fromarray(np.clip(_pu, 0, 255).astype(np.uint8)).save(_pf)
# la hoja de la puerta, del mismo tono que el marco (si no, en unas salas la hoja salía más clara que el marco)
if os.environ.get('PUERTA_COMO_MARCO', '1') == '1' and os.environ.get('MARCO_PIEDRA') != '1':
    _mj = np.asarray(Image.open(f'{out}/{MJ}.png').convert('RGB'), np.float32).reshape(-1, 3).mean(0)
    _pf = f'{out}/{TEX["puerta"]}.png'; _pu = np.asarray(Image.open(_pf).convert('RGB'), np.float32)
    _pu = _pu * (_mj / np.maximum(_pu.reshape(-1, 3).mean(0), 1))
    Image.fromarray(np.clip(_pu, 0, 255).astype(np.uint8)).save(_pf)
def marco_puerta(P, W_, H_, w=0.14, cf=0.08, cr=0.03, c0=0.006):
    """marco propio de una puerta: arquitrabe a inglete con el perfil continuo (u: de fuera a dentro igual en jambas y
    cabezal, así las molduras casan en el inglete; v: longitud a lo largo del eje del marco, un único recorrido de lado a
    lado), retornos, plintos y cornisa encima con el mismo tono. Sin caras coincidentes ni piezas que se crucen."""
    a0, a1 = -W_ / 2, W_ / 2; per = w * 8          # la franja es 1:8
    def Q(m, pts, uv): quad(m, [P(*p_) for p_ in pts], uv, dos=True)
    SJ = H_ + w / 2; SH = W_ + w          # recorrido del eje: jamba izquierda, cabezal, jamba derecha
    vI = lambda y: y / per
    vH = lambda x: (SJ + (x - (a0 - w / 2))) / per
    vD = lambda y: (SJ + SH + (SJ - y)) / per
    uJ = lambda x, izq: ((x - (a0 - w)) / w) if izq else (((a1 + w) - x) / w)
    uH = lambda y: (H_ + w - y) / w
    # frente (c = cf)
    pts = [(a0 - w, 0, cf), (a0, 0, cf), (a0, H_, cf), (a0 - w, H_ + w, cf)]
    Q(MJ, pts, [[uJ(p[0], True), vI(p[1])] for p in pts])
    pts = [(a1, 0, cf), (a1 + w, 0, cf), (a1 + w, H_ + w, cf), (a1, H_, cf)]
    Q(MJ, pts, [[uJ(p[0], False), vD(p[1])] for p in pts])
    pts = [(a0, H_, cf), (a1, H_, cf), (a1 + w, H_ + w, cf), (a0 - w, H_ + w, cf)]
    Q(MJ, pts, [[uH(p[1]), vH(p[0])] for p in pts])
    # retornos: interior (hacia la hoja) y exterior (hacia la pared), con el filete del borde de la franja
    for x_, izq, uu in ((a0, True, (0.93, 1.0)), (a1, False, (0.93, 1.0)), (a0 - w, True, (0.0, 0.07)), (a1 + w, False, (0.0, 0.07))):
        yt = H_ if uu[0] > 0.5 else H_ + w; c_in = cr if uu[0] > 0.5 else c0
        vf = vI if izq else vD
        pts = [(x_, 0, c_in), (x_, 0, cf), (x_, yt, cf), (x_, yt, c_in)]
        Q(MJ, pts, [[uu[0], vf(0)], [uu[1], vf(0)], [uu[1], vf(yt)], [uu[0], vf(yt)]])
    Q(MJ, [(a0, H_, cr), (a1, H_, cr), (a1, H_, cf), (a0, H_, cf)], [[0.93, vH(a0)], [0.93, vH(a1)], [1.0, vH(a1)], [1.0, vH(a0)]])
    Q(MJ, [(a0 - w, H_ + w, c0), (a1 + w, H_ + w, c0), (a1 + w, H_ + w, cf), (a0 - w, H_ + w, cf)], [[0.0, vH(a0 - w)], [0.0, vH(a1 + w)], [0.07, vH(a1 + w)], [0.07, vH(a0 - w)]])
    # cornisa tallada sobre el cabezal, centrada (el motivo arranca simétrico desde el eje de la puerta)
    hc, e = 0.20, 0.05; b0, b1 = H_ + w, H_ + w + hc; x0, x1 = a0 - w - e, a1 + w + e; cc = cf + 0.04
    npar_ = 2 * max(1, round((x1 - x0) / (hc * 2.3) / 2)) - 1          # pares panel+espejo, impar: el eje de la puerta cae en una junta de espejo
    pu = (x1 - x0) / npar_; uc = lambda x: (x - x0) / pu
    Q(MD, [(x0, b0, cc), (x1, b0, cc), (x1, b1, cc), (x0, b1, cc)], [[uc(x0), 0], [uc(x1), 0], [uc(x1), 1], [uc(x0), 1]])
    Q(MD, [(x0, b1, cc), (x1, b1, cc), (x1, b1, c0), (x0, b1, c0)], [[uc(x0), 0.92], [uc(x1), 0.92], [uc(x1), 1], [uc(x0), 1]])
    Q(MD, [(x1, b0, c0), (x1, b0, cc), (x0, b0, cc), (x0, b0, c0)], [[uc(x1), 0], [uc(x1), 0.04], [uc(x0), 0.04], [uc(x0), 0]])
    for x_, sg in ((x0, -1), (x1, 1)):
        pts = [(x_, b0, c0), (x_, b0, cc), (x_, b1, cc), (x_, b1, c0)]
        Q(MD, pts, [[0.02, 0], [0.02 + (cc - c0) / pu, 0], [0.02 + (cc - c0) / pu, 1], [0.02, 1]])
    # plintos: bloque liso con las bandas bajas de la cornisa (filete y dentículos), mismo tono
    for ai, ao in ((a0 + 0.005, a0 - w - 0.015), (a1 - 0.005, a1 + w + 0.015)):
        lo, hi = min(ai, ao), max(ai, ao); cp = cf + 0.015; hp = 0.26
        Q(MD, [(lo, 0.002, cp), (hi, 0.002, cp), (hi, hp, cp), (lo, hp, cp)], [[uc(lo), 0.0], [uc(hi), 0.0], [uc(hi), 0.2], [uc(lo), 0.2]])
        Q(MD, [(lo, hp, cp), (hi, hp, cp), (hi, hp, c0), (lo, hp, c0)], [[uc(lo), 0.2], [uc(hi), 0.2], [uc(hi), 0.22], [uc(lo), 0.22]])
        for x_ in (lo, hi):
            pts = [(x_, 0.002, c0), (x_, 0.002, cp), (x_, hp, cp), (x_, hp, c0)]
            Q(MD, pts, [[0.02, 0.0], [0.02 + (cp - c0) / pu, 0.0], [0.02 + (cp - c0) / pu, 0.2], [0.02, 0.2]])
_TOPE = [[float(v) for v in c_.split(',')] for c_ in os.environ.get('TOPE_PAREDES', '').split(';') if c_]          # x0,x1,z0,z1,ymax: muros que no pasan de ymax (foso abierto)
_TCORTE = [[float(v) for v in c_.split(',')] for c_ in os.environ.get('TECHO_CORTE', '').split(';') if c_]          # x0,x1,zmax: techos recortados a z <= zmax
def recorte_techo(q):
    """polígono del techo (3 puntos) recortado contra los planos de TECHO_CORTE; devuelve lista de triángulos"""
    c_ = q.mean(0)
    for x0_, x1_, zc_ in _TCORTE:
        if not (x0_ <= c_[0] <= x1_ or any(x0_ <= p_[0] <= x1_ for p_ in q)): continue
        pol = []
        for i_ in range(len(q)):
            a_, b_ = q[i_], q[(i_ + 1) % len(q)]; ia, ib = a_[2] <= zc_, b_[2] <= zc_
            if ia: pol.append(a_)
            if ia != ib: t_ = (zc_ - a_[2]) / (b_[2] - a_[2]); pol.append(a_ + (b_ - a_) * t_)
        if len(pol) < 3: return []
        return [np.array([pol[0], pol[k], pol[k + 1]]) for k in range(1, len(pol) - 1)]
    return [q]
def techo_y(x, z, yf):
    h = heights(TF, x, z); h = h[h > yf + 0.5]
    return yf + (min(ALTO, h.min() - yf - 0.12) if len(h) else ALTO)
plano = n[:, 1] > 0.97; rampa = (n[:, 1] > 0.45) & ~plano; pared = np.abs(n[:, 1]) < 0.35
if os.environ.get('SIN_TECHOS_COL'):          # superficies de colisión que hacen de techo (hay suelo 2.5-3.6 m debajo)
    _tc = np.array([bool(np.any((heights(TF, *c_[[0, 2]]) < c_[1] - 2.5) & (heights(TF, *c_[[0, 2]]) > c_[1] - 3.6))) for c_ in T.mean(1)])
    plano &= ~_tc; rampa &= ~_tc
E = 1.4
# ---------------- suelos y techos
_REC = None
if os.environ.get('SUELO_RECORTE'):          # exteriores: el suelo de losas solo donde se pisa (el resto lo cubre el césped de piezas)
    from scipy.spatial import cKDTree as _KD
    _FL = np.load(os.environ['SUELO_RECORTE']); _REC = (_KD(_FL[:, [0, 2]]), _FL)
def suelo_recortado(t3, c=0.5):
    a_, b_, c_ = t3; nn_ = np.cross(b_ - a_, c_ - a_)
    if abs(nn_[1]) < 1e-9: return
    x0_, x1_ = t3[:, 0].min(), t3[:, 0].max(); z0_, z1_ = t3[:, 2].min(), t3[:, 2].max()
    def dentro(px_, pz_):
        d0 = (b_[0] - a_[0]) * (pz_ - a_[2]) - (b_[2] - a_[2]) * (px_ - a_[0]); d1 = (c_[0] - b_[0]) * (pz_ - b_[2]) - (c_[2] - b_[2]) * (px_ - b_[0]); d2 = (a_[0] - c_[0]) * (pz_ - c_[2]) - (a_[2] - c_[2]) * (px_ - c_[0])
        return (d0 >= 0 and d1 >= 0 and d2 >= 0) or (d0 <= 0 and d1 <= 0 and d2 <= 0)
    yof = lambda px_, pz_: a_[1] - (nn_[0] * (px_ - a_[0]) + nn_[2] * (pz_ - a_[2])) / nn_[1]
    for gx in np.arange(np.floor(x0_ / c) * c, x1_, c):
        for gz in np.arange(np.floor(z0_ / c) * c, z1_, c):
            cx_, cz_ = gx + c / 2, gz + c / 2
            if not dentro(cx_, cz_): continue
            ks_ = _REC[0].query_ball_point([cx_, cz_], 0.42)          # algún punto pisable cerca y a esa altura
            if not any(abs(_REC[1][k_, 1] - yof(cx_, cz_)) < 0.35 for k_ in ks_): continue
            q_ = np.array([[gx, yof(gx, gz), gz], [gx, yof(gx, gz + c), gz + c], [gx + c, yof(gx + c, gz + c), gz + c], [gx + c, yof(gx + c, gz), gz]])
            quad(TEX['suelo'], q_, q_[:, [0, 2]] / E)
for t3 in T[plano]:
    if t3[:, 1].mean() > float(os.environ.get('SUELO_MAX', 99)) or t3[:, 1].mean() < float(os.environ.get('SUELO_MIN', -99)): continue
    if _REC is not None: suelo_recortado(t3)
    else: tri(TEX['suelo'], t3, t3[:, [0, 2]] / E)
    if os.environ.get('SIN_TECHO'): continue          # exterior: cielo abierto
    q = t3.copy(); q[:, 1] = [techo_y(p[0], p[2], p[1]) for p in t3]
    for q_ in recorte_techo(q): tri(TEX['techo'], q_, q_[:, [0, 2]] / 1.0)
# ---------------- paredes por bandas: zócalo, listel, papel y cornisa
BANDAS = [(0.0, 0.95, 'zocalo', 0.95), (0.95, 1.03, 'listel', 0.5), (1.03, ALTO - 0.16, 'papel', float(os.environ.get('PAPEL_ESC', 0.9))), (ALTO - 0.16, ALTO + 0.4, 'listel', 0.5)]
npar = 0
# las dos mitades de un muro sobre una rampa (y los duplicados) se tratan como un solo muro: si no, cada mitad
# ponía sus bandas desde su diagonal y se solapaban (parpadeo)
_TP = T[pared]; _NP = n[pared]
_EXT = [[float(v) for v in c_.split(',')] for c_ in os.environ.get('EXCLUIR_TRI', '').split(';') if c_]          # triángulos de muro sueltos que no llevan papel (fuera)
if _EXT:
    _ct = _TP.mean(1); _k = np.array([not any(b_[0] <= c_[0] <= b_[1] and b_[2] <= c_[2] <= b_[3] for b_ in _EXT) for c_ in _ct], bool)
    _TP = _TP[_k]; _NP = _NP[_k]
_gp = list(range(len(_TP)))
def _raiz(i):
    while _gp[i] != i: _gp[i] = _gp[_gp[i]]; i = _gp[i]
    return i
for i_ in range(len(_TP)):
    for j_ in range(i_ + 1, len(_TP)):
        if _NP[i_] @ _NP[j_] < 0.995 or abs((_TP[j_][0] - _TP[i_][0]) @ _NP[i_]) > 0.03: continue
        dd_ = np.linalg.norm(_TP[i_][:, None] - _TP[j_][None], axis=2); _sh = np.nonzero(dd_.min(1) < 0.06)[0]
        if len(_sh) >= 3 or (len(_sh) == 2 and np.hypot(*(_TP[i_][_sh[0]] - _TP[i_][_sh[1]])[[0, 2]]) > 0.1): _gp[_raiz(j_)] = _raiz(i_)
_GR = {}
for i_ in range(len(_TP)): _GR.setdefault(_raiz(i_), []).append(i_)
_MUROS = [(np.concatenate([_TP[k] for k in l_]), _NP[g_], [(_TP[k][a_], _TP[k][b_]) for k in l_ for a_, b_ in ((0, 1), (1, 2), (2, 0))]) for g_, l_ in _GR.items()]
_EXP = [[float(v) for v in c_.split(',')] for c_ in os.environ.get('EXCLUIR_PAREDES', '').split(';') if c_]          # muebles que la colisión da como muro: no llevan papel
for t3, nn, _EDG in _MUROS:
    _cm = t3.mean(0)
    if any(b_[0] <= _cm[0] <= b_[1] and b_[2] <= _cm[2] <= b_[3] for b_ in _EXP): continue
    if t3[:, 1].max() - t3[:, 1].min() < float(os.environ.get('PARED_MIN_ALTO', 0)): continue          # barandillas (muros bajos de colisión): van aparte
    h_ = np.array([-nn[2], 0, nn[0]]); h_ /= np.linalg.norm(h_) + 1e-12
    pr = t3 @ h_; A_, B_ = t3[pr.argmin()], t3[pr.argmax()]
    if pr.max() - pr.min() < 0.03: continue
    ya = t3[:, 1].min(); nh = np.array([nn[0], 0, nn[2]]) / (np.hypot(nn[0], nn[2]) + 1e-12)
    amb = 0
    for sg in (1, -1):
        q = t3.mean(0) + sg * 0.35 * nh; hh = heights(TF, q[0], q[2]); amb += int(np.any((hh > ya - 0.6) & (hh < ya + 0.6)))
    if amb == 2 and t3[:, 1].max() - ya < 1.3:          # escalón o murete: solo su altura
        yt_ = t3[:, 1].max()
        quad(TEX['tabica'], [A_ * [1, 0, 1] + [0, ya, 0], B_ * [1, 0, 1] + [0, ya, 0], B_ * [1, 0, 1] + [0, yt_, 0], A_ * [1, 0, 1] + [0, yt_, 0]],
             [[pr.min() / 0.5, ya / 0.5], [pr.max() / 0.5, ya / 0.5], [pr.max() / 0.5, yt_ / 0.5], [pr.min() / 0.5, yt_ / 0.5]]); continue
    # columnas a lo largo de la pared (las rampas tienen el suelo inclinado)
    nu_ = max(1, int(np.ceil((pr.max() - pr.min()) / 0.5)))
    cols = []
    for i in range(nu_ + 1):
        u = i / nu_; pu = pr.min() + (pr.max() - pr.min()) * u; q = A_ + (B_ - A_) * u; ys_ = []
        for e0, e1 in _EDG:
            a0, a1 = e0 @ h_, e1 @ h_
            if min(a0, a1) - 0.08 <= pu <= max(a0, a1) + 0.08 and abs(a1 - a0) > 0.05:
                pc_ = min(max(pu, min(a0, a1)), max(a0, a1)); ys_.append(e0[1] + (e1[1] - e0[1]) * (pc_ - a0) / (a1 - a0))
        yf = min(ys_) if ys_ else ya
        _hs = [h_ for sg_ in (1, -1) for h_ in heights(TF, q[0] + sg_ * nh[0] * 0.25, q[2] + sg_ * nh[2] * 0.25) if float(os.environ.get('SUELO_MIN', -99)) < h_ < float(os.environ.get('SUELO_MAX', 99))]
        if _hs and not any(abs(h_ - yf) < 0.3 for h_ in _hs) and any(h_ > yf for h_ in _hs): yf = min(h_ for h_ in _hs if h_ > yf)          # muro de colisión que baja por debajo del suelo
        if os.environ.get('PARED_ALTA') and _hs: yf = max(yf, max(_hs))          # muro entre dos suelos: arranca del más alto (el otro lado lo tapa piezas)
        # lado del paso para el techo
        ytop = max(techo_y(q[0] + nh[0] * 0.2, q[2] + nh[2] * 0.2, yf), techo_y(q[0] - nh[0] * 0.2, q[2] - nh[2] * 0.2, yf))
        _hc = [h_ for h_ in _hs if yf < h_ < yf + 1.2]
        if _hc: ytop = max(ytop, max(techo_y(q[0] + sg_ * nh[0] * 0.2, q[2] + sg_ * nh[2] * 0.2, max(_hc)) for sg_ in (1, -1)))          # rampa junto al muro: techo de la rampa
        for x0_, x1_, z0_, z1_, ym_ in _TOPE:
            if x0_ <= q[0] <= x1_ and z0_ <= q[2] <= z1_: ytop = min(ytop, ym_)
        cols.append((q, pu, yf, ytop))
    for (q0, p0, y0, t0), (q1, p1, y1, t1) in zip(cols[:-1], cols[1:]):
        for b0, b1, tx, esc in BANDAS:
            ya0, yb0 = y0 + b0, min(y0 + b1, t0); ya1, yb1 = y1 + b0, min(y1 + b1, t1)
            if yb0 <= ya0 + 0.005 and yb1 <= ya1 + 0.005: continue
            yb0 = max(yb0, ya0); yb1 = max(yb1, ya1)
            quad(TEX[tx], [q0 * [1, 0, 1] + [0, ya0, 0], q1 * [1, 0, 1] + [0, ya1, 0], q1 * [1, 0, 1] + [0, yb1, 0], q0 * [1, 0, 1] + [0, yb0, 0]],
                 [[p0 / esc, (ya0 - y0) / esc], [p1 / esc, (ya1 - y1) / esc], [p1 / esc, (yb1 - y1) / esc], [p0 / esc, (yb0 - y0) / esc]])
    npar += 1
# ---------------- rampas -> escaleras
idx = np.nonzero(rampa)[0]; grupo = {}
for i in idx:
    for g, lst in grupo.items():
        j = lst[0]
        if np.dot(n[i], n[j]) > 0.97 and np.min(np.linalg.norm(T[i][:, None] - np.concatenate([T[k] for k in lst])[None], axis=2)) < 0.05: lst.append(i); break
    else: grupo[i] = [i]
esc = 0
for g, lst in grupo.items():
    P = np.concatenate([T[k] for k in lst]); nn = n[lst[0]]
    up = -np.array([nn[0], 0, nn[2]]); up /= np.linalg.norm(up) + 1e-12; ac = np.array([-up[2], 0, up[0]])
    u = P @ up; v = P @ ac; u0, u1 = u.min(), u.max(); v0, v1 = v.min(), v.max()
    y0 = P[np.argmin(u), 1]; y1 = P[np.argmax(u), 1]
    for k in lst:
        if os.environ.get('SIN_TECHO'): break
        c = T[k].mean(0); q = T[k].copy(); q[:, 1] = [techo_y(p[0], p[2], p[1]) for p in T[k]]
        for q_ in recorte_techo(q): tri(TEX['techo'], q_, q_[:, [0, 2]])
    if y1 - y0 < 0.3 or u1 - u0 < 0.4:
        for k in lst: tri(TEX['suelo'], T[k], T[k][:, [0, 2]] / E)
        continue
    if _REC is not None:          # exteriores: el ancho de los peldaños, solo lo pisable (la rampa de colisión es más ancha y asomaba)
        _F = _REC[1]; _fu = _F @ up; _fv = _F @ ac
        _y_r = y0 + (y1 - y0) * np.clip((_fu - u0) / max(u1 - u0, 1e-6), 0, 1)
        _m = (_fu > u0 + 0.05) & (_fu < u1 - 0.05) & (np.abs(_F[:, 1] - _y_r) < 0.3) & (_fv > v0 - 0.1) & (_fv < v1 + 0.1)
        if _m.sum() > 8: v0, v1 = max(v0, _fv[_m].min() - 0.12), min(v1, _fv[_m].max() + 0.12)
    N = max(2, int(round((y1 - y0) / 0.18))); rise = (y1 - y0) / N; run = (u1 - u0) / N
    def pt(uu, vv, yy): return up * uu + ac * vv + np.array([0, yy, 0])
    for s in range(N):
        ua, ub = u0 + s * run, u0 + (s + 1) * run; yt = y0 + (s + 1) * rise; yb = y0 + s * rise
        quad(TEX['huella'], [pt(ua, v0, yt), pt(ub, v0, yt), pt(ub, v1, yt), pt(ua, v1, yt)], [[ua / E, v0 / E], [ub / E, v0 / E], [ub / E, v1 / E], [ua / E, v1 / E]])
        quad(TEX['tabica'], [pt(ua, v0, yb), pt(ua, v1, yb), pt(ua, v1, yt), pt(ua, v0, yt)], [[v0 / 0.5, 0], [v1 / 0.5, 0], [v1 / 0.5, 0.4], [v0 / 0.5, 0.4]])
        for vv in (v0, v1):
            if any(abs((pt(0, vv, 0) - t3_[0]) @ nn_) < 0.06 and abs(nn_[1]) < 0.3 for t3_, nn_ in zip(T[pared], n[pared]) if np.hypot(*(t3_.mean(0) - pt((ua + ub) / 2, vv, 0))[[0, 2]]) < 4): continue          # ya hay muro en ese costado: no duplicar (parpadeaba)
            quad(TEX['zocalo'], [pt(ua, vv, y0 - 0.02), pt(ub, vv, y0 - 0.02), pt(ub, vv, yt), pt(ua, vv, yt)], [[ua / 0.95, 0], [ub / 0.95, 0], [ub / 0.95, (yt - y0) / 0.95], [ua / 0.95, (yt - y0) / 0.95]])
    esc += 1
# ---------------- puertas: hoja de madera con marco en la pared más cercana a cada puerta del REmake
G = [] if os.environ.get('SIN_PUERTAS') else json.load(open('/home/claude/re1gc/work/puertas_remake.json')).get(r, [])
Wc = [(t3, nn) for t3, nn in zip(T[pared], n[pared])]
npu = 0
for d in G:
    if d['dst'] == r or d['dst'] in os.environ.get('SIN_PUERTA', '').split(','): continue          # SIN_PUERTA: salidas que no son puerta de madera (verjas, etc.)
    Q = np.array(d['quad'], float).reshape(4, 2) / 1000; c = Q.mean(0)
    best = None
    for t3, nn in Wc:
        if t3[:, 1].max() - t3[:, 1].min() < 1.5: continue
        nh = np.array([nn[0], nn[2]]) / (np.hypot(nn[0], nn[2]) + 1e-12); p0 = t3[0, [0, 2]]
        dist = abs((c - p0) @ nh)
        tg = np.array([-nh[1], nh[0]]); pr_ = (t3[:, [0, 2]] - p0) @ tg; s_ = (c - p0) @ tg
        if not (pr_.min() - 0.3 <= s_ <= pr_.max() + 0.3): continue
        if best is None or dist < best[0]: best = (dist, t3, nh)
    if best is None or best[0] > 1.6: print('  puerta sin pared:', d['dst']); continue
    _, t3, nh = best; p0 = t3[0, [0, 2]]; tg = np.array([-nh[1], nh[0]])
    pc = p0 + tg * ((c - p0) @ tg)                          # centro de la puerta sobre la pared
    _hv = lambda q_: (lambda h_: h_[(h_ < float(os.environ.get('SUELO_MAX', 99))) & (h_ > float(os.environ.get('SUELO_MIN', -99)))])(np.asarray(heights(TF, *q_)))
    lados = [sg for sg in (1.0, -1.0) if len(_hv(pc + nh * sg * 0.4))]
    lado = lados[0] if len(lados) == 1 else (np.sign((c - pc) @ nh) or 1.0)          # la puerta mira al lado del paso
    if os.environ.get('PUERTA_ALTA') and len(lados) == 2:          # la puerta da al lado más alto (rellano sobre el patio)
        lado = max(lados, key=lambda sg: _hv(pc + nh * sg * 0.4).max())
    hh = _hv(pc + nh * lado * 0.4)
    yf = (float(hh.max()) if os.environ.get('PUERTA_ALTA') else float(hh.min())) if len(hh) else float(t3[:, 1].min())
    W_, H_ = 1.0, 2.2; o = np.array([pc[0], yf, pc[1]]); tt = np.array([tg[0], 0, tg[1]]); nn3 = np.array([nh[0], 0, nh[1]]) * lado
    P = lambda a_, b_, c_: o + tt * a_ + np.array([0, b_, 0]) + nn3 * c_
    # hoja (dos caras) un poco hacia el paso, marco y dintel saliendo de la pared
    quad(TEX['puerta'], [P(-W_ / 2, 0, 0.03), P(W_ / 2, 0, 0.03), P(W_ / 2, H_, 0.03), P(-W_ / 2, H_, 0.03)], [[0, 0], [1, 0], [1, 1], [0, 1]], dos=False)
    quad(TEX['puerta'], [P(W_ / 2, 0, 0.03), P(-W_ / 2, 0, 0.03), P(-W_ / 2, H_, 0.03), P(W_ / 2, H_, 0.03)], [[1, 0], [0, 0], [0, 1], [1, 1]], dos=False)
    marco_puerta(P, W_, H_)
    for zz in (0.06, 0.0):
        caja(tuple(np.minimum(P(W_ / 2 - 0.16, 0.98, zz), P(W_ / 2 - 0.1, 1.06, zz + 0.05))), tuple(np.maximum(P(W_ / 2 - 0.16, 0.98, zz), P(W_ / 2 - 0.1, 1.06, zz + 0.05))), TEX['pomo'], 0.1)
    npu += 1; print('  puerta', d['dst'], 'en', np.round(o, 2), 'normal', np.round(nn3, 2))
for _ex in [e for e in os.environ.get('MODELOS_EXTRA', '').split(';') if e]:
    _d = os.path.dirname(_ex); _mt = {}; _m = None
    for l in open(os.path.join(_d, os.path.basename(_ex)[:-4] + '.mtl')):
        if l.startswith('newmtl'): _m = l.split()[1]
        elif l.startswith('map_Kd'): _mt[_m] = l.split()[1]
    for _m, _t in _mt.items():
        _im = np.asarray(Image.open(os.path.join(_d, _t)).convert('RGBA'), np.float32); _im[..., :3] *= float(os.environ.get('OSCURO_EXTRA', 0.9))
        Image.fromarray(np.clip(_im, 0, 255).astype(np.uint8), 'RGBA').save(f'{out}/{_m}.png')
    _V = []; _T = []; _m = None
    for l in open(_ex):
        if l.startswith('v '): _V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): _T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('usemtl'): _m = l.split()[1]
        elif l.startswith('f '):
            q = [x.split('/') for x in l.split()[1:4]]
            tri(_m, [_V[int(a[0]) - 1] for a in q], [_T[int(a[1]) - 1] for a in q])
    print('modelo añadido:', _ex)
with open(f'{out}/sala.mtl', 'w') as fm:
    for m in geo: fm.write(f'newmtl {m}\nKd 1 1 1\nmap_Kd {m}.png\n')
with open(f'{out}/sala.obj', 'w') as fo:
    fo.write('mtllib sala.mtl\n'); nv = 1
    for m, lst in geo.items():
        fo.write(f'usemtl {m}\n')
        for p, uv in lst:
            for q in p: fo.write(f'v {q[0]:.4f} {q[1]:.4f} {q[2]:.4f}\n')
            for q in uv: fo.write(f'vt {q[0]:.4f} {q[1]:.4f}\n')
            fo.write(f'f {nv}/{nv} {nv+1}/{nv+1} {nv+2}/{nv+2}\n'); nv += 3
import shutil; shutil.copy(col, f'{out}/colision.obj')
print(f'{r}: {sum(len(l) for l in geo.values())} triángulos, {npar} paredes, {esc} tramos de escalera, {npu} puertas')
