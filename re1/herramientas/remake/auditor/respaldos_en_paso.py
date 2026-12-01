"""respaldos_en_paso.py respaldos.obj colision.obj : respaldos verticales que están de pie sobre suelo pisable (cortan un paso)"""
import sys, numpy as np
def load(f):
    V=[];F=[];M=[];cur=None
    for l in open(f):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('usemtl'):cur=l.split()[1]
        elif l.startswith('f '):F.append([int(x.split('/')[0])-1 for x in l.split()[1:4]]);M.append(cur)
    return np.array(V)[np.array(F)],M
R,RM=load(sys.argv[1]); C,_=load(sys.argv[2])
cn=np.cross(C[:,1]-C[:,0],C[:,2]-C[:,0]);cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9
CF=C[cn[:,1]>0.45]
def alt(x,z):
    a,b,c=CF[:,0],CF[:,1],CF[:,2]; v0=c-a;v1=b-a; v2=np.array([x,0,z])-a
    d=v0[:,0]*v1[:,2]-v1[:,0]*v0[:,2]
    with np.errstate(all='ignore'):
        u=(v2[:,0]*v1[:,2]-v1[:,0]*v2[:,2])/d; w=(v0[:,0]*v2[:,2]-v2[:,0]*v0[:,2])/d
    ok=(abs(d)>1e-9)&(u>=0)&(w>=0)&(u+w<=1)
    return (a[:,1]+u*v0[:,1]+w*v1[:,1])[ok]
malos=[]
for q in range(0,len(R),4):
    Q=R[q:q+2].reshape(-1,3); n=np.cross(R[q][1]-R[q][0],R[q][2]-R[q][0]); n/=np.linalg.norm(n)+1e-12
    if abs(n[1])>0.3: continue
    lo,hi=Q.min(0),Q.max(0); k=0; tot=0
    for t in np.linspace(0.1,0.9,9):
        x=lo[0]+(hi[0]-lo[0])*t; z=lo[2]+(hi[2]-lo[2])*t
        ok=[np.any((h>lo[1]-1.0)&(h<hi[1]-0.3)) for h in (alt(x+n[0]*s,z+n[2]*s) for s in (-0.3,0.3))]
        tot+=1; k+=all(ok)
    if k>=3: malos.append(q//4); print('respaldo',q//4,RM[q],'sobre suelo pisable a ambos lados:',f'{k}/{tot}',lo.round(2),hi.round(2))
print('malos:',malos)
