"""piezas.py: muebles y piezas sencillas hechas a mano (cajas, cortinas, alfombras, cuadros, columnas salomónicas,
globo terráqueo) para amueblar salas modeladas desde la colisión. Se escriben como OBJ + MTL + texturas para
MODELOS_EXTRA de sala_mansion.py / sala_colision.py. Metros, coordenadas de la sala."""
import os, shutil
import numpy as np
from PIL import Image
import extras as _ex


class Piezas:
    def __init__(self, out):
        self.out = out; os.makedirs(out, exist_ok=True); self.geo = {}; self.tex = {}

    def mat(self, nombre, png, oscuro=1.0):
        if nombre not in self.tex:
            im = Image.open(png).convert('RGBA'); a = np.asarray(im, np.float32); a[..., :3] *= oscuro
            Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(f'{self.out}/{nombre}.png'); self.tex[nombre] = f'{nombre}.png'
        return nombre

    def tri(self, m, p, uv, dos=False):
        self.geo.setdefault(m, []).append((np.array(p, float), np.array(uv, float)))
        if dos: self.geo[m].append((np.array(p, float)[::-1], np.array(uv, float)[::-1]))

    def quad(self, m, p, uv, dos=False):
        self.tri(m, [p[0], p[1], p[2]], [uv[0], uv[1], uv[2]], dos); self.tri(m, [p[0], p[2], p[3]], [uv[0], uv[2], uv[3]], dos)

    def malla(self, m, V, T, F, dos=False):
        for f in F: self.tri(m, V[f], T[f], dos)

    def caja(self, p0, p1, m, esc=0.5, caras='todas', m_frente=None, frente=None, uv_frente=None):
        """caja alineada; frente = '+x' '-x' '+z' '-z' (esa cara lleva m_frente con la textura entera)"""
        x0, y0, z0 = p0; x1, y1, z1 = p1
        C = {'-z': [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], '+z': [(x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1)],
             '-x': [(x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0)], '+x': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
             '+y': [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], '-y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]}
        for k, q in C.items():
            if caras != 'todas' and k not in caras: continue
            q = [np.array(v, float) for v in q]
            if frente == k and m_frente:
                uv = uv_frente or [[0, 0], [0, 1], [1, 1], [1, 0]]
                if k in ('+x', '-z'): pass
                self.quad(m_frente, q, uv); continue
            ax = {'x': (2, 1), 'z': (0, 1), 'y': (0, 2)}[k[1]]
            self.quad(m, q, [[v[ax[0]] / esc, v[ax[1]] / esc] for v in q])

    def cilindro(self, c, r, y0, y1, m, lados=16, uv=(1, 1), tapa=True):
        V, T, F = _ex.torneado((c[0], y0, c[1]), y1 - y0, [(0, r), (1, r)], lados=lados, uv_vueltas=uv[0], uv_alto=uv[1])
        self.malla(m, V, T, F)
        if tapa:
            a = np.linspace(0, 2 * np.pi, lados + 1)
            for i in range(lados):
                p = [(c[0], y1, c[1]), (c[0] + np.cos(a[i + 1]) * r, y1, c[1] + np.sin(a[i + 1]) * r), (c[0] + np.cos(a[i]) * r, y1, c[1] + np.sin(a[i]) * r)]
                self.tri(m, p, [[0.5, 0.5], [0.5 + np.cos(a[i + 1]) / 2, 0.5 + np.sin(a[i + 1]) / 2], [0.5 + np.cos(a[i]) / 2, 0.5 + np.sin(a[i]) / 2]])

    def torneado(self, base, alto, perfil, m, lados=14, uv=(1, 1)):
        V, T, F = _ex.torneado(base, alto, perfil, lados=lados, uv_vueltas=uv[0], uv_alto=uv[1]); self.malla(m, V, T, F)

    def salomonica(self, base, alto, r, m, vueltas=6, lados=12, pasos=60):
        """columna salomónica: fuste retorcido (sección que gira desplazada del eje)"""
        V = []; T = []; F = []; ang = np.linspace(0, 2 * np.pi, lados + 1)
        for i in range(pasos + 1):
            h = i / pasos; fase = h * vueltas * 2 * np.pi; off = 0.25 * r
            cx = base[0] + np.cos(fase) * off; cz = base[2] + np.sin(fase) * off
            rr = r * (0.9 + 0.1 * np.cos(h * vueltas * 4 * np.pi))
            for a in ang:
                V.append([cx + np.cos(a) * rr, base[1] + h * alto, cz + np.sin(a) * rr]); T.append([a / (2 * np.pi), h * alto / 0.4])
        n = lados + 1
        for i in range(pasos):
            for j in range(lados):
                a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
                F.append([a, c, b]); F.append([a, d, c])
        self.malla(m, np.array(V), np.array(T), np.array(F))
        # basa y capitel
        for y_, h_ in ((base[1], 0.12), (base[1] + alto - 0.12, 0.12)):
            self.caja((base[0] - r * 1.35, y_, base[2] - r * 1.35), (base[0] + r * 1.35, y_ + h_, base[2] + r * 1.35), m, 0.3)

    def esfera(self, c, r, m, lados=24, filas=14):
        V = []; T = []; F = []
        for i in range(filas + 1):
            th = np.pi * i / filas
            for j in range(lados + 1):
                ph = 2 * np.pi * j / lados
                V.append([c[0] + r * np.sin(th) * np.cos(ph), c[1] + r * np.cos(th), c[2] + r * np.sin(th) * np.sin(ph)]); T.append([j / lados, 1 - i / filas])
        n = lados + 1
        for i in range(filas):
            for j in range(lados):
                a, b, c_, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
                F.append([a, b, c_]); F.append([a, c_, d])
        self.malla(m, np.array(V), np.array(T), np.array(F))

    def anillo(self, c, r, grosor, m, eje='y', lados=40, inclin=0.0):
        """aro fino (meridiano o ecuador del globo)"""
        a = np.linspace(0, 2 * np.pi, lados + 1); P = []
        for t in a:
            if eje == 'y': v = np.array([np.cos(t) * r, 0, np.sin(t) * r])
            else: v = np.array([np.cos(t) * r, np.sin(t) * r, 0])
            ci, si = np.cos(inclin), np.sin(inclin); v = np.array([v[0] * ci - v[1] * si, v[0] * si + v[1] * ci, v[2]])
            P.append(np.array(c) + v)
        for i in range(lados):
            p0, p1 = P[i], P[i + 1]; d = p1 - p0; d /= np.linalg.norm(d) + 1e-9
            u = np.cross(d, [0, 1, 0]) if eje != 'y' else np.array([0, 1.0, 0])
            u = u / (np.linalg.norm(u) + 1e-9) * grosor
            self.quad(m, [p0 - u, p1 - u, p1 + u, p0 + u], [[i / lados * 8, 0], [(i + 1) / lados * 8, 0], [(i + 1) / lados * 8, 1], [i / lados * 8, 1]], dos=True)

    def cortina(self, a, b, y0, y1, m, pliegues=None, fondo=0.08, normal=None):
        """cortina plisada de a a b (x,z) que cuelga de y1 a y0; los pliegues salen hacia 'normal'"""
        a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L
        nrm = np.array(normal, float) if normal is not None else np.array([-t[1], t[0]])
        k = pliegues or max(3, int(L / 0.18)); pts = []
        for i in range(2 * k + 1):
            s = i / (2 * k); off = 0.03 + fondo * (0.5 + 0.5 * np.cos(i * np.pi)); p = a + t * L * s + nrm * off; pts.append((p, s * L))
        for (p0, s0), (p1, s1) in zip(pts[:-1], pts[1:]):
            self.quad(m, [[p0[0], y0, p0[1]], [p1[0], y0, p1[1]], [p1[0], y1, p1[1]], [p0[0], y1, p0[1]]],
                      [[s0 / 0.9, 0], [s1 / 0.9, 0], [s1 / 0.9, (y1 - y0) / 0.9], [s0 / 0.9, (y1 - y0) / 0.9]], dos=True)

    def alfombra(self, c, ancho, largo, y, m, giro=0.0):
        """textura entera sobre un rectángulo (largo en z antes del giro)"""
        cg, sg = np.cos(np.radians(giro)), np.sin(np.radians(giro))
        P = []
        for dx, dz in ((-ancho / 2, -largo / 2), (ancho / 2, -largo / 2), (ancho / 2, largo / 2), (-ancho / 2, largo / 2)):
            P.append([c[0] + dx * cg + dz * sg, y, c[1] - dx * sg + dz * cg])
        self.quad(m, [P[0], P[3], P[2], P[1]], [[0, 0], [0, 1], [1, 1], [1, 0]])

    def alfombra_tira(self, a, b, ancho, y, m, rep=1.6):
        """alfombra de pasillo de a a b (x,z): la textura se repite a lo largo"""
        a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L; nn = np.array([-t[1], t[0]]) * ancho / 2
        P = [a - nn, b - nn, b + nn, a + nn]
        self.quad(m, [[P[0][0], y, P[0][1]], [P[3][0], y, P[3][1]], [P[2][0], y, P[2][1]], [P[1][0], y, P[1][1]]], [[0, 0], [1, 0], [1, L / rep], [0, L / rep]])

    def cuadro(self, c, ancho, alto, normal, m_lienzo, m_marco, marco=0.08, hondo=0.05):
        """cuadro colgado: c = centro (x,y,z) sobre la pared, normal = hacia la sala (x,z)"""
        nrm = np.array([normal[0], 0, normal[1]], float); nrm /= np.linalg.norm(nrm); t = np.array([-nrm[2], 0, nrm[0]]); up = np.array([0, 1.0, 0])
        c = np.array(c, float); f = c + nrm * hondo
        def P(u, v, d=0.0): return c + t * u + up * v + nrm * d
        w, h = ancho / 2, alto / 2
        self.quad(m_lienzo, [P(-w, -h, hondo), P(w, -h, hondo), P(w, h, hondo), P(-w, h, hondo)][::-1] if False else [P(w, -h, hondo), P(-w, -h, hondo), P(-w, h, hondo), P(w, h, hondo)], [[1, 0], [0, 0], [0, 1], [1, 1]])
        W, H = w + marco, h + marco
        # moldura dorada a inglete, con la tira sin costura (tex/marco_cuadro.py): u de fuera (0) a dentro (1), v a lo largo
        mt = self.mat(m_marco + '_tira', '/home/claude/uc/m/re5/marco_cuadro_tira.png', 1.0) if not m_marco.endswith('_tira') else m_marco
        per = marco * (256 / 64) * (30 / 34)          # largo de una repetición de la tira en metros
        z_ = hondo + 0.02
        lados = (((-W, -H), (W, -H), (w, -h), (-w, -h)), ((W, -H), (W, H), (w, h), (w, -h)), ((W, H), (-W, H), (-w, h), (w, h)), ((-W, H), (-W, -H), (-w, -h), (-w, h)))
        for (o0, o1, i1, i0) in lados:
            L = np.hypot(o1[0] - o0[0], o1[1] - o0[1]); d = np.array([o1[0] - o0[0], o1[1] - o0[1]]) / L
            s_ = lambda p_: (np.array(p_) - np.array(o0)) @ d / per
            self.quad(mt, [P(*o0, z_), P(*o1, z_), P(*i1, z_), P(*i0, z_)], [[0, s_(o0)], [0, s_(o1)], [1, s_(i1)], [1, s_(i0)]], dos=True)
            # canto exterior
            self.quad(mt, [P(*o0, 0), P(*o1, 0), P(*o1, z_), P(*o0, z_)], [[0, s_(o0)], [0, s_(o1)], [0.12, s_(o1)], [0.12, s_(o0)]], dos=True)
            # canto interior (bisel hacia el lienzo)
            self.quad(mt, [P(*i0, hondo), P(*i1, hondo), P(*i1, z_), P(*i0, z_)], [[0.9, s_(i0)], [0.9, s_(i1)], [1, s_(i1)], [1, s_(i0)]], dos=True)

    def escribir(self, nombre='piezas'):
        with open(f'{self.out}/{nombre}.mtl', 'w') as fm:
            for m, t in self.tex.items(): fm.write(f'newmtl {m}\nKd 1 1 1\nmap_Kd {t}\n')
        n = 1
        with open(f'{self.out}/{nombre}.obj', 'w') as fo:
            fo.write(f'mtllib {nombre}.mtl\n')
            for m, lst in self.geo.items():
                fo.write(f'usemtl {m}\n')
                for p, uv in lst:
                    for q in p: fo.write(f'v {q[0]:.4f} {q[1]:.4f} {q[2]:.4f}\n')
                    for q in uv: fo.write(f'vt {q[0]:.4f} {q[1]:.4f}\n')
                    fo.write(f'f {n}/{n} {n+1}/{n+1} {n+2}/{n+2}\n'); n += 3
        print(f'{nombre}: {sum(len(l) for l in self.geo.values())} triángulos, {len(self.tex)} texturas')


def importar_obj(P, obj, pos, giro=0.0, escala=1.0, oscuro=1.0, prefijo='imp', suelo=True, tinte=None, levantar=None):
    """mete un modelo OBJ ya hecho (pieza de RE4 o de UC) en las piezas: giro en grados sobre Y, escala, y la base
    del modelo (su y mínima) apoyada en pos[1] si suelo; pos es el centro de la base. Devuelve la caja final."""
    base = os.path.dirname(obj); V = []; T = []; mats = {}; cur = None; tex = {}; caras = []
    mtl = None
    for l in open(obj):
        if l.startswith('mtllib'): mtl = os.path.join(base, l.split()[1])
    if mtl:
        n_ = None
        for l in open(mtl):
            if l.startswith('newmtl'): n_ = l.split()[1]
            elif l.startswith('map_Kd') and n_: tex[n_] = os.path.join(os.path.dirname(mtl), l.split()[1])
    for l in open(obj):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('usemtl'): cur = l.split()[1]
        elif l.startswith('f '):
            idx = [x.split('/') for x in l.split()[1:]]
            vi = [int(x[0]) - 1 for x in idx]; ti = [int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in idx]
            for k in range(1, len(vi) - 1): caras.append((cur, [vi[0], vi[k], vi[k + 1]], [ti[0], ti[k], ti[k + 1]]))
    V = np.array(V) * escala; T = np.array(T) if T else np.zeros((1, 2))
    c = np.array([(V[:, 0].min() + V[:, 0].max()) / 2, V[:, 1].min() if suelo else 0.0, (V[:, 2].min() + V[:, 2].max()) / 2])
    V = V - c; g = np.radians(giro); R = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]])
    V = V @ R.T + np.array(pos)
    for m, vi, ti in caras:
        nm = f'{prefijo}_{m}'
        if nm not in P.tex:
            png = tex.get(m)
            if png is None or not os.path.exists(png): continue
            P.mat(nm, png, oscuro)
            if tinte is not None:
                im = Image.open(f'{P.out}/{nm}.png').convert('RGBA'); a = np.asarray(im, np.float32); a[..., :3] *= np.array(tinte)
                Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(f'{P.out}/{nm}.png')
        P.tri(nm, V[vi] + (np.array([0, levantar[m], 0]) if levantar and m in levantar else 0), T[ti])          # levantar: material -> dy (m) contra caras coplanarias
    return V.min(0), V.max(0)


