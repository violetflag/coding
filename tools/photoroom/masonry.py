"""hand-laid stone: how the stones are packed, what a broken stone looks like, the mortar that follows them, fire bricks, embers.
everything is numpy in the app's coordinates (metres, y up); build.py turns it into objects and gives it materials"""
from lib import *; from lib import _h
sm=lambda x,a,b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
E0=[0.,.168,.333,.497,.664,.828,.997]; E1=[.083,.250,.417,.586,.753,.915]      # where the stones of the photo begin
def cell(q,La,Lb):
    """a patch inside one stone of the photo, true to scale, mirrored at random: metres on a face -> uv"""
    row=int(q.integers(8)); ed=E1 if row%2 else E0; k=int(q.integers(len(ed)-1)); u0,u1=ed[k]+.018,ed[k+1]-.018; v0,v1=1-(row+.88)/8,1-(row+.12)/8; fu,fv=min(1.,La/.26),min(1.,Lb/.19); ou,ov=q.random()*(1-fu),q.random()*(1-fv); a,b=q.random(2)<.5
    def f(x,y): s=ou+fu*np.clip(x/La+.5,0,1); t=ov+fv*np.clip(y/Lb+.5,0,1); return np.stack([u0+(u1-u0)*(1-s if a else s),v0+(v1-v0)*(1-t if b else t)],1)
    return f
