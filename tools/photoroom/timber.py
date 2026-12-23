"""sawn boards, calculated: every board is a slice through its own trunk (rings round a wandering pith, branches that push the rings aside), then dried, nailed up and lived with.
an atlas holds ROWS boards of 3.072 m at .75 mm a pixel; along the board everything repeats without a seam, so longer pieces are fine too. make(out,kind)"""
import numpy as np, os, math
from numba import njit, prange
PX=.00075; NX=4096; LEN=PX*NX
KIND=dict(wall=(40,188),floor=(22,164))     # rows, pixels across one board
@njit(inline='always')
def hs(i,j,s):
    n=(np.uint32(i)*np.uint32(374761393)+np.uint32(j)*np.uint32(668265263)+np.uint32(s)*np.uint32(1274126177))&np.uint32(0xffffffff); n=((n^(n>>np.uint32(13)))*np.uint32(1274126177))&np.uint32(0xffffffff); n=n^(n>>np.uint32(16)); return (n&np.uint32(0xffffff))/16777215.
@njit(inline='always')
def ns(x,y,p,s):
    """smooth noise -1..1, repeating every p cells in x"""
    fx=math.floor(x); fy=math.floor(y); u=x-fx; v=y-fy; u=u*u*(3-2*u); v=v*v*(3-2*v); i0=int(fx)%p; i1=(i0+1)%p; j=int(fy)+4096
    return 2*((hs(i0,j,s)*(1-u)+hs(i1,j,s)*u)*(1-v)+(hs(i0,j+1,s)*(1-u)+hs(i1,j+1,s)*u)*v)-1
