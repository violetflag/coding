"""what is seen through the window: snow-laden spruces, built as plain arrays (metres, y up), and the frost on the panes"""
import numpy as np, math
from lib import vnoise, fbm
UP=np.array([0,1.,0])
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def spruce(seed,h=7.,lod=0):
    """returns needles (V, F of triangles, colour per face), twigs (V,F), trunk (path, radii), snow (V, F of quads).
    boughs in loose whorls, stiff and rising near the top, bent down under their load below; side twigs, hanging twigs and needles one by one;
    the snow is one sheet per bough that runs out in fingers along the side twigs and has slid off here and there. lod 0 near, 1 middle, 2 far"""
    r=np.random.default_rng(100+seed); tw=(.055,.075,.13)[lod]; ph=r.uniform(0,6.3,4); lean=r.normal(0,.012,2)
    axis=lambda y: np.stack([lean[0]*y+.02*np.sin(y*1.3+ph[0]),y,lean[1]*y+.02*np.sin(y*1.1+ph[1])],-1)
    TB,TD,TL,TW=[],[],[],[]; SV,SF=[],[]; sn=0; Y=[]; y=.22; fat=r.uniform(.9,1.12)
    while y<h-.26:      # where the boughs leave the trunk
        t=y/h; dy=(.215*(1-t)+.085)*r.uniform(.75,1.3); nb=int(round(5+4*(1-t)+r.uniform(-.7,.7)))
        if lod==2: nb=max(4,nb-2); dy*=1.25
        a0=r.uniform(0,6.3); Y+=[(y+r.normal(0,.16)*dy,a0+6.283*(k+r.normal(0,.16))/nb,1.) for k in range(nb) if r.random()>.09*(t<.85)]; ni=nb//2+(t<.8)*2-(lod==2)*2
        Y+=[(y+dy*r.uniform(.25,.8),r.uniform(0,6.3),r.uniform(.40,.78)) for k in range(ni)]; y+=dy
    for y,an,f in Y:
        t=min(y/h,1.); l=(1.42*fat*(1-t)**.84*(1+.10*math.sin(an+ph[2])+.09*math.sin(y*2.1+ph[3]))+.075)*f*np.clip(r.normal(1.,.17),.55,1.38)*(1 if y>.6 else .8)
        e=np.interp(t,(0,.35,.7,.88,.97,1),(-.27,-.12,.10,.38,.75,1.25))+r.normal(0,.09); sag=(.42*(1-t)+.06)*r.uniform(.6,1.35)*min(l,1.); L=l/math.sqrt(1+e*e); d=np.array([math.cos(an),0,math.sin(an)]); sd=np.array([-math.sin(an),0,math.cos(an)]); cv=r.normal(0,.10); o=axis(np.array(y))
        P=lambda q: o+np.outer(q*L,d)+np.outer((q*L)**2*cv,sd)+np.outer(L*(e*q-sag*q*q+.13*(1-t)*q**4),UP)
        plan=lambda q: min(.36,.045+.30*l)*np.sin(np.pi*np.clip(.20+.76*q,0,1))**.75
        m=max(3,int(l/tw)); q=np.sort((np.arange(m)+.5+r.normal(0,.30,m))/m); q=q[(q>min(.10,.03/l))&(q<1.02)]; q=q if len(q) else np.array([.5]); tan=unit(np.outer(np.ones(len(q)),d)+np.outer(e-2*sag*q,UP)); bp=P(q)
        for sg in (-1,1):
            tl=plan(q)*r.uniform(.72,1.22,len(q)); TB.append(bp); TD.append(unit(tan*.60+sd*sg*.80-UP*(.20*(1-t)+.02)+r.normal(0,.10,(len(q),3)))); TL.append(tl)
        if True:       # twigs that hang under the bough: they give it body and close the view to the trunk
            k=r.random(len(q))<(.95 if lod==0 else .8); TB.append(bp[k]); TD.append(unit(tan[k]*r.uniform(.1,.6,(k.sum(),1))+sd*r.normal(0,.45,(k.sum(),1))-UP*(.8 if t<.85 else .1))); TL.append(plan(q[k])*r.uniform(.35,.75,k.sum())*min(1,1.5-t))
        TB.append(P(np.array([.0,.45,.80]))); TD.append(unit(P(np.array([.45,.80,1.06]))-P(np.array([.0,.45,.80])))); TL.append(l*np.array([.45,.35,.26]))
        # snow
        n=max(5,int(round(l/tw*(2 if lod<2 else 1)))+1); nc=(9,7,5)[lod]; qs=np.linspace(.06,1.02,n)+np.r_[0,r.uniform(-.33,.33,n-2),0]*.96/(n-1); c=np.linspace(-1,1,nc); nz=vnoise(np.stack([qs*l*3.1,np.full(n,an*3+seed),np.full(n,y*5)],1),seed)+.45*vnoise(np.stack([qs*l*9,np.full(n,an*5),np.full(n,y*9)],1),seed+1)
        on=np.clip((nz+.34+.22*math.sin(an+ph[0]))*2.4,0,1)*np.clip(qs*5+.1,0,1)*np.clip((1.03-qs)*14,.25,1)*(1 if f==1 else .8)
        if l<.09 or on.max()<.1: continue
        fing=(r.uniform(.42,1.12,(n,1)) if lod<2 else np.ones((n,1))); q2=np.repeat(qs,nc); cc=np.tile(c,n); ed=1+.35*vnoise(np.stack([q2*l*11,np.sign(cc)*2.+an,np.full(n*nc,y*7)],1),seed+2).reshape(n,nc)
        ex=(plan(np.clip(qs,0,.97))[:,None]*.86*fing*ed*np.clip(on*1.6,.2,1)[:,None])*np.abs(c)[None]; tn=unit(np.outer(np.ones(n),d)+np.outer(e-2*sag*qs,UP)); dl=unit(tn[:,None]*.60+sd*np.sign(c)[None,:,None]*.80-UP*(.20*(1-t)+.02))
        th=(.018+.050*min(l,1.1))*on[:,None]*np.clip(1-np.abs(c)**2.6,0,1)[None]**.5*(.85+.55*vnoise(np.stack([q2*l*13,cc*1.6+an*4,np.full(n*nc,y*3)],1),seed+3).reshape(n,nc))*(.80+.32*fing)
        V=P(qs)[:,None]+dl*ex[...,None]+UP*(th+(.004+.010*(1-np.abs(c)))[None]-.13*ex*np.abs(c)[None])[...,None]; i=np.arange(n*nc).reshape(n,nc)+sn; F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1)[np.minimum(on[:-1],on[1:])>.07].reshape(-1,4); SV.append(V.reshape(-1,3)); SF.append(F); sn+=n*nc
    TB.append(axis(np.array([h-.36,h-.24]))); TD.append(np.array([[.05,1,0],[-.03,1,.04]])); TL.append(np.array([.24,.27]))
    TB,TD,TL=np.concatenate(TB),np.concatenate(TD),np.concatenate(TL); up=UP; wd=(.0035,.006,.038)[lod]
    if lod==2: s_=unit(np.cross(TD,r.normal(0,1,(len(TB),3))))*wd; nV=np.stack([TB-s_,TB+s_,TB+TD*TL[:,None]*1.08-UP*(.10*TL)[:,None]],1).reshape(-1,3); col=r.random((len(TB),4)); tV=np.zeros((0,3))
    else:
        cnt=np.maximum(3,(TL/(.0150,.022)[lod]).astype(int)); id_=np.repeat(np.arange(len(TB)),cnt); s=(np.arange(len(id_))-np.repeat(np.cumsum(cnt)-cnt,cnt)+.5)/np.repeat(cnt,cnt); base=TB[id_]+TD[id_]*(TL[id_]*s)[:,None]-UP*(.10*TL[id_]*s*s)[:,None]
        sd=unit(np.cross(TD[id_],UP)+1e-4); a=r.uniform(-.6,np.pi+.6,len(id_)); nd=unit(TD[id_]*.62+(sd*np.cos(a)[:,None]+UP*(np.sin(a)*.55-.05)[:,None])*.80); nl=r.uniform(.020,.034,len(id_))*(1.15-.4*s)*(1,1.25)[lod]; w=unit(np.cross(nd,r.normal(0,1,(len(id_),3))))*(.0030,.0052)[lod]
        nV=np.stack([base-w,base+w,base+nd*nl[:,None]],1).reshape(-1,3); col=np.repeat(r.random((len(TB),4)),cnt,0); s_=unit(np.cross(TD,r.normal(0,1,(len(TB),3))))*wd; tV=np.stack([TB-s_,TB+s_,TB+TD*TL[:,None]*.95-UP*(.09*TL)[:,None]],1).reshape(-1,3)
    ys=np.linspace(0,h-.02,22); return dict(needles=(nV,np.arange(len(nV)).reshape(-1,3),col.astype(np.float32)),twigs=(tV,np.arange(len(tV)).reshape(-1,3)),trunk=(axis(ys),.078*fat*(1-ys/(h))**.9+.004),snow=(np.concatenate(SV),np.concatenate(SF)))