def frame(o,eu,ev,ew): return np.array(o,float),np.array([eu,ev,ew],float)
def rock(b,fr,quad,w0,w1,seed,dens=.005,deep=.028,gap=.013,r=.0035,cuts=6,chip=.012,amp=.008,bulge=.008,ledge=.06,edge=.35,skip=(),down=False,warp=None,mi=0,rnd=None,ends=(1,1,1,1),free=None):
    """one broken block. quad: its four corners on the wall (00,10,11,01), w0..w1 how far it reaches along the wall's normal. corners and arrises are split off along planes, the face breaks in ledges.
    deep: how far back the sides are finely meshed. ends: which sides (left,right,bottom,top) meet a joint. down: a trodden top, relief goes into the stone only. free: the arrises (axis,sign) that may be split off"""
    q=np.random.default_rng(seed); o,E=fr; c4=np.asarray(quad,float); L=np.array([(np.linalg.norm(c4[1]-c4[0])+np.linalg.norm(c4[2]-c4[3]))/2,(np.linalg.norm(c4[3]-c4[0])+np.linalg.norm(c4[2]-c4[1]))/2,w1-w0]); g0=q.uniform(.7,1.3,4)*gap/2*np.array(ends); H=L/2
    def ax(i):
        if i<2: return axis(L[i],r,int(L[i]/dens))
        d=min(deep,L[2]-2*r); a=np.linspace(H[2]-r-d,H[2]-r,max(2,int(d/dens)+1)); k=int((L[2]-d-r)/.03); return np.concatenate([np.linspace(-H[2],H[2]-r-d,k+2)[:-1],a,[H[2]-r*.35,H[2]]])
    A=[ax(i) for i in range(3)]; flip=np.linalg.det(E)<0; pl=[]
    chip=chip*min(1.,min(H[:2])/.07)
    for k in range(cuts):       # planes that split off an arris or a corner of the face
        i=int(q.integers(2)); s,s2=q.choice([-1,1],2); (i,s)=free[int(q.integers(len(free)))] if free else (i,s); n=np.zeros(3)
        if k%3<2: ph=q.uniform(.35,1.2); n[i]=s*math.cos(ph); n[2]=math.sin(ph); n[1-i]=np.clip(q.normal(0,1.),-1.6,1.6)*min(.13,1.3*chip/H[1-i]); e=np.array([0,0,H[2]]); e[i]=s*H[i]; e[1-i]=q.uniform(-1,1)*H[1-i]; dp=chip*q.uniform(.1,1.)**1.5
        else: sg_=(s,s2) if i==0 else (s2,s); n[:]=(sg_[0]*q.uniform(.5,1.2),sg_[1]*q.uniform(.5,1.2),q.uniform(.3,1.3)); e=np.array([sg_[0]*H[0],sg_[1]*H[1],H[2]]); dp=chip*q.uniform(.3,1.5)*(.35 if deep>.1 else 1)
        n/=np.linalg.norm(n); pl.append((n,n@e-dp))
    an=q.uniform(-.9,.9)+(math.pi/2 if q.random()<.25 else 0); gd=np.array([math.sin(an),math.cos(an),q.uniform(-.4,.4)]); so=q.uniform(-50,50,3); pt=ledge*q.uniform(.7,1.4); rnd=tuple(q.random(3))+(1,) if rnd is None else rnd
    for k,(w,u,v) in enumerate(FACES):
        for sg in (-1,1):
            if (w,sg) in skip or (w==2 and sg<0): continue
            X,Y=np.meshgrid(A[u],A[v],indexing='ij'); p=np.zeros((X.size,3)); p[:,w]=sg*H[w]; p[:,u]=X.ravel(); p[:,v]=Y.ravel(); f0=p.copy(); inn=np.clip(p,r-H,H-r); d=p-inn; nn=d/np.linalg.norm(d,axis=1,keepdims=True); p=inn+nn*r; s=p/H; Q_=p+so
            fz=np.clip(nn[:,2],0,1)**2; c=(Q_@gd)/pt+1.1*vnoise(Q_*6,seed+1); ci=np.floor(c); c=c-ci; saw=(np.minimum(c/.92,(1-c)/.08)-.5)*(np.sin(ci*78.233+seed)*43758.5453%1)**1.6*1.7; m=sm(vnoise(Q_*4,seed+2),-.05,.45); F=.75*vnoise(Q_*8,seed+3)+.75*m*saw+.42*fbm(Q_*24,seed+4,3,.6); F=F if down else np.where(F<0,F*.5,F)      # no hollow faces
            pil=(1-np.abs(s[:,0])**2.6)*(1-np.abs(s[:,1])**2.6)
            if down: rel=fz*(amp*(np.minimum(F,.35)-.35))+(1-fz)*edge*amp*4*F
            else: rel=fz*(bulge*pil+amp*F*(.35+.65*np.clip(pil*1.7,0,1)))+(1-fz)*edge*amp*F
            if deep>.1: ps=(1-np.abs(s[:,2])**2.6)*(1-np.abs(s[:,1])**2.6); fs=np.clip(nn[:,0]**2+nn[:,1]**2,0,1)*(np.abs(nn[:,0])>.5); rel=rel+fs*(bulge*.8*ps+amp*F*(1-edge)*np.clip(ps*1.7+.3,0,1))   # a corner stone shows a second face
            p=p+nn*rel[:,None]; t0=.0014*vnoise(Q_*70,seed)+.0030*vnoise(Q_*19,seed+6)
            for n,dd in pl: t=np.maximum(p@n-dd+t0,0); p=p-t[:,None]*n
            a,e=p[:,0]/L[0]+.5,p[:,1]/L[1]+.5
            a=(a*(L[0]-g0[0]-g0[1])+g0[0])/L[0]; e=(e*(L[1]-g0[2]-g0[3])+g0[2])/L[1]; U=c4[0]*((1-a)*(1-e))[:,None]+c4[1]*(a*(1-e))[:,None]+c4[2]*(a*e)[:,None]+c4[3]*((1-a)*e)[:,None]; P=o+U[:,:1]*E[0]+U[:,1:]*E[1]+(p[:,2]+(w0+w1)/2)[:,None]*E[2]
            if warp: P=P+warp(P)
            na,nb=len(A[u]),len(A[v]); i=np.arange(na*nb).reshape(na,nb); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); f=f[:,::-1] if (sg<0)!=flip else f
            ia,ib=(0,1) if w==2 else ((2,1) if w==0 else (0,2)); UV=cell(q,L[ia],L[ib])(f0[:,ia],f0[:,ib]); b.add(P,f,UV[f].reshape(-1,2),rnd,mi)
def rect(u0,v0,u1,v1): return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
def pack(U0,U1,V0,V1,blocked,q,wr=(.14,.42),hr=(.10,.24),un=.02,wmin=.10,hmin=.08,asp=(1.1,3.2),amin=.035):
    """squared rubble: always fill the lowest free spot with the stone that fits best, breaking the joints below"""
    nu,nv=round((U1-U0)/un),round((V1-V0)/un); G=np.zeros((nv+1,nu+1),int); G[nv]=G[:,nu]=-1; out=[]
    for a,c,d,e in blocked: G[max(0,round((c-V0)/un)):max(0,round((e-V0)/un)),max(0,round((a-U0)/un)):max(0,round((d-U0)/un))]=-1
    wm,hm=round(wmin/un),round(hmin/un)
    while (G==0).any():
        j=int(np.argmax((G==0).any(1))); i=int(np.argmax(G[j]==0)); run=int(np.argmax(G[j,i:]!=0)); best=None
        for _ in range(70):
            w=min(run,max(1,round(q.uniform(*wr)/un))); w=run if run-w<wm else w; col=G[j:,i:i+w]; free=int(np.argmax((col!=0).any(1))); h=min(free,max(1,round(q.uniform(*hr)/un))); h=free if free-h<hm else h
            as_=w/h; cost=q.random()*.8+max(0,asp[0]-as_)*2+max(0,as_-asp[1])*1.5+max(0,h*un-hr[1]*1.15)*30+max(0,w*un-wr[1]*1.15)*20+(w<wm)*1.+(h<hm)*1.+max(0,1-w*h*un*un/amin)*2.2
            if j and i+w<nu and G[j-1,i+w-1]!=G[j-1,i+w]: cost+=3.     # no joint straight above a joint
            if i and j+h<=nv and G[j+h-1,i-1]>0 and G[min(nv,j+h),i-1]!=G[j+h-1,i-1]: cost+=.5  # nor one long bed joint
            if best is None or cost<best[0]: best=(cost,w,h)
        _,w,h=best; G[j:j+h,i:i+w]=len(out)+1; out.append((U0+i*un,V0+j*un,U0+(i+w)*un,V0+(j+h)*un))
    return out
