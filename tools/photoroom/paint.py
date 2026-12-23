"""pictures that hang or stand in the room, made once: the oil painting over the mantel, stroke by stroke with the thickness of the paint, and the backs of the books. ready(dir) -> oil.jpg, oil_h.png, spines.jpg, spines_g.png"""
import numpy as np, os, math
from numba import njit, prange
from scipy.ndimage import uniform_filter; from PIL import Image, ImageDraw, ImageFont, ImageFilter
from timber import ns, st, srgb
@njit(parallel=True,fastmath=True)
def fb(H,W,fx,fy,s,o,ridge=False):
    """fractal noise picture, fx and fy cells across"""
    r=np.zeros((H,W),np.float32)
    for j in prange(H):
        for i in range(W):
            a=1.; t=0.; v=0.; x=(i+.5)/W*fx; y=(j+.5)/H*fy
            for k in range(o):
                q=ns(x*2**k+k*7.3,y*2**k+k*3.1,1<<20,s+k); q=1-2*abs(q) if ridge else q; v+=a*q; t+=a; a*=.52
            r[j,i]=v/t
    return r
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): t=t[...,None] if np.ndim(t)==2 else t; return a+(np.asarray(b,np.float32)-a)*t
# ---------- the subject: the last light on a snowy valley, firs, a cabin with a lit window. linear colours
def scene(W=1600,H=1032,seed=3):
    r=np.random.default_rng(seed); X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H); c1=fb(H,W,3.2,9.,11,6); c2=fb(H,W,9.,20.,12,5); hz=.53
    t=np.clip(Y/hz,0,1); C=lerp(np.float32([.040,.043,.085])*np.ones((H,W,3),np.float32),(.17,.105,.13),ss(.05,.55,t)); C=lerp(C,(.50,.235,.115),ss(.45,.95,t)*np.exp(-((X-.66)/.55)**2)); C=lerp(C,(.78,.47,.20),ss(.70,1.05,t)*np.exp(-((X-.68)/.26)**2))
    cl=ss(-.05,.40,c1+.35*c2-.10+.25*(.5-t)); lit=ss(.0,.45,np.roll(c1,-26,0)-c1+.18*c2+.16)*ss(.12,.8,t); C=lerp(C,(.060,.050,.082),cl*.85); C=lerp(C,(.62,.27,.13),cl*lit*np.exp(-((X-.6)/.5)**2)*.85)
    def ridge(base,amp,f,s,col,snow,haze,sun,sharp,cut):
        nonlocal C
        x=np.arange(W)/W; p=np.zeros(W)
        for k in range(7): g=np.interp(np.arange(W)*f*2**k/W,np.arange(int(f*2**k)+3),np.random.default_rng(s+k).random(int(f*2**k)+3)); p+=(1-2*np.abs(g-.5))*.5**(k*sharp)
        top=base-amp*(p/p.max()-.35); d=(Y-top[None]); m=ss(-.0012,.0012,d); wx=fb(H,W,f*5,f*3.4,s+20,6,True); wy=np.roll(wx,-5,1)-np.roll(wx,5,1); wv=np.roll(wx,-4,0)-np.roll(wx,4,0); li=np.clip(.5+wy*3.4-wv*1.2,0,1); sn=ss(cut,cut-.10,d/amp+.35*(1-wx))*ss(.25,.5,wx+.35*li); q=lerp(np.float32(col)*np.ones((H,W,3),np.float32)*(.55+.9*wx[...,None]),snow,sn*.9); q=q*(.45+.75*li[...,None]); q=lerp(q,np.float32(sun)*(.6+.6*wx[...,None]),sn*ss(.62,.95,li)*.8*ss(.32,.02,d)); q=lerp(q,haze,ss(.02,amp*1.1,d)*.75); C=lerp(C,q,m)
    ridge(.47,.20,2.3,40,(.055,.058,.090),(.26,.27,.36),(.20,.165,.20),(.72,.34,.20),.95,.62); ridge(.53,.115,3.4,51,(.030,.036,.056),(.20,.22,.30),(.115,.110,.145),(.46,.23,.15),.9,.42)
    # wooded hills, then the snow of the valley
    def wood(base,amp,f,s,col,tall,sno):
        nonlocal C
        x=np.arange(W); b0=base-amp*np.interp(x*f/W,np.arange(int(f)+3),np.random.default_rng(s).random(int(f)+3)); q=np.random.default_rng(s+1); top=b0.copy()
        for _ in range(int(W*.42/tall*8)):
            c=q.random()*W; h=tall*q.uniform(.45,1.25); w=h*q.uniform(.15,.25)*H/1.; a=np.maximum(0,1-np.abs(x-c)/w); top=np.minimum(top,np.where(a>0,b0-h*a**.85+.0016*q.random(W)*0,9))
        d=Y-top[None]; m=ss(-.0008,.0010,d+.0022*fb(H,W,300,180,s+3,1)); n=fb(H,W,130,60,s+5,3); C=lerp(C,np.float32(col)*(.7+.7*ss(-.3,.6,n))[...,None],m); C=lerp(C,sno,m*ss(.15,.55,n)*ss(tall*1.2,tall*.1,d)*.55)
    wood(.575,.05,4.,70,(.040,.050,.066),.030,(.15,.16,.21)); wood(.625,.045,3.,80,(.020,.030,.036),.052,(.13,.14,.18))
    x=np.arange(W)/W; g0=.655-.030*np.sin(x*2.6+.4)-.012*np.sin(x*8.); d=Y-g0[None]; m=ss(-.002,.002,d); u1=fb(H,W,3.,9.,90,5); u2=fb(H,W,14.,60.,91,4); dep=np.clip(d/.34,0,1); sl=ss(-.35,.45,u1+.35*u2+.25*np.sin(X*5+Y*9)); S=lerp(np.float32([.145,.165,.245])*np.ones((H,W,3),np.float32),(.50,.40,.36),sl*.85); S=lerp(S,(.70,.46,.29),sl**3*np.exp(-((X-.62)/.35)**2-(dep/.5)**2)*.8); S=S*(1-.45*dep[...,None]**1.5)*(1+.18*u2[...,None]); C=lerp(C,S,m)
    # a trodden path, winding to the door
    pc=.735-.30*dep**1.35+.05*np.sin(dep*7.); pw=.006+.050*dep**1.3; C=lerp(C,C*np.float32([.55,.60,.72]),m*np.exp(-((X-pc)/pw)**2)*(.55+.4*ss(-.2,.5,u2)))
    im=Image.fromarray((srgb(C)*255).astype(np.uint8)); dr=ImageDraw.Draw(im); I=lambda c,k=1.: tuple(int(v) for v in srgb(np.clip(np.float32(c)*k,0,1))*255); px=lambda a,b: (a*W,b*H)
    # cabin: gable to the viewer's left, deep snow on the roof
    x0,y0,w,h=.700,.700,.088,.060; dr.polygon([px(x0,y0),px(x0,y0-h),px(x0+w*.33,y0-h*1.72),px(x0+w*.66,y0-h*.98),px(x0+w*.66,y0+.004)],fill=I((.075,.040,.024))); dr.polygon([px(x0+w*.66,y0+.004),px(x0+w*.66,y0-h*.98),px(x0+w*1.75,y0-h*.86),px(x0+w*1.75,y0-.006)],fill=I((.036,.022,.017)))
    for k in range(1,8): a=k/8; dr.line([px(x0,y0-h*a),px(x0+w*.66,y0+.004-h*.98*a)],fill=I((.030,.017,.012)),width=2); dr.line([px(x0+w*.66,y0+.004-h*.98*a),px(x0+w*1.75,y0-.006-h*.80*a)],fill=I((.016,.010,.009)),width=2)
    dr.polygon([px(x0+w*.33,y0-h*1.98),px(x0+w*1.44,y0-h*1.86),px(x0+w*1.86,y0-h*.86),px(x0+w*.74,y0-h*.93)],fill=I((.30,.30,.38))); dr.polygon([px(x0+w*.33,y0-h*1.98),px(x0+w*.80,y0-h*1.93),px(x0+w*1.16,y0-h*.93),px(x0+w*.74,y0-h*.93)],fill=I((.47,.39,.37))); dr.line([px(x0-w*.09,y0-h*.90),px(x0+w*.33,y0-h*1.94)],fill=I((.52,.42,.38)),width=9); dr.rectangle([*px(x0+w*1.12,y0-h*2.32),*px(x0+w*1.26,y0-h*1.75)],fill=I((.085,.045,.035))); dr.line([px(x0+w*1.10,y0-h*2.34),px(x0+w*1.28,y0-h*2.34)],fill=I((.5,.45,.45)),width=6)
    for a,b,k in ((.24,.42,1.),(1.02,1.17,.85),(1.38,1.52,.7)): z=.0 if a<.6 else -.004; dr.rectangle([*px(x0+w*a,y0+z-h*.66),*px(x0+w*b,y0+z-h*.26)],fill=I((.98,.56,.14),k)); m_=(a+b)/2; dr.line([px(x0+w*m_,y0+z-h*.66),px(x0+w*m_,y0+z-h*.26)],fill=I((.10,.05,.03)),width=2); dr.line([px(x0+w*a,y0+z-h*.46),px(x0+w*b,y0+z-h*.46)],fill=I((.10,.05,.03)),width=2)
    A=np.asarray(im,np.float32)/255; A=np.where(A<=.04045,A/12.92,((A+.055)/1.055)**2.4).astype(np.float32); gl=np.exp(-(((X-x0-w*.36)/.045)**2+((Y-y0-.030)/.024)**2)); A=A+gl[...,None]*np.float32([.42,.19,.045])*.8; sm=np.exp(-((X-(x0+w*1.19)-.35*np.clip(y0-h*2.3-Y,0,1)**1.3-.006*np.sin(Y*60))/(.004+.14*np.clip(y0-h*2.3-Y,0,1)))**2)*(Y<y0-h*2.3)*np.clip(1-(y0-h*2.3-Y)/.20,0,1); A=lerp(A,(.27,.21,.24),(sm*.55).astype(np.float32))
    # firs, one bough after the other, the far ones first
    im=Image.fromarray((srgb(A)*255).astype(np.uint8)); dr=ImageDraw.Draw(im); T=[(.055,.86,.40),(.115,.80,.27),(.19,.765,.20),(.255,.735,.135),(.29,.728,.10),(.345,.722,.115),(.395,.80,.22),(.435,.775,.175),(.475,.728,.10),(.60,.722,.105),(.625,.728,.13),(.672,.732,.15),(.862,.735,.15),(.895,.74,.19),(.93,.79,.27),(.985,.88,.46)]
    for x_,yb,h in sorted(T,key=lambda q:q[1]):
        n=int(26+h*70); lean=r.normal(0,.010); k0=np.clip((yb-.70)/.18,0,1); dk=np.float32([.020,.030,.030])*(1-k0)+np.float32([.010,.016,.013])*k0; dr.line([px(x_,yb),px(x_+lean,yb-h)],fill=I(dk*.8),width=max(2,int(h*16)))
        for i in range(n):
            t_=(i+.3)/n; y_=yb-h*(1-t_)*.985-.004; wd=h*(.030+.200*t_**.85)*r.uniform(.62,1.18)*(H/W)*1.5
            for sg in (-1,1):
                if r.random()<.10: continue
                a=wd*r.uniform(.7,1.1); dp=a*r.uniform(.28,.62)*W/H; xc=x_+lean*(1-t_); pts=[px(xc,y_)]+[px(xc+sg*a*q,y_+dp*q**1.35-.16*dp*(q>.9)+r.normal(0,.0012)) for q in (.3,.6,.85,1.)]; dr.line(pts,fill=I(dk*r.uniform(.6,1.5)),width=max(2,int(h*r.uniform(24,46)*(.35+.65*t_))),joint='curve')
                if r.random()<.55 and t_>.06: q0=r.uniform(.15,.5); q1=q0+r.uniform(.25,.5); sn=[px(xc+sg*a*q,y_+dp*q**1.35-h*.012) for q in np.linspace(q0,min(q1,1),4)]; dr.line(sn,fill=I(np.float32([.27,.28,.37]) if sg<0 else np.float32([.50,.38,.34]),r.uniform(.55,1.05)),width=max(2,int(h*r.uniform(8,20))),joint='curve')
        dr.line([px(x_-h*.10,yb+.004),px(x_-h*.62,yb+.012+h*.05)],fill=I((.085,.105,.175)),width=max(3,int(h*34)))
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)),np.float32)/255; return np.where(A<=.04045,A/12.92,((A+.055)/1.055)**2.4).astype(np.float32)
# ---------- brush strokes
@njit(fastmath=True)
def strokes(src,det,ang,C,Z,px_,py_,wd,ln,jit,sd):
    H,W=Z.shape
    for k in range(len(px_)):
        w=wd[k]; x,y=px_[k],py_[k]; i0,j0=min(max(int(x),0),W-1),min(max(int(y),0),H-1); cr=src[j0,i0,0]*jit[k,0]; cg=src[j0,i0,1]*jit[k,1]; cb=src[j0,i0,2]*jit[k,2]; a=ang[j0,i0]+jit[k,3]; L=ln[k]; n=int(L/1.0)+1; x-=math.cos(a)*L/2; y-=math.sin(a)*L/2; load=.5+.5*hs1(k,sd)
        for q in range(n):
            t=q/n; ii,jj=min(max(int(x),0),W-1),min(max(int(y),0),H-1); b=ang[jj,ii]+jit[k,3]; da=math.atan2(math.sin(b-a),math.cos(b-a)); da=da-math.pi if da>math.pi/2 else da+math.pi if da<-math.pi/2 else da; a+=da*.06+jit[k,4]*.012; x+=math.cos(a); y+=math.sin(a)
            hw=w/2*min(1.,math.sqrt(max(1-(1-min(t*L/w,1.))**2,0.))*1.02)*(1-.45*max(t-.75,0.)*4*.5); m=int(hw*1.5)+1
            for p in range(-m,m+1):
                s=p/1.5;
                if abs(s)>hw: continue
                i=int(x-math.sin(a)*s); j=int(y+math.cos(a)*s)
                if i<0 or j<0 or i>=W or j>=H: continue
                br=ns(s*1.15/ max(w/14.,.55)+k*13.7,t*1.5+k*.77,1<<20,sd); dry=min(max((1.15*load-t*.75+br*.55)*3.2,0.),1.)*min((hw-abs(s))*1.2+.25,1.)
                sh=1+.13*br; C[j,i,0]+=(cr*sh-C[j,i,0])*dry; C[j,i,1]+=(cg*sh-C[j,i,1])*dry; C[j,i,2]+=(cb*sh-C[j,i,2])*dry; e=abs(s)/max(hw,.5); Z[j,i]+=(Z[j,i]*.55+(.45+.40*br+.55*e*e*e)*min(w/12.,1.6)*(.5+.6*load)-Z[j,i])*dry
