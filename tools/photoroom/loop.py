"""the same fire, run for many seconds and photographed every frame from the reading chair -> <out>.f16 (frames,h,w,4) + <out>.json"""
import numpy as np, numba as nb, sys, time, math
from numba import njit, prange
import argparse; from paths import *; from march import march,cam,quad; import json
A_=argparse.ArgumentParser(); A_.add_argument('--h',type=float,default=.006); A_.add_argument('--warm',type=float,default=1.4); A_.add_argument('--sec',type=float,default=10); A_.add_argument('--fps',type=int,default=30); A_.add_argument('--out'); A_.add_argument('--seed',type=int,default=3); A_.add_argument('--pow',type=float,default=1.1); A_.add_argument('--W',type=int,default=2560); A_.add_argument('--H',type=int,default=1440); A_.add_argument('--depth',default=''); A_.add_argument('--fields',default=''); q_=A_.parse_args(); h=q_.h; seed=q_.seed; POW=q_.pow; out=q_.out
lo=np.array([5.10,.262,1.17]); hi=np.array([5.58,1.262,2.03]); n=np.round((hi-lo)/h).astype(int); nx,ny,nz=map(int,n); print('grid',n,nx*ny*nz/1e6,'M')
X=(lo[0]+(np.arange(nx)+.5)*h)[:,None,None]; Y=(lo[1]+(np.arange(ny)+.5)*h)[None,:,None]; Z=(lo[2]+(np.arange(nz)+.5)*h)[None,None,:]
def logsd(c,L,r,yaw,pitch):
    # axis of the log in world space after Ry(yaw)@Rz(pitch) applied to +x
    ax=np.array([np.cos(yaw)*np.cos(pitch),np.sin(pitch),-np.sin(yaw)*np.cos(pitch)]); d=[X-c[0],Y-c[1],Z-c[2]]; t=np.clip(d[0]*ax[0]+d[1]*ax[1]+d[2]*ax[2],-L/2,L/2); return np.sqrt((d[0]-t*ax[0])**2+(d[1]-t*ax[1])**2+(d[2]-t*ax[2])**2)-r
SD=np.minimum(np.minimum(logsd((5.27,.385,1.58),.60,.058,1.45,.03),logsd((5.42,.375,1.62),.56,.052,1.68,-.03)),logsd((5.34,.475,1.60),.54,.050,1.32,.10))
solid=(SD<0); 
near=np.exp(-(np.maximum(SD,0)/.007)**2)*(SD>=0)
# where the wood gives off gas: patches, more in the middle and on the undersides between the logs
def vn(p,s):
    i=np.floor(p).astype(np.int64); f=p-i; f=f*f*(3-2*f); r=0
    def H(a,b,c): q=(a*374761393+b*668265263+c*2147483647+s*1274126177)&0xffffffff; q=((q^(q>>13))*1274126177)&0xffffffff; return ((q^(q>>16))&0xffffff)/0xffffff
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r=r+np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])*H(i[...,0]+a,i[...,1]+b,i[...,2]+c)
    return r
P=np.stack(np.broadcast_arrays(X,Y,Z),-1); pat=np.clip((vn(P*np.array([13,13,11.]),3+seed)*.8+vn(P*30,4)*.2-.40)*4.5,0,1); env=np.exp(-((Z-1.54)/.25)**6)*np.exp(-((X-5.35)/.12)**2)
src=(near*pat*env).astype(np.float32); bed=(Y<lo[1]+h*2)*np.exp(-((Z-1.6)/.20)**2-((X-5.35)/.07)**2)*np.clip((vn(P*14,8)-.5)*4,0,1); src=np.clip(src+.5*bed*(~solid),0,1).astype(np.float32); del P,pat
back=np.clip((X-5.262)/.03,0,1); src=(src*back*back*(3-2*back)).astype(np.float32)      # nothing burns on the face of the front log: seen against dark bark those licks look like a double exposure. the slow terms in push() are chosen so that the second half of a 15 s film is not the first half again
sol=solid.astype(np.uint8)
@njit(fastmath=True,inline='always')
def tri(a,x,y,z):
    nx,ny,nz=a.shape; x=min(max(x,0.),nx-1.001); y=min(max(y,0.),ny-1.001); z=min(max(z,0.),nz-1.001); i=int(x);j=int(y);k=int(z); f=x-i;g=y-j;w=z-k
    return ((a[i,j,k]*(1-w)+a[i,j,k+1]*w)*(1-g)+(a[i,j+1,k]*(1-w)+a[i,j+1,k+1]*w)*g)*(1-f)+((a[i+1,j,k]*(1-w)+a[i+1,j,k+1]*w)*(1-g)+(a[i+1,j+1,k]*(1-w)+a[i+1,j+1,k+1]*w)*g)*f
