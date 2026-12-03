import json,subprocess,os,numpy as np,sys
from PIL import Image,ImageDraw
C=json.load(open('/tmp/re4p/cand_tumba.json'))
os.makedirs('/tmp/re4p/c3',exist_ok=True)
S=Image.new('RGB',(13*170,12*185),(40,40,40));d=ImageDraw.Draw(S)
for i,r in enumerate(C):
    o=f"/tmp/re4p/c3/{r['sala']}_{r['w']}"
    if not os.path.exists(o+'/pieza.obj'):
        subprocess.run(['python3','/tmp/re4p/pieza2obj.py',r['sala'],str(r['w']),o],capture_output=True)
    try:
        V=np.array([[float(x) for x in l.split()[1:4]] for l in open(o+'/pieza.obj') if l.startswith('v ')])
    except Exception: continue
    c=(V.min(0)+V.max(0))/2;rr=np.linalg.norm(V.max(0)-V.min(0))
    dv=np.array((0.6,0.45,1.0));dv/=np.linalg.norm(dv);e=c+dv*rr*1.25
    subprocess.run(['python3','/home/claude/tools/render.py',o+'/pieza.obj','/tmp/re4p/_r.png',','.join(map(str,e)),','.join(map(str,c)),'45','170','165'],env=dict(os.environ,CULL='0'),capture_output=True)
    try: S.paste(Image.open('/tmp/re4p/_r.png'),((i%13)*170,(i//13)*185+18))
    except Exception: pass
    d.text(((i%13)*170+2,(i//13)*185+2),f"{i} {r['sala']}_{r['w']} {max(r['dim']):.1f}",fill=(255,255,0))
S.save('/tmp/re4p/hoja3.png')
