"""saved fire fields -> film as seen from the chair, cut by the final depth picture. remarch.py <fields> <loop.json> <base with _depth.npy> W H out/movie [first last]
SPEED: how much faster than calculated the fire runs. the fields are smoothed by most of a cell first: the grid layers lie level with the eye and would show as fine lines"""
import sys,json,time,os; from march import *; from scipy.ndimage import gaussian_filter
SPEED=1.2; SM=(.6,.95,.7)
fd,lj,base,W,H,out=sys.argv[1:7]; W,H=int(W),int(H); J=json.load(open(WORK+'room.json')); R,o,fov,sy=cam(W,H,J); D0=np.load(base+'_depth.npy'); D=quad(D0,W,H)
g=np.load(fd+'/grid.npz'); n=tuple(int(v) for v in g['n']); lo=g['lo']; h=float(g['h']); L=json.load(open(lj)); fps=L['fps']; sub=150//fps; N=int(L['n']/SPEED); f0,f1=(int(v) for v in sys.argv[7:9]) if len(sys.argv)>8 else (0,N)
# window: the whole fire box as seen by the camera, only where it is not hidden
t2=math.tan(math.radians(fov)/2); dx=((np.arange(W)+.5)/W*2-1)*t2*W/H; dy=(1-(np.arange(H)+.5)/H*2)*t2+sy; cs=[]
for x in (lo[0],lo[0]+n[0]*h):
    for y in (lo[1],lo[1]+n[1]*h):
        for z in (lo[2],lo[2]+n[2]*h): c=R.T@(np.array([x,y,z])-o); cs.append(((c[0]/-c[2]/(t2*W/H)+1)/2*W,(1-(c[1]/-c[2]-sy)/t2)/2*H))
cs=np.array(cs); a0,b0=np.maximum(cs.min(0).astype(int),0); a1,b1=np.minimum(cs.max(0).astype(int)+1,(W,H)); px=o[0]+D[b0:b1,a0:a1,3]*(R[0,0]*dx[None,a0:a1]+R[0,1]*dy[b0:b1,None]-R[0,2]); see=px>lo[0]; ys,xs=np.where(see); pad=round(14*W/2560); x0=max(a0+int(np.percentile(xs,.2))-pad,0)//2*2; x1=min(a0+int(np.percentile(xs,99.8))+pad,W)//2*2; y0=max(b0+int(np.percentile(ys,.2))-pad,0)//2*2; y1=min(b0+int(np.percentile(ys,99.8))+pad,H)//2*2; w,hh=x1-x0,y1-y0; print('window',x0,y0,w,hh)
np.save(out+'_front.npy',np.mean([(o[0]+D[y0:y1,x0:x1,q]*(R[0,0]*dx[None,x0:x1]+R[0,1]*dy[y0:y1,None]-R[0,2])<lo[0]-.02) for q in range(4)],0).astype(np.float32))    # how much of each pixel is something standing in front of the fire
t=time.time(); fo=open(out+'.f16','wb'); lt=[]; q=np.clip((lo[1]+(np.arange(n[1])+.5)*h-.29)/.09,0,1); LOWY=(.3+.7*q*q*(3-2*q)).astype(np.float32)[None,:,None]    # little flames under the logs burn low
sm=lambda a,b,v: (lambda q: q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1)); x_,y_,z_=(lo[i]+(np.arange(n[i])+.5)*h for i in range(3)); FRONT=1-.88*(1-sm(.40,.47,y_))[None,:,None]*np.maximum((1-sm(5.255,5.295,x_))[:,None,None],(1-sm(1.30,1.35,z_))[None,None,:]); LOWY=(LOWY*FRONT).astype(np.float32)      # and hardly any stand before the front log or round its end
def step(s):
    """fields nearest to one step of the calculation (three of every five were kept)"""
    f,m=divmod(int(round(s)),sub); m=min(m,2) if m<4 else 0; f=min(f+(1 if int(round(s))%sub==4 else 0),L['n']-1); z=np.load(f'{fd}/{f:04d}_{m}.npz'); S=np.zeros(np.prod(n),np.float32); T=S.copy(); S[z['i']]=z['s']/255.; T[z['i']]=z['t']/255.; S=S.reshape(n)*LOWY; T=T.reshape(n); S2=gaussian_filter(S,SM); return S2,gaussian_filter(S*T,SM)/np.maximum(S2,1e-4)
for f in range(f0,f1):
    s=f*sub*SPEED; acc=0
    for m in (0,1.2,2.4): S,T=step(s+m); acc=acc+march(S,T,lo,h,R,o,fov,sy,W,H,D,h*.4,9.,x0,y0,x1,y1)
    fo.write((acc/3*1000).astype(np.float16).tobytes()); q=min(f*SPEED,L['n']-1.001); i=int(q); lt.append(L['light'][i]+(L['light'][i+1]-L['light'][i])*(q-i))
    if f%60==0: print(f,round(time.time()-t,1),flush=True)
fo.close(); json.dump(dict(w=int(w),h=int(hh),x=int(x0),y=int(y0),W=W,H=H,n=f1-f0,fps=fps,scale=1000,light=lt),open(out+'.json','w')); print('done',round(time.time()-t,1))
