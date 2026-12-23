"""layers.py output -> public/lite: webp photographs, the soft picture for reading, the flame movie and the description file with every place on the photograph.  pack.py <layers dir> <repo> [made]"""
import sys,json,os,shutil,datetime; from PIL import Image,ImageFilter; from paths import *; from view import view,matrix,pixel
d,repo=sys.argv[1:3]; P=f'{repo}/public/lite/'; L=json.load(open(d+'/layers.json')); R=json.load(open(WORK+'room.json')); K=R['marks']
for c in K['candles']:
    if c['p'][2]<.2: c['p']=[2.735,.886,.105]      # build.py (SC) stands the sill candle clear of the glazing bar
for i in range(len(L['levels'])): im=Image.open(f'{d}/room-reading-{i}.png').convert('RGB'); W,H=im.size; im.save(P+f'room-reading-{i}.webp',quality=88,method=6); print(i,im.size,os.path.getsize(P+f'room-reading-{i}.webp')//1024,'KB')
im=Image.open(d+'/preview.png').convert('RGB').resize((640,360),Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)); im.save(P+'room-reading-soft.jpg',quality=86)
shutil.copy(d+'/fire-reading.webm',P+'room-reading-fire.webm'); f=L['flame']; f['src']='-fire.webm'; M=matrix(R,W,H); px=lambda p: pixel(M,W,H,p); _,eye,fov,sy=view(R)
top=max(p[1] for p in K['hole']); hole=[px([p[0],1.13 if p[1]==top else p[1],p[2]]) for p in K['hole']]      # masonry.py builds the opening a little higher than the app does
hole=hole if hole[0][0]<hole[1][0] else [hole[1],hole[0],hole[3],hole[2]]; bed=sorted((px(p) for p in K['bed']),key=lambda p: p[0])
J=dict(v=2,chair=K['chair'],w=W,h=H,made=sys.argv[3] if len(sys.argv)>3 else datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ'),hour=K['hour'],lamp=True,eye=[round(float(v),4) for v in eye],fov=round(fov,3),shift=round(sy,4),matrix=[float(f'{v:.9g}') for v in M.T.ravel()],hole=hole,bed=bed,fire=px(K['fire']),glow=px(K['glow']),candles=[dict(at=px(c['p']),lit=c['lit']) for c in K['candles']],
 layers=[dict(level=l,src=f'-{i}.webp') for i,l in enumerate(L['levels'])],flame=f)
open(P+'room-reading.json','w').write(json.dumps(J,indent=1)); print('webm',os.path.getsize(P+'room-reading-fire.webm')//1024,'KB')