@njit(inline='always')
def hs1(k,s): n=(np.uint32(k)*np.uint32(2654435761)+np.uint32(s)*np.uint32(1274126177))&np.uint32(0xffffffff); n=(n^(n>>np.uint32(15)))&np.uint32(0xffffff); return n/16777215.
def oil(out,W=1600,H=1032):
    src=scene(W,H); r=np.random.default_rng(8); L=src.mean(-1)**.5; bl_=lambda a,s: uniform_filter(uniform_filter(a.astype(np.float32),2*int(s)+1),2*int(s)+1); C=np.float32([.115,.070,.042])*np.ones((H,W,3),np.float32); Z=.25*fb(H,W,60,40,5,3)+.3; Y=(np.arange(H)+.5)/H
    for i,(w,n,s) in enumerate(((46,2600,9),(24,9000,6),(12,26000,3),(6.5,42000,2),(3.6,52000,1))):
        a=bl_(L,s); gy,gx=np.gradient(a); jxx,jyy,jxy=bl_(gx*gx,s*3),bl_(gy*gy,s*3),bl_(gx*gy,s*3); co=np.hypot(jxx-jyy,2*jxy)/(jxx+jyy+1e-9); ang=.5*np.arctan2(2*jxy,jxx-jyy)+np.pi/2; fr=.30*fb(H,W,5,4,30+i,3)-.10+.9*fb(H,W,2.4,3.,60+i,2)*(Y[:,None]<.50); vx=np.cos(2*ang)*co*1.6+np.cos(2*fr)*(1-co)*.6; vy=np.sin(2*ang)*co*1.6+np.sin(2*fr)*(1-co)*.6; ang=(.5*np.arctan2(vy,vx)).astype(np.float32); sb=np.stack([bl_(src[...,q],max(int(w*.16),0)) if w>5 else src[...,q] for q in range(3)],-1)
        if i==0: px_,py_=r.random(n)*W,r.random(n)*H
        else:      # go over again only where the picture is not yet right
            d=np.abs(np.sqrt(C)-np.sqrt(src)).sum(-1); d=bl_(d,max(int(w*.3),1)); d=d+.10*d.mean(); c_=np.cumsum((d**(.9+.25*i)).ravel()); q=np.searchsorted(c_,r.random(n)*c_[-1]); px_,py_=q%W+r.random(n),q//W+r.random(n)
        v=1+r.normal(0,.11/(1+.35*i),(n,1)); jit=np.concatenate([v*(1+r.normal(0,.055,(n,3))),r.normal(0,.22/(1+.3*i),(n,1)),r.normal(0,1.,(n,1))],1).astype(np.float32); strokes(sb.astype(np.float32),None,ang,C,Z,px_.astype(np.float64),py_.astype(np.float64),w*r.uniform(.65,1.25,n),w*r.uniform(2.6,6.5,n),jit,91+i)
    dirt=ss(-.4,.7,fb(H,W,4,3,150,5)); ed=np.minimum(np.minimum(np.arange(W)+1,W-np.arange(W))[None],np.minimum(np.arange(H)+1,H-np.arange(H))[:,None]); C=C*(1-.18*dirt[...,None])*(1-.35*np.exp(-ed/34.))[...,None]; C=C*np.float32([.96,.86,.64])      # a hundred years of wood smoke in the varnish
    Image.fromarray((srgb(C)*255+.5).clip(0,255).astype(np.uint8)).save(out+'oil.jpg',quality=95,subsampling=0); Image.fromarray((np.clip(Z/2.2,0,1)*65535).astype(np.uint16)).save(out+'oil_h.png')
