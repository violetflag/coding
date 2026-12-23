"""saved fire fields -> movie as seen from the chair, cut by the final depth picture. remarch.py <fields> <loop.json> <base with _depth.npy> W H out/movie [first last]"""
import sys,json,time; from march import *
fd,lj,base,W,H,out=sys.argv[1:7]; W,H=int(W),int(H); J=json.load(open(WORK+'room.json')); R,o,fov=cam(W,H,J); D=np.load(base+'_depth.npy').astype(np.float32); assert D.shape==(H,W),D.shape
g=np.load(fd+'/grid.npz'); n=tuple(int(v) for v in g['n']); lo=g['lo']; h=float(g['h']); L=json.load(open(lj)); f0,f1=(int(v) for v in sys.argv[7:9]) if len(sys.argv)>8 else (0,L['n'])
x0,y0,w,hh=L['x']*W//L['W'],L['y']*H//L['H'],L['w']*W//L['W'],L['h']*H//L['H']; x0-=x0%2; y0-=y0%2; w+=w%2; hh+=hh%2; t=time.time(); fo=open(out+'.f16','wb')
for f in range(f0,f1):
    acc=0
    for m in range(3):
        z=np.load(f'{fd}/{f:04d}_{m}.npz'); S=np.zeros(np.prod(n),np.float32); T=S.copy(); S[z['i']]=z['s']/255.; T[z['i']]=z['t']/255.; acc=acc+march(S.reshape(n),T.reshape(n),lo,h,R,o,fov,W,H,D,h*.4,9.,x0,y0,x0+w,y0+hh)
    fo.write((acc/3*1000).astype(np.float16).tobytes())
    if f%60==0: print(f,round(time.time()-t,1),flush=True)
fo.close(); json.dump(dict(w=w,h=hh,x=x0,y=y0,W=W,H=H,n=f1-f0,fps=L['fps'],scale=1000,light=L['light'][f0:f1]),open(out+'.json','w')); print('done',round(time.time()-t,1))
