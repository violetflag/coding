"""film frames on the photograph, side by side: look.py <base> <out.png> <movie> [movie ...] [tone options]  (one frame each)"""
import sys,json; from develop import *
base,outp=sys.argv[1:3]; mv=[a for a in sys.argv[3:] if '=' not in a]; W_=dict(fire=.7,lamp=1.,candle=.25,sky=1.,flame=.04); kw={}
for a in sys.argv[3:]:
    if '=' in a: k,v=a.split('='); (W_ if k in W_ else kw)[k]=float(v)
MG=kw.pop('movie',.08); FH=kw.pop('fhue',.8); FR=kw.pop('front',.35)
import subprocess
FULL=kw.pop('full',0); v=sum(weigh(groups(base,kw.pop('q',.0)),W_,kw.pop('skysat',1.)).values()); rows=[]
for m in mv:
    M=json.load(open(m+'.json')); OW,OH=M['W'],M['H']
    if v.shape[0]!=OH: v=np.stack([np.asarray(Image.fromarray(v[...,c]).resize((OW,OH),Image.LANCZOS)) for c in range(3)],-1).clip(0)
    y,s1=develop(v,ret=True,**kw); f=np.fromfile(m+'.f16',np.float16).reshape(-1,M['h'],M['w'],4)[0].astype(np.float32)/M['scale']; sc=float(np.load(base+'_flamescale.npy'))*W_['flame']; cut=lambda a: a[M['y']:M['y']+M['h'],M['x']:M['x']+M['w']]
    k=s1['k0']*cut(s1['gain'])/s1['m']; vl=kw.get('veil',.035); fr=np.load(m+'_front.npy')[...,None]; e=f[...,:3]*sc; e=e*(1-vl)+vl*sum(c*blur(np.minimum(e,60),q*OW/1920) for c,q in GLARE[:2])*(1-(1-FR)*fr); s=np.clip(curve(e*k*MG,1.,FH)*cut(s1['vg']),0,1); p=cut(y); rows.append(np.concatenate([1-(1-p)*(1-s),s],0))
    if FULL: p[:]=1-(1-p)*(1-s); Image.fromarray((y*255+.5).astype(np.uint8)).resize((1280,720),Image.LANCZOS).save(outp); sys.exit()
im=np.concatenate(rows,1); Image.fromarray((im*255+.5).astype(np.uint8)).save(outp); print(im.shape)