# ---- objetos del castillo de RE4 (modelos/re4p): apliques, candeleros, lámparas colgantes, mesas, consolas
RE4P = '/home/claude/re1gc/modelos/re4p'
def aplique_re4(P, x, y, z, nx, nz, escala=2.0):
    """aplique de pared del castillo (r208): la placa en la pared (x, z), mirando hacia (nx, nz); y = altura del cuenco.
    Devuelve el punto de luz."""
    g = np.degrees(np.arctan2(nx, nz)); d = 0.142 * escala          # el modelo mira a +z; fondo 0.142 por unidad
    alto = 0.233 * escala
    importar_obj(P, f'{RE4P}/r208_31/pieza.obj', (x + nx * d / 2, y - alto * 0.85, z + nz * d / 2), giro=g, escala=escala, prefijo='re4')
    return [x + nx * d * 0.55, y + 0.08, z + nz * d * 0.55]
def candelero_re4(P, x, y, z, alto=0.45, cera=None):
    """candelero de bronce del castillo (r210) con vela; devuelve la llama"""
    e = alto / 0.264
    importar_obj(P, f'{RE4P}/candelero/pieza.obj', (x, y, z), escala=e, prefijo='re4')
    if cera: P.cilindro((x, z), 0.022, y + alto - 0.01, y + alto + 0.13, cera, lados=8)
    return [x, y + alto + 0.15, z]
