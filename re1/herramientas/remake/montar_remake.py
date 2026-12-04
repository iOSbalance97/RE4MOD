"""Monta el RE1 REmake completo dentro de RE4 (H15+): todas las salas del REmake de GameCube convertidas
(re1gc/re4/re_rNNN), con sus puertas reales (tabla de puertas de cada .dat: área, destino, llegada y giro).
 - salas de la mansión (REmake st1-st2) -> St1 de RE4; patio, residencia, cuevas y laboratorio (st3-st5) -> St2
 - r120 de RE4 (partida nueva) = puerta automática al vestíbulo
 - ids dentro de la tabla de la fase primero para las salas de paso; las de un solo acceso pueden ir a ids nuevos
uso: montar_remake.py salida_files"""
import json, os, shutil, struct, subprocess, sys
import numpy as np
sys.path.insert(0, '/home/claude/tools'); sys.path.insert(0, '/home/claude/re4src/tools')
import drs, re4inject as RI, uc_ambiente
from hmap import floors, heights
from uc_montar2_mapa import TPL

OUT = sys.argv[1]; ORIG = '/home/claude/disc/ext1/files'; R1 = '/home/claude/re1gc'
for d in ('St1', 'St2', 'Rel', 'etc'): os.makedirs(f'{OUT}/{d}', exist_ok=True)
G = json.load(open(f'{R1}/work/puertas_remake.json'))
# salas del REmake que en el juego son una sola (comedor de dos plantas: se tira la estatua al piso de abajo)
FUSION = {'r202': 'r105'}
for _a in list(G):
    for _d in G[_a]:
        _d['_de'] = _a; _d['_a'] = _d['dst']          # salas originales del REmake (para emparejar ida y vuelta)
        if _d['dst'] in FUSION: _d['dst'] = FUSION[_d['dst']]
for _o, _b in FUSION.items():
    G[_b] = G[_b] + [d for d in G.pop(_o, []) if d['dst'] != _b]
ST = {}
for st in range(1, 6):
    for f in sorted(os.listdir(f'{R1}/files/st{st}')):
        if f.endswith('.dat'): ST[f[:4]] = st
ST['r1f0'] = ST['r10b']          # sala nueva (cueva del fuego bajo la cripta, sala_r1f0.py): no viene del REmake
listas = {r for r in ST if os.path.exists(f'{R1}/re4/re_{r}/v2') and os.path.exists(f'{R1}/re4/re_{r}/col/sala.sat')} - set(FUSION)
faltan = sorted(set(ST) - listas)
if faltan: print('sin convertir (fuera del montaje):', ' '.join(faltan))

# ---------------- enlaces válidos: con puerta de vuelta, entre salas convertidas
def enlaces(a):
    out = []
    for d in G[a]:
        b = d['dst']
        if b == a or b not in listas or a not in listas: continue
        if not any(e['dst'] == a for e in G[b]): continue
        out.append(d)
    return out
grado = {r: len({d['dst'] for d in enlaces(r)}) for r in listas}
# componente conectada desde el vestíbulo
INICIO = 'r106'
vistas = {INICIO}; pila = [INICIO]
while pila:
    a = pila.pop()
    for d in enlaces(a):
        if d['dst'] not in vistas: vistas.add(d['dst']); pila.append(d['dst'])
sueltas = sorted(listas - vistas)
if sueltas: print('no se llega desde el vestíbulo:', ' '.join(sueltas))

# ---------------- asignación de huecos
EN_TABLA = {1: [i for i in range(0x20)], 2: [i for i in range(46)]}     # r120 (0x20) queda para la partida nueva
EXTRA = {1: list(range(0x21, 0x60)), 2: list(range(46, 0x80))}
fase = lambda r: 1 if ST[r] <= 2 else 2
HUECO = {}
for f_ in (1, 2):
    rs = sorted([r for r in listas if fase(r) == f_], key=lambda r: (r != INICIO, -grado[r], r))
    libres = list(EN_TABLA[f_]); extra = list(EXTRA[f_])
    if f_ == 1: libres.remove(0x00); HUECO[INICIO] = (1, 0x00); rs.remove(INICIO)
    for r in rs:
        HUECO[r] = (f_, libres.pop(0)) if libres else (f_, extra.pop(0))