def bed(b,fr,U0,U1,V0,V1,plates,recess=.011,holes=(),d=.0047,seed=0,base=0.,warp=None,mi=0,sand=1.,rise=0.):
    """mortar: one rough sheet a finger's breadth behind the faces of the stones round it, above the mantel nearer by rise. plates: (u0,v0,u1,v1,front)"""
    s=.01; nu,nv=int((U1-U0)/s)+1,int((V1-V0)/s)+1; M=np.full((nv,nu),np.nan)
    for a,c,e,f,w in plates: M[max(0,int((c-V0)/s)):max(0,int(math.ceil((f-V0)/s))),max(0,int((a-U0)/s)):max(0,int(math.ceil((e-U0)/s)))]=w
    M=np.where(np.isnan(M),base,M)
    for _ in range(6): T=np.pad(M,1,mode='edge'); M=(T[1:-1,1:-1]*2+T[:-2,1:-1]+T[2:,1:-1]+T[1:-1,:-2]+T[1:-1,2:])/6
    au,av=np.linspace(U0,U1,int((U1-U0)/d)+1),np.linspace(V0,V1,int((V1-V0)/d)+1); U,V=np.meshgrid(au,av,indexing='ij'); x,y=np.clip((U-U0)/s-.5,0,nu-1.001),np.clip((V-V0)/s-.5,0,nv-1.001); i,j=x.astype(int),y.astype(int); x,y=x-i,y-j; W=(M[j,i]*(1-x)+M[j,i+1]*x)*(1-y)+(M[j+1,i]*(1-x)+M[j+1,i+1]*x)*y; o,E=fr; P=o+U.ravel()[:,None]*E[0]+V.ravel()[:,None]*E[1]; n=W.ravel()-(recess-rise*sm(V.ravel(),1.36,1.52))+sand*(.0045*vnoise(P*13,seed)+.0042*fbm(P*42,seed+1,4,.75)); P=P+n[:,None]*E[2]
    if warp: P=P+warp(P)
    i=np.arange(U.size).reshape(U.shape); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); cu,cv=(U[:-1,:-1]+d/2).ravel(),(V[:-1,:-1]+d/2).ravel(); k=np.ones(len(f),bool)
    for a,c,e,g in holes: k&=~((cu>a)&(cu<e)&(cv>c)&(cv<g))
    f=f[k]; f=f[:,::-1] if np.linalg.det(E)<0 else f; b.add(P,f,np.stack([U.ravel(),V.ravel()],1)[f].reshape(-1,2),(.5,.5,.5,1),mi)
# ---------- the chimney
XF,ZR,ZL,YH=5.1,2.60,.60,.25; JL,JR=1.1575,2.0425
FRONT=frame((XF,0,0),(0,0,1),(0,1,0),(-1,0,0)); SIDE=frame((0,0,ZR),(1,0,0),(0,1,0),(0,0,1)); TOP=frame((0,0,0),(0,0,1),(1,0,0),(0,1,0))
def settle(P):
    """nothing in an old wall is quite level or plumb; the opening and the outer arrises stay put"""
    x,y,z=P.T; k=np.maximum(sm(np.abs(z-1.6),.47,.60),sm(y,1.36,1.52)); q=P*2.4+7.7; D=np.zeros_like(P); D[:,1]=.011*vnoise(q,91)*k*sm(y,.25,.36); D[:,2]=.012*vnoise(q,92)*k*sm(z,ZL,ZL+.12)*sm(-z,-ZR,-ZR+.12); D[:,0]=.012*vnoise(q,93)*sm(x,XF+.04,XF+.2)*sm(-x,-5.6,-5.5); return D