# faces: u[i] sits at x=i-.5 (in cell units, cell centres at integers); arrays have one more slot along their axis
@njit(fastmath=True,inline='always')
def vel(u,v,w,x,y,z): return tri(u,x+.5,y,z),tri(v,x,y+.5,z),tri(w,x,y,z+.5)
@njit(parallel=True,fastmath=True)
def adv(a,ox,oy,oz,u,v,w,k,o,X):
    nx,ny,nz=a.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                x=i-ox;y=j-oy;z=l-oz; a0,b0,c0=vel(u,v,w,x,y,z); a1,b1,c1=vel(u,v,w,x-.5*k*a0,y-.5*k*b0,z-.5*k*c0); px=x-k*a1+ox;py=y-k*b1+oy;pz=z-k*c1+oz; o[i,j,l]=tri(a,px,py,pz); X[i,j,l,0]=px;X[i,j,l,1]=py;X[i,j,l,2]=pz
@njit(parallel=True,fastmath=True)
def mac(a,f,b,X,o):
    nx,ny,nz=a.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                x=min(max(X[i,j,l,0],0.),nx-1.001);y=min(max(X[i,j,l,1],0.),ny-1.001);z=min(max(X[i,j,l,2],0.),nz-1.001); p=int(x);q=int(y);r=int(z); mn=1e9;mx=-1e9
                for A in range(2):
                    for B in range(2):
                        for C in range(2): t=a[p+A,q+B,r+C]; mn=min(mn,t); mx=max(mx,t)
                o[i,j,l]=min(max(f[i,j,l]+.5*(a[i,j,l]-b[i,j,l]),mn),mx)
def advect(a,off,u,v,w,k):
    f=np.empty_like(a); b=np.empty_like(a); o=np.empty_like(a); X=np.empty(a.shape+(3,),np.float32); Y_=np.empty_like(X); adv(a,*off,u,v,w,k,f,X); adv(f,*off,u,v,w,-k,b,Y_); mac(a,f,b,X,o); return o
@njit(parallel=True,fastmath=True)
def walls(u,v,w,sol):
    nx,ny,nz=sol.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                if sol[i,j,l]: u[i,j,l]=0;u[i+1,j,l]=0;v[i,j,l]=0;v[i,j+1,l]=0;w[i,j,l]=0;w[i,j,l+1]=0
    u[nx]=0; v[:,0]=0; w[:,:,0]=0; w[:,:,nz]=0
@njit(parallel=True,fastmath=True)
def project(u,v,w,p,sol,dv,it):
    nx,ny,nz=sol.shape
    for s in range(it):
        for c in range(2):
            for i in prange(nx):
                for j in range(ny):
                    for l in range((i+j+c)&1,nz,2):
                        if sol[i,j,l]: continue
                        n=0.; t=0.
                        if i>0:
                            if not sol[i-1,j,l]: n+=1; t+=p[i-1,j,l]
                        else: n+=1
                        if i<nx-1 and not sol[i+1,j,l]: n+=1; t+=p[i+1,j,l]
                        if j>0 and not sol[i,j-1,l]: n+=1; t+=p[i,j-1,l]
                        if j<ny-1:
                            if not sol[i,j+1,l]: n+=1; t+=p[i,j+1,l]
                        else: n+=1
                        if l>0 and not sol[i,j,l-1]: n+=1; t+=p[i,j,l-1]
                        if l<nz-1 and not sol[i,j,l+1]: n+=1; t+=p[i,j,l+1]
                        if n==0: continue
                        d=u[i+1,j,l]-u[i,j,l]+v[i,j+1,l]-v[i,j,l]+w[i,j,l+1]-w[i,j,l]-dv[i,j,l]; q=p[i,j,l]; p[i,j,l]=q+1.8*((t-d)/n-q)
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                if sol[i,j,l]: continue
                q=p[i,j,l]
                if i==0: u[0,j,l]-=q
                elif not sol[i-1,j,l]: u[i,j,l]-=q-p[i-1,j,l]
                if j>0 and not sol[i,j-1,l]: v[i,j,l]-=q-p[i,j-1,l]
                if j==ny-1: v[i,ny,l]+=q
                if l>0 and not sol[i,j,l-1]: w[i,j,l]-=q-p[i,j,l-1]