# salas con lluvia: van al hueco de una sala de tormenta de RE4 y conservan su script (R111Init: lluvia, gotas sobre
# León, truenos) y sus efectos (EFF) y sonidos; el que ocupaba ese hueco pasa al de la sala con lluvia
NIEBLA = {'r10b': (2200.0, 13000.0, (0x03, 0x04, 0x06))}          # cementerio: niebla casi negra (penumbra), se traga el fondo sin blanquear
LLUVIA = {'r203': (1, 0x11), 'r212': (1, 0x12), 'r10b': (1, 0x13)}
CLON_LLUVIA = {(1, 0x12): (1, 0x11), (1, 0x13): (1, 0x11)}          # el hueco r112 corre el script de tormenta de r111 (mismo módulo de código)
# zonas a cubierto de las salas con lluvia (mm, coordenadas de la sala): ahí no caen gotas ni salpicaduras
# Efectos de ambiente de r111 (bloque 9 del EFF: registros con posición, repartidos alrededor de la aldea a ras de
# suelo) que en el cementerio caen dentro de la cripta (árboles y humo dentro de la cripta): se hunden a y -60 m.
EFF_FUERA = {'r10b': (-14000.0, 8000.0, -48000.0, -33000.0, -3000.0, 6000.0)}
def eff_fuera(eff, caja):
    x0, x1, z0, z1, y0, y1 = caja
    e = bytearray(eff); off9 = struct.unpack_from('>I', e, 4 + 4 * 8)[0]; n = 0
    for o in range(off9, len(e) - 12, 4):
        x, y, z = struct.unpack_from('>3f', e, o)
        if x0 < x < x1 and z0 < z < z1 and y0 < y < y1 and abs(x) > 200 and abs(z) > 200:
            struct.pack_into('>f', e, o + 4, -60000.0); n += 1
    print('  EFF de r111: efectos sacados de la cripta', n)
    return bytes(e)
CUBIERTO = {'r212': [(-16000.0, -8000.0, -980.0, 6000.0)], 'r10b': [(-12000.0, -46000.0, 5000.0, -25100.0)]}
for _r, _h in LLUVIA.items():
    if _r in HUECO:
        _otro = [k for k, v in HUECO.items() if v == _h]
        if _otro: HUECO[_otro[0]] = HUECO[_r]
        HUECO[_r] = _h
nuevas = sorted(r for r, (f_, i) in HUECO.items() if i not in EN_TABLA[f_])
print(f'{len(HUECO)} salas; {len(nuevas)} en ids nuevos (fuera de la tabla de la fase): {" ".join(nuevas)}')

# ---------------- colocación del vestíbulo: r120 (intro original de RE4) salta a r100 en (-109450, -515, 820) mirando a 0
ENT_H = np.array([0.0, 2030.0, 8000.0]); ANG_H = np.pi              # entrada principal del vestíbulo, mirando a la escalera
J = np.array([-109450.0, -515.0, 820.0]); GIRO = -ANG_H
_c, _s = np.cos(GIRO), np.sin(GIRO); RM = np.array([[_c, 0, _s], [0, 1, 0], [-_s, 0, _c]])
def tp(sala, p):        # punto (mm) de la sala -> mundo del juego
    p = np.asarray(p, float)
    return RM @ (p - ENT_H) + J if sala == INICIO else p
def tang(sala, a): return a + GIRO if sala == INICIO else a
def txz(sala, x, z):
    q = tp(sala, (x, 0.0, z)); return float(q[0]), float(q[2])
