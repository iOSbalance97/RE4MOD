import numpy as np, glob
from PIL import Image, ImageFilter
rng=np.random.default_rng(11)
W,H=768,576
def r2(w,h,seed,esc=64,oct=5):
    r=np.random.default_rng(seed);a=np.zeros((h,w));amp=1
    for o in range(oct):
        n=r.random((max(2,h*(2**o)//esc)+1,max(2,w*(2**o)//esc)+1))
        a+=amp*np.asarray(Image.fromarray((n*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255;amp*=0.5
    return (a-a.min())/(a.max()-a.min())
def perfil(seed,n=W,rug=0.55):
    r=np.random.default_rng(seed);p=np.zeros(2);amp=1.0
    while len(p)<n:
        q=np.zeros(len(p)*2-1);q[0::2]=p;q[1::2]=(p[:-1]+p[1:])/2+r.normal(0,amp,len(p)-1);p=q;amp*=rug
    p=np.interp(np.linspace(0,len(p)-1,n),np.arange(len(p)),p);return (p-p.min())/(p.max()-p.min())
y=np.linspace(0,1,H)[:,None,None]
img=np.concatenate([0.16+0.30*y,0.19+0.30*y,0.27+0.26*y],-1)*np.ones((H,W,1))
img+=(r2(W,H,1,96)[...,None]-0.5)*0.10
X=np.arange(W)
capas=[(0.50,0.30,3,(0.40,0.44,0.52),0.6),(0.64,0.24,7,(0.27,0.29,0.34),0.5),(0.76,0.18,9,(0.18,0.18,0.21),0.4)]
for base,amp,seed,col,nv in capas:
    pf=base-amp*perfil(seed);tex=r2(W,H,seed+5,150,4);gul=r2(W,H,seed+9,30,3)
    top=(pf*H).astype(int)
    lad=np.convolve(np.gradient(np.convolve(pf*H,np.ones(15)/15,'same')),np.ones(41)/41,'same')
    for i in range(W):
        yy=np.arange(max(top[i],0),H);d=(yy-top[i])/(H*amp)
        lado=np.clip(lad[i]*0.6,-1,1)          # cara iluminada (izquierda)
        c=np.array(col)*(0.9+0.25*tex[yy,i][:,None]+0.12*lado)
        sn=(d<nv*(0.25+0.9*tex[yy,i]+0.35*(gul[yy,i]-0.5)))[:,None]
        nieve=np.array([0.80,0.84,0.92])*(0.78+0.18*tex[yy,i][:,None]+0.14*lado-0.25*np.clip(d,0,1)[:,None])
        img[yy,i]=np.where(sn,nieve,c)
    img=img*(1)  # niebla entre capas
    m=np.zeros((H,W),bool)
    for i in range(W): m[max(top[i],0):,i]=True
# cima en primer plano
pf=0.84-0.06*perfil(31,rug=0.45);t=r2(W,H,21,40)
for i in range(W):
    tp=int(pf[i]*H);img[tp:,i]=np.array([0.78,0.81,0.88])*(0.78+0.25*t[tp:,i][:,None])
yes=np.asarray(Image.open('/home/claude/uc/m/re5/re5_yeso.png').convert('RGB'),float)/255
def bloque(x0,x1,y0,y1,k=0.8):
    img[y0:y1,x0:x1]=np.asarray(Image.fromarray((yes*255).astype(np.uint8)).resize((x1-x0,y1-y0)),float)/255*k+0.05
    img[y0:y1,x0:x1]*=np.linspace(1.12,0.70,x1-x0)[None,:,None]
cx=W//2;pw=110
bloque(cx-pw-26,cx+pw+26,int(H*0.83),int(H*0.87),0.7)          # basa
bloque(cx-pw,cx+pw,int(H*0.36),int(H*0.83),0.82)              # fuste
bloque(cx-pw-20,cx+pw+20,int(H*0.32),int(H*0.36),0.8)          # cornisa
img[int(H*0.305):int(H*0.322),cx-pw-18:cx+pw+18]=[0.86,0.88,0.94]          # nieve encima
for k in range(40):          # nieve acumulada al pie
    xx=cx+rng.integers(-pw-60,pw+60);yy=int(H*0.85)+rng.integers(-4,10);img[yy:yy+6,xx:xx+rng.integers(10,40)]=[0.82,0.85,0.92]
lg=Image.open(glob.glob('/home/claude/re5x/tex_s700/tx0041*')[0]).convert('RGB').crop((131,130,255,252))
S=170;lg=np.asarray(lg.resize((S,S),Image.LANCZOS),float)/255
blanco=lg.mean(-1)>0.62;rojo=(lg[...,0]>0.45)&(lg[...,1]<0.35)
alt=np.where(blanco,1.0,np.where(rojo,0.25,0.62))
alt=np.asarray(Image.fromarray((alt*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)),float)/255
gx=np.gradient(alt,axis=1);gy=np.gradient(alt,axis=0)
luz=np.clip(1.0-(gx*1.2+gy*0.8)*2.2,0.55,1.45)
ox,oy=cx-S//2,int(H*0.43)
img[oy:oy+S,ox:ox+S]*=(luz*(0.80+0.28*alt))[...,None]
rs=np.asarray(Image.fromarray((rojo*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)),float)[...,None]/255
img[oy:oy+S,ox:ox+S]*=1+rs*(np.array([1.35,0.72,0.66])-1)
img=np.clip(img,0,1)
im=Image.fromarray((img*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
a=np.asarray(im,float)/255
a=a*np.array([1.0,0.94,0.78])*0.9+np.array([0.035,0.028,0.0])
cr=r2(W,H,40,24,6);a*=(0.95+0.05*(cr>0.6))[...,None];a+=rng.normal(0,0.012,a.shape)
yy,xx=np.mgrid[0:H,0:W];a*=(1-0.4*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/2)[...,None]
Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((512,384),Image.LANCZOS).save('/home/claude/uc/m/re5/cuadro_umbrella.png')
