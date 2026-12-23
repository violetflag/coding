"""layers.py output -> public/lite: webp photographs, the soft picture for reading, the flame movie and the description file.  pack.py <layers dir> <repo> [made]"""
import sys,json,os,shutil,datetime; from PIL import Image,ImageFilter
d,repo=sys.argv[1:3]; P=f'{repo}/public/lite/'; L=json.load(open(d+'/layers.json')); J=json.load(open(P+'room-reading.json'))
for i in range(len(L['levels'])): im=Image.open(f'{d}/room-reading-{i}.png').convert('RGB'); im.save(P+f'room-reading-{i}.webp',quality=88,method=6); print(i,im.size,os.path.getsize(P+f'room-reading-{i}.webp')//1024,'KB')
im=Image.open(d+'/preview.png').convert('RGB').resize((640,360),Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)); im.save(P+'room-reading-soft.jpg',quality=86)
shutil.copy(d+'/fire-reading.webm',P+'room-reading-fire.webm'); f=L['flame']; f['src']='-fire.webm'
J.update(v=2,made=sys.argv[3] if len(sys.argv)>3 else datetime.datetime.utcnow().isoformat(timespec='seconds')+'Z',layers=[dict(level=l,src=f'-{i}.webp') for i,l in enumerate(L['levels'])],flame=f)
open(P+'room-reading.json','w').write(json.dumps(J,indent=1)); print('webm',os.path.getsize(P+'room-reading-fire.webm')//1024,'KB')