def ty(sala, y): return float(y + (J[1] - ENT_H[1])) if sala == INICIO else float(y)
def preparar_inicio():
    base = f'{R1}/re4/re_{INICIO}'; dst = f'{R1}/re4/re_{INICIO}_ini'
    col = f'{R1}/salas/{INICIO}/colision.obj'
    obj_ = f'{R1}/salas_uc5/{INICIO}/sala.obj' if os.path.exists(f'{R1}/salas_uc5/{INICIO}/sala.obj') else f'{R1}/salas/{INICIO}/sala.obj'
    # caché: solo vale si es más nueva que el modelo y la colisión (si no, la sala inicial se quedaba con la versión vieja)
    if os.path.exists(f'{dst}/hecho') and os.path.getmtime(f'{dst}/hecho') > max(os.path.getmtime(obj_), os.path.getmtime(col)): return dst
    shutil.rmtree(f'{dst}/mod', ignore_errors=True); os.makedirs(f'{dst}/col', exist_ok=True)
    esp = ','.join(str(x) for x in list(ENT_H / 1000) + list(J) + [GIRO])
    subprocess.run(['python3', '/home/claude/tools/re4room.py', obj_, f'{dst}/mod', '--tex-max', '1024', f'--colocar={esp}'], check=True, capture_output=True)
    L = []
    for l in open(col):
        if l.startswith('v '):
            v = np.array(l.split()[1:4], float) * 1000; v = tp(INICIO, v) / 1000; L.append(f'v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n')
        else: L.append(l)
    open(f'{dst}/col/c.obj', 'w').writelines(L)
    subprocess.run(['python3', '/home/claude/tools/obj2sat.py', f'{dst}/col/c.obj', f'{dst}/col'], check=True, capture_output=True)
    open(f'{dst}/hecho', 'w').write('ok'); return dst
DIR_INICIO = preparar_inicio()

# ---------------- puertas
def hit_xz4(p, q):
    x, z = q
    (x0, z0), (x1, z1), (x2, z2), (x3, z3) = p
    if (x3 - x0) * (z - z0) > (z3 - z0) * (x - x0) or (x1 - x0) * (z - z0) < (z1 - z0) * (x - x0): return False
    if (x3 - x2) * (z - z2) < (z3 - z2) * (x - x2) or (x1 - x2) * (z - z2) > (z1 - z2) * (x - x2): return False
    return True
TFL = {}
def hay_suelo(sala, x0, z0, x1, z1, piso):
    if sala not in TFL: TFL[sala] = floors(f'{R1}/re4/re_{sala}/col/colision.obj')
    for x in np.linspace(x0, x1, 7):
        for z in np.linspace(z0, z1, 7):
            h = heights(TFL[sala], x / 1000, z / 1000) * 1000
            if len(h) and np.abs(h - piso).min() < 500: return True
    return False
def area_de(quad, piso, sala=None):
    P = np.array(quad, float).reshape(4, 2); c = P.mean(0)
    # ampliar hasta que el área pise suelo de colisión (si no, no se podría pulsar)
    ext = 300.0
    if sala:
        for e_ in (300.0, 600.0, 1000.0, 1500.0, 2200.0, 3000.0):
            ext = e_; lo = P.min(0) - e_; hi = P.max(0) + e_
            if hay_suelo(sala, lo[0], lo[1], hi[0], hi[1], piso): break
        if ext > 300:
            lo = P.min(0) - ext; hi = P.max(0) + ext
            P = np.array([lo, [hi[0], lo[1]], hi, [lo[0], hi[1]]])
    P = c + (P - c) * (1 + 300.0 / max(np.linalg.norm(P - c, axis=1).max(), 1.0))
    pts = [tuple(map(float, p)) for p in P]
    if not hit_xz4(pts, tuple(c)): pts = pts[::-1]
    if not hit_xz4(pts, tuple(c)):
        # cuadrilátero raro: caja alineada
        x0, z0 = P.min(0); x1, z1 = P.max(0); pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        if not hit_xz4(pts, tuple(c)): pts = pts[::-1]
    if sala == INICIO:
        pts = [txz(sala, x, z) for x, z in pts]
        if not hit_xz4(pts, txz(sala, *c)): pts = pts[::-1]
        piso = ty(sala, piso)
    return dict(floor=float(piso - 400.0), height=3200.0, pts=pts)
def door_rec(no, area, dest, pos, ang):
    rr = bytearray(TPL)
    rr[4], rr[5], rr[6], rr[7] = 1, 1, 0, 0
    struct.pack_into('>3f', rr, 0x08, area['floor'], area['height'], 0.0)
    for k, (x, z) in enumerate(area['pts']): struct.pack_into('>2f', rr, 0x14 + 8 * k, x, z)
    rr[0x36] = no
    struct.pack_into('>4f', rr, 0x5C, *pos, ang)
    rr[0x6C], rr[0x6D], rr[0x6E], rr[0x6F] = dest[0], dest[1], 0, 0
    return bytes(rr)
