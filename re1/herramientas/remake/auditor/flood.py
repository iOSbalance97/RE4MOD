import numpy as np,sys
sys.path.insert(0,'/home/claude/tools');from hmap import floors,heights
from PIL import Image,ImageDraw
col=sys.argv[1];sx,sy,sz=[float(v) for v in sys.argv[2].split(',')]
V=[];F=[]
for l in open(col):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('f '):F.append([int(t.split('/')[0])-1 for t in l.split()[1:4]])
V=np.array(V);T=V[np.array(F)]
n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
W=T[abs(n[:,1])<0.3]
seg=[]
for t in W:
    p=t[:,[0,2]];nn=np.cross(t[1]-t[0],t[2]-t[0]);tg=np.array([-nn[2],nn[0]]);o=np.argsort(p@tg);seg.append((p[o[0]],p[o[-1]],t[:,1].min(),t[:,1].max()))
TF=floors(col);R=0.15
lo=V[:,[0,2]].min(0);hi=V[:,[0,2]].max(0)
nx=int((hi[0]-lo[0])/R)+1;nz=int((hi[1]-lo[1])/R)+1
cr=lambda u,v:u[0]*v[1]-u[1]*v[0]
def cruza(a,b,y):
    for p,q,y0,y1 in seg:
        if not(y0-0.1<=y+0.5<=y1): continue
        d1=cr(q-p,a-p);d2=cr(q-p,b-p);d3=cr(b-a,p-a);d4=cr(b-a,q-a)
        if d1*d2<0 and d3*d4<0: return True
    return False
from collections import deque
H={}
i0=int((sx-lo[0])/R);k0=int((sz-lo[1])/R)
def hy(i,k,yref):
    h=heights(TF,lo[0]+i*R,lo[1]+k*R)
    if not len(h): return None
    j=np.argmin(abs(h-yref));return float(h[j]) if abs(h[j]-yref)<0.45 else None
y=hy(i0,k0,sy);H[(i0,k0)]=y;Q=deque([(i0,k0)])
while Q:
    i,k=Q.popleft();y=H[(i,k)]
    for di,dk in ((1,0),(-1,0),(0,1),(0,-1)):
        j=(i+di,k+dk)
        if j in H or not(0<=j[0]<nx and 0<=j[1]<nz): continue
        y2=hy(j[0],j[1],y)
        if y2 is None: continue
        if cruza(np.array([lo[0]+i*R,lo[1]+k*R]),np.array([lo[0]+j[0]*R,lo[1]+j[1]*R]),max(y,y2)): continue
        H[j]=y2;Q.append(j)
np.save('/tmp/flood.npy',np.array([[lo[0]+i*R,v,lo[1]+k*R] for (i,k),v in H.items()]))
S=40;im=Image.new('RGB',(int(nx*R*S)+40,int(nz*R*S)+40),(25,25,25));d=ImageDraw.Draw(im);f=lambda x,z:((x-lo[0])*S,(z-lo[1])*S)
ys=np.array(list(H.values()))
for (i,k),v in H.items():
    c=int((v-ys.min())/(np.ptp(ys)+1e-6)*200+40);x,z=lo[0]+i*R,lo[1]+k*R;d.rectangle([f(x-R/2,z-R/2),f(x+R/2,z+R/2)],fill=(c//2,c,255-c))
for p,q,y0,y1 in seg: d.line([f(*p),f(*q)],fill=(255,70,70),width=2)
for x in range(int(lo[0]),int(hi[0])+1):d.text(f(x,lo[1]+0.1),str(x),fill=(255,255,0))
for z in range(int(lo[1]),int(hi[1])+1):d.text(f(lo[0],z),str(z),fill=(255,255,0))
im.save('/tmp/flood.png');print(len(H),'celdas',ys.min(),ys.max())