# ---------- backs of books (spines_kind.npy: which ones have raised bands): 24 slim ones, 24 stout ones. a cell is 160 px wide: 128 of back, 32 of plain cover
TI=['Winter Roads','The Quiet Valley','Notes on Snow','Birds of the North','A Year in the Hills','The Lamp and the Oak','Letters from Abroad','Salt and Cedar','The Miller\'s Son','River Songs','On Keeping Bees','The Far Meadow','Of Wind and Iron','Collected Tales','An Old Garden','The Ferryman','Under Tall Trees','Maps of Memory','The Clockmaker','Harvest Home','The Glass Harbour','Night Trains','A Small History','Stone and Water']
AU=['E. Marlow','H. Aldane','J. Whitcombe','R. Søberg','A. Fenn','M. Calloway','T. Orrick','L. Vane','P. Hartley','C. Dunmore','S. Ashby','W. Tarrant']
def spines(out,seed=12):
    r=np.random.default_rng(seed); CW,CH=160,768; A=np.zeros((4*CH,12*CW,3),np.float32); Gm=np.zeros((4*CH,12*CW),np.float32); FD='/usr/share/fonts/truetype/'; fn=[p for p in (FD+'dejavu/DejaVuSerif-Bold.ttf',FD+'freefont/FreeSerifBold.ttf',FD+'freefont/FreeSerif.ttf',FD+'liberation/LiberationSerif-Regular.ttf') if os.path.exists(p)]; font=lambda z: ImageFont.truetype(fn[int(r.integers(len(fn)))],z) if fn else ImageFont.load_default(z)
    pal=[(.070,.014,.012),(.018,.032,.020),(.016,.022,.044),(.120,.070,.032),(.034,.020,.014),(.055,.026,.013),(.022,.024,.026),(.085,.024,.014),(.042,.040,.022),(.150,.105,.060),(.050,.012,.022),(.020,.036,.040)]
    nz=lambda fx,fy,s,o=4: fb(CH,CW,fx,fy,int(s),o)
    def text(t,z,maxw,maxh):       # white letters on black, squeezed to fit
        f=font(z); bb=f.getbbox(t); im=Image.new('L',(bb[2]-bb[0]+4,bb[3]-bb[1]+4)); ImageDraw.Draw(im).text((2-bb[0],2-bb[1]),t,255,font=f); k=min(1,maxw/im.width,maxh/im.height); return im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS)
    kd=[]
    for c in range(48):
        slim=c<24; mm=128/(.019 if slim else .036); ml=CH/.215; kind=r.choice(4,p=[.42,.24,.18,.16] if not slim else [.55,.05,.25,.15]); base=np.float32(pal[int(r.integers(len(pal)))])*r.uniform(.75,1.25); ti=TI[c%24]; au=AU[int(r.integers(12))]; kd+=[c]*(kind==1); ink=Image.new('L',(128,CH)); d=ImageDraw.Draw(ink); lab=Image.new('L',(128,CH)); dl=ImageDraw.Draw(lab)
        if kind==2: base=np.float32([(.235,.18,.11),(.21,.165,.105),(.25,.21,.145),(.16,.105,.065)][int(r.integers(4))])      # paper jackets
        line=lambda y,t=2: d.rectangle([6 if kind!=1 else 0,y,121 if kind!=1 else 128,y+t],fill=255)
        def put(t,y0,y1,z,up=False):   # words running down the back
            L_=(y1-y0); hgt=.0062*mm if slim else .0075*mm; im=text(t,z,1e9,1e9); s_=min(L_/im.width,hgt/im.height/(mm/ml)); im=im.resize((max(1,int(im.width*s_)),max(1,int(im.height*s_*mm/ml))),Image.LANCZOS).rotate(-90,expand=True); im=im.resize((min(im.width,112),im.height)); ink.paste(im,((128-im.width)//2,y0+(L_-im.height)//2),im)
        def across(t,y,z): im=text(t,z,1e9,1e9); s_=min(104/(im.width*mm/ml),.0042*ml/im.height); im=im.resize((max(1,int(im.width*s_*mm/ml)),max(1,int(im.height*s_))),Image.LANCZOS); ink.paste(im,((128-im.width)//2,y),im); return im.height
        rib=[]
        if kind==1:       # leather with raised bands and a pasted label
            rib=[.16,.34,.52,.70,.86]; [line(int(CH*q+s_),1) for q in rib for s_ in (-13,11)]; ly0,ly1=int(CH*.185),int(CH*.325); dl.rectangle([0,ly0,128,ly1],fill=255); y=ly0+10; line(ly0+4,1); line(ly1-6,1)
            for wd in ti.split() if len(ti)<16 else [' '.join(ti.split()[:2]),' '.join(ti.split()[2:])]: y+=across(wd.upper(),y,46)+7
            y=int(CH*.56); across(au.split()[-1].upper(),y,40)
        elif slim or kind==2:
            put(ti,int(CH*.16),int(CH*.66),64); put(au.split()[-1],int(CH*.70),int(CH*.88),50); [line(int(CH*q),2) for q in ((.055,.066,.925,.936) if r.random()<.6 else (.04,.95))]
        else:
            y=int(CH*r.uniform(.12,.20)); line(y-16,2); line(y-10,1)
            for wd in ti.replace(' of ',' of~').replace(' the ',' the~').replace('The ','The~').replace('A ','A~').replace('On ','On~').split(): y+=across(wd.replace('~',' ').upper(),y,52)+8
            line(y+4,1); y+=22; across(au,y,40); line(int(CH*.90),3); line(int(CH*.915),1); ImageDraw.Draw(ink).ellipse([52,int(CH*.80),76,int(CH*.80)+34],outline=255,width=3)
        k_=np.asarray(ink,np.float32)/255; lb=np.asarray(lab,np.float32)/255; y=(np.arange(CH)+.5)/CH; x=(np.arange(CW)+.5)/128; sd=r.integers(1000,9000)
        a=np.ones((CH,CW,3),np.float32)*base; n1=nz(5,24,sd); n2=nz(24,110,sd+9,3); n3=nz(3,5,sd+20,3); a*=(1+.22*n1+.20*n2)[...,None]; fade=r.uniform(.1,.75) if kind!=2 else .15; gr=a.mean(-1,keepdims=True); fd=(fade*(.6+.4*np.sin(np.pi*np.clip(x,0,1)))*ss(-.8,.6,n3))[...,None]; a=a+(gr*np.float32([1.75,1.45,1.05])+np.float32([.035,.026,.014])-a)*fd*.62
        if kind==1: q=np.float32([(.050,.010,.008),(.012,.012,.013),(.014,.024,.016)][int(r.integers(3))]); a[:,:128]=a[:,:128]*(1-lb[...,None])+q*(1+.25*n2[:,:128,None])*lb[...,None]
        for q in rib: e=np.exp(-((y-q)/.0085)**2); a*=(1+.45*e-.5*np.exp(-((y-q-.014)/.006)**2))[:,None,None]
        if kind==2 and r.random()<.7: q=np.float32(pal[int(r.integers(len(pal)))]); y0=r.uniform(.03,.1); m=((y>y0)&(y<y0+r.uniform(.08,.2)))|(y>.9); a[m,:128]=q*(1+.2*n2[m,:128,None])
        worn=ss(.62,1.25,n2*.75+n1*.45+1.25*np.exp(-y/.014)[:,None]+1.25*np.exp(-(1-y)/.014)[:,None]+.70*np.exp(-np.minimum(np.abs(x),np.abs(1-x))/.05)*(x<=1)); a=a+(np.float32([.27,.205,.13])*(1 if kind!=2 else .55)-a)*(worn*.62)[...,None]; dirt=ss(.05,.6,-n1*.7-n3*.6+.35*np.exp(-(1-y)/.10)[:,None]); a*=(1-.24*dirt)[...,None]
        rub=ss(-.55,.15,n2+.6*n1+.35); g=k_*rub[:,:128]*(1-.8*worn[:,:128]); gold=kind!=2 and r.random()<.82; j,i=divmod(c,12); s0=slice(j*CH,(j+1)*CH)
        if gold: a[:,:128]=a[:,:128]*(1-g[...,None])+np.float32([.50,.33,.12])*g[...,None]; Gm[s0,i*CW:i*CW+128]=g
        else: a[:,:128]=a[:,:128]*(1-.85*g[...,None])+np.float32([.012,.009,.008] if base.mean()>.06 else [.40,.33,.22])*.85*g[...,None]
        A[s0,i*CW:(i+1)*CW]=a
    Image.fromarray((srgb(A)*255+.5).clip(0,255).astype(np.uint8)).save(out+'spines.jpg',quality=95,subsampling=0); Image.fromarray((Gm*255).astype(np.uint8)).save(out+'spines_g.png'); np.save(out+'spines_kind.npy',np.array(kd,int))
def ready(d):
    os.makedirs(d,exist_ok=True)
    if not os.path.exists(d+'oil_h.png'): oil(d)
    if not os.path.exists(d+'spines_g.png'): spines(d)
if __name__=='__main__': import sys; [globals()[k](sys.argv[1]) for k in sys.argv[2:]]