def frost(ns=(4,3),px=400,size=.43,seed=3):
    """one sheet of ferns for all panes (opacity 0..1): they grow out of the frame, most from the lower corners, least in the upper panes, and thin out within a few centimetres"""
    from PIL import Image, ImageDraw, ImageFilter
    r=np.random.default_rng(seed); out=np.zeros((ns[1]*px,ns[0]*px),np.float32); m=px/size; Y,X=(np.mgrid[0:px,0:px]+.5)/m; Y=size-Y      # metres from the lower left corner
    for k in range(ns[0]*ns[1]):
        row=k%4; amt=(1.25,.85,.55,.35)[row]*r.uniform(.55,1.25); cl,cr_=r.uniform(.4,1.5,2)*amt
        reach=lambda x,y: amt*.014+.050*(cl*np.exp(-np.hypot(x,y*.8)/.055)+cr_*np.exp(-np.hypot(size-x,y*.8)/.055))+.012*amt*np.exp(-y/.03)
        im=Image.new('L',(px*2,px*2)); dr=ImageDraw.Draw(im); q=lambda p: (p[0]*m*2,(size-p[1])*m*2)
        for j in range(int(50+95*amt)):
            sd=r.random(); u=r.random(); corner=r.random()<.55; u=(u**2.2 if r.random()<cl/(cl+cr_) else 1-u**2.2) if corner else u
            if sd<.62: p=np.array([u*size,0.]); an=math.pi/2
            elif sd<.80: p=np.array([0.,u**1.6*size]); an=0.
            elif sd<.97: p=np.array([size,u**1.6*size]); an=math.pi
            else: p=np.array([u*size,size]); an=-math.pi/2
            if float(vnoise(np.array([[p[0]*13+k*7,p[1]*13,k]]),7)[0])<-.18*(1 if sd<.62 else -.6): continue      # some stretches stay clear
            L=(.55+1.25*r.random()**2)*reach(*p)*1.45; an+=r.normal(0,.60); cu=r.normal(0,16.); n=max(4,int(L/.0036)); st=L/n; br=r.uniform(.28,.46)*L; ba=r.uniform(.75,1.1)
            for i in range(n):
                p2=p+st*np.array([math.cos(an),math.sin(an)]); f=i/n; dr.line([q(p),q(p2)],fill=int(235-110*f),width=4 if f<.35 else 3 if f<.7 else 2)
                for sg in (-1,1):
                    l=br*(1-f)**.8*r.uniform(.6,1.1); a2=an+sg*ba; e=p2+l*np.array([math.cos(a2),math.sin(a2)]); dr.line([q(p2),q(e)],fill=int(165-60*f),width=2)
                    for g in (.35,.65): b0=p2+g*(e-p2); a3=a2-sg*.9; dr.line([q(b0),q(b0+l*.3*np.array([math.cos(a3),math.sin(a3)]))],fill=105,width=1)
                p=p2; an+=cu*st
        A=np.asarray(im.filter(ImageFilter.GaussianBlur(.7)).resize((px,px),Image.BOX),np.float32)/255; dist=-.012*np.log(np.exp(-X/.012)+np.exp(-(size-X)/.012)+np.exp(-Y/.012)+.4*np.exp(-(size-Y)/.012)); rc=reach(X,Y); P=np.stack([X.ravel(),Y.ravel(),0*X.ravel()+k],1); n1=fbm(P*np.array([30,30,1]),k,4).reshape(px,px); n2=fbm(P*np.array([6,6,1]),k+50,3).reshape(px,px)
        fall=np.clip(1-dist/(rc*(1.7+1.0*n2)+1e-4),0,1); film=.045*amt*np.clip(1-Y/.20+.5*n2,0,1)            # breath on the lower part of the glass
        a=np.clip(A*np.clip(1-dist/(rc*3.4+1e-4),0,1)**.8*.9+.34*fall**2.*np.clip(.55+1.3*n1+.7*n2,0,1.5)+film,0,1); c,rw=k%ns[0],k//ns[0]; out[rw*px:(rw+1)*px,c*px:(c+1)*px]=a
    return out     # row 0 is the top