def colgante_re4(P, x, ytecho, z, ancho, eje='x'):
    """lámpara colgante del castillo (r22c): cuerda en catenaria de pared a pared (ancho del pasillo) y farol; devuelve la luz"""
    e = ancho / 1.07
    importar_obj(P, f'{RE4P}/r22c_45/pieza.obj', (x, ytecho - 0.61 * e, z), giro=0 if eje == 'x' else 90, escala=e, prefijo='re4')
    return [x, ytecho - 0.61 * e + 0.1, z]
def mesa_redonda_re4(P, x, y, z, diam=0.8):
    e = diam / 0.18
    # la tapa de mármol (t54) es coplanaria con el canto (t25): sube 3 mm para que no parpadee
    return importar_obj(P, f'{RE4P}/r201_67/pieza.obj', (x, y, z), escala=e, prefijo='re4', levantar={'r201_t54': 0.003})
def consola_re4(P, x, y, z, nx, nz, largo=1.16):
    """consola con cajón (r208): frente del cajón hacia (nx, nz)"""
    e = largo / 1.94; g = np.degrees(np.arctan2(-nz, nx))          # el modelo mira a +x
    return importar_obj(P, f'{RE4P}/r208_57/pieza.obj', (x, y, z), giro=g, escala=e, prefijo='re4')
def antorcha_re4(P, x, y, z, nx, nz, escala=2.5):
    """antorcha de pared con jaula (r201): placa en la pared, mirando a (nx, nz); devuelve la luz"""
    g = np.degrees(np.arctan2(-nz, nx)); d = 0.164 * escala
    importar_obj(P, f'{RE4P}/r201_69/pieza.obj', (x + nx * d / 2, y, z + nz * d / 2), giro=g, escala=escala, prefijo='re4')
    return [x + nx * d * 0.8, y + 0.2 * escala, z + nz * d * 0.8]
def arana_re4(P, x, ytecho, z, diam=1.0):
    """araña de hierro con velas del castillo (r208) colgada del techo; devuelve la luz"""
    e = diam / 0.53
    importar_obj(P, f'{RE4P}/r208_126/pieza.obj', (x, ytecho - 0.53 * e, z), escala=e, prefijo='re4')
    return [x, ytecho - 0.53 * e * 0.6, z]
def macetero_uc(P, x, y, z, escala=0.8):
    """macetero de piedra de UC (el del mirador de la terraza)"""
    return importar_obj(P, f'{RE4P}/naranjo/pieza.obj', (x, y, z), escala=escala, prefijo='uc')