def chimney(b,bs,bm):
    """b: field and corner stones, bs: jamb stones, bm: mortar. corner stones are single blocks, long and short side by turns"""
    q=np.random.default_rng(771); F=[]; S=[]; n=[1000]
    def put(bb,fr,rc_,w0,w1,**kw):
        n[0]+=1; j=q.normal(0,.0022,(4,2)); a=dict(warp=settle,bulge=q.uniform(.003,.014),amp=q.uniform(.005,.0115),cuts=int(q.integers(4,9)),chip=q.uniform(.006,.015)); a.update(kw); rock(bb,fr,np.array(rc_ if isinstance(rc_,list) else rect(*rc_))+j,w0,w1,n[0],**a)
    def corner(y0,y1,lf,ls,sd=1,up=False):
        w1=q.uniform(-.008,-.002) if up else q.uniform(.004,.012)
        if sd>0: so=q.uniform(.000,.008); put(b,FRONT,(ZR-lf,y0,ZR+so+.006,y1),-ls,w1,deep=1.,ends=(1,0,1,1),skip=((0,-1),),free=[(1,1),(1,-1),(0,-1)],bulge=q.uniform(.003,.008),chip=q.uniform(.004,.010)); F.append((ZR-lf,y0,ZR,y1,w1)); S.append((XF,y0,XF+ls,y1,so))
        else: put(b,FRONT,(ZL,y0,ZL+lf,y1),-.10,w1,ends=(0,1,1,1)); F.append((ZL,y0,ZL+lf,y1,w1))
    def field(rs,lo,hi,**kw):
        for r_ in rs: w1=q.uniform(lo,hi); put(b,FRONT,r_,-.07,w1,**kw); F.append((*r_,w1))
    side=[]
    # piers beside the opening: a long corner stone against a long jamb stone, then three short ones
    for sd,ys in ((1,(.25,.45,.61,.83,.97,1.13)),(-1,(.25,.41,.63,.79,.97,1.13))):
        for i,(y0,y1) in enumerate(zip(ys[:-1],ys[1:])):
            long=(i%2==0)==(sd>0); lf=(.335 if long else .185)+q.uniform(-.012,.012); lj=(.5575-lf) if long else .145+q.uniform(-.01,.015); ls=(.20 if long else .34)+q.uniform(-.02,.02); corner(y0,y1,lf,ls,sd); w1=.036+q.uniform(-.005,.005); side.append((y0,y1,ls)) if sd>0 else None
            j=(JR,y0,JR+lj,y1) if sd>0 else (JL-lj,y0,JL,y1); put(bs,FRONT,j,-.075,w1,deep=.12,ends=(0,1,1,1) if sd>0 else (1,0,1,1),bulge=q.uniform(.002,.006),amp=.005,chip=.008,warp=None); F.append((*j,w1))
            if not long: u0,u1=(JR+lj,ZR-lf) if sd>0 else (ZL+lf,JL-lj); ym=y0+(y1-y0)*q.uniform(.42,.58); field([(u0,y0,u1,ym),(u0,ym,u1,y1)] if y1-y0>.17 else [(u0,y0,u1,y1)],.0,.016)
    # beside the flat arch: a stone cut to its slope, then the corner
    y0,y1=1.13,1.33
    for sd in (1,-1): corner(y0,y1,.17,.31,sd); u=[1.6+sd*k for k in (.612,.83,.83,.702)]; quad=[(u[0],y0),(u[1],y0),(u[2],y1),(u[3],y1)]; quad=quad if sd>0 else [quad[1],quad[0],quad[3],quad[2]]; put(b,FRONT,quad,-.07,.026,bulge=.004,amp=.006); F.append((min(u),y0,max(u),y1,.026))
    side.append((y0,y1,.31)); up=[]
    for i,(y0,y1) in enumerate(zip(*[iter((1.33,1.51,1.51,1.71,1.71,1.87,1.87,2.09,2.09,2.25,2.25,2.47,2.47,2.71))]*2)):
        long=i%2==0; lf=.38 if long else .22; ls=(.20,.34,.24,.40,.18,.30,.22)[i]
        for sd in (1,-1): corner(y0,y1,lf,ls,sd,True); up.append((ZR-lf,y0,ZR,y1) if sd>0 else (ZL,y0,ZL+lf,y1))
        side.append((y0,y1,ls))
    field(pack(ZL,ZR,1.47,2.71,up,q,wr=(.18,.48),hr=(.12,.24),amin=.05),-.014,-.005,bulge=.006)
    for r_ in pack(XF,5.60,YH,2.71,[(XF,y0,XF+round(ls/.02)*.02,y1) for y0,y1,ls in side],q,wr=(.13,.30),hr=(.10,.22),amin=.03): w1=q.uniform(-.008,.001); put(b,SIDE,r_,-.07,w1,bulge=q.uniform(.002,.007),amp=q.uniform(.004,.0075)); S.append((*r_,w1))
    bed(bm,FRONT,ZL,ZR-.012,.24,2.70,F+[(.985,1.13,2.215,1.33,.036)],holes=[(JL-.02,.2,JR+.02,1.135)],seed=5,warp=settle,rise=.0065); bed(bm,SIDE,XF+.012,5.60,.24,2.70,S,seed=8,warp=settle); slab(bm,(XF+.0275,1.47,ZR-.0275),(.033,2.46,.033),r=.006,n=(5,420,5),disp=.003,freq=60,octv=4)      # the two beds of mortar meet at the corner