@njit(inline='always')
def st(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
@njit(parallel=True,fastmath=True)
def board(H,sd,d0,c0,tilt,sp,bow,kn,ck,saw,old,rgh,edge,out,hgt,rou):
    """d0,c0: pith below and beside the middle of the face; tilt: how much the saw ran across the rings; sp: ring width; kn: branches (x,y,radius,dead,slant); ck: drying cracks (x,y,half length,width)"""
    SS=3
    for j in prange(H):
        for i in range(NX):
            X=(i+.5)*PX; e_=0.; k_=0.; rim=0.; kr=0.; f1=0.; star=0.; hh=0.; hw=0.; u_=X/LEN
            for q in range(SS):
                y=((j+(q+.5)/SS)-H/2)*PX
                y0=y+.0030*ns(u_*7,y*9,7,sd+1)+.0011*ns(u_*31,y*30,31,sd+2)
                ye=y0; bul=0.; kk=0.; rr_=0.; ko=0.
                for t in range(kn.shape[0]):
                    R=kn[t,2]
                    if R<=0: continue
                    dx=X-kn[t,0]; dx-=LEN*round(dx/LEN); dy=y0-kn[t,1]; dx-=dy*kn[t,4]
                    if abs(dx)>R*22 or abs(dy)>R*14: continue
                    fd=(1-st(R*10,R*22,abs(dx)))*(1-st(R*6,R*14,abs(dy)))
                    an=math.atan2(dy,dx); Rk=R*(1+.10*math.sin(2*an+t)+.05*math.sin(5*an+t*3)); r2=(dx/2.1)**2+dy*dy; r1=math.sqrt((dx/1.25)**2+dy*dy)
                    ye-=fd*dy*Rk*Rk*.92/max(r2,Rk*Rk); bul+=fd*Rk*1.25*math.exp(-r2/(6.5*Rk*Rk)); kk=max(kk,1-st(Rk*.90,Rk*1.03,r1)); hl=math.exp(-((r1-Rk)/(Rk*.16+.0004))**2)*(.35+.65*kn[t,3]); rr_=max(rr_,hl)
                    if r1<Rk*1.05:
                        ko=r1/Rk+t*3.; ca=an-t*1.9-kn[t,0]*9; cl=min(abs(math.sin(ca)),2*abs(math.sin(ca-2.2)))*r1+.0012*ns(X*400,y*400,1<<20,sd+23)*(r1/Rk); star=max(star,kn[t,3]*(1-st(.0003,.0010,abs(cl)))*(1-st(.75,1.,r1/Rk)))
                    hw+=math.exp(-(dx/(R*6))**2-(dy/(R*1.5))**2)*.55/SS
                d=d0+tilt*math.sin(2*math.pi*(u_+sd*.137))+bow*ns(u_*5,.5,5,sd+3)+.35*bow*ns(u_*13,.5,13,sd+4); c=c0+.012*ns(u_*3,.5,3,sd+5)
                r=math.sqrt(d*d+(ye-c)**2)-bul+.0013*ns(u_*24,y0*60,24,sd+6)+.00045*ns(u_*90,y0*210,90,sd+7)+.00030*ns(u_*46,y0*900,46,sd+24)
                g=r/sp+1.7*ns(r/sp*.13,.5,1<<20,sd+8)+400.; n=math.floor(g); f=g-n; w=.16+.30*hs(int(n),1,sd); a=.45+.55*hs(int(n),2,sd)
                e=a*st(1-w-.34,1-.05,f)*(1-st(.965,1.,f)); e_+=e/SS; k_+=kk/SS; rim+=rr_/SS; kr+=(.5+.5*math.sin(ko*17+2.5*ns(X*300,y*300,1<<20,sd+9)))*kk/SS; hh+=st(.105,.075,r+.012*ns(u_*6,y*14,6,sd+10))/SS
                f1+=(.55*ns(u_*190,y*1500,190,sd+11)+.45*ns(u_*75,y*560,75,sd+12))/SS
            y=(j+.5-H/2)*PX; free=1-k_
            s1=ns(u_*9,y*85,9,sd+13); s2=ns(u_*34,y*300,34,sd+14); m1=ns(u_*16,y*17,16,sd+15); m2=ns(u_*61,y*52,61,sd+16); m3=ns(u_*230,y*190,230,sd+17)
            # cracks follow the grain
            cr=0.; ch=0.
            for t in range(ck.shape[0]):
                if ck[t,3]<=0: continue
                dx=X-ck[t,0]; dx-=LEN*round(dx/LEN); q=1-(dx/ck[t,2])**2
                if q<=0: continue
                yy=y-ck[t,1]-.0045*ns(u_*21,t*3.3,21,sd+18)-.0012*ns(u_*110,t*3.3,110,sd+19); wd=ck[t,3]*math.sqrt(q)*(.65+.5*ns(u_*160,t*5.,160,sd+20)); v=1-st(wd*.45,wd*.45+.0006,abs(yy)); cr=max(cr,v); ch=max(ch,.35*math.exp(-abs(yy)/.004)*q)
            # colour: linear reflectance of the pale summer wood, the dark winter wood, the red heart
            E=min(max(e_*free*(1+.35*s2),0.),1.); tone=(1+.15*s1+.15*m1+.10*m2+.06*m3+.17*f1)*(1+.14*ns(u_*4,.5,4,sd+25))*(1-.30*st(.30,.85,ns(u_*8,y*24,8,sd+26)+.45*m2))
            for t in range(3):
                pale=(.335,.222,.130)[t]*(1-hh)+(.262,.152,.082)[t]*hh; dark=(.112,.058,.028)[t]*(1-hh)+(.082,.037,.018)[t]*hh; grey=(.160,.124,.092)[t]
                v=pale+(dark-pale)*E*.92; v=v+(grey-v)*old*st(-.35,.75,.6*m1+.5*s1+.3*m2); v*=tone; v*=1-hw*(.30,.40,.48)[t]
                kc=(.120,.052,.022)[t]*(1-.45*kr)*(1+.35*m3)*(1-.85*star); v=v*(1-k_)+kc*k_; v*=1-rim*(.68,.74,.78)[t]
                ed=min(j+.5,H-j-.5)*PX; v*=1-.50*math.exp(-ed/.0030)*(.75+.5*m2)-.16*math.exp(-ed/.013)*(.6+.8*m1); v*=1-ch*.55; v=v*(1-cr)+(.012,.009,.007)[t]*cr; out[j,i,t]=max(v,.004)
            hgt[j,i]=.00016*e_*free+.00005*f1+.00012*m2*rgh+.00020*k_-.00025*rim-.0012*cr-.0006*star*k_+saw*(.00006*math.sin((X+.010*y+.0015*ns(u_*40,y*20,40,sd+21))*2*math.pi/.0085)+.00004*ns(u_*900,y*40,900,sd+22))*st(-.4,.4,m1+.4*s1)
            rou[j,i]=min(max(.60-.13*E-.16*k_+.07*f1+.06*m2+.10*old+.25*cr+.42*edge*math.exp(-(min(j+.5,H-j-.5)*PX/.0045)**2),0.),1.)
def srgb(a): a=np.clip(a,0,1); return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def make(out,kind='wall',seed=5):
    from PIL import Image, ImageDraw; rows,H=KIND[kind]; os.makedirs(out,exist_ok=True); r=np.random.default_rng(seed+len(kind)); fl=kind=='floor'; W_=H*PX
    C=np.zeros((rows*H,NX,3),np.uint8); Nn=np.zeros_like(C); Q=np.zeros((rows*H,NX),np.uint8)
    for b in range(rows):
        flat=r.random()<.72; d0=r.uniform(.030,.085) if flat else r.uniform(.10,.17); c0=r.uniform(-.30,.30)*W_ if flat else r.choice([-1,1])*r.uniform(.05,.16); sp=r.uniform(.0021,.0042)*(.8 if fl else 1.)
        n=int(r.poisson(1.6 if fl else 3.6)); kn=np.zeros((max(n*2,1),5)); q=0; at=r.random()*LEN
        for _ in range(n):       # branches grow in whorls, a hand or two apart
            at+=r.uniform(.32,1.05)
            for _ in range(1 if r.random()<.72 else 2):
                if q<len(kn): R=float(np.clip(r.lognormal(math.log(.0072),.52),.0026,.021)); y_=r.uniform(-.40,.40)*W_; kn[q]=(at+r.normal(0,.012),y_,R,r.random()<.42,r.uniform(-.35,.35)); q+=1
        nc=int(r.integers(0,3)) if r.random()<.55 else 0; ck=np.zeros((max(nc,1),4))
        for t in range(nc): ck[t]=(r.random()*LEN,r.uniform(-.36,.36)*W_,r.uniform(.04,.26),r.uniform(.0006,.0017))
        o=np.zeros((H,NX,3),np.float32); h=np.zeros((H,NX),np.float32); g=np.zeros((H,NX),np.float32)
        board(H,int(r.integers(1,1<<20)),d0,c0,r.uniform(.002,.016),sp,r.uniform(.002,.009),kn,ck,0. if fl else float(r.random()<.45),r.uniform(0,.30)+(.35 if r.random()<.15 else 0),r.uniform(.4,1.3),1. if fl else .25,o,h,g)
        t_=r.normal(0,1.); o*=np.float32([1+.03*t_,1,1-.07*t_])*np.float32(1+r.normal(0,.10));
        if fl:                   # scratches, dents and the walked-off middle
            im=Image.new('L',(NX,H),0); dr=ImageDraw.Draw(im)
            for _ in range(int(r.integers(40,110))): x,y=r.random()*NX,r.random()*H; a=r.normal(0,.5) if r.random()<.6 else r.uniform(-1.5,1.5); l=r.lognormal(3.6,.7); dr.line([(x,y),(x+l*math.cos(a),y+l*math.sin(a))],fill=int(r.uniform(40,200)),width=1)
            s_=np.asarray(im,np.float32)/255; o=o*(1+.55*s_[...,None]); h=h-s_*.00008; g=np.clip(g+.12*s_,0,1)
            for _ in range(int(r.integers(3,12))): x,y,a=r.random()*NX,r.random()*H,r.uniform(2,7); yy,xx=np.ogrid[:H,:NX]; dn=np.exp(-(((xx-x)/a/1.6)**2+((yy-y)/a)**2)); h-=.0004*dn.astype(np.float32); o*=1-.35*dn[...,None].astype(np.float32)
        gy,gx=np.gradient(h,PX); gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*PX); nz=1/np.sqrt(1+gx*gx+gy*gy); s=slice(b*H,(b+1)*H)
        C[s]=(srgb(o)*255+.5).astype(np.uint8); Nn[s]=np.clip(np.stack([-gx*nz,gy*nz,nz],-1)*127.5+128,0,255).astype(np.uint8); Q[s]=np.clip(g*255,0,255).astype(np.uint8)
    for n,a in (('color',C),('normal',Nn),('roughness',Q)): Image.fromarray(a).save(out+n+'.jpg',quality=95,subsampling=0)
def ready(d,kind):
    if not os.path.exists(d+'roughness.jpg'): make(d,kind)
    return d
if __name__=='__main__': import sys; make(sys.argv[1],sys.argv[2])