AEVS = {}; informe_p = []
AJ_LLEGADA = json.load(open(f'{R1}/work/llegadas_ajuste.json')) if os.path.exists(f'{R1}/work/llegadas_ajuste.json') else {}
for a in sorted(HUECO):
    for d in enlaces(a):
        b = d['dst']
        if b not in HUECO: continue
        c = np.array(d['quad'], float).reshape(4, 2).mean(0)
        # altura del suelo junto a esta puerta: la llegada de la puerta de vuelta (b -> a) más cercana
        vuelta = [e for e in G[b] if e['dst'] == a]
        _exacta = [e for e in vuelta if e.get('_de') == d.get('_a') and e.get('_a') == d.get('_de')]
        if _exacta: vuelta = _exacta
        e = min(vuelta, key=lambda e: np.hypot(e['llegada'][0] - c[0], e['llegada'][2] - c[1]))
        piso = e['llegada'][1]
        x, y, z, ang = d['llegada']
        if b not in TFL: TFL[b] = floors(f'{R1}/re4/re_{b}/col/colision.obj')
        h = heights(TFL[b], x / 1000, z / 1000) * 1000
        if not len(h) or np.abs(h - y).min() > 400:
            mejor = None
            for rr in np.arange(200, 3001, 200):
                for t in np.linspace(0, 2 * np.pi, 16, endpoint=False):
                    xx, zz = x + rr * np.sin(t), z + rr * np.cos(t); hh = heights(TFL[b], xx / 1000, zz / 1000) * 1000
                    if len(hh):
                        k_ = int(np.argmin(np.abs(hh - y)))
                        if abs(hh[k_] - y) < 1500: mejor = (xx, float(hh[k_]), zz); break
                if mejor: break
            if mejor: print(f'  llegada {a}->{b} movida a suelo: {np.round(mejor)}'); x, y, z = mejor
        _f = AJ_LLEGADA.get(f'{a}->{b}')          # adelantar la llegada hacia dentro (la cámara quedaba detrás de la puerta)
        if _f:          # adelantar (mm) o [adelantar, a un lado] (lado + = derecha de la dirección de llegada girada 90°)
            _fw, _lt = (_f, 0) if not isinstance(_f, list) else _f
            x, z = x + _fw * np.sin(ang) + _lt * np.cos(ang), z + _fw * np.cos(ang) - _lt * np.sin(ang); print(f'  llegada {a}->{b} adelantada {_fw} mm, de lado {_lt} mm')
        q_ = tp(b, (x, y, z))
        AEVS.setdefault(a, []).append((area_de(d['quad'], piso, a), HUECO[b], (float(q_[0]), float(q_[1]), float(q_[2])), float(tang(b, ang)), f'{a} -> {b}'))
        informe_p.append((a, b))
SALTOS = json.load(open(f'{R1}/work/saltos_internos.json'))
for _o, _b in FUSION.items(): SALTOS[_b] = SALTOS.get(_b, []) + SALTOS.pop(_o, [])
for a, lst in SALTOS.items():
    if a not in HUECO: continue
    for quad, (x, y, z, ang), y0 in lst:
        if y0 is None:
            if a not in TFL: TFL[a] = floors(f'{R1}/re4/re_{a}/col/colision.obj')
            c = np.array(quad, float).reshape(4, 2).mean(0); hs = heights(TFL[a], c[0] / 1000, c[1] / 1000) * 1000
            y0 = float(hs.min()) if len(hs) else float(y)
        ar = area_de(quad, y0, a); ar['height'] = 1500.0            # solo a la altura de ese lado
        q_ = tp(a, (x, y, z))
        AEVS.setdefault(a, []).append((ar, HUECO[a], (float(q_[0]), float(q_[1]), float(q_[2])), float(tang(a, ang)), f'{a} -> {a} (interno)'))
        informe_p.append((a, a))
print('puertas:', len(informe_p))

