"""linear light groups -> what an eye would see: weights per light, veil around bright things, two-scale adaptation, partial white adaptation, film-like curve, grain"""
import sys, numpy as np, os
from paths import *
import bpy
from PIL import Image
K=256.   # build.py lights the scene this much brighter so the sampler keeps going in the dark
GROUPS=('fire','lamp','candle','sky')
def groups(base,q=.28):
    """the light groups of one render, each denoised by itself, with a little of the real grain mixed back so it sits in the texture"""
    c=f'{base}_den.npz'; p=f'{base}_lg.exr'
    if not os.path.exists(c) or os.path.getmtime(c)<os.path.getmtime(p):
        import OpenEXR; from den import denoise
        ch={}; [ch.update(x.channels) for x in OpenEXR.File(p,separate_channels=True).parts]; g=lambda n,x='RGB': np.nan_to_num(np.stack([ch[f'ViewLayer.{n}.{k}'].pixels for k in x],-1).astype(np.float32))
        al,no=g('Denoising Albedo'),g('Denoising Normal','XYZ'); o={}
        for k in GROUPS: n=g('Combined_'+k); d=np.maximum(denoise(n,al,no),0); o[k]=(d/K).astype(np.float32); o['n_'+k]=(n/K).astype(np.float32)
        np.savez(c,**o)
    z=np.load(c); return {k:z[k]+q*np.clip(z['n_'+k]-z[k],-z[k],1.5*z[k]) for k in GROUPS}
L=np.array([.2126,.7152,.0722],np.float32)
def weigh(G,W,skysat=1.):
    """light groups times their weights; night sky light can be greyed a little: at night the eye sees less colour in it"""
    o={k:G[k]*W[k] for k in GROUPS}; y=(o['sky']@L)[...,None]; o['sky']=y+(o['sky']-y)*skysat; return o
def blur(a,s):
    """gaussian by fft, reflected edges"""
    if s<.3: return a
    p=int(min(s*3+1,min(a.shape[:2])-1)); q=np.pad(a,((p,p),(p,p))+((0,0),)*(a.ndim-2),'reflect'); fy=np.fft.fftfreq(q.shape[0])[:,None]; fx=np.fft.rfftfreq(q.shape[1])[None]; G=np.exp(-2*(np.pi*s)**2*(fx*fx+fy*fy)); G=G[...,None] if a.ndim==3 else G
    r=np.fft.irfft2(np.fft.rfft2(q,axes=(0,1))*G,s=q.shape[:2],axes=(0,1)); return r[p:-p,p:-p].astype(np.float32)
GLARE=((.62,3),(.25,12),(.09,50),(.04,220))
def develop(v,key=.17,adapt=.55,white=.50,veil=.035,grain=.0045,sat=1.0,hue=.32,seed=1,ev=0.,hi=1.2,state=None,own=.35,ret=False):
    """state: another frame's adaptation (from ret=True). the eye follows slow changes only partly: own = how far"""
    h,w=v.shape[:2]; k=w/1920
    g=sum(c*blur(np.minimum(v,60),s*k) for c,s in GLARE); v=v*(1-veil)+g*veil
    Y=v@L; lit=Y[(Y>np.percentile(Y,2))&(Y<np.percentile(Y,97))]; mid=np.exp(np.mean(np.log(lit+1e-5))); mid=mid if state is None else state['mid']**(1-own)*mid**own; k0=(key/mid)*2**ev; v=v*k0; Y=v@L
    if state is None: m=(v*(1/(1+Y))[...,None]).mean((0,1)); m=(m/(m@L))**white                          # the eye discounts part of the fire's orange
    else: m=state['m']
    v=v/m; Y=np.maximum(v@L,1e-6); l=np.log2(Y/.18); base=blur(l,46*k); gain=np.where(base>0,-(base)*adapt*.62-np.maximum(base-hi,0)*(1-adapt*.62)*.75,-(base)*adapt*.42); gain=np.exp2(np.clip(gain,-6,1.3))[...,None]; x=v*gain
    y=curve(x,sat,hue)
    r=np.random.default_rng(seed); G=r.normal(0,1,(h,w,1)).astype(np.float32); G=.6*G+1.1*blur(G[...,0],.8)[...,None]; C=r.normal(0,1,(h,w,3)).astype(np.float32)*.35; yy=np.clip(y@L,0,1)[...,None]; y=y+(G+C)*grain*(.4+1.1*np.exp(-((yy-.22)/.25)**2)); vg=vignette(h,w); y=np.clip(y*vg,0,1)
    return (y,dict(mid=mid,m=m,k0=k0,gain=gain,x=x,vg=vg)) if ret else y
def vignette(h,w): yy_,xx=np.mgrid[0:h,0:w]; rr=np.hypot((xx-w/2)/(w/2),(yy_-h/2)/(w/2)); return (1-.16*np.clip(rr-.35,0,1)**1.6)[...,None].astype(np.float32)
def curve(x,sat=1.,hue=.32):
    n=1.12; s=.18*((1-.46)/.46)**(1/n); f=lambda v: 1/(1+(s/np.maximum(v,1e-6))**n); M=np.eye(3,dtype=np.float32)*.95+.05*np.float32([[.34,.52,.14]]*3); x=np.maximum(x@M.T,1e-6); y=f(x)
    mx=x.max(-1,keepdims=True); hu=hue*(1-.65*np.clip((np.log2(mx)-2)/3,0,1)); y=y*(1-hu)+hu*(x/mx)*f(mx)      # part of the curve keeps the hue, so fire stays orange as it gets brighter
    gY=(y@L)[...,None]; y=gY+(y-gY)*1.07*sat*(1-.35*np.clip((gY-.75)/.25,0,1)); return (y-.008)/(.955-.008)
if __name__=='__main__':
    base,out=sys.argv[1],sys.argv[2]; W=dict(fire=.7,lamp=1.,candle=.25,sky=1.,all=1.,flame=.04); kw={}
    for a in sys.argv[3:]:
        k,v=a.split('='); (W if k in W else kw)[k]=float(v)
    v=sum(weigh(groups(base,kw.pop('q',.28)),W,kw.pop('skysat',1.)).values())
    fl=f'{base}_flame.npy'
    if os.path.exists(fl):
        f=np.load(fl); k=f.shape[0]//v.shape[0]; h,w=v.shape[:2]; f=f[:h*k,:w*k].reshape(h,k,w,k,4).mean((1,3)); v=v*(1-f[...,3:]*.35)+f[...,:3]*float(np.load(f'{base}_flamescale.npy'))*W['flame']*W['fire']
    y=develop(v,**kw); Image.fromarray((y*255+.5).astype(np.uint8)).save(out,quality=95); print(out,y.shape,'mean',y.mean().round(3))
