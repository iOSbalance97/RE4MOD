"""anadir_obj.py sala_dir obj : añade un OBJ (con su mtl y texturas al lado) a la sala ya convertida (sala.obj/mtl)"""
import sys, os, shutil
D, obj = sys.argv[1], sys.argv[2]; od = os.path.dirname(obj)
L = open(f'{D}/sala.obj').read().splitlines(); A = open(obj).read().splitlines()
nv = sum(1 for l in L if l.startswith('v ')); nvt = sum(1 for l in L if l.startswith('vt '))
cab = [l for l in L if not (l.startswith('v ') or l.startswith('vt ') or l.startswith('f ') or l.startswith('usemtl'))]
v = [l for l in L if l.startswith('v ')] + [l for l in A if l.startswith('v ')]
vt = [l for l in L if l.startswith('vt ')] + [l for l in A if l.startswith('vt ')]
f = [l for l in L if l.startswith('f ') or l.startswith('usemtl')]
for l in A:
    if l.startswith('usemtl'): f.append(l)
    elif l.startswith('f '):
        f.append('f ' + ' '.join(f'{int(x.split("/")[0]) + nv}/{int(x.split("/")[1]) + nvt}' for x in l.split()[1:]))
open(f'{D}/sala.obj', 'w').write('\n'.join(cab + v + vt + f) + '\n')
mtl = [l for l in A if l.startswith('mtllib')][0].split()[1]; mt = open(f'{D}/sala.mtl').read()
for l in open(f'{od}/{mtl}'):
    mt += l
    if l.startswith('map_Kd'): shutil.copy(f'{od}/{l.split()[1]}', f'{D}/{l.split()[1]}')
open(f'{D}/sala.mtl', 'w').write(mt)
print('añadido', obj, '->', D)