# ---------------- montaje de cada sala
CAM_VACIO = open('/home/claude/tools/cam_vacio.bin', 'rb').read()
BASE = {1: f'{ORIG}/St1/r10d.das', 2: f'{ORIG}/St2/r22b.das'}
def montar(r):
    f_, i = HUECO[r]; name = f'r{f_}{i:02x}'
    src = f'{ORIG}/St{f_}/{name}.das'
    sig, snd_rec, snd, body, _ = RI.read_das(BASE[2])          # base ligera (r22b: solo escenario) para no gastar memoria
    entries, rel = RI.parse_body(body)
    if r in LLUVIA:          # efectos y sonidos de la sala de tormenta original (lluvia, gotas, truenos, viento)
        sig, snd_rec, snd, b2, _ = RI.read_das(f'{ORIG}/St1/r111.das')
        eff = [d for t, d in RI.parse_body(b2)[0] if drs.tag_name(t) == 'EFF'][0]
        if r in EFF_FUERA: eff = eff_fuera(eff, EFF_FUERA[r])
        entries = [[t, eff if drs.tag_name(t) == 'EFF' else d] for t, d in entries]
    recs = [door_rec(k, *x[:4]) for k, x in enumerate(AEVS.get(r, []))]
    aev = b'AEV\0' + struct.pack('>HH8x', 0x104, len(recs)) + b''.join(recs)
    base = DIR_INICIO if r == INICIO else f'{R1}/re4/re_{r}'
    bmod = base
    if r != INICIO and os.path.exists(f'{R1}/re4/re_{r}_uc/mod/sala.smd') and os.environ.get('SIN_UC') is None: bmod = f'{R1}/re4/re_{r}_uc'
    elif r != INICIO and os.path.exists(f'{R1}/re4/re_{r}_s4/mod/sala.smd') and os.environ.get('SIN_S4') is None: bmod = f'{R1}/re4/re_{r}_s4'
    new = {'SMD': open(f'{bmod}/mod/sala.smd', 'rb').read(), 'SMX': open(f'{bmod}/mod/sala.smx', 'rb').read(),
           'SAT': open(f'{base}/col/sala.sat', 'rb').read(), 'EAT': open(f'{base}/col/sala.eat', 'rb').read(), 'AEV': aev,
           'CAM': CAM_VACIO}
    lamp = []
    fl = f'{R1}/salas_uc5/{r}/luces.json' if (r == INICIO or bmod.endswith('_uc')) else f'{R1}/salas4/{r}/luces.json'
    if os.path.exists(f'{R1}/work/luces_{r}.json'): fl = f'{R1}/work/luces_{r}.json'          # luces puestas a mano (sustituyen a las de UC)
    fac = json.load(open(fl)).get('intensidad', 1.0) if os.path.exists(fl) else 1.0
    if os.path.exists(fl) and (r == INICIO or bmod != base):
        fu = json.load(open(fl))['fuentes']; grupos_l = []
        for p in fu:
            for g in grupos_l:
                if np.linalg.norm(np.mean(g, 0) - np.array(p)) < 1.3: g.append(p); break
            else: grupos_l.append([p])
        lamp = [tuple(tp(r, np.mean(g, 0) * 1000)) for g in grupos_l]
    llam = []
    if os.path.exists(fl) and (r == INICIO or bmod != base):
        llam = [tuple(tp(r, np.array(p) * 1000)) for p in json.load(open(fl)).get('llamas', [])]
    amb, nl, nluz = uc_ambiente.ambiente('r22b', llam, lamp, horneada=True, intensidad=fac, niebla=NIEBLA.get(r))
    if r in LLUVIA:          # áreas de efecto solo donde está a cubierto: el resto, a la intemperie (lluvia y salpicaduras)
        zs = CUBIERTO.get(r, [])
        if zs:
            ear = bytearray(struct.pack('>II8x', len(zs), 0))
            for i, (x0, z0, x1, z1) in enumerate(zs):
                e = bytearray(0x98); e[0], e[1], e[2] = i, 1, i; e[4], e[5] = 1, 1
                struct.pack_into('>3f', e, 0x08, -100000.0, 200000.0, 0.0)
                for k, (x, z) in enumerate(((x0, z0), (x1, z0), (x1, z1), (x0, z1))):          # orden que pide areaHitCheck_xz4 (interior a la izquierda)
                    struct.pack_into('>2f', e, 0x14 + 8 * k, *txz(r, x, z))
                struct.pack_into('>I', e, 0x34, 1); ear += e
            amb['EAR'] = bytes(ear)
        else: amb.pop('EAR')
    new.update(amb)
    done = set(); out = []
    for t, d in entries:
        n = drs.tag_name(t)
        if n in new and n not in done: done.add(n); out.append([t, new[n]])
        elif n in ('FCV', 'SEQ', 'TEX'): out.append([b'x' + t[1:], bytes(32)])
        elif n == 'ITA': out.append([b'x' + t[1:], d])
        else: out.append([t, d])
    for n in new:
        if n not in done: out.append([n.encode() + b'\0', new[n]]); done.add(n)
    nb = RI.pack_body(out, rel); das = RI.write_das(sig, snd_rec, snd, nb)
    open(f'{OUT}/St{f_}/{name}.das', 'wb').write(das)
    return name, len(recs), len(nb), len(das)
