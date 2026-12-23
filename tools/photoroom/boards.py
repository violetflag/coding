import numpy as np
from PIL import Image
from paths import TEX
T=TEX+'wall/'
def boards(out,rows=24,wide=2048,seed=41):
    """24 boards of 4 m at true scale, spliced from the four photographed boards at places without a joint"""
    import os; os.makedirs(out,exist_ok=True); r=np.random.default_rng(seed)
    J_=(.004,.263,.034,.290,None,.302,.096,.351,.116,.379,.102,None,.129,.463,.226,.015); KIND=('MQ','KK','KK','PQ','','MK','QP','PP','QP','MK','PQ','','KP','KQ','PQ','QQ')
    runs={k:[(i,j+.5*h) for i,j in enumerate(J_) if j is not None for h in (0,1) if KIND[i][h]==k] for k in 'KMQP'}
    src={n:np.asarray(Image.open(T+n+'.jpg').convert('RGB'),np.float32) for n in ('color','normal','roughness')}; dst={n:np.zeros((rows*64,wide,3),np.float32) for n in src}; ref=src['color'].mean((0,1))
    for y in range(rows):
        x=0; prev=''; n_=0; fv=r.random()<.5; spike=int(r.integers(5))
        g=runs['KMQ'[y%3]]; g=g[int(r.integers(len(g)))]; c0=int((g[1]+.05)*1024); rf=.25*ref+.75*src['color'][g[0]*64+4:g[0]*64+52][:,np.arange(c0,c0+450)%1024].mean((0,1))      # one real board gives the whole length its colour
        while x<wide:
            k='P' if n_==spike and y%3==0 else str(r.choice([c for c in 'KMQMQ' if c!=prev])); prev=k; row,j=runs[k][int(r.integers(len(runs[k])))]; ln=int(r.integers(250,410)); a=int((j+.045)*1024)+int(r.integers(max(1,461-ln+1))); fu=r.random()<.5; X=np.arange(a,a+ln)%1024; Y=np.arange(row*64-4,row*64+60)%1024
            w=min(ln,wide-x); ov=56 if x else 0; m=np.ones(ln,np.float32); m[:ov]=np.linspace(0,1,ov)**2*(3-2*np.linspace(0,1,ov)) if ov else 1; m=m[None,:w,None]
            for n in src:
                q=src[n][Y][:,X]
                if n=='color': q=q*(.2+.8*rf/q.mean((0,1)))
                if fu: q=q[:,::-1].copy(); q[...,0]=255-q[...,0] if n=='normal' else q[...,0]
                if fv: q=q[::-1].copy(); q[...,1]=255-q[...,1] if n=='normal' else q[...,1]
                d=dst[n][y*64:y*64+64,x:x+w]; dst[n][y*64:y*64+64,x:x+w]=d*(1-m)+q[:,:w]*m
            x+=ln-56; n_+=1
    for n in dst: Image.fromarray(dst[n].clip(0,255).astype(np.uint8)).save(out+n+'.jpg',quality=97,subsampling=0)
if __name__=='__main__': boards(__import__('sys').argv[1])