@njit(parallel=True,fastmath=True)
def diffuse(a,k):
    nx,ny,nz=a.shape; o=a.copy()
    for i in prange(1,nx-1):
        for j in range(1,ny-1):
            for l in range(1,nz-1): o[i,j,l]=a[i,j,l]+k*(a[i+1,j,l]+a[i-1,j,l]+a[i,j+1,l]+a[i,j-1,l]+a[i,j,l+1]+a[i,j,l-1]-6*a[i,j,l])
    return o

fade=np.clip(SD/.016,0,1)**2; (np.savez(q_.fields+'/grid.npz',n=[nx,ny,nz],lo=lo,h=h) if q_.fields else None); fade=fade.astype(np.float32); ZST=np.float32(.16); src=src.astype(np.float32); zc=Z.ravel().astype(np.float32); xc=X.ravel().astype(np.float32); yc=Y.ravel().astype(np.float32); del SD
@njit(fastmath=True,inline='always')
def heat1(F,A): 
    q=F/ZST if F<ZST else (1-F)/(1-ZST); return q*min(max(1-max(A-.25,0.)*1.6,0.),1.)
@njit(parallel=True,fastmath=True)
def push(u,v,w,F,A,S,rate,src,t,dt,ph,POW,xc,yc,zc,sway):
    nx,ny,nz=F.shape
    for i in prange(nx):
        for j in range(ny):
            g=math.exp(-((yc[j]-.75)/.25)**2)*dt*sway
            for l in range(nz):
                T=heat1(F[i,j,l],A[i,j,l]); Td=heat1(F[i,j-1,l],A[i,j-1,l]) if j>0 else T; v[i,j,l]+=dt*(13.*.5*(T+Td)+.12)     # hot gas rises; the flue draws a little all the time
                if j==ny-1: v[i,ny,l]+=dt*(13.*T+.12)
                if l>0: w[i,j,l]+=g
                s=src[i,j,l]
                if s>0:
                    p=1+.45*math.sin(t*8+ph[0]+zc[l]*16)*math.sin(t*3.1-xc[i]*20)+.2*math.sin(t*19+ph[1]-zc[l]*23)+.34*math.sin(t*.35+ph[4]+zc[l]*13)+.30*math.sin(t*1.75+ph[5]-zc[l]*17); r=min(max(s*p*POW*12*dt,0.),1.)
                else: r=0.*s
                rate[i,j,l]=r*.25; F[i,j,l]+=(1-F[i,j,l])*r; A[i,j,l]*=1-r; S[i,j,l]*=1-r
@njit(parallel=True,fastmath=True)
def burn(F,A,S,sol,dt):
    nx,ny,nz=F.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                open_=.9 if i==0 else 1.; f=min(max(F[i,j,l],0.),1.)*(1-sol[i,j,l])*open_; F[i,j,l]=f; a=min((A[i,j,l]+dt)*(1. if f>.004 else 0.),.92); A[i,j,l]=a; f=f*(1-dt*4. if a>.86 else 1.); F[i,j,l]=f;      # spent gas is spent: it must not go on ageing, or a trace of it puts out every new flame it touches
                T=heat1(f,a); g=math.exp(-((f-ZST*1.9)/(ZST*.9))**2)*T; S[i,j,l]=min(max(S[i,j,l]+dt*(g*9-S[i,j,l]*((30. if f<ZST else 1.)+2.)),0.),1.)*(1-sol[i,j,l])
@njit(parallel=True,fastmath=True)
def field(F,A,S,fade,So,To):
    nx,ny,nz=F.shape; tot=np.zeros(nx)
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                s=S[i,j,l]*fade[i,j,l]; T=heat1(F[i,j,l],A[i,j,l]); So[i,j,l]=s; To[i,j,l]=T
                if s>1e-4: tot[i]+=s*math.exp(-14388/.610*(1/(950+950*T)-1/1900.))
    return tot.sum()