import concurrent.futures as cf
informe = []
with cf.ProcessPoolExecutor(max_workers=int(os.environ.get('HILOS', 4))) as ex:
    SOLO = os.environ.get('SOLO', '').split(',') if os.environ.get('SOLO') else None
    fut = {ex.submit(montar, r): r for r in sorted(HUECO) if not SOLO or r in SOLO}
    for fu in cf.as_completed(fut):
        r = fut[fu]; name, nd, nb, nd_ = fu.result()
        informe.append((r, name, nd, nb, nd_))
        print(f'{name} <- {r}  puertas {nd:2d}  descomprimido {nb/1e6:.2f} MB  fichero {nd_/1e6:.2f} MB', flush=True)

# r120 queda original: película, intro en el coche y salto a r100 (el vestíbulo, colocado para recibirlo)
ENTRADA = tuple(J.tolist())

# ---------------- scripts fuera (Rel) y enemigos fuera (ESL)
if SOLO: open(f'{OUT}/../FIN_MONTAJE', 'w').write('solo'); raise SystemExit
for pref, f_ in (('st1', 1), ('st2', 2)):
    lst = sorted(set(EN_TABLA[f_]) - {i for _r, (ff, i) in LLUVIA.items() if ff == f_ and _r in HUECO})          # las de lluvia conservan su script
    tmp = f'/tmp/rel_{pref}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for f in os.listdir(f'{ORIG}/Rel'):
        if f.startswith(pref + '_'): shutil.copy(f'{ORIG}/Rel/{f}', tmp)
    clon = ','.join('%x=%x' % (d_[1], o_[1]) for d_, o_ in CLON_LLUVIA.items() if d_[0] == f_)
    rr = subprocess.run(['python3', '/home/claude/tools/relpatch.py', tmp, f'{OUT}/Rel', ','.join('%x' % x for x in lst)], capture_output=True, text=True,
                        env=dict(os.environ, RELPREF=pref, CLONAR=clon))
    print(pref, rr.stdout.strip().splitlines()[-1] if rr.stdout else rr.stderr[-500:])
for k in range(10):
    f = f'{ORIG}/etc/emleon{k:02d}.esl'; d = bytearray(open(f, 'rb').read()); n = 0
    for i in range(len(d) // 0x20):
        e = d[i * 0x20:(i + 1) * 0x20]
        if e[1] and struct.unpack('>H', e[0x18:0x1A])[0] >> 8 in (1, 2): d[i * 0x20 + 1] = 0; n += 1
    open(f'{OUT}/etc/emleon{k:02d}.esl', 'wb').write(d); print(f'emleon{k:02d}.esl: {n} enemigos quitados')
json.dump(dict(HUECO={r: list(v) for r, v in HUECO.items()}, puertas=AEVS and {a: [x[4] for x in v] for a, v in AEVS.items()},
               nuevas=nuevas, informe=informe, entrada=ENTRADA), open(f'{OUT}/../montaje_remake.json', 'w'), indent=1)
open(f'{OUT}/../FIN_MONTAJE', 'w').write('ok')
