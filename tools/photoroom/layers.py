"""light groups + flame movie -> what the 2D mode shows: three photographs of the room (low, normal, high fire), a soft one for reading, and the flame on black
usage: layers.py out/F out/loop3 <outdir> key=.. adapt=.. (same options as develop.py)"""
import sys,json,subprocess,os; from develop import *
base,loop,od=sys.argv[1:4]; W=dict(fire=.7,lamp=1.,candle=.25,sky=1.,flame=.04); kw={}; levels=[.10,.62,1.18]; SECS=15
for a in sys.argv[4:]: k,v=a.split('='); (W if k in W else kw)[k]=float(v)
MG=kw.pop('movie',.08); FH=kw.pop('fhue',.8); FR=kw.pop('front',.35)      # the flame film is exposed much shorter than the room and keeps its hue, so its shape and colour survive
g=weigh(groups(base,kw.pop('q',.04)),W,kw.pop('skysat',1.)); rest=g['lamp']+g['candle']+g['sky']; h,w=rest.shape[:2]; os.makedirs(od,exist_ok=True)
up=lambda y: Image.fromarray((np.clip(y,0,1)*255+.5).astype(np.uint8))
M=json.load(open(loop+'.json')); OW,OH=M['W'],M['H']; fl=np.memmap(loop+'.f16',np.float16,'r',shape=(M['n'],M['h'],M['w'],4)) ; sc=float(np.load(base+'_flamescale.npy'))*W['flame']
mean=np.zeros((M['h'],M['w'],4),np.float32); 
for i in range(0,M['n'],3): mean+=fl[i].astype(np.float32)/M['scale']
mean/=len(range(0,M['n'],3)); mf=np.zeros((OH,OW,4),np.float32); mf[M['y']:M['y']+M['h'],M['x']:M['x']+M['w']]=mean
m_=mean[...,0]; foot=[int(np.flatnonzero(m_.max(0)>.08*m_.max()).max()),int(np.flatnonzero(m_.max(1)>.45*m_.max()).max())]; print('foot of the flame',foot)
def fit(a): return a if a.shape[0]==OH else np.stack([np.asarray(Image.fromarray(a[...,c]).resize((OW,OH),Image.LANCZOS)) for c in range(3)],-1).clip(0)
g['fire']=fit(g['fire']); rest=fit(rest); ref=g['fire']+rest
# the glow the flame itself spreads over the picture belongs to the photograph, the flame does not
vl=kw.get('veil',.035); glow=sum(c*blur(np.minimum(mf[...,:3]*sc,60),s*OW/1920) for c,s in GLARE[2:])*vl
_,st=develop(ref+glow,ret=True,**kw); out=[]
for i,e in enumerate(levels):
    y,s=develop(g['fire']*e+rest+glow*e,state=st,ret=True,**kw); out.append((y,s)); up(y).save(f'{od}/room-reading-{i}.png'); print('level',e,'mean',y.mean().round(3))
# flame movie: each frame by itself on black, with its own small halo, brought out like the room around it. the app adds it to the photograph (screen)
one,s1=develop(ref+glow,state=st,ret=True,**{**kw,'grain':0.}); Y0,Y1,X0,X1=M['y'],M['y']+M['h'],M['x'],M['x']+M['w']; cut=lambda a: a[Y0:Y1,X0:X1];  k=s1['k0']*cut(s1['gain'])/s1['m']; vg=cut(s1['vg']); n=int(SECS*M['fps']); nx=min(M['n']-n,36); print('frames',n,'overlap',nx)
front=np.load(loop+'_front.npy')[...,None]; yy,xx=np.mgrid[0:M['h'],0:M['w']]; edge=np.clip(np.minimum(np.minimum(xx,M['w']-1-xx),np.minimum(yy,M['h']-1-yy))/10,0,1)[...,None]
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f"{M['w']}x{M['h']}",'-r',str(M['fps']),'-i','-','-c:v','libvpx-vp9','-crf','24','-b:v','0','-row-mt','1','-cpu-used','2','-pix_fmt','yuv420p','-color_range','pc','-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-vf','scale=out_color_matrix=bt709:out_range=pc',f'{od}/fire-reading.webm'],stdin=subprocess.PIPE); lt=[]
for i in range(n):
    f=fl[i].astype(np.float32)/M['scale']; l=M['light'][i]
    if i<nx: q=(i+.5)/nx; f=f*q+fl[n+i].astype(np.float32)/M['scale']*(1-q); l=l*q+M['light'][n+i]*(1-q)
    e=f[...,:3]*sc; e=e*(1-vl)+vl*sum(c*blur(np.minimum(e,60),q_*OW/1920) for c,q_ in GLARE[:2])*(1-(1-FR)*front); s=np.clip(curve(e*k*MG,kw.get('sat',1.),FH)*vg,0,1)*edge; ff.stdin.write((s*255+.5).astype(np.uint8).tobytes()); lt.append(l)
    if i==n//2: comp=out[1][0].copy(); comp=out[1][0]+(out[2][0]-out[1][0])*((1-levels[1])/(levels[2]-levels[1])); p=comp[Y0:Y1,X0:X1]; comp[Y0:Y1,X0:X1]=1-(1-p)*(1-s); up(comp).save(f'{od}/preview.png')
ff.stdin.close(); ff.wait(); lt=np.array(lt); lt/=lt.mean(); print('light',lt.min().round(3),lt.max().round(3)); json.dump(dict(levels=levels,flame=dict(src='',x=M['x'],y=M['y'],w=M['w'],h=M['h'],fps=M['fps'],dur=n/M['fps'],base=foot,light=[round(float(v),3) for v in lt])),open(f'{od}/layers.json','w'))