import math
@njit(parallel=True,fastmath=True)
def calm(u,v,w,F,dt,VM):
    """air that comes in from the room or down the flue is still air: it brings no swirl with it. without this the box slowly spins itself up"""
    nx,ny,nz=F.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                hot=min(max(F[i,j,l]*12,0.),1.); e=math.exp(-(i*1.)/5.)*14+math.exp(-(ny-j)/6.)*10*(1-hot)+.9*(1-hot)+.12; k=math.exp(-e*dt); k2=math.exp(-(.9*(1-hot)+.12)*dt)
                u[i,j,l]=min(max(u[i,j,l]*k2,-VM),VM); v[i,j,l]=min(max(v[i,j,l]*k,-1.2),VM); w[i,j,l]=min(max(w[i,j,l]*k,-VM),VM)
    for i in prange(nx):
        for l in range(nz): v[i,ny,l]=max(v[i,ny,l],0.)
Z0=lambda *s: np.zeros(s,np.float32); u,v,w=Z0(nx+1,ny,nz),Z0(nx,ny+1,nz),Z0(nx,ny,nz+1); p,F,A,S,rate,So,To=(Z0(nx,ny,nz) for _ in range(7)); r=np.random.default_rng(seed); dt=1/150; t=0.; ph=r.random(6)*6.28; NU=1.7e-4*dt/h**2; v[:]=.15; print('visc',NU)
sub=150//q_.fps; W_,H_=q_.W,q_.H; J=json.load(open(WORK+'room.json')); Rc,oc,fov,sy=cam(W_,H_,J); D=quad(np.load(q_.depth) if q_.depth else None,W_,H_)
# pixel window that holds the whole fire box
cs=[]; t2=math.tan(math.radians(fov)/2)
for x in (lo[0],hi[0]):
    for y in (lo[1],hi[1]):
        for z in (lo[2],hi[2]): c=Rc.T@(np.array([x,y,z])-oc); cs.append(((c[0]/-c[2]/(t2*W_/H_)+1)/2*W_,(1-(c[1]/-c[2]-sy)/t2)/2*H_))
cs=np.array(cs); x0,y0=np.floor(cs.min(0)).astype(int)//2*2; x1,y1=(np.ceil(cs.max(0)).astype(int)+1)//2*2; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W_),min(y1,H_); print('window',x0,y0,x1,y1)
warm=int(q_.warm*150); N=int(q_.sec*q_.fps); lights=[]; fo=open(out+'.f16','wb'); t0=time.time(); acc=None
import os
for s in range(warm+N*sub):
    t+=dt; sway=.7*math.sin(t*2.44+ph[2])+.5*math.sin(t*5.3+ph[3])+.35*math.sin(t*1.05+ph[5]); push(u,v,w,F,A,S,rate,src,t,dt,ph,POW,xc,yc,zc,sway)
    u,v,w=diffuse(u,NU),diffuse(v,NU),diffuse(w,NU); walls(u,v,w,sol); project(u,v,w,p,sol,rate,32); walls(u,v,w,sol); calm(u,v,w,F,dt,4.5)
    k=dt/h; nu=advect(u,(.5,0,0),u,v,w,k); nv=advect(v,(0,.5,0),u,v,w,k); nw=advect(w,(0,0,.5),u,v,w,k); F=advect(F,(0,0,0),u,v,w,k); A=advect(A,(0,0,0),u,v,w,k); S=advect(S,(0,0,0),u,v,w,k); u,v,w=nu,nv,nw; walls(u,v,w,sol); F=diffuse(F,NU*1.2); burn(F,A,S,sol,dt)
    if s>=warm:
        m=(s-warm)%sub
        if m in (0,1,2):       # shutter open for three of five steps
            L=field(F,A,S,fade,So,To); im=0 if q_.fields else march(So,To,lo,h,Rc,oc,fov,sy,W_,H_,D,h*.4,9.,x0,y0,x1,y1); acc=im if m==0 else acc+im; LL=L if m==0 else LL+L
            if q_.fields: ix=np.flatnonzero(So>.004).astype(np.uint32); np.savez_compressed(q_.fields+'/%04d_%d'%(len(lights),m),i=ix,s=(So.ravel()[ix]*255+.5).astype(np.uint8),t=(To.ravel()[ix]*255+.5).astype(np.uint8))
            if m==2: (None if q_.fields else fo.write((acc/3*1000).astype(np.float16).tobytes())); lights.append(LL/3*h**3)
    if s%60==0: print(s,round(time.time()-t0,1),'vmax',round(float(np.abs(v).max()),2),'light',lights[-1:] ,flush=True)
fo.close(); json.dump(dict(w=int(x1-x0),h=int(y1-y0),x=int(x0),y=int(y0),W=W_,H=H_,n=N,fps=q_.fps,scale=1000,light=[float(x) for x in lights]),open(out+'.json','w')); print('done',round(time.time()-t0,1))