def arch(b):
    """flat arch: upright stones whose joints lean away from the middle, resting on an iron bar"""
    q=np.random.default_rng(6); n=11; w=q.uniform(.86,1.16,n); e=np.concatenate([[0],np.cumsum(w)])/w.sum()*2-1; y0,y1=1.137,1.327
    for i in range(n): a,c=1.6+e[i]*.612,1.6+e[i+1]*.612; a1,c1=1.6+e[i]*.702,1.6+e[i+1]*.702; dy=q.normal(0,.004,4); rock(b,FRONT,[(a,y0+dy[0]),(c,y0+dy[1]),(c1,y1+dy[2]),(a1,y1+dy[3])],-.07,.036+q.uniform(-.006,.006),3000+i,gap=.010,bulge=q.uniform(.002,.007),amp=q.uniform(.004,.008),cuts=6,chip=.008,deep=.05)
# ---------- the hearth
def hearth(bf,br,bm):
    """bf: flagstones, br: the stones that carry them, bm: mortar. the slabs hang over by an uneven thumb's breadth or two"""
    q=np.random.default_rng(29); XR,ZS=4.590,2.710; RF=frame((XR,0,0),(0,0,1),(0,1,0),(-1,0,0)); RS=frame((0,0,ZS),(1,0,0),(0,1,0),(0,0,1)); T=.187; F=[]; S=[]; n=5000
    co=(ZS-.27,-.01,ZS+.004,T); rock(br,RF,rect(*co),-.31,.004,4999,deep=1.,ends=(1,0,1,1),skip=((0,-1),),bulge=.005,amp=.008,cuts=7,chip=.012,gap=.012,rnd=(.30,.35,.8,1)); F.append((*co,.004)); S.append((XR,0,XR+.31,T,.004))
    for fr,rs,lst in ((RF,pack(.47,ZS-.27+.002,-.01,T+.003,[],q,wr=(.22,.46),hr=(.10,.30),hmin=.08,asp=(1.,3.)),F),(RS,pack(XR+.31,5.608,-.01,T+.003,[],q,wr=(.22,.40),hr=(.10,.30),hmin=.08,asp=(1.,2.6)),S)):
        for r_ in rs: n+=1; r_=(r_[0],r_[1],r_[2],min(r_[3],T)); w1=q.uniform(-.008,.008); rock(br,fr,np.array(rect(*r_))+q.normal(0,.0025,(4,2)),-.07,w1,n,bulge=q.uniform(.004,.013),amp=q.uniform(.006,.012),cuts=int(q.integers(5,9)),chip=.012,gap=.014); lst.append((*r_,w1))
    bed(bm,RF,.47,ZS-.012,-.01,.20,F,recess=.014,seed=21); bed(bm,RS,XR+.012,5.60,-.01,.20,S,recess=.014,seed=22); slab(bm,(XR+.029,.095,ZS-.029),(.033,.21,.033),r=.006,n=(5,40,5),disp=.003,freq=60,octv=4)
    x0,zs=4.541,2.756; lay=lambda P: np.stack([.014*vnoise(P*3.1,61)*sm(P[:,0],x0+.05,x0+.2)*sm(-P[:,0],-5.08,-4.98),0*P[:,0],.016*vnoise(P*3.1,62)*sm(-P[:,2],-zs+.03,-zs+.16)],1); pl=[]
    cr_=(2.212,x0-.005,zs,4.92)      # one big slab on the corner
    for r_ in [cr_]+pack(.452,zs,x0-.005,5.60,[(.40,5.08,2.592,5.62),cr_],q,wr=(.34,.62),hr=(.18,.36),wmin=.22,hmin=.16,asp=(.8,2.6)):
        n+=1; c=np.array(rect(*r_)); fr_,sd_=r_[1]<x0+.01,r_[2]>zs-.01; c[[0,1],1]+=q.uniform(-.014,.010,2)*fr_; c[[1,2],0]+=q.uniform(-.010,.014,2)*sd_; t=.2496+q.uniform(-.0018,.0004); rock(bf,TOP,c,.193,t,n,dens=.0055,deep=.052,gap=.010,r=.003,amp=.0028,edge=.62,ledge=.13,cuts=8 if fr_ or sd_ else 3,chip=.0085 if fr_ or sd_ else .003,free=[(1,-1)]*fr_+[(0,1)]*sd_ or None,down=True,warp=lay,rnd=(.70,.62,.35,1) if r_ is cr_ else None); pl.append((*r_,t))
    bed(bm,TOP,.47,zs-.03,x0+.03,5.60,pl,recess=.006,seed=23,base=.249,warp=lay,holes=[(.40,5.10,2.58,5.62)],d=.007,sand=.55)
