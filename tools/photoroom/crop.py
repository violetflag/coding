"""develop a cropped test render with the adaptation of a whole small frame. crop.py out/x out/m x0 y0 (fractions, from the bottom as in build.py) W H out.png opts"""
import sys; from develop import *
b,ref,x0,y0,W,H,out=sys.argv[1:8]; w_=dict(fire=.7,lamp=1.,candle=.25,sky=1.,flame=.04); kw={}
for a in sys.argv[8:]: k,v=a.split('='); (w_ if k in w_ else kw)[k]=float(v)
q=kw.pop('q',.05); ss=kw.pop('skysat',1.); mix=lambda G: sum(weigh(G,w_,ss).values()); _,st=develop(mix(groups(ref,0.)),ret=True,**kw); v=mix(groups(b,q)); h,w=v.shape[:2]; W,H=int(W),int(H); y1=H-round(H*float(y0)); X=round(W*float(x0))
if os.path.exists(b+'_flame.npy'): f=np.load(b+'_flame.npy').reshape(H,2,W,2,4).mean((1,3))[y1-h:y1,X:X+w]; v=v*(1-f[...,3:]*.35)+f[...,:3]*float(np.load(b+'_flamescale.npy'))*w_['flame']*w_['fire']
y=develop(v,state=st,own=0.,**kw); Image.fromarray((y*255).astype(np.uint8)).save(out); print(out,y.shape)
