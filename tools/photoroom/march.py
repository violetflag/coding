"""flame field -> emission picture from the camera, cut by the scene's depth. usage: march.py field.npz W H out.npy [depth.npy]"""
import numpy as np, sys, json, math
from paths import *
from numba import njit, prange
def cam(W,H,J,cam=None):
    m=np.array(J['cam']['m']).reshape(4,4).T; fov=J['cam']['fov']; R=m[:3,:3]; o=m[:3,3]
    if cam: v=[float(x) for x in cam.split(',')]; o=np.array(v[:3]); f=np.array(v[3:6])-o; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); R=np.stack([r,np.cross(r,f),-f],1); fov=v[6]
    return R,o,fov
@njit(parallel=True,fastmath=True)
def march(S,T,lo,h,R,o,fov,W,H,depth,ds,absk,wx0,wy0,wx1,wy1):
    out=np.zeros((wy1-wy0,wx1-wx0,4),np.float32); n=np.array(S.shape); hi=lo+n*h; t2=math.tan(math.radians(fov)/2)
    for y in prange(wy0,wy1):
        for x in range(wx0,wx1):
            dx=((x+.5)/W*2-1)*t2*W/H; dy=(1-(y+.5)/H*2)*t2; d0=R[0,0]*dx+R[0,1]*dy-R[0,2]; d1=R[1,0]*dx+R[1,1]*dy-R[1,2]; d2=R[2,0]*dx+R[2,1]*dy-R[2,2]; L=math.sqrt(d0*d0+d1*d1+d2*d2); d=(d0/L,d1/L,d2/L); a=0.; b=1e9
            for q in range(3):
                if abs(d[q])<1e-9: continue
                p=(lo[q]-o[q])/d[q]; r=(hi[q]-o[q])/d[q]; a=max(a,min(p,r)); b=min(b,max(p,r))
            b=min(b,depth[y,x]*L)   # depth is along the view axis
            if a>=b: continue
            t=a+ds*((52.9829189*((.06711056*x+.00583715*y)%1.))%1.); tr=1.; e0=e1=e2=0.
            while t<b:
                g=[ (o[q]+d[q]*t-lo[q])/h-.5 for q in range(3)]; i,j,k=int(max(g[0],0)),int(max(g[1],0)),int(max(g[2],0)); i=min(i,n[0]-2);j=min(j,n[1]-2);k=min(k,n[2]-2); f=min(max(g[0]-i,0.),1.);gg=min(max(g[1]-j,0.),1.);w=min(max(g[2]-k,0.),1.)
                s=0.;T_=0.
                for A in range(2):
                    for B in range(2):
                        for C in range(2): ww=(f if A else 1-f)*(gg if B else 1-gg)*(w if C else 1-w); s+=ww*S[i+A,j+B,k+C]; T_+=ww*T[i+A,j+B,k+C]
                if s>1e-4:
                    K=950+950*min(max(T_,0.),1.)      # soot temperature
                    # blackbody through three broad bands, relative to 1900 K
                    c=1/K-1/1900.; b0=math.exp(-14388/.610*c); b1=math.exp(-14388/.549*c); b2=math.exp(-14388/.465*c); q=s*ds*tr; e0+=q*b0; e1+=q*b1*.36; e2+=q*b2*.068; tr*=math.exp(-s*ds*absk)
                t+=ds
            out[y-wy0,x-wx0]=(e0,e1,e2,1-tr)
    return out
if __name__=='__main__':
    f=np.load(sys.argv[1]); W,H=int(sys.argv[2]),int(sys.argv[3]); J=json.load(open(WORK+'room.json')); c=[a[4:] for a in sys.argv if a.startswith('cam=')]; R,o,fov=cam(W,H,J,c[0] if c else None); dp=[a for a in sys.argv[5:] if a.endswith('.npy')]; D=np.load(dp[0]).astype(np.float32) if dp else np.full((H,W),1e9,np.float32)
    r=march(f['S'].astype(np.float32),f['T'].astype(np.float32),f['lo'],float(f['h']),R,o,fov,W,H,D,float(f['h'])*.3,9.,0,0,W,H); np.save(sys.argv[4],r); print('flame',r[...,:3].max((0,1)),r[...,3].max())