def sill(b):
    for j,(za,zb) in enumerate(((1.150,1.424),(1.424,1.774),(1.774,2.050))): rock(b,TOP,[(za,4.985),(zb,4.985+(.004,-.003,.002)[j]),(zb,5.105),(za,5.105)],.246,.299+(.002,-.001,.001)[j],78+j,deep=.05,gap=.009,amp=.0045,edge=.5,cuts=9,chip=.007,ledge=.09,down=True,rnd=((.3,.45,.3,1),(.7,.30,.5,1),(.4,.55,.8,1))[j])
# ---------- the firebox: real bricks, seen on the back and on the left cheek
def bricks(b):
    q=np.random.default_rng(4); h,l,g=.0735,.224,.009
    for fr,u0,u1,s in ((frame((5.592,0,0),(0,0,1),(0,1,0),(-1,0,0)),1.135,2.065,0),(frame((0,0,1.147),(1,0,0),(0,1,0),(0,0,1)),5.150,5.600,1)):
        pl=[]
        for j in range(12):
            y0=.254+j*h; u=u0-(l/2 if (j+s)%2 else 0)-.03*s
            while u<u1-.01:
                a,c=max(u,u0),min(u+l,u1); w1=q.normal(0,.0016)
                if c-a>.02: rock(b,fr,np.array(rect(a,y0,c,y0+h))+q.normal(0,.0010,(4,2)),-.03,w1,7000+int(q.integers(1<<20)),dens=.0065,deep=.012,gap=g,r=.0025,amp=q.uniform(.0014,.0034),bulge=0.,cuts=int(q.integers(2,8)),chip=q.uniform(.002,.007),ledge=.22); pl.append((a,y0,c,y0+h,w1))
                u+=l
        bed(b,fr,u0,u1,.25,1.13,pl,recess=.0045,d=.007,seed=31+s,mi=1,sand=.45)
# ---------- embers. what every little face knows: how hot (it sits where it is walled in by others), how much ash, a random number
def ico(n):
    t=(1+5**.5)/2; v=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]; f=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]); v=np.array(v,float)
    for _ in range(n): m=np.concatenate([v[f[:,[0,1]]].mean(1),v[f[:,[1,2]]].mean(1),v[f[:,[2,0]]].mean(1)]); k=len(f); o=len(v); a,c,d=[o+np.arange(k)+k*i for i in range(3)]; v=np.concatenate([v,m]); f=np.concatenate([np.stack(x,1) for x in ((f[:,0],a,d),(f[:,1],c,a),(f[:,2],d,c),(a,c,d))]); _,i,j=np.unique(np.round(v,6),axis=0,return_index=True,return_inverse=True); v=v[i]; f=j.reshape(-1)[f]
    return v/np.linalg.norm(v,axis=1,keepdims=True),f
def normals(P,f):
    N_=np.zeros_like(P); n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])
    for i in range(f.shape[1]): np.add.at(N_,f[:,i],n)
    return N_/np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-12)
def walled(P,N_,C_,r,own=None):
    """how much of what a point looks at is taken up by the lumps round it (0 open .. 1 and more shut in)"""
    k=np.zeros(len(P),np.float32); P,N_,C_=[np.asarray(x,np.float32) for x in (P,N_,C_)]
    for j in range(len(C_)):
        d=C_[j]-P; d2=(d*d).sum(1); m=np.flatnonzero(d2<(6*r[j])**2)
        if own is not None: m=m[own[m]!=j]
        if len(m): l=np.sqrt(d2[m])+1e-6; k[m]+=np.clip(r[j]**2/np.maximum(d2[m],r[j]**2),0,1)*np.clip((d[m]*N_[m]).sum(1)/l+.15,0,1)
    return k
LOGS=(((5.27,.385,1.58),.60,.058,1.45,.03,31),((5.42,.375,1.62),.56,.052,1.68,-.03,32),((5.34,.475,1.60),.54,.050,1.32,.10,33))
def fuel(b,bc):
    """three burnt logs (b) and the bed of coals under them (bc)"""
    q=np.random.default_rng(53); BC,BR=[],[]
    n=0
    while n<190:       # a heap: each lump comes to rest on those below
        r=q.uniform(.009,.021)*(1.25 if q.random()<.12 else 1); x,z=5.335+q.normal(0,.070),1.6+q.normal(0,.165)
        if not(5.17<x<5.53 and 1.2<z<2.0): continue
        y=.262+r*.55
        for c,s in zip(BC,BR):
            d2=(c[0]-x)**2+(c[2]-z)**2; t=(r+s)*.80
            if d2<t*t: y=max(y,c[1]+math.sqrt(t*t-d2))
        if y+r>.352: n+=.2; continue
        BC.append((x,y,z)); BR.append(r); n+=1
    BC,BR=np.array(BC),np.array(BR); LC=[]; LR=[]; LM=[]
    for c,L,rad,yaw,pit,sd in LOGS: Rm=np.array(Matrix.Rotation(yaw,3,'Y')@Matrix.Rotation(pit,3,'Z')); t=np.linspace(-.5,.5,13)*L; LC.append(np.stack([t,0*t,0*t],1)@Rm.T+np.array(c)); LR.append(np.full(13,rad)); LM.append(Rm)
    V0,F0=ico(3); V1,F1=ico(2); nc=len(BC); cr=600; cx=np.stack([5.335+q.normal(0,.085,cr),np.zeros(cr),1.6+q.normal(0,.19,cr)],1); rr=q.uniform(.0025,.0065,cr); P_=[];F_=[];O_=[];k=0
    for i in range(nc+cr):
        big=i<nc; v,f=(V0,F0) if big else (V1,F1); r=BR[i] if big else rr[i-nc]; s=np.random.default_rng(900+i); p=v.copy()
        for _ in range(8): m=s.normal(0,1,3); m/=np.linalg.norm(m); t=np.maximum(p@m-s.uniform(.52,.90),0); p=p-t[:,None]*m      # charcoal breaks into lumps with flat sides
        p=p*np.array([1.,s.uniform(.62,.9),s.uniform(.7,1.)])*1.18; a_=s.uniform(0,6.28,3); Rm=np.array(Matrix.Rotation(a_[0],3,'X')@Matrix.Rotation(a_[1],3,'Y')@Matrix.Rotation(a_[2],3,'Z')); p=(p*(1+.09*vnoise(p*2.1+i*3.3,3)+.07*vnoise(p*6+i*1.7,4))[:,None])@Rm.T*r
        if big: c=BC[i]
        else:
            c=cx[i-nc].copy(); d2=(BC[:,0]-c[0])**2+(BC[:,2]-c[2])**2; m=d2<BR**2; c[1]=max([.262]+list(BC[m,1]+np.sqrt(BR[m]**2-d2[m])*.86)) if m.any() else .262
        P_.append(p+c); F_.append(f+k); O_.append(np.full(len(p),i if big else -1)); k+=len(p)
    P,F,O=np.concatenate(P_),np.concatenate(F_),np.concatenate(O_); N_=normals(P,F); w=walled(P,N_,BC,BR,O)+.8*walled(P,N_,np.concatenate(LC),np.concatenate(LR)); mid=np.exp(-((P[:,0]-5.335)/.105)**2-((P[:,2]-1.6)/.23)**2); own=q.uniform(.45,1.1,nc+1)[O]
    heat=np.clip(sm(w+.25*vnoise(P*55,71),.30,1.55)*own*(.35+.85*mid),0,1); ash=sm(N_[:,1]*.55+.55*vnoise(P*38,72)-heat*1.4,-.25,.45); rn=q.random(nc+1)[O]
    bc.add(P,F,np.zeros((F.size,2))); bc.c[-1]=np.stack([heat[F].mean(1),ash[F].mean(1),rn[F[:,0]],np.ones(len(F))],1).astype(np.float32)
    for (c,L,rad,yaw,pit,sd),Rm,me in zip(LOGS,LM,range(3)):       # charred like crocodile skin: blocks between deep cracks
        d=.0026; na,nu=int(2*np.pi*rad/d),int(L/d); T,U=np.meshgrid(np.linspace(0,2*np.pi,na+1),np.linspace(-L/2,L/2,nu+1)); ca=int(round(2*np.pi*rad/.019)); cyl=np.stack([np.cos(T).ravel()*2,np.sin(T).ravel()*2,U.ravel()*9],1); A_=T/(2*np.pi)*ca+(.55*vnoise(cyl,sd)+.22*vnoise(cyl*3.1,sd+1)).reshape(T.shape); ia=np.floor(A_).astype(int); fa=np.abs(A_-ia-.5)*2     # strips along the grain, each broken across at its own places
        def across(k,l): h=_h((k%ca).ravel(),0*k.ravel(),0*k.ravel(),sd+l).reshape(T.shape); B_=U/(.017+.024*h)+h*9+.35*vnoise(np.stack([A_.ravel()*2.3,U.ravel()*30,0*T.ravel()],1),sd+l).reshape(T.shape); return np.abs(B_-np.floor(B_)-.5)*2,_h((k%ca).ravel(),np.floor(B_).astype(int).ravel(),0*k.ravel(),sd+l+1).reshape(T.shape)
        fb_,rb=across(ia,2); e=np.minimum((1-fa)*.019,(1-fb_)*.030*(.4+rb*.9))/.012; e=np.minimum(e,.5); Q_=np.stack([U.ravel()*6+sd,np.cos(T).ravel()*1.6,np.sin(T).ravel()*1.6],1); lo=vnoise(Q_,sd+5).reshape(T.shape); fi=fbm(np.stack([U.ravel()*14,np.cos(T).ravel()*rad*90,np.sin(T).ravel()*rad*90],1),sd+6,3).reshape(T.shape); dp=(.25+.75*sm(lo,-.5,.4))*(.35+.65*rb); R_=rad*(1.02+.10*lo-.13*np.exp(-((U-.03)/.13)**2))+.0022*(rb-.5)*sm(e,0,.2)-.0058*np.exp(-(e/.17)**2)*dp+.0026*fi
        if sd==33: a_=np.angle(np.exp(1j*(T-.5))); fl=rad*.30/np.maximum(np.cos(a_),.05); R_=np.where((np.cos(a_)>.18)&(fl<R_),fl-.004*np.exp(-(e/.12)**2)+.0015*fi,R_)     # this one was split
        P=np.stack([U,R_*np.cos(T)+.012*np.sin(U*5+sd),R_*np.sin(T)],-1).reshape(-1,3); i=np.arange(P.shape[0]).reshape(nu+1,na+1); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); P=P@Rm.T+np.array(c); N_=normals(P,f); m=(N_*(P-(np.array(c)+np.outer(((P-np.array(c))@Rm)[:,0],Rm[:,0])))).sum(1).mean(); N_=N_ if m>0 else -N_; f=f if m>0 else f[:,::-1]
        w=1.0*walled(P,N_,BC,BR)+.55*sum(walled(P,N_,LC[k],LR[k]*.9) for k in range(3) if k!=me); u=U.ravel(); mid=np.exp(-((u+.02)/.19)**2); lw=vnoise(P*17,sd+7); zone=np.clip(sm(w+.35*lw-.30*N_[:,1],.18,1.10)*(.25+.95*mid),0,1); cr_=np.exp(-(e.ravel()/.20)**2); heat=np.clip(zone*(.42+.75*cr_),0,1)*sm(zone,.05,.3); ash=.36*sm(.55*lw+.55*vnoise(P*48,sd+8)+.45*N_[:,1]+.25*mid-1.1*heat+.30*(rb.ravel()-.5),.15,1.05)*(1-.25*cr_)
        b.add(P,f,np.zeros((f.size,2))); b.c[-1]=np.stack([heat[f].mean(1),ash[f].mean(1),np.full(len(f),.3+.2*me),np.ones(len(f))],1).astype(np.float32); P3=P.reshape(nu+1,na+1,3)
        for k_ in (0,nu):        # the burnt ends: rough, hollow in the middle
            ring=P3[k_]; cen=ring[:-1].mean(0); s_=np.linspace(1,0,12)[:,None,None]; Q3=cen+(ring-cen)*s_; ax_=Rm[:,0]*(1 if k_ else -1); Q3=Q3+ax_*((-.010*(1-s_[...,0]**2)+.006*fbm(Q3.reshape(-1,3)*60,sd+9,3).reshape(12,-1)*np.minimum(1,(1-s_[...,0])*5))[...,None]); j=np.arange(12*(na+1)).reshape(12,na+1); f=np.stack([j[:-1,:-1],j[:-1,1:],j[1:,1:],j[1:,:-1]],-1).reshape(-1,4); f=f if k_ else f[:,::-1]; b.add(Q3.reshape(-1,3),f,np.zeros((f.size,2))); an=sm(vnoise(Q3.reshape(-1,3)*50,sd+10),-.2,.5)*.6; b.c[-1]=np.stack([0*an[f].mean(1),an[f].mean(1),np.full(len(f),.4),np.ones(len(f))],1).astype(np.float32)
