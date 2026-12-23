import sys, json, time; from paths import *
from lib import *; import argparse
S=WORK
A=argparse.ArgumentParser(); A.add_argument('--w',type=int,default=960); A.add_argument('--h',type=int,default=540); A.add_argument('--spp',type=int,default=48); A.add_argument('--groups',default='all'); A.add_argument('--out',default=S+'out/t'); A.add_argument('--rug',type=int,default=500000); A.add_argument('--cam',default=''); A.add_argument('--crop',default=''); A.add_argument('--flame',default=''); A.add_argument('--depth',type=int,default=2); a=A.parse_args(sys.argv[1:]); T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; R=np.random.default_rng(11)
from boards import boards; (None if os.path.exists(S+'tex/boards/roughness.jpg') else boards(S+'tex/boards/'))
J=json.load(open(S+'room.json')); BIN=open(S+'room.bin','rb').read()
K=256.; SKY=.05
def arr(e,t): return np.frombuffer(BIN,t,e[1],e[0])
def rc(): return (R.random(),R.random(),R.random(),1)
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
# ---------------- materials
fireB=bl((5.05,.62,1.6))
M=dict(
 floor=photo('floor','floor',tint=(.62,.52,.44),rough=(.16,.72),grain=(120,3,120),coatpatch=True,var=.24,hue=.012,sat=.85,grime=.5,dust=.10,edge=.5,bevel=.002,normal=.9,coat=.22),
 plank=photo('plank',S+'tex/boards/',tint=(1.,.90,.80),val=2.5,rough=(.40,.95),var=.26,hue=.012,sat=.72,grime=.45,dust=.0,edge=.35,normal=1.2,grain=(3,120,120)),
 panel=photo('panel',S+'tex/boards/',tint=(1.,.84,.70),val=1.75,rough=(.35,.9),var=.22,hue=.012,sat=.72,grime=.55,dust=.0,edge=.45,normal=1.1,grain=(120,120,3)),
 ceiling=photo('ceil',S+'tex/boards/',tint=(1.,.86,.74),val=1.5,rough=(.5,1.),var=.28,sat=.7,grime=.5,dust=0,edge=.2),
 wood=photo('wood','wood',tint=(.50,.42,.36),rough=(.24,.66),var=.20,sat=.66,grime=.4,dust=.35,edge=.6,bevel=.004,bump=.15),
 beam=photo('beam','wood',tint=(.52,.42,.34),rough=(.35,.8),var=.1,sat=.8,val=.9,grime=.6,dust=.4,edge=.75,bevel=.008,bump=.35,bumps=40),
 hewn=photo('hewn',S+'tex/boards/',tint=(.62,.45,.33),val=2.2,rough=(.35,.85),var=.05,hue=.004,sat=.65,grime=.55,grime_scale=2.5,dust=.45,edge=.55,bevel=.007,normal=1.9,bump=.30,bumps=34,grain=(110,4,110)),
 woodDark=photo('woodDark','woodDark',gam=1.8,tint=(7.6,8.4,8.3),rough=(.35,.85),var=.20,hue=.02,grime=.5,dust=.3,edge=.9,bevel=.005,normal=1.8,bump=.35),
 brass=photo('brass','brass',tint=(.86,.72,.46),rough=(.12,.55),metal=1,var=.05,grime=.6,grime_scale=14,dust=.15,edge=.2,normal=.4),
 iron=photo('iron','iron',tint=(.55,.52,.50),rough=(.35,.8),metal=.7,var=.05,grime=.4,dust=.2,edge=.3,normal=.6),
 copper=photo('copper','copper',tint=(1.05,1.55,2.0),rough=(.18,.60),metal=1,var=.08,grime=.9,grime_scale=5,dust=.12,edge=0,normal=.5,bump=.2,bumps=14,soot=(bl((5.02,.24,1.18)),.30,.85)),
 leather=photo('leather','leather',tint=(.85,.80,.76),rough=(.28,.62),var=.05,grime=.3,dust=.05,edge=0,normal=1.,bump=.3,bumps=22),
 cloth=photo('cloth','cloth',tint=(.86,.80,.70),rough=(.8,1),var=.05,grime=.2,dust=0,edge=0,normal=1.4,sheen=.5,scale=1.),
 blanket=photo('blanket','blanket',tint=(.80,.34,.26),rough=(.8,1),var=.08,grime=.2,dust=0,edge=0,normal=1.4,sheen=.7,sat=1.),
 split=photo('split','wood',tint=(1.10,1.50,1.30),val=1.7,rough=(.6,1.),var=.22,hue=.012,sat=.62,grime=.45,grime_scale=9,dust=.1,edge=0,normal=1.3),
 bark=photo('bark','bark',tint=(.70,.58,.49),rough=(.75,1),var=.35,sat=.55,grime=.5,dust=.15,edge=0,normal=2.0,bump=.5,bumps=90),
 endGrain=photo('end','endGrain',rings=9.,tint=(.70,.64,.54),rough=(.75,1),var=.30,sat=.55,grime=.55,grime_scale=20,dust=0,edge=0,normal=1.2),
 ceramic=flat('ceramic',(.62,.56,.47),.22), wax=flat('wax',(.86,.78,.62),.42,sss=.6,bump=.1,bumps=60), tea=flat('tea',(.03,.012,.004),.05),
 brick=photo('brick','firebrick',tint=(.16,.120,.095),spec=.05,uvscale=(1/2.4,1/1.2,1),rough=(.95,1),var=.1,sat=.55,grime=.9,dust=0,edge=0,normal=2.4,bump=.5,soot=(bl((5.50,1.15,1.6)),1.5,.94)),
 paint=None)
M['wall']=M['plank']; M['paper']=flat('paper',(.72,.66,.52),.9); M['roof']=M['woodDark']; M['wicker']=photo('wicker','wood',tint=(.95,.80,.58),rough=(.4,.8),var=.35,sat=.75,val=1.25,grime=.5,dust=.2,edge=0,normal=.4)
def stone_mat(name,base,var,soot,dust=.3,scale=1.,ph=0.,side=0.):
    s=N(name); g=s.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; at=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}); sp=s.n('ShaderNodeSeparateColor',Color=at.outputs[0]); off=s.n('ShaderNodeVectorMath',{'operation':'ADD'}); s.set(off,0,pos); v=s.n('ShaderNodeVectorMath',{'operation':'SCALE'}); s.set(v,0,at.outputs[0]); s.set(v,'Scale',9.); s.set(off,1,v.outputs[0]); P=off.outputs[0]
    n1=s.noise(P,5*scale,6,.6,.6); n2=s.noise(P,38*scale,6,.7); n3=s.noise(P,170*scale,3,.6)
    c=s.mix(s.ramp(n1,.3,.7),base[0],base[1]); c=s.mix(s.ramp(sp.outputs[0],.55,.95,0,var),c,base[2]); c=s.mix(s.ramp(sp.outputs[2],.6,1.,0,var),c,base[3]); c=s.mix(s.ramp(n2,.35,.75,0,.55),c,s.mix(1.,c,(.42,.40,.38),'MULTIPLY')); c=s.mix(s.ramp(n3,.60,.78,0,.5),c,(.44,.42,.39)); c=s.mix(1.,c,s.mix(sp.outputs[1],(.50,.50,.51),(1.28,1.25,1.20)),'MULTIPLY')
    nm=None
    if ph:
        uv=s.n('ShaderNodeUVMap').outputs[0]; hs=s.n('ShaderNodeHueSaturation',Color=s.img(TEX+'stone/color.jpg',uv)); s.set(hs,'Saturation',.75); s.set(hs,'Value',7.6); c=s.mix(ph,c,s.mix(1.,c,hs.outputs[0],'MULTIPLY')); nn_=s.n('ShaderNodeNormalMap',{'uv_map':'UV'},Strength=1.5,Color=s.img(TEX+'stone/normal.jpg',uv,False)); nm=nn_.outputs[0]
    vd=s.n('ShaderNodeVectorMath',{'operation':'DISTANCE'}); s.set(vd,0,pos); s.set(vd,1,soot[0]); k=s.math('MULTIPLY',s.ramp(s.math('ADD',vd.outputs['Value'],s.math('MULTIPLY',s.math('SUBTRACT',n1,.5),.5)),soot[1],soot[1]*.3),soot[2]); c=s.mix(k,c,(.016,.013,.011))
    if side: c=s.mix(s.math('MULTIPLY',s.ramp(s.math('ABSOLUTE',s.n('ShaderNodeSeparateXYZ',Vector=g.outputs['Normal']).outputs[1]),.35,.80),side),c,(.016,.013,.011))
    nz=s.n('ShaderNodeSeparateXYZ',Vector=g.outputs['Normal']).outputs[2]; dk=s.math('MULTIPLY',s.ramp(nz,.5,.95),dust); c=s.mix(dk,c,(.33,.29,.24))
    h=s.math('ADD',s.math('MULTIPLY',n2,1.),s.math('MULTIPLY',n3,.45)); b=s.n('ShaderNodeBump',Strength=.8,Distance=.007,Height=h); (s.set(b,'Normal',nm) if nm else None); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',c); s.set(p,'Roughness',s.math('ADD',.62,s.math('MULTIPLY',n2,.3))); s.set(p,'Normal',b.outputs[0]); return s.done(p.outputs[0])
soot=(bl((5.1,1.16,1.6)),.78,.90)
M['stone']=stone_mat('stone',((.090,.088,.085),(.180,.170,.156),(.185,.130,.092),(.068,.075,.084)),.9,soot,ph=.95)
M['archstone']=stone_mat('archstone',((.090,.088,.085),(.180,.170,.156),(.185,.130,.092),(.068,.075,.084)),.9,(bl((5.02,1.02,1.6)),.42,.96),ph=.95)
M['jamb']=stone_mat('jamb',((.090,.088,.085),(.180,.170,.156),(.185,.130,.092),(.068,.075,.084)),.9,(bl((5.02,1.02,1.6)),.42,.96),ph=.95,side=.92)
M['dressed']=stone_mat('dressed',((.105,.100,.094),(.165,.155,.140),(.15,.125,.10),(.09,.092,.095)),.5,soot)
M['flag']=stone_mat('flag',((.085,.084,.084),(.140,.136,.130),(.135,.110,.090),(.070,.076,.084)),.7,(bl((4.95,.25,1.6)),.70,.6),dust=.10,scale=.8,ph=.9)
M['mortar']=stone_mat('mortar',((.115,.106,.095),(.16,.148,.13),(.13,.12,.105),(.12,.112,.104)),.2,soot,scale=2)
# ---------------- take over from the app what stays, replace the rest
DROP_KEYS={'floor','wall','stone','hearth','rug','bark','ceiling'}
def keep(o):
    ks=[J['mats'][m]['key'] for m in o['mats']]; p=o['path']; e0,e1=o['ext']
    if 'outside' in p or 'outdoor' in p: return None
    if any(k in DROP_KEYS for k in ks) or 'fireboxFallback' in p: return None
    if J['geos'][o['geo']]['type']=='PlaneGeometry' and ks[0] is None and (e1[0]-e0[0])<.15 and (e1[1]-e0[1])<.16 and e0[1]<.9: return None  # steam cards
    if ks[0]=='wood' and e0[1]>1.3 and e1[1]<1.5 and e0[0]>4.8 and e1[0]<5.2 and e1[2]-e0[2]>2: return None   # mantel beam
    if ks[0]=='woodDark' and e0[0]>4.9 and abs(e0[1]-1.16)<.01 and abs(e1[1]-1.36)<.01: return None   # mantel brackets
    if ks[0]=='wicker' or (ks[0]=='cloth' and e0[0]>1.7 and e1[0]<2.3): return None                             # basket + folded blanket
    if o['mats'][0] in (46,47,48): return None                                                                    # body: legs, slippers
    if J['geos'][o['geo']]['type']=='SphereGeometry' and J['mats'][o['mats'][0]]['name']=='MeshBasicMaterial': return None      # flame blobs, bulb
    if o['mats'][0]==5: return None
    if ks[0]=='woodDark' and e1[0]-e0[0]>3 and e0[1]>.1 and e1[1]<.67 and e1[2]<.03: return None   # wainscot sheet
    if 'wood' in str(ks[0]) and e0[0]>4.45 and e1[1]<.12 and e0[2]>.4 and e1[2]<2.8: return None
    return ks
cache={}
def extra(mi):
    m=J['mats'][mi]
    if mi in cache: return cache[mi]
    if 'tex' in m:
        s=N(f'x{mi}'); uv=s.n('ShaderNodeUVMap').outputs[0]; c=s.img((HERE+f'art/oil{mi}.jpg' if mi in (16,18,20) else S+m['tex']),uv)
        if m['book']: pass
        p=s.n('ShaderNodeBsdfPrincipled'); 
        if mi in (16,18,20): # paintings: calmer varnish colours, canvas grain
            h=s.n('ShaderNodeHueSaturation',Color=c); s.set(h,'Saturation',.85 if mi==16 else .10); s.set(h,'Value',.62); c=h.outputs[0]; c=c if mi==16 else s.mix(1.,c,(1.,.84,.62),'MULTIPLY'); s.set(p,'Coat Weight',.35); s.set(p,'Coat Roughness',.36); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.25,Distance=.001,Height=s.noise(s.n('ShaderNodeNewGeometry').outputs['Position'],420,3)).outputs[0])
        s.set(p,'Base Color',c); s.set(p,'Roughness',.55); r=s.done(p.outputs[0])
    elif m['book'] or m['vcol']:
        s=N(f'x{mi}'); at=s.n('ShaderNodeAttribute',{'attribute_name':'col'}); p=s.n('ShaderNodeBsdfPrincipled'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n=s.noise(pos,30,5,.6); s.set(p,'Base Color',s.mix(s.ramp(n,.45,.75,0,.4),at.outputs[0],s.mix(1.,at.outputs[0],(.5,.45,.4),'MULTIPLY'))); s.set(p,'Roughness',.7); s.set(p,'Sheen Weight',.2); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.25,Distance=.001,Height=s.noise(pos,900,2)).outputs[0]); r=s.done(p.outputs[0])
    elif mi in (22,24,31,35): r=M['wax']
    elif mi==30: r=M['tea']
    elif mi==37: # lamp shade: linen that lets light through
        s=N('shade'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; d=s.n('ShaderNodeBsdfDiffuse',Color=(.70,.58,.42,1)); r=s.done(d.outputs[0])
    elif mi==33 or mi==34: r=M['paper']
    else: c=m.get('color') or [.5]*3; r=flat(f'x{mi}',[min(max(v,0),.9) for v in c[:3]],m.get('rough') or .7,m.get('metal') or 0)
    cache[mi]=r; return r
def bring(o,ks):
    g=J['geos'][o['geo']]; v=arr(g['pos'],np.float32).reshape(-1,3); uv=arr(g['uv'],np.float32).reshape(-1,2) if g['uv'] else np.zeros((len(v),2),np.float32); idx=arr(g['idx'],np.uint32).astype(np.int64) if g['idx'] else np.arange(len(v)); 
    m=np.array(o['m']).reshape(4,4).T; w=(np.c_[v,np.ones(len(v))]@(C@m).T)[:,:3]; tri=idx[:len(idx)//3*3].reshape(-1,3)
    me=bpy.data.meshes.new(o['path'] or g['type']); me.vertices.add(len(w)); me.vertices.foreach_set('co',w.astype(np.float32).ravel()); me.loops.add(tri.size); me.loops.foreach_set('vertex_index',tri.ravel().astype(np.int32)); me.polygons.add(len(tri)); me.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(tri),3,np.int32))
    mi=np.zeros(len(tri),np.int32)
    if len(o['mats'])>1:
        for gr in g['groups']: mi[gr['start']//3:(gr['start']+gr['count'])//3]=gr.get('materialIndex',0)
    me.polygons.foreach_set('material_index',mi); size=1.
    k=ks[0]; 
    if k: man=MAN.get(k,{}); size=man.get('sizeM',1) if man.get('tileable',True) is not False else 1
    me.uv_layers.new(name='UV').data.foreach_set('uv',(uv[tri.ravel()]/size+(R.random(2) if k else 0)).astype(np.float32).ravel())
    if g['col']: cc=arr(g['col'][0],np.float32).reshape(-1,g['col'][1])[:,:3]; at=me.attributes.new('col','FLOAT_COLOR','CORNER'); at.data.foreach_set('color',np.c_[cc[tri.ravel()],np.ones(tri.size)].astype(np.float32).ravel())
    at=me.attributes.new('rnd','FLOAT_COLOR','FACE'); at.data.foreach_set('color',np.tile(np.float32(rc()),(len(tri),1)).ravel()); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); 
    if g['type'] in ('BoxGeometry',) and k in ('wood','woodDark','iron'): bmesh.ops.join_triangles(bm,faces=bm.faces,angle_face_threshold=.01,angle_shape_threshold=3.14)
    bm.to_mesh(me); bm.free()
    for q,mm in zip(o['mats'],ks): me.materials.append(M[mm] if mm and mm in M else extra(q))
    ob=bpy.data.objects.new(me.name,me); sc.collection.objects.link(ob); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(38))
    if g['type']=='BoxGeometry' and k in ('wood','woodDark'): b=ob.modifiers.new('b','BEVEL'); b.width=min(.004,min(ob.dimensions)*.2 if min(ob.dimensions)>0 else .001); b.segments=2; b.limit_method='ANGLE'; b.harden_normals=False
    return ob
MAN=json.load(open(TEX+'manifest.json')); lampShade=None
for o in J['objs']:
    ks=keep(o)
    if ks is None: continue
    ob=bring(o,ks)
    if o['mats'][0]==37: lampShade=ob
print('app geometry',round(time.time()-T0,1))
# ---------------- boards: floor, walls, ceiling. texture = one board row of the photo
last=[]; RB=np.random.default_rng(41); BN=[0]
JNT={16:[.10,.263,.034,.290,.10,.302,.096,.351,.116,.379,.102,.39,.129,.463,.226,.015],8:[.485,.735,.027,.392,.740,.520,.278,.593]}   # where the photographed boards end
def pick(rows):
    r_=int(R.integers(rows))
    while r_ in last[-5:] or (rows==16 and r_ in (4,11)): r_=int(R.integers(rows))
    last.append(r_); return r_
def board_uv(rows,shift,axis_u,axis_v,width,size,span=.90,L=1.):
    """one real board of the photo per board of the room, inside a run without a joint"""
    row=pick(rows); run=.48 if rows==16 else .965; sc=min(run,L/size); off=JNT[rows][row]+(.01 if rows==16 else .017)+(R.integers(2)*.5 if rows==16 else 0)+(run-sc)*R.random(); fu=-1 if R.random()<.5 else 1; fv=-1 if R.random()<.5 else 1
    if rows==16: BN[0]+=1; row=(BN[0]*7)%24; sc=min(.98,L/4.); off=RB.random()*(1-sc); rows,shift=24,0.   # spliced 4 m boards, true scale
    def f(q,w,sg):
        U=off+sc*(fu*q[:,axis_u]/L+.5); V=1-(row+.5+shift+fv*np.clip(q[:,axis_v]/width,-.5,.5)*span)/rows
        if w==axis_v: V=1-(row+.5+shift+.36)/rows+q[:,[i for i in (0,1,2) if i not in (axis_u,w)][0]]*.4
        return np.stack([U,np.broadcast_to(V,U.shape)],1)
    return f
WALLP=(16,-.0625); 
b=B(); z=0.;
W,H,D=5.6,2.7,4.8
x=0.
bw=.12
k=0
while x<W-1e-3:      # floor boards run toward the window
    w=min(bw,W-x); z=-R.random()*1.8
    while z<D:
        L=1.5+R.random()*1.6; z0,z1=max(z,0),min(z+L,D)
        if z1-z0>.02: slab(b,(x+w/2,-.012+R.normal(0,.0004),(z0+z1)/2),(w-.0016,.024,z1-z0-.0014),r=.0022,n=(3,1,10),warp=.0009,warpf=1.6,seed=k,rnd=rc(),uvmode=board_uv(8,0.,2,0,w,1.3,L=z1-z0)); k+=1
        z+=L
    x+=w
b.obj('floor',M['floor'])
def planks(b,plane,u0,u1,y0,y1,holes=(),pitch=.132,out=1,th=.02,mi=0):
    """horizontal boards on a wall. plane=('z',0,+1): wall at z=0 facing +z; u runs along x"""
    ax,pos,sg=plane; y=y0; k=int(R.integers(1000))
    while y<y1-1e-3:
        h=min(pitch*(.95+.10*R.random()),y1-y); h=y1-y if y1-y-h<.03 else h; segs=[(u0,u1)]
        for (hu0,hu1,hy0,hy1) in holes:
            if y<hy1-.004 and y+h>hy0+.004: segs=[t for s in segs for t in ((s[0],min(s[1],hu0)),(max(s[0],hu1),s[1])) if t[1]-t[0]>.01]
        for s0,s1 in segs:
            u=s0-R.random()*1.2
            while u<s1:
                L=1.8+R.random()*1.6; a0,a1=max(u,s0),min(u+L,s1)
                if a1-a0>.015:
                    off=pos+sg*(th/2+R.random()*.003); c=((a0+a1)/2,y+h/2,off) if ax=='z' else (off,y+h/2,(a0+a1)/2); sz=(a1-a0-.002,h-.0022,th) if ax=='z' else (th,h-.0022,a1-a0-.002)
                    slab(b,c,sz,r=.004,n=(12,4,1) if ax=='z' else (1,4,12),warp=.0014,warpf=2.2,disp=.0006,freq=14,grain=(.15,1,1) if ax=='z' else (1,1,.15),seed=k,rnd=rc(),uvmode=board_uv(*WALLP,0 if ax=='z' else 2,1,h,2.0,L=a1-a0)); k+=1
                u+=L
        y+=h
b=B()
planks(b,('z',-.012,1),1.95,5.60,.70,2.58,holes=[(1.90,3.53,.60,2.50)])
slab(b,(2.012,1.60,.010),(.112,1.80,.024),r=.004,n=(2,24,1),warp=.0012,warpf=2,seed=901,rnd=rc(),uvmode=board_uv(*WALLP,1,0,.112,2.0,L=1.80))
planks(b,('x',W+.004,-1),0,.62,0.,2.58); planks(b,('x',W+.004,-1),2.58,D,.10,2.58,holes=[(3.02,4.08,0,2.13)]); planks(b,('z',D+.004,-1),.3,W,.1,2.58)
b.obj('planks',M['plank'])
b=B(); x=1.975
while x<5.59:
    w=min(.093+R.uniform(-.004,.004),5.60-x); slab(b,(x+w/2,.395,.010+R.normal(0,.0008)),(w-.0018,.57,.018),r=.0045,n=(3,12,1),warp=.0011,warpf=3,seed=int(x*1000),rnd=rc(),uvmode=board_uv(*WALLP,1,0,w,2.0,L=.57)); x+=w
b.obj('wainscot',M['panel'])
b=B(); slab(b,(3.775,.064,.021),(3.66,.128,.040),r=.007,n=(120,4,2),disp=.0012,freq=5,grain=(.4,1,1),warp=.0016,warpf=1.3,uvs=.8,uva=0,seed=5,rnd=rc()); b.obj('skirting',M['woodDark'])
# window reveal, dark backing behind every gap, ceiling boards, hewn beams
b=B(); slab(b,(W/2,-.1,D/2),(W+.6,.1,D+.6),n=(1,1,1),r=.001); slab(b,(-.06,H/2,D/2),(.1,H,D+.4),n=(1,1,1),r=.001); slab(b,(W+.08,H/2,D/2),(.1,H,D+.4),n=(1,1,1),r=.001); slab(b,(W/2,H/2,D+.08),(W+.4,H,.1),n=(1,1,1),r=.001)
for (x0,x1,y0,y1) in ((-.1,2.15,-.1,H),(3.45,W+.1,-.1,H),(2.15,3.45,-.1,.72),(2.15,3.45,2.42,H)): slab(b,((x0+x1)/2,(y0+y1)/2,-.17),(x1-x0,y1-y0,.27),n=(1,1,1),r=.001)
b.obj('backing',flat('backing',(.02,.015,.012),1.))
b=B(); x=0.; k=0
while x<W:
    w=min(.135,W-x); zb=R.uniform(1.4,3.4)
    for z0,z1 in ((0,zb),(zb,D)): slab(b,(x+w/2,H+.01,(z0+z1)/2),(w-.003,.02,z1-z0-.002),r=.004,n=(2,1,14),warp=.002,warpf=1.4,seed=k+400,rnd=rc(),uvmode=board_uv(*WALLP,2,0,w,2.0,L=z1-z0)); k+=1
    x+=w
b.obj('ceiling',M['ceiling'])
# ---------------- chimney: every stone its own piece
E0=[0.,.168,.333,.497,.664,.828,.997]; E1=[.083,.250,.417,.586,.753,.915]
def stone_uv(sz,main,ua,va):
    row=int(R.integers(8)); ed=E1 if row%2 else E0; q_=int(R.integers(len(ed)-1)); u0,u1=ed[q_],ed[q_+1]; fl=R.random()<.5; ins=.10
    a_=sz[ua]/sz[va]; fu=min(1.,a_/1.02); fv=min(1.,1.73/a_); ou,ov=R.random()*(1-fu),R.random()*(1-fv)
    def f(q,w,sg):
        u=ou+fu*(q[:,ua]/sz[ua]+.5); v=ov+fv*(q[:,va]/sz[va]+.5)
        if w==ua: u=.5+min(1.,fu*sz[main]/sz[ua])*q[:,main]/sz[main]
        if w==va: v=.5+min(1.,fv*sz[main]/sz[va])*q[:,main]/sz[main]
        u=np.clip(u,0,1); v=np.clip(v,0,1); u=1-u if fl else u; return np.stack([u0+(u1-u0)*(ins+u*(1-2*ins)),1-(row+ins+(1-v)*(1-2*ins))/8],1)
    return f
def course(b,plane,u0,u1,y0,y1,seed,depth=(.0,.035),disp=.013,hr=(.10,.20),wr=(.15,.38),skip=None,gap=.014,face=.10):
    ax,pos,sg=plane; y=y0; k=seed
    while y<y1-.03:
        h=R.uniform(*hr); h=y1-y if y1-(y+h)<.09 else h; u=u0; first=True
        while u<u1-.02:
            w=R.uniform(*wr)*(1.15 if h>.16 else .9); w=u1-u if u1-(u+w)<.11 else w; two=(h>.17 and R.random()<.28)
            for j in range(2 if two else 1):
                hh=h/2 if two else h; yy=y+hh*(j+.5); d=R.uniform(*depth); c0=pos-sg*(face/2-d); cc=(c0,yy,u+w/2) if ax=='x' else (u+w/2,yy,c0); sz=(face,hh-gap,w-gap) if ax=='x' else (w-gap,hh-gap,face)
                n=lambda L: max(3,int(L/.011)); nn=(4,n(hh),n(w)) if ax=='x' else (n(w),n(hh),4)
                rot=Matrix.Rotation(R.normal(0,.012),3,'X' if ax=='x' else 'Z'); slab(b,cc,sz,r=.013+R.random()*.012,n=nn,disp=disp,freq=11,octv=5,warp=.010,warpf=6,seed=k,rnd=rc(),rot=np.array(rot),uvmode=stone_uv(sz,0,2,1) if ax=='x' else stone_uv(sz,2,0,1)); k+=1
            u+=w
        y+=h
    return k
X0=5.1; b=B(); k=100
k=course(b,('x',X0,-1),.60,1.02,.25,1.14,k); k=course(b,('x',X0,-1),2.18,2.60,.25,1.14,k); k=course(b,('x',X0,-1),.60,2.60,1.30,1.52,k); k=course(b,('x',X0,-1),.60,2.60,1.52,2.70,k,depth=(-.016,.002)); k=course(b,('x',X0,-1),.60,.98,1.14,1.30,k,hr=(.16,.16),depth=(.0,.025)); k=course(b,('x',X0,-1),2.22,2.60,1.14,1.30,k,hr=(.16,.16),depth=(.0,.025)); k=course(b,('z',2.60,1),5.12,5.60,.25,2.70,k,wr=(.2,.34)); k=course(b,('z',.60,-1),5.12,5.60,.0,2.70,k,wr=(.2,.34))
b.obj('chimney',M['stone'],smooth=60)
b=B()
for (z0,z1,y0,y1) in ((.62,1.10,0,H),(2.10,2.58,0,H),(1.10,2.10,1.125,H)): slab(b,((X0+W)/2+.03,(y0+y1)/2,(z0+z1)/2),(W-X0-.02,y1-y0,z1-z0),n=(3,60,14),r=.004,disp=.006,freq=16)
for zc,yc,h_,w_ in ((.825,.70,.88,.41),(2.375,.70,.88,.41),(1.6,1.41,.24,1.96)): slab(b,(5.135,yc,zc),(.06,h_,w_),n=(3,60,30),r=.004,disp=.005,freq=16)
b.obj('mortar',M['mortar'],smooth=60)
# fire surround: jambs, arch lintel, sill; hearth: riser course + flagstones
b=B()
for zc in (1.09,2.11):
    y=.25
    for i_,h in enumerate((.19,.28,.17,.24) if zc<1.5 else (.27,.18,.25,.18)): wl=(.135 if (i_+(zc>1.5))%2 else .235)+R.uniform(-.01,.01); zz=zc+(wl-.135)/2*(1 if zc>1.5 else -1); sz=(.12,h-.008,wl); slab(b,(5.080+R.normal(0,.004),y+h/2,zz),sz,r=.011,n=(8,int(h/.012),int(wl/.014)),disp=.008,freq=10,octv=5,warp=.005,warpf=7,seed=int(k:=k+1),rnd=rc(),uvmode=stone_uv(sz,0,2,1)); y+=h
b.obj('jambs',M['jamb'],smooth=60); b=B(); z=.985; nv=11
for i in range(nv):      # flat arch of upright stones
    w=1.23/nv; t_=(i-(nv-1)/2)/nv; hh=.165+.03*(1-abs(t_)*2)+R.uniform(-.006,.006); ro=np.array(Matrix.Rotation(-t_*.42,3,'X')); sz=(.13,hh,w-.007); slab(b,(5.078+R.normal(0,.004),1.135+hh/2,z+w/2),sz,r=.010,n=(10,16,9),disp=.007,freq=10,octv=5,warp=.004,warpf=6,seed=300+i,rnd=rc(),rot=ro,uvmode=stone_uv(sz,0,2,1)); z+=w
rs_=R.bit_generator.state
for j_,(za,zb) in enumerate(((1.143,1.418),(1.427,1.771),(1.780,2.057))): sz=(.12,.05,zb-za); slab(b,(5.045,.275+(.002,-.001,.001)[j_],(za+zb)/2),sz,r=.010,n=(8,5,22),disp=.005,freq=9,octv=5,seed=78+j_,rnd=((.3,.45,.3,1),(.7,.30,.5,1),(.4,.55,.8,1))[j_],uvmode=stone_uv(sz,1,2,0))
R.bit_generator.state=rs_; rc()
b.obj('surround',M['archstone'],smooth=60); b=B(); slab(b,(5.112,1.235,1.6),(.150,.195,1.25),r=.004,n=(4,6,40),disp=.004,freq=16); [slab(b,(5.095,.69,zc),(.10,.87,.112),r=.004,n=(4,40,6),disp=.003,freq=16) for zc in (1.09,2.11)]; b.obj('archcore',M['mortar']); b=B(); slab(b,(5.070,1.128,1.6),(.105,.012,1.13),r=.002,n=(2,1,20),warp=.001); b.obj('lintelbar',flat('blackiron',(.018,.016,.015),.90,0.,bump=.5,bumps=200))
b=B(); kw=dict(hr=(.19,.19),wr=(.20,.36),depth=(0,.014),disp=.006); k=course(b,('x',4.60,-1),.66,2.50,.0,.19,k,**kw); k=course(b,('z',2.70,1),4.84,5.60,.0,.19,k,**kw); k=course(b,('z',.50,-1),4.84,5.60,.0,.19,k,**kw)
for zc in (.58,2.60): slab(b,(4.715,.095,zc),(.245,.176,.185),r=.016,n=(20,16,16),disp=.007,freq=10,octv=5,warp=.006,warpf=6,seed=int(zc*100),rnd=rc(),uvmode=stone_uv((.245,.176,.185),0,2,1))
b.obj('riser',M['stone'],smooth=60)
def chip(sz,sd):
    def f(p):
        p=p.copy(); c=np.clip(vnoise(np.stack([p[:,2]*18+sd*9.1,p[:,1]*16,0*p[:,0]],1),sd)-.18,0,1)*.032+np.abs(vnoise(np.stack([p[:,2]*45+sd*3.3,p[:,1]*50,0*p[:,0]],1),sd+1))*.004; p[:,0]+=c*np.exp(-((p[:,0]+sz[0]/2)/.05)**2); return p
    return f
b=B(); xs=[4.535,4.86,5.13]; 
for i in range(2):
    z=.44
    while z<2.76:
        L=R.uniform(.34,.62); L=2.76-z if 2.76-(z+L)<.22 else L; sz=(xs[i+1]-xs[i]-.010,.056,L-.010); slab(b,((xs[i]+xs[i+1])/2,.222+R.normal(0,.0015),z+L/2),sz,uvmode=stone_uv(sz,1,2,0),r=.004,n=(44,8,int(L/.009)),disp=.0028,freq=22,octv=5,warp=.002,warpf=5,taper=chip(sz,k) if i==0 else None,seed=int(k:=k+1),rnd=rc()); z+=L
b.obj('flags',M['flag'],smooth=60); b=B(); slab(b,(5.104,.10,1.59),(.992,.196,2.17),n=(20,3,40),r=.004,disp=.004,freq=14); b.obj('hearthfill',M['mortar'])
# firebox: brick lining, floor, grate, charred logs, embers, ash
b=B(); fb=lambda c,s,**kw: slab(b,c,s,r=.003,uvs=1.,**kw)
fb((5.62,.66,1.6),(.06,.9,.98),n=(2,30,30),uva=2,disp=.004,freq=20); fb((5.39,.66,1.115),(.52,.9,.06),n=(20,30,2),uva=0,disp=.004,freq=20); fb((5.39,.66,2.085),(.52,.9,.06),n=(20,30,2),uva=0,disp=.004,freq=20); fb((5.36,.235,1.6),(.6,.04,.98),n=(20,2,30),uva=2); fb((5.4,1.14,1.6),(.6,.05,.98),n=(8,2,8))
b.obj('firebox',M['brick'])
def log(b,c,L,rad,yaw=0,pitch=0,seed=0,split=False,mi=(0,1),axis0='x'):
    n=max(20,int(rad*2*np.pi/.007)); m=max(12,int(L/.012)); t=np.linspace(0,2*np.pi,n+1); u=np.linspace(-L/2,L/2,m+1); T_,U_=np.meshgrid(t,u,indexing='xy'); ct,st=np.cos(T_),np.sin(T_); q=np.stack([U_.ravel()*3+seed*5,ct.ravel()*2.2,st.ravel()*2.2],1); rr=rad*(1+.07*vnoise(q*.9,seed)).reshape(T_.shape); g=np.stack([U_.ravel()*9,ct.ravel()*rad*70,st.ravel()*rad*70+seed],1); rr=rr+(.0042*np.abs(fbm(g,seed+3,4))-.001).reshape(T_.shape); bend=.012*np.sin(U_*5+seed)
    if split: a_=np.angle(np.exp(1j*(T_-.5))); flat_=rad*.18/np.maximum(np.cos(a_),.05); rr=np.where((np.cos(a_)>.18)&(flat_<rr),flat_+.0015*vnoise(np.stack([U_.ravel()*6,ct.ravel()*rad*160,st.ravel()*rad*160],1),seed).reshape(T_.shape),rr)
    P=np.stack([U_,rr*ct+bend,rr*st],-1).reshape(-1,3); Rm=np.array(Matrix.Rotation(yaw,3,'Y')@Matrix.Rotation(pitch,3,'Z')); i=np.arange((m+1)*(n+1)).reshape(m+1,n+1); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); uv=np.stack([T_.ravel()*rad/.8*1.0+seed*.37,U_.ravel()/.8+seed*.21],1); r_=rc(); b.add(P@Rm.T+c,f,uv[f].reshape(-1,2),r_,mi[0])
    for e in (0,m): # end faces as rings, slightly rough saw cut
        ring=P.reshape(m+1,n+1,3)[e]; cen=ring[:-1].mean(0); Q=[];UV=[]; 
        for s_ in np.linspace(1,0,9): pp=cen+(ring-cen)*s_; pp=pp.copy(); pp[:,0]+=(.0016*fbm(pp*np.array([1,60,60])+seed,seed,3)+(.0015 if e else -.0015)*(1-s_)); Q.append(pp); d=(pp-cen)[:,1:]/rad; UV.append(.5+.46*d)
        Q=np.concatenate(Q); UV=np.concatenate(UV); j=np.arange(9*(n+1)).reshape(9,n+1); f=np.stack([j[:-1,:-1],j[:-1,1:],j[1:,1:],j[1:,:-1]],-1).reshape(-1,4); f=f if e else f[:,::-1]; b.add(Q@Rm.T+c,f,UV[f].reshape(-1,2),r_,mi[1])
def section(kind,rad,seed):
    """cross-section of a piece of firewood: closed outline round its own middle, which points are bark, where the pith is"""
    rq=np.random.default_rng(seed); 
    if kind==1: th=np.linspace(0,2*np.pi,240,endpoint=False); pts=np.stack([np.cos(th),np.sin(th)],1)*rad; brk=np.ones(len(pts),bool)
    else:
        al=2*np.pi/kind*rq.uniform(.88,1.1); th=np.linspace(-al/2,al/2,160); arc=np.stack([np.cos(th),np.sin(th)],1)*rad; t=np.linspace(0,1,50)[1:-1,None]; ap=np.array([rad*(math.cos(al/2) if kind==2 else rq.uniform(-.02,.05)),0]); bow=rq.normal(0,.014,2)*rad
        e1=arc[-1]+(ap-arc[-1])*t+np.array([[-arc[-1][1],arc[-1][0]]])/rad*(np.sin(np.pi*t)*bow[0]); e0=ap+(arc[0]-ap)*t+np.array([[-arc[0][1],arc[0][0]]])/rad*(np.sin(np.pi*t)*bow[1]); pts=np.concatenate([arc,e1,ap[None],e0]); brk=np.r_[np.ones(len(arc),bool),np.zeros(len(pts)-len(arc),bool)]
    f=1+.02*np.sin(np.arctan2(pts[:,1],pts[:,0])*2+rq.random()*6); pts=pts*f[:,None]; area=.5*np.sum(pts[:,0]*np.roll(pts[:,1],-1)-np.roll(pts[:,0],-1)*pts[:,1]); cx_=np.array([np.sum((pts[:,0]+np.roll(pts[:,0],-1))*(pts[:,0]*np.roll(pts[:,1],-1)-np.roll(pts[:,0],-1)*pts[:,1])),np.sum((pts[:,1]+np.roll(pts[:,1],-1))*(pts[:,0]*np.roll(pts[:,1],-1)-np.roll(pts[:,0],-1)*pts[:,1]))])/(6*area); return pts-cx_,brk,-cx_
def piece(b,c,L,pts,brk,pith,rad,yaw,pitch,seed):
    """bark on the outside, torn fibres on the split faces, rings on the ends"""
    n,m=200,int(L/.010); th=np.linspace(0,2*np.pi,n+1); a_=np.arctan2(pts[:,1],pts[:,0]); o=np.argsort(a_); a3=np.concatenate([a_[o]-2*np.pi,a_[o],a_[o]+2*np.pi]); r3=np.tile(np.hypot(pts[o,0],pts[o,1]),3); b3=np.tile(brk[o].astype(float),3); th_=(th+np.pi)%(2*np.pi)-np.pi; r0=np.interp(th_,a3,r3); bk=np.interp(th_,a3,b3); u=np.linspace(-L/2,L/2,m+1); T_,U_=np.meshgrid(th,u); r0=np.broadcast_to(r0,T_.shape); bk_=np.broadcast_to(bk,T_.shape); ct,st=np.cos(T_),np.sin(T_); y_,z_=r0*ct,r0*st
    q=np.stack([U_.ravel()*7,y_.ravel()*70+seed,z_.ravel()*70],1); bark_=(.0050*np.abs(fbm(q,seed+3,4))-.0015); q2=np.stack([U_.ravel()*3.5,y_.ravel()*210+seed,z_.ravel()*210],1); fib=.0024*fbm(q2,seed+5,3)+.0060*vnoise(np.stack([U_.ravel()*5,y_.ravel()*30,z_.ravel()*30+seed],1),seed)
    rr=r0+np.where(bk_>.5,bark_.reshape(T_.shape),fib.reshape(T_.shape)); y_,z_=rr*ct,rr*st; bend=.006*np.sin(U_*4+seed)
    P=np.stack([U_,y_+bend,z_],-1).reshape(-1,3); Rm=np.array(Matrix.Rotation(yaw,3,'Y')@Matrix.Rotation(pitch,3,'Z')); i=np.arange((m+1)*(n+1)).reshape(m+1,n+1); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); isb=(np.broadcast_to((bk[:-1]+bk[1:])/2,(m,n))>.5).ravel(); arc=np.concatenate([[0],np.cumsum(np.hypot(np.diff(r0[0]*np.cos(th)),np.diff(r0[0]*np.sin(th))))]); A_=np.broadcast_to(arc,T_.shape); r_=rc()
    uv=np.stack([A_.ravel()/.55+seed*.37,U_.ravel()/.55+seed*.21],1); uvw=np.stack([U_.ravel()/.7+seed*.13,A_.ravel()/.7+seed*.29],1); W3=P@Rm.T+c
    if isb.any(): fb_=f[isb]; b.add(W3,fb_,uv[fb_].reshape(-1,2),r_,0)
    if (~isb).any(): fb_=f[~isb]; b.add(W3,fb_,uvw[fb_].reshape(-1,2),r_,2)
    ro=R.random()*6.28; 
    for e in (0,m):
        ring=P.reshape(m+1,n+1,3)[e]; cen=ring[:-1].mean(0); Q=[];UV=[]
        for s_ in np.linspace(1,0,11): pp=cen+(ring-cen)*s_; pp=pp.copy(); d=np.stack([pp[:,1]-bend[e,0]-pith[0],pp[:,2]-pith[1]],1); rh=np.hypot(d[:,0],d[:,1]); an=np.arctan2(d[:,1],d[:,0]); pp[:,0]+=(.0013*fbm(pp*np.array([1,60,60])+seed,seed,3)-(1 if e else -1)*(.009*np.exp(-((np.sin((an-seed*1.7)/2))/.035)**2)+.006*np.exp(-((np.sin((an-seed*1.7-2.3)/2))/.028)**2))*np.clip(rh/rad*1.5,0,1)); Q.append(pp); d=d/rad*.485; UV.append(np.stack([.5+d[:,0]*math.cos(ro)-d[:,1]*math.sin(ro),.5+d[:,0]*math.sin(ro)+d[:,1]*math.cos(ro)],1))
        Q=np.concatenate(Q); UV=np.concatenate(UV); j=np.arange(11*(n+1)).reshape(11,n+1); f=np.stack([j[:-1,:-1],j[:-1,1:],j[1:,1:],j[1:,:-1]],-1).reshape(-1,4); f=f if e else f[:,::-1]; rb=np.concatenate([(bk[:-1]+bk[1:])/2>.5,np.zeros(9*n,bool)])
        for mk,mm in ((rb,0),(~rb,1)):
            ff=f[mk]
            if len(ff): b.add(Q@Rm.T+c,ff,UV[ff].reshape(-1,2),r_,mm)
b=B(); n=0; g_=.002; z0_,z1_=2.306,2.736; nc=int((z1_-z0_)/g_); top=np.full(nc,.268); rl=np.random.default_rng(23); logs_=0
while logs_<60:
    kind=int(rl.choice([1,2,4,5],p=[.22,.34,.30,.14])); rad=rl.uniform(.034,.046) if kind==1 else rl.uniform(.054,.078); pts,brk,pith=section(kind,rad,logs_+7); best=None
    for ph in rl.uniform(0,2*np.pi,30):
        p2=pts@np.array([[math.cos(ph),math.sin(ph)],[-math.sin(ph),math.cos(ph)]]); lo_,hi_=p2.min(0),p2.max(0); w_=int(math.ceil((hi_[1]-lo_[1])/g_))+1   # p2: (height, z)
        if w_>=nc: continue
        col=np.clip(((p2[:,1]-lo_[1])/g_).astype(int),0,w_-1); bot=np.full(w_,np.inf); tp=np.full(w_,-np.inf); np.minimum.at(bot,col,p2[:,0]); np.maximum.at(tp,col,p2[:,0]); ok_=np.isfinite(bot); bot=np.interp(np.arange(w_),np.flatnonzero(ok_),bot[ok_]); tp=np.interp(np.arange(w_),np.flatnonzero(ok_),tp[ok_])
        for s0 in range(0,nc-w_,3):
            seg=top[s0:s0+w_]; gap=seg-bot; h_=gap.max(); void=np.mean(h_-gap); at=np.flatnonzero(gap>h_-.0015); cz=-lo_[1]/g_; stable=(at.min()<cz-2) and (at.max()>cz+2)
            sc_=h_+tp.max()+1.5*void+(0 if stable else .05)
            if best is None or sc_<best[0]: best=(sc_,h_,s0,p2,brk,pith@np.array([[math.cos(ph),math.sin(ph)],[-math.sin(ph),math.cos(ph)]]),bot,tp,w_,-lo_[1])
    _,h_,s0,p2,brk_,pi2,bot,tp,w_,oz=best
    if h_+tp.max()>.685: break
    top[s0:s0+w_]=h_+tp+.0012; L_=rl.uniform(.35,.42); piece(b,np.array([4.845+rl.normal(0,.013),h_,z0_+s0*g_+oz]),L_,p2,brk_,pi2,rad,rl.normal(0,.012),rl.normal(0,.008),logs_+3); logs_+=1
print('firewood',logs_)
b2=b; b=B()
for z_ in (2.29,2.75): tube(b,[(4.62,.262,z_),(5.02,.262,z_)],.006)
for x_ in (4.68,4.98): tube(b,[(x_,.262,2.29),(x_,.262,2.75)],.006)
b.obj('rackrail',M['iron']); b=b2
for i in range(5): log(b,np.array([4.70+R.random()*.1,.262,2.05+i*.035]),R.uniform(.16,.26),R.uniform(.008,.014),yaw=R.normal(1.2,.5),seed=60+i)
b.obj('logpile',[M['bark'],M['endGrain'],M['split']],smooth=50)
def ember_mat(coal=False):
    s=N('coal' if coal else 'charlog'); g=s.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; nz=s.n('ShaderNodeSeparateXYZ',Vector=g.outputs['Normal']).outputs[2]; wn=s.n('ShaderNodeTexNoise',Vector=pos,Scale=22.,Detail=3.); wv=s.n('ShaderNodeVectorMath',{'operation':'SCALE'}); s.set(wv,0,wn.outputs['Color']); s.set(wv,'Scale',.022); ad=s.n('ShaderNodeVectorMath',{'operation':'ADD'}); s.set(ad,0,pos); s.set(ad,1,wv.outputs[0]); st=s.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'}); s.set(st,0,ad.outputs[0]); s.set(st,1,(1.,.32,1.))
    v=s.n('ShaderNodeTexVoronoi',{'feature':'DISTANCE_TO_EDGE'},Vector=st.outputs[0],Scale=44.,Randomness=1.); cr=s.ramp(v.outputs[0],.050,.0); n8=s.noise(pos,8.,3); n60=s.noise(pos,70.,5,.65); sp=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0])
    if coal: hot=s.ramp(sp.outputs[0],.62,.95); e=s.math('MULTIPLY',hot,s.math('ADD',.25,s.math('MULTIPLY',s.ramp(n60,.45,.7),.9))); ash=s.math('MULTIPLY',s.ramp(nz,-.1,.6),s.ramp(s.math('ADD',n60,s.math('MULTIPLY',sp.outputs[1],.25)),.45,.66))
    else: hot=s.math('MULTIPLY',s.ramp(n8,.50,.66),s.ramp(nz,.55,-.35)); e=s.math('MULTIPLY',s.math('ADD',cr,s.math('MULTIPLY',s.ramp(n60,.50,.74),.45)),hot); ash=s.math('MULTIPLY',s.ramp(nz,.15,.75),s.ramp(s.math('ADD',n60,s.math('MULTIPLY',s.math('SUBTRACT',n8,.5),.8)),.42,.60))
    p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.math('MULTIPLY',ash,s.math('SUBTRACT',1.,cr)),s.mix(n60,(.012,.011,.010),(.034,.030,.028)),(.36,.34,.32))); s.set(p,'Roughness',.95); s.set(p,'Specular IOR Level',.2); s.set(p,'Emission Color',s.mix(hot,(1,.085,.004),(1,.30,.022))); s.set(p,'Emission Strength',s.math('MULTIPLY',e,1.5*K)); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=1.,Distance=.007,Height=s.math('ADD',s.math('MULTIPLY',s.ramp(v.outputs[0],.0,.09),1.),s.math('MULTIPLY',n60,.35))).outputs[0]); return s.done(p.outputs[0])
M['char']=ember_mat(); b=B(); log(b,np.array([5.27,.385,1.58]),.60,.058,yaw=1.45,pitch=.03,seed=31,mi=(0,0)); log(b,np.array([5.42,.375,1.62]),.56,.052,yaw=1.68,pitch=-.03,seed=32,mi=(0,0)); log(b,np.array([5.34,.475,1.60]),.54,.050,yaw=1.32,pitch=.10,seed=33,split=True,mi=(0,0))
b.obj('fuel',M['char'],smooth=50); b=B()
for i in range(230): p=np.array([5.34+R.normal(0,.075),.275+abs(R.normal(0,.016)),1.6+R.normal(0,.15)]); slab(b,p,R.uniform(.012,.035,3),r=.004,n=(2,2,2),disp=.004,freq=40,seed=i,rnd=rc())
b.obj('coals',ember_mat(True),smooth=50); b=B(); 
g=60; u=np.linspace(-1,1,g); UU,VV=np.meshgrid(u,u,indexing='ij'); hgt=.258+.022*np.exp(-(UU**2+VV**2)*2.2)+.006*fbm(np.stack([UU.ravel()*6,VV.ravel()*6,0*UU.ravel()],1),5).reshape(g,g); P=np.stack([5.36+UU*.23,hgt,1.6+VV*.42],-1).reshape(-1,3); i=np.arange(g*g).reshape(g,g); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); b.add(P,f,np.zeros((f.size,2))); b.obj('ash',flat('ash',(.32,.30,.28),1.,bump=1.,bumps=120),smooth=180)
b=B()
for zc in (1.36,1.6,1.84): tube(b,[(5.14,.33,zc),(5.2,.325,zc),(5.5,.325,zc)],.009)
for zc in (1.32,1.88): tube(b,[(5.13,.26,zc),(5.13,.36,zc),(5.125,.50,zc)],.012); lathe(b,[(0,.0),(.02,.0),(.026,.018),(.016,.035),(0,.04)],(5.125,.50,zc),16)
tube(b,[(5.14,.33,1.3),(5.14,.33,1.9)],.009); b.obj('andiron',M['iron'])
# mantel: hewn beam
def beam_uv(row,off,ua,sz,span=.94,turn=None):
    """one weathered board of the photo per face, grain along ua; the sawn ends show a slice of it"""
    def f(q,w,sg):
        if w==ua: o_=[i for i in (0,1,2) if i!=w]; t_=min(o_,key=lambda i: sz[i]); l_=max(o_,key=lambda i: sz[i]); return np.stack([off*.6+.2+q[:,l_]/4.,1-(row%24+.5+q[:,t_]/.125*.9)/24],1)
        va=[i for i in (0,1,2) if i not in (w,ua)][0]; rw=(row+3*w+(5 if sg>0 else 0))%24; sc=sz[ua]/4.; return np.stack([off*(1-sc)+sc*(q[:,ua]/sz[ua]+.5),1-(rw+.5+q[:,va]/sz[va]*min(1.,sz[va]/.125)*span)/24],1)
    return f
def hew(p):
    """axe cuts in steps along the beam and a few long drying cracks"""
    p=p.copy(); c=p[:,2]/.14+1.2*vnoise(np.stack([p[:,2]*2.3,0*p[:,0],0*p[:,0]],1),5)+.5*p[:,1]/.115+40; i=np.floor(c); f=c-i; h=lambda k,s_: (np.sin(k*12.9898+s_*78.233)*43758.5453)%1; fr=np.clip((-p[:,0]-.10)/.05,0,1); un=np.clip((-p[:,1]-.03)/.025,0,1)
    d=.003*h(i,1)+(h(i,2)-.5)*.008*(f-.5)+(h(i,3)-.5)*.05*p[:,1]
    for z0,y0,L,dp in ((-.55,.016,.95,.012),(.30,-.014,1.2,.014),(.85,.022,.45,.009),(-.95,-.02,.35,.008)): e=np.clip(1-((p[:,2]-z0)/(L/2))**2,0,1); d=d+dp*e*np.exp(-((p[:,1]-y0-.006*np.sin(p[:,2]*7+z0*5))/.0025)**2)
    p[:,0]+=fr*d; p[:,1]+=un*(.003*h(i,4)+(h(i,5)-.5)*.008*(f-.5)); return p
b=B(); sz=(.31,.115,2.28); slab(b,(4.985,1.40,1.6),sz,r=.007,n=(24,46,260),disp=.0022,freq=14,grain=(3,3,.25),octv=6,warp=.007,warpf=1.8,taper=hew,uvmode=beam_uv(4,.13,2,sz),seed=9,rnd=(.5,.5,.5,1))
for zc,rw in ((.75,7),(2.45,12)):
    sz=(.215,.20,.115); q_=lambda p: np.stack([p[:,0],np.where((p[:,1]<0)&(p[:,0]<.02),p[:,1]+np.clip((.02-p[:,0])/.13,0,1)**1.7*.105*(-p[:,1]/.10),p[:,1]),p[:,2]],1); slab(b,(5.01,1.245,zc),sz,r=.007,n=(30,26,14),disp=.0028,freq=9,grain=(.4,3,3),octv=5,warp=.004,warpf=3,uvmode=beam_uv(rw,.61,0,sz),taper=q_,seed=int(zc*100),rnd=rc())
b.obj('mantel',M['hewn'],smooth=60)
# ---------------- rug: real pile
from PIL import Image
im=np.asarray(Image.open(S+J['mats'][26]['tex']).convert('RGB')).astype(np.float32)/255; im=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4); print('rug tex',im.shape)
kk=im.shape[1]/1400; hw=im.shape[1]//2; a0,p0=87*kk,84.85*kk; p1=(hw-a0)/7.5; X=np.arange(hw); n_=np.floor((X-a0)/p1+.5); u_=(X-a0)/p1-n_; n_=np.where((n_>=7)&(u_>0),n_-2,n_); src=np.clip(np.where(X<a0,X,a0+(n_+u_)*p0),0,hw-1).astype(int)   # 16 rosettes at one even step instead of two colliding in the middle
for y0,y1 in ((41,127),(836,921)): s_=slice(round(y0*kk),round(y1*kk)); im[s_]=np.concatenate([im[s_][:,src],im[s_][:,::-1][:,src][:,::-1]],1)
rx0,rx1,rz0,rz1=1.18,4.48,1.35,3.65; b=B(); slab(b,(2.83,.004,2.5),(3.30,.007,2.30),r=.002,n=(60,1,50),warp=.002,warpf=1.5,rnd=rc()); b.obj('rugbase',flat('rugbase',(.05,.025,.018),1.))
if a.rug:
    n=a.rug; px=R.uniform(rx0+.004,rx1-.004,n); pz=R.uniform(rz0+.004,rz1-.004,n); uu=(px-rx0)/3.3; vv=(pz-rz0)/2.3; ih,iw=im.shape[:2]; col=im[np.clip((vv*ih).astype(int),0,ih-1),np.clip((uu*iw).astype(int),0,iw-1)]
    q=np.stack([px,0*px,pz],1); wear=.5+.5*fbm(q*1.1,71,4); abr=vnoise(np.stack([0*px,0*px,pz*7],1),5); g=col.mean(1,keepdims=True); col=g+(col-g)*.86; col=col*(.80+.34*wear)[:,None]*(1+.10*abr)[:,None]*(1+R.normal(0,.13,n))[:,None]; col=np.clip(col*np.array([.92,.93,.98])+.005*wear[:,None],.004,.75)
    ln=.0085*(.62+.42*wear)*(1+R.normal(0,.12,n)); lean=.0035*np.stack([vnoise(q*3.1,6)+.8*vnoise(q*22,8),vnoise(q*2.7,7)+.8*vnoise(q*22,9)],1)+R.normal(0,.0016,(n,2)); base=np.stack([px,-pz,np.full(n,.006)],1); mid=base+np.c_[lean[:,0]*.4,-lean[:,1]*.4,ln*.6]; tip=base+np.c_[lean[:,0],-lean[:,1],ln]
    hc=bpy.data.hair_curves.new('pile'); hc.add_curves([3]*n); hc.attributes['position'].data.foreach_set('vector',np.stack([base,mid,tip],1).astype(np.float32).ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.float32([.00125,.0012,.0007]),n)); ca=hc.attributes.new('tuft','FLOAT_COLOR','CURVE'); ca.data.foreach_set('color',np.c_[col,np.ones(n)].astype(np.float32).ravel())
    s=N('wool'); at=s.n('ShaderNodeAttribute',{'attribute_name':'tuft'}); hi=s.n('ShaderNodeHairInfo').outputs['Intercept']; p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.ramp(hi,0.,.8,.55,0.),at.outputs[0],(.01,.006,.005))); s.set(p,'Roughness',.85); s.set(p,'Sheen Weight',.25); hc.materials.append(s.done(p.outputs[0])); ho=bpy.data.objects.new('pile',hc); sc.collection.objects.link(ho)
    # fringe
    fr=[]
    for ex,sg in ((rx0,-1),(rx1,1)):     # knotted tassels, combed by feet
        for zz in np.arange(rz0+.012,rz1-.01,.0135):
            if R.random()<.035: continue
            L=.060+R.normal(0,.008); an=R.normal(0,.20)+.25*vnoise(np.array([[ex,0,zz*3]]),3)[0]; ln_=R.uniform(.35,1.)
            for j in range(13):
                ph_=2*np.pi*j/13; sp_=R.normal(0,.0042); l_=L*R.uniform(.82,1.08); pts=[]
                for t in (0,.12,.2,.45,.72,1.): rad=(.0022 if t<.15 else .0028+.0035*(t-.2)); pts.append([ex+sg*l_*t*math.cos(an),.0045+(.0045*math.sin(ph_)*.6+.004*(1-t)+(.003 if abs(t-.12)<.02 else 0))*(1 if t<.9 else .5),zz+l_*t*math.sin(an)+rad*math.cos(ph_)+sp_*t*t*ln_])
                fr.append(pts)
    fr=np.array(fr); hc=bpy.data.hair_curves.new('fringe'); hc.add_curves([6]*len(fr)); w=np.stack([fr[...,0],-fr[...,2],fr[...,1]],-1); hc.attributes['position'].data.foreach_set('vector',w.astype(np.float32).ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.full(len(fr)*6,.00085,np.float32)); hc.materials.append(flat('fringe',(.46,.38,.27),.95)); ho=bpy.data.objects.new('fringe',hc); sc.collection.objects.link(ho)
print('rug',round(time.time()-T0,1))
# ---------------- wicker basket, woven for real, with a wool blanket stuffed in
b=B(); cx,cz=2.0,1.25; ns=26
prof=lambda y: .178+.045*np.sin(min(y/.30,1)*1.5)
for i in range(ns): th=2*np.pi*i/ns; tube(b,[((cx+prof(y)*math.cos(th)),y+.004,cz+prof(y)*math.sin(th)) for y in np.linspace(0,.31,14)],.0036,8,rc())
rows=30
for j in range(rows):
    y=.012+j*.0099; t=np.linspace(0,2*np.pi,ns*8+1); amp=.0055; rr=prof(y)+amp*np.cos(t*ns/2+(np.pi if j%2 else 0))*1.0; tube(b,np.stack([cx+rr*np.cos(t),y+.0012*np.sin(t*9+j),cz+rr*np.sin(t)],1),.0047,8,rc())
t=np.linspace(0,2*np.pi,400)
for q in (0,2.1,4.2): tube(b,np.stack([cx+(prof(.3)+.007*np.cos(t*22+q))*np.cos(t),.312+.007*np.sin(t*22+q),cz+(prof(.3)+.007*np.cos(t*22+q))*np.sin(t)],1),.0052,8,rc())
b.obj('basket',M['wicker'],smooth=180)
g=150; u=np.linspace(-1,1,g); UU,VV=np.meshgrid(u,u,indexing='ij'); q=np.stack([UU.ravel()*2.2,VV.ravel()*2.2,0*UU.ravel()],1); rr=np.hypot(UU,VV); hgt=.36-.10*rr**3+.055*fbm(q,41,4).reshape(g,g)+.035*np.abs(np.sin(UU*5+2*vnoise(q,3).reshape(g,g)))-.0; P=np.stack([cx+UU*.205*np.sqrt(1-.5*VV**2),hgt,cz+VV*.205*np.sqrt(1-.5*UU**2)],-1).reshape(-1,3); i=np.arange(g*g).reshape(g,g); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); uv=np.stack([UU.ravel()*.9,VV.ravel()*.9],1); b=B(); b.add(P,f,uv[f].reshape(-1,2),rc()); b.obj('basketwool',M['blanket'],smooth=180)
# ---------------- signs of life
def mug(b,c,r=.040,h=.092,rnd=None):
    lathe(b,[(0,0),(r*.9,0),(r,.006),(r*1.02,h*.5),(r*1.0,h),(r*.95,h+.002),(r*.90,h-.004),(r*.90,.012),(0,.010)],c,64,rnd or rc()); t=np.linspace(-1.25,1.25,14); tube(b,[(c[0]+math.cos(.6)*(r+.028*math.cos(x)-.002),c[1]+h*.5+.030*math.sin(x),c[2]+math.sin(.6)*(r+.028*math.cos(x)-.002)) for x in t],.0052,12)
b=B(); mug(b,(4.72,.252,1.88)); b.obj('mug2',M['ceramic'],smooth=50); b=B(); lathe(b,[(0,0),(.0355,0)],(4.72,.252+.070,1.88),48); b.obj('tea2',M['tea'])
b=B()                                     # matchbox, spilled matches, a few books lying on the mantel, a closed book on the hearth
slab(b,(4.93,1.470,2.52),(.036,.015,.056),r=.001,n=(2,2,2),rot=np.array(Matrix.Rotation(.4,3,'Y')),rnd=rc()); b.obj('matchbox',flat('matchbox',(.36,.09,.05),.7))
b=B()
for i in range(4): an=R.random()*3; tube(b,[(4.90+R.random()*.03,1.4605,2.44+i*.012),(4.90+.045*math.cos(an),1.4605,2.44+i*.012+.045*math.sin(an))],.0011,6)
b.obj('matches',flat('match',(.62,.48,.30),.9))
cols=[(.10,.028,.020),(.030,.045,.030),(.040,.045,.075),(.16,.11,.055)]
def book(c,sz,yaw,col,seed):
    ro=np.array(Matrix.Rotation(yaw,3,'Y')); b=B(); w,h,d=sz
    for sy in (-1,1): slab(b,np.array(c)+ro@np.array([0,sy*(h/2-.0015),0]),(w,.003,d),r=.0012,n=(10,1,14),rot=ro,warp=.0008,seed=seed,rnd=rc())
    slab(b,np.array(c)+ro@np.array([-w/2+.002,0,0]),(.004,h,d),r=.002,n=(1,6,14),rot=ro,rnd=rc()); s=N('cover%d'%seed); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n=s.noise(pos,24,5,.6); e=s.n('ShaderNodeBevel',{'samples':4},Radius=.003); dt=s.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'}); s.set(dt,0,e.outputs[0]); s.set(dt,1,s.n('ShaderNodeNewGeometry').outputs['Normal']); w_=s.ramp(dt.outputs['Value'],.98,.8); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.math('MULTIPLY',w_,.6),s.mix(s.ramp(n,.4,.75,0,.5),tuple(col),tuple(v*.45 for v in col)),(.34,.27,.18))); s.set(p,'Roughness',.72); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.3,Distance=.001,Height=s.noise(pos,1100,2)).outputs[0]); b.obj('cover',s.done(p.outputs[0])); b=B(); slab(b,np.array(c)+ro@np.array([.002,0,0]),(w-.008,h-.006,d-.008),r=.001,n=(2,30,2),rot=ro,disp=.0006,freq=1,grain=(1,900,1)); b.obj('pages',M['paper'])
book((4.70,.270,2.18-.62),(.135,.034,.20),.35,cols[0],1); book((4.97,1.475,1.36),(.13,.030,.19),.12,cols[1],2); book((4.965,1.503,1.365),(.12,.026,.18),-.22,cols[2],3)
def shelf_books():
    s=N('bookcloth'); at=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]; pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n=s.noise(pos,26,6,.65); e=s.n('ShaderNodeBevel',{'samples':4},Radius=.0035); dt=s.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'}); s.set(dt,0,e.outputs[0]); s.set(dt,1,s.n('ShaderNodeNewGeometry').outputs['Normal']); w_=s.math('MULTIPLY',s.ramp(dt.outputs['Value'],.985,.80),.55)
    p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(w_,s.mix(s.ramp(n,.38,.72,0,.6),at,s.mix(1.,at,(.42,.37,.32),'MULTIPLY')),(.33,.26,.17))); s.set(p,'Roughness',s.math('ADD',.45,s.math('MULTIPLY',n,.4))); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.35,Distance=.001,Height=s.noise(pos,1200,2)).outputs[0]); cm=s.done(p.outputs[0])
    pal=np.array([(.085,.022,.018),(.030,.046,.030),(.028,.036,.062),(.15,.10,.052),(.050,.032,.022),(.20,.165,.115),(.095,.050,.022),(.040,.044,.046),(.12,.035,.022),(.060,.060,.035)]); cb,pb,gb=B(),B(),B(); r_=np.random.default_rng(77)
    def one(c,sz,ang,col,seed):   # c: middle of the foot of the spine edge; stands upright, spine to the room
        w,h,d=sz; ro=np.array(Matrix.Rotation(ang,3,'Z')); off=lambda v: np.array(c)+ro@np.array(v,float); cl=tuple(col)+(1,)
        for sg in (-1,1): slab(cb,off((sg*(w/2-.0013),h/2,-d/2)),(.0026,h,d),r=.0011,n=(1,12,8),rot=ro,warp=.0006,seed=seed,rnd=cl)
        t=np.linspace(-1,1,9); P=[]; 
        for y in np.linspace(0,h,16): P+= [off((w/2*tt,y,.0055*math.sqrt(max(1-tt*tt,0))+.0007*vnoise(np.array([[tt*2,y*30,seed]]),seed)[0]+(.0012 if min(abs(y-h*k) for k in (.2,.36,.68,.84))<h*.013 else 0))) for tt in t]
        P=np.array(P); i=np.arange(16*9).reshape(16,9); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); cb.add(P,f,np.zeros((f.size,2)),cl)
        slab(pb,off((0,h/2,-d/2-.001)),(w-.005,h-.007,d-.006),r=.001,n=(6,2,2),rot=ro,disp=.0005,freq=1,grain=(900,1,1),rnd=rc())
        if r_.random()<.55:       # worn gilt title lines
            for k in ((.62,.55,.585) if r_.random()<.6 else (.8,.77,.24,.21)): ww=w*r_.uniform(.35,.6); gs=[off((x_,h*k+q,.0062)) for q in (0,.0016) for x_ in (-ww/2,ww/2)]; gb.add(np.array(gs),np.array([[0,1,3,2]]),np.zeros((4,2)),cl)
    k=0
    for y,x0,x1,gap in ((.45,.42,1.88,.12),(.80,.36,1.62,.08),(1.15,.38,1.90,.10),(1.50,.36,1.52,.1),(1.85,.40,1.86,.12)):
        x=x0
        while x<x1-.02:
            w=r_.uniform(.014,.046); h=min(r_.uniform(.17,.255),.285); d=h*r_.uniform(.62,.74); lean=r_.normal(0,.012); 
            if r_.random()<gap*.45: x+=r_.uniform(.015,.05); lean=r_.uniform(.06,.16)
            col=pal[r_.integers(len(pal))]*r_.uniform(.7,1.35); one((x+w/2+abs(math.sin(lean))*h/2*0,y+.001+abs(math.sin(lean))*w/2,.255+r_.normal(0,.007)),(w,h,d),lean,col,k); x+=w+.0012+abs(math.sin(lean))*h*.55; k+=1
        yy=y+.001
        if x1<1.7:      # a lying stack at the free end
            for j in range(3): sz=(r_.uniform(.15,.17),r_.uniform(.018,.034),r_.uniform(.20,.23)); book((1.80,yy+sz[1]/2,.155),(sz[2]*.8,sz[1],sz[2]*.9),1.57+r_.normal(0,.10),pal[r_.integers(len(pal))],900+k); yy+=sz[1]+.0008; k+=1
    cb.obj('shelfcovers',cm,smooth=40); pb.obj('shelfpages',M['paper'],smooth=40); gb.obj('gilt',flat('gilt',(.60,.44,.18),.38,1.),smooth=0,weld=False); print('books',k)
shelf_books()
# reading glasses on the hearth book
b=B(); gc=np.array([4.70,.292,1.55])
for sg in (-1,1): t=np.linspace(0,2*np.pi,40); tube(b,np.stack([gc[0]+.021*np.cos(t),gc[1]+.018+.018*np.sin(t),np.full(40,gc[2]+sg*.030)+.022*0],1)[:, [0,1,2]]*1.0,.0011,8) if False else tube(b,np.stack([np.full(40,gc[0]),gc[1]+.017+.0165*np.sin(t),gc[2]+sg*.029+.022*np.cos(t)],1),.0011,8); tube(b,[(gc[0],gc[1]+.022,gc[2]+sg*.051),(gc[0]+.06,gc[1]+.016,gc[2]+sg*.054),(gc[0]+.115,gc[1]+.004,gc[2]+sg*.050)],.0011,8)
tube(b,[(gc[0],gc[1]+.022,gc[2]-.008),(gc[0],gc[1]+.026,gc[2]),(gc[0],gc[1]+.022,gc[2]+.008)],.0011,8); b.obj('glasses',M['iron'],smooth=180)
# wood chips, ash specks and bark crumbs in front of the fire
b=B()
for i in range(260): 
    if R.random()<.7: p=(4.60+R.beta(2,2)*.44,.2535,1.1+R.random()*1.6)
    else: p=(4.30+R.random()*.24,.004,1.2+R.random()*1.5)
    s_=R.uniform(.0015,.007)*np.array([1.,.35,R.uniform(1,3.2)]); slab(b,p,s_,r=.0006,n=(1,1,1),rot=np.array(Matrix.Rotation(R.random()*6.3,3,'Y')),rnd=rc())
b.obj('chips',M['bark'])
# ---------------- window: old glass, frost, snow, a wood outside
b=B(); k=0; norm=lambda sz: (lambda q,w,sg: np.stack([q[:,0]/sz[0]+.5,q[:,1]/sz[1]+.5],1))
for x0,x1 in ((2.146,2.575),(2.592,3.008),(3.025,3.454)):
    for y0,y1 in ((.716,1.136),(1.154,1.549),(1.591,1.986),(2.004,2.424)):
        sz=(x1-x0,y1-y0,.003); ro=np.array(Matrix.Rotation(R.normal(0,.0065),3,'X')@Matrix.Rotation(R.normal(0,.0065),3,'Y')); slab(b,((x0+x1)/2,(y0+y1)/2,-.121+R.normal(0,.0006)),sz,r=.0005,n=(14,14,1),warp=.0011,warpf=4.5,seed=700+k,rnd=rc(),rot=ro,uvmode=norm(sz)); k+=1
s=N('glass'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; g_=s.n('ShaderNodeBsdfGlass',Color=(.95,.98,.97,1),Roughness=0.,IOR=1.45); tr=s.n('ShaderNodeBsdfTransparent',Color=(.93,.965,.955,1)); lp=s.n('ShaderNodeLightPath'); mx=s.n('ShaderNodeMixShader'); s.set(mx,0,s.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray'])); s.set(mx,1,g_.outputs[0]); s.set(mx,2,tr.outputs[0])
uvs_=s.n('ShaderNodeSeparateXYZ',Vector=s.n('ShaderNodeUVMap').outputs[0]); ux,uy=uvs_.outputs[0],uvs_.outputs[1]; ex=s.math('MINIMUM',ux,s.math('SUBTRACT',1.,ux)); ed=s.math('ADD',s.math('MULTIPLY',uy,.62),s.math('MULTIPLY',ex,.32)); hgt=s.n('ShaderNodeSeparateXYZ',Vector=pos).outputs[2]; low=s.ramp(hgt,2.3,.75); rs=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]).outputs[0]
reach=s.math('MULTIPLY',s.math('ADD',.035,s.math('MULTIPLY',low,.10)),s.math('ADD',.10,s.math('MULTIPLY',rs,1.5))); nn1=s.noise(pos,16.,5,.65); fr=s.ramp(s.math('ADD',ed,s.math('ADD',s.math('MULTIPLY',s.math('SUBTRACT',nn1,.5),.17),s.math('MULTIPLY',s.math('SUBTRACT',s.noise(pos,5.,3),.5),.16))),s.math('ADD',reach,.012),s.math('SUBTRACT',reach,.012)); vf=s.n('ShaderNodeTexVoronoi',{'feature':'F1'},Vector=pos,Scale=230.,Randomness=1.); fern=s.math('MULTIPLY',s.ramp(s.noise(pos,120.,6,.75,1.5),.35,.65),s.ramp(vf.outputs[0],.75,.1)); fa=s.math('MULTIPLY',fr,s.math('ADD',.12,s.math('MULTIPLY',fern,.80)))
ft=s.n('ShaderNodeBsdfTranslucent',Color=(.80,.84,.88,1)); fd=s.n('ShaderNodeBsdfDiffuse',Color=(.62,.65,.68,1)); fm=s.n('ShaderNodeMixShader'); s.set(fm,0,.20); s.set(fm,1,ft.outputs[0]); s.set(fm,2,fd.outputs[0]); fin=s.n('ShaderNodeMixShader'); s.set(fin,0,fa); s.set(fin,1,mx.outputs[0]); s.set(fin,2,fm.outputs[0]); b.obj('pane',s.done(fin.outputs[0]),smooth=180)
def snow_mat():
    s=N('snow'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n1=s.noise(pos,28.,4,.55); n2=s.noise(pos,420.,4,.7); n3=s.noise(pos,1500.,2,.6); h_=s.math('ADD',s.math('MULTIPLY',n1,1.),s.math('ADD',s.math('MULTIPLY',n2,.34),s.math('MULTIPLY',n3,.12))); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.ramp(n2,.35,.7),(.62,.66,.72),(.86,.88,.90))); s.set(p,'Roughness',.8); s.set(p,'Subsurface Weight',.25); s.set(p,'Subsurface Radius',(.010,.012,.014)); s.set(p,'Subsurface Scale',1.); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.9,Distance=.006,Height=h_).outputs[0]); return s.done(p.outputs[0])
snow=snow_mat()
def drift(x0,x1,z0,z1,y,h,seed,m=None,n=(90,24)):
    uu=np.linspace(0,1,n[0]); vv=np.linspace(0,1,n[1]); UU,VV=np.meshgrid(uu,vv,indexing='ij'); X=x0+(x1-x0)*UU; Z=z0+(z1-z0)*VV; e=np.clip(np.minimum(np.minimum(UU,1-UU)*n[0]/9,1),0,1)*np.sqrt(np.clip(1-(2*VV-1)**2,0,1)); q=np.stack([X.ravel()*4,Z.ravel()*4,0*X.ravel()+seed],1); Y=y+h*e**.6*(.70+.60*fbm(q*np.array([1,1.6,1]),seed,5).reshape(X.shape)+.05*fbm(q*9,seed+3,3).reshape(X.shape)); i=np.arange(X.size).reshape(X.shape); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); b=B(); b.add(np.stack([X,Y,Z],-1).reshape(-1,3),f,np.zeros((f.size,2))); return b.obj('drift',m or snow,smooth=180)
drift(2.12,3.48,-.40,-.128,.712,.088,3,n=(260,60))
for yy in (1.158,1.60,2.008):
    for i in range(3): drift(2.16+i*.433,2.57+i*.433,-.152,-.139,yy-.001,.016+.008*R.random(),20+i,n=(110,14))
g=160; uu=np.linspace(-1,1,g); UU,VV=np.meshgrid(uu,uu,indexing='ij'); X=2.8+UU*30; Z=-.9-(VV+1)*24; q=np.stack([X.ravel()*.16,Z.ravel()*.16,0*X.ravel()],1); Y=-.35+.9*fbm(q,51,5).reshape(g,g)+np.clip(-Z-10,0,99)*.10; i=np.arange(g*g).reshape(g,g); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); b=B(); b.add(np.stack([X,Y,Z],-1).reshape(-1,3),f,np.zeros((f.size,2))); b.obj('ground',snow,smooth=180)
def gy(x,z): return float(np.interp(0,[0,1],[0,0]))-.35+.9*float(fbm(np.array([[x*.16,z*.16,0]]),51,5)[0])+max(-z-10,0)*.10
def foggy(m,scale=220.):
    t=m.node_tree; out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=out.inputs[0].links[0].from_socket; cam=t.nodes.new('ShaderNodeCameraData'); d=t.nodes.new('ShaderNodeMath'); d.operation='DIVIDE'; t.links.new(cam.outputs['View Distance'],d.inputs[0]); d.inputs[1].default_value=-scale; e=t.nodes.new('ShaderNodeMath'); e.operation='EXPONENT'; t.links.new(d.outputs[0],e.inputs[0]); i=t.nodes.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1.; t.links.new(e.outputs[0],i.inputs[1]); em=t.nodes.new('ShaderNodeEmission'); em.label='FOG'; em.inputs['Color'].default_value=(.042,.047,.054,1); em.inputs['Strength'].default_value=SKY*K; mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(i.outputs[0],mx.inputs[0]); t.links.new(src,mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0]); return m
def needle_mat(name,cols):
    s=N(name); rn=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(rn.outputs[0],cols[0],cols[1])); s.set(p,'Roughness',.6); s.set(p,'Specular IOR Level',.25); return foggy(s.done(p.outputs[0]))
snowOut=foggy(flat('snowOut',(.78,.80,.84),.75,bump=.6,bumps=55)); needM=needle_mat('needles',((.014,.026,.016),(.034,.050,.026))); barkM=foggy(flat('firbark',(.055,.042,.034),.95,bump=1.,bumps=60)); bpy.data.objects['ground'].data.materials.clear(); bpy.data.objects['ground'].data.materials.append(snowOut)
def fir(name,seed,h=7.):
    """trunk, whorls of drooping boughs, side twigs, needles one by one; snow lies as lumps on top of the boughs"""
    r_=np.random.default_rng(seed); b=B(); lean=r_.normal(0,.022,2); wob=lambda y: np.stack([lean[0]*y+.03*np.sin(y*1.3+seed),0*y,lean[1]*y+.03*np.sin(y*1.1+seed*2)],-1)
    ys=np.linspace(0,h,14); b2=B(); tube(b2,wob(ys)+np.stack([0*ys,ys,0*ys],1),np.linspace(.085,.010,14),9); TB=[];TD=[];TL=[]; SV=[];SF=[];sn=0
    y=.35
    while y<h-.12:
        t=y/h
        if r_.random()<.10: y+=.16; continue
        Lm=1.55*(1-t)**.80+.07; nb=int(r_.integers(9,13)-(2 if t>.85 else 0))
        for k in range(nb):
            an=2*np.pi*(k+r_.random()*.8)/nb+y*3.1; l=Lm*np.clip(r_.normal(1.,.2),.45,1.35); dr=-.10-.34*(1-t)+r_.normal(0,.06); d=np.array([math.cos(an),0,math.sin(an)]); sd=np.array([-math.sin(an),0,math.cos(an)]); cv=r_.normal(0,.10)
            P_=lambda q: np.array([0,y,0])+wob(np.array([y]))[0]+np.outer(q*l,d)+np.outer((q*l)**2*cv,sd)+np.outer(dr*l*q*(1-.45*q)*1.25+.16*l*q**3,[0,1,0])
            m=max(3,int(l/.062)); q=(np.arange(m)+.6)/m; q=q[q>.10]; bp=P_(q); w_=(.07+.30*np.sin(np.pi*np.clip(q*.80+.20,0,1))**.9*min(l,1.2)**.6)
            for sg in (-1,1):
                tl=w_*r_.uniform(.7,1.25,len(q)); dd=d*.62+sd*sg*.78+np.array([0,-.16,0])+r_.normal(0,.12,(len(q),3)); dd/=np.linalg.norm(dd,axis=1,keepdims=True); TB.append(bp); TD.append(dd); TL.append(tl)
            TB.append(P_(np.array([.80]))); TD.append(d[None]+np.array([[0,-.02,0]])); TL.append(np.array([.22*l+.05]))
            if r_.random()<.88 and l>.18:   # snow: lumps along the bough, wider than thick, broken where it slid off
                ms=max(5,int(l/.045)); qs=np.linspace(.12,1.02,ms); c_=P_(qs); nz_=vnoise(np.stack([qs*l*7,np.full(ms,an*3),np.full(ms,y*5)],1),seed)+.35*vnoise(np.stack([qs*l*19,np.full(ms,an*5),np.full(ms,y*9)],1),seed+1); on=np.clip((nz_+.42)*2.6,0,1); wd=(.030+.26*np.interp(qs,q,w_))*on*r_.uniform(.6,1.1); hg=(.014+.050*on*r_.uniform(.5,1.2))*on; cs=np.linspace(-1,1,7)
                V=c_[:,None]+np.outer(wd,cs)[...,None]*sd+((hg[:,None]*np.sqrt(np.clip(1-cs**2,0,1))[None]+.008*on[:,None]-.35*np.abs(np.outer(wd,cs))*.55)*(1+.35*r_.normal(0,1,(ms,7))*0+.35*vnoise(np.stack([np.repeat(qs*l*24,7),np.tile(cs*2.2,ms),np.full(ms*7,an*7)],1),seed+2).reshape(ms,7)))[...,None]*np.array([0,1,0]); i=np.arange(ms*7).reshape(ms,7); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); keepf=(np.minimum(on[:-1],on[1:])>.04).repeat(6); SV.append(V.reshape(-1,3)); SF.append(f[keepf]+sn); sn+=ms*7
        y+=(.13+.10*(1-t))*r_.uniform(.8,1.25)
    TB,TD,TL=np.concatenate(TB),np.concatenate(TD),np.concatenate(TL); cnt=np.maximum(2,(TL/.0125).astype(int)); id_=np.repeat(np.arange(len(TB)),cnt); s_=(np.arange(len(id_))-np.repeat(np.cumsum(cnt)-cnt,cnt)+.5)/np.repeat(cnt,cnt); base=TB[id_]+TD[id_]*(TL[id_]*s_)[:,None]-np.stack([0*s_,.10*TL[id_]*s_**2,0*s_],1); up=np.array([0,1.,0]); sd=np.cross(TD[id_],up); sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-6; ph_=r_.uniform(-.5,np.pi+.5,len(id_)); out=sd*np.cos(ph_)[:,None]+up*(np.sin(ph_)*.55-.05)[:,None]; nd=TD[id_]*.62+out*.80; nd/=np.linalg.norm(nd,axis=1,keepdims=True); nl=r_.uniform(.022,.036,len(id_))*(1.15-.4*s_); ws=np.cross(nd,r_.normal(0,1,(len(id_),3))); ws/=np.linalg.norm(ws,axis=1,keepdims=True)+1e-6; ws*=.0021
    tip=base+nd*nl[:,None]; V=np.stack([base-ws,base+ws,tip+ws*.35,tip-ws*.35],1).reshape(-1,3); F=np.arange(len(V)).reshape(-1,4); o1=None
    me=B(); me.add(V,F,np.zeros((F.size,2))); cl=np.repeat(r_.random((len(TB),4)),cnt,0); me.c=[cl.astype(np.float32)]; tw=np.stack([TB-np.array([0,.003,0]),TB+np.array([0,.003,0]),TB+TD*TL[:,None]*.95-np.stack([0*TL,.08*TL-.001,0*TL],1),TB+TD*TL[:,None]*.95-np.stack([0*TL,.08*TL+.001,0*TL],1)],1).reshape(-1,3); me.add(tw,np.arange(len(tw)).reshape(-1,4),np.zeros((len(tw),2)),(.5,.5,.5,1),1)
    a_=me.obj(name+'n',[needM,barkM],smooth=0,weld=False); c_=b2.obj(name+'t',barkM,smooth=60); SV,SF=np.concatenate(SV),np.concatenate(SF); sb=B(); sb.add(SV,SF,np.zeros((SF.size,2))); d_=sb.obj(name+'s',snowOut,smooth=180); return [a_,c_,d_]
protos=[fir('fir%d'%i,i,7.*(1-.06*i)) for i in range(5)]; print('needles',[len(o[0].data.polygons) for o in protos],round(time.time()-T0,1))
for pr in protos:
    for o in pr: o.location=(0,300,0)
R2=np.random.default_rng(5); pts=[]; tries=0
while len(pts)<120 and tries<40000:
    tries+=1; x,z=2.8+R2.uniform(-30,30),-R2.uniform(8.,46)
    if abs(x-2.8)<abs(z)*.95+3 and all((x-p[0])**2+(z-p[1])**2>(1.7+R2.random()*1.6)**2 for p in pts) and not(-12.5<z and 1.0<x<4.2): pts.append((x,z))
for x,z in pts:
    pr=protos[R2.integers(5)]; s_=R2.uniform(.45,1.25); rot=(R2.normal(0,.022),R2.normal(0,.022),R2.random()*6.3); sz=s_*R2.uniform(.92,1.18); loc=bl((x,gy(x,z)-.12,z))
    for q in pr: o=bpy.data.objects.new('f',q.data); o.scale=(s_,s_,sz); o.rotation_euler=rot; o.location=loc; sc.collection.objects.link(o)
# ---------------- light groups
flameM=emit('flame',(1.,.42,.11),1.); LG={'fire':[],'lamp':[],'candle':[],'sky':[]}
def pointl(name,p,col,W_,rad,grp,vis=False):
    l=bpy.data.lights.new(name,'POINT'); l.color=col; l.energy=W_*K; l.shadow_soft_size=rad; o=bpy.data.objects.new(name,l); o.location=bl(p); sc.collection.objects.link(o); o.visible_camera=False; LG[grp].append(o); return o
FC=(1.,.40,.115)
PW=34.
if a.flame:   # the flame itself is the lamp: lights sit where the simulated fire is bright
    ff=np.load(a.flame); fS=ff['S'].astype(np.float32); fT=ff['T'].astype(np.float32); KT=950+950*np.clip(fT,0,1); q=1/KT-1/1900.; J3=np.stack([np.exp(-14388/.610*q),.36*np.exp(-14388/.549*q),.068*np.exp(-14388/.465*q)],-1)*fS[...,None]; hh=float(ff['h']); tot=J3.sum((0,1,2)); print('flame colour',(tot/tot[0]).round(3)); np.save(a.out+'_flamescale.npy',PW/(4*np.pi)/(tot[0]*hh**3))
    e=J3[...,0]; bs=np.array(e.shape); cell=int(round(.08/hh)); 
    for ix in range(0,bs[0],cell):
        for iy in range(0,bs[1],cell):
            for iz in range(0,bs[2],cell):
                blk=e[ix:ix+cell,iy:iy+cell,iz:iz+cell]; m_=blk.sum()/tot[0]
                if m_<.004: continue
                g_=np.stack(np.meshgrid(*[np.arange(t) for t in blk.shape],indexing='ij'),-1); c_=(g_*blk[...,None]).sum((0,1,2))/blk.sum()+np.array([ix,iy,iz])+.5; pointl('fire',ff['lo']+c_*hh,tuple(tot/tot[0]),PW*m_,.028,'fire')
    print('fire lights',len(LG['fire']))
else:
    for p,w,r in (((5.26,.50,1.52),9.,.085),((5.30,.66,1.62),10.,.09),((5.30,.84,1.58),5.,.07),((5.24,.46,1.74),6.,.07),((5.28,.33,1.60),4.,.10)): pointl('fire',p,FC,w,r,'fire')
pointl('bulb',(.78,1.56,1.12),(1.,.60,.29),4.,.10,'lamp')
glow=pointl('shadeglow',(.78,1.57,1.12),(1.,.50,.20),3.0,.20,'lamp')     # what the linen shade lets through, as one soft ball of light
oil=pointl('oil',(3.895,.86,4.126),(1.,.52,.22),.9,.022,'lamp')          # the small oil lamp on the table beside the reader
def candle(p,e=.16):
    b=B(); lathe(b,[(0,0),(.0032,.004),(.0046,.011),(.0036,.021),(.0014,.031),(0,.036)],p,20); s=N('cf'); y=s.n('ShaderNodeSeparateXYZ',Vector=s.n('ShaderNodeNewGeometry').outputs['Position']).outputs[2]; k=s.ramp(y,p[1]+.001,p[1]+.009); s_=s.n('ShaderNodeEmission',Color=s.mix(k,(.10,.12,.55),(1.,.45,.11)),Strength=s.math('ADD',.5*K,s.math('MULTIPLY',k,8.*K))); o=b.obj('cflame',s.done(s_.outputs[0]),smooth=180); o.visible_diffuse=False; o.visible_shadow=False; LG['candle'].append(o); pointl('cl',(p[0],p[1]+.018,p[2]),(1.,.36,.085),e,.010,'candle')
b=B()
for (cx_,cy_,cz_,cr_,nd_) in ((4.970,1.832,.820,.012,5),(4.970,1.742,1.020,.012,4),(2.650,.862,.060,.032,7)):
    for j in range(nd_): an=R.random()*6.28; L_=R.uniform(.015,.065 if cr_>.02 else .05); t_=np.linspace(0,1,9); w_=R.uniform(.0016,.0030)*(1.3 if cr_>.02 else 1); tube(b,[(cx_+math.cos(an+.06*math.sin(q*4))*(cr_-.0004),cy_+.001-L_*q,cz_+math.sin(an+.06*math.sin(q*4))*(cr_-.0004)) for q in t_],w_*np.array([.75,1,.95,.8,.75,.75,.85,1.15,.5]),8)
b.obj('drips',M['wax'],smooth=180)
b=B(); lathe(b,[(0,0),(.050,0),(.058,.010),(.055,.012),(.046,.004),(.034,.005),(.034,.022),(0,.022)],(2.65,.720,.06)); b.obj('dish',M['brass'],smooth=50)
for p,e_ in (((4.971,1.838,.82),.16),((4.971,1.748,1.02),.16),((2.65,.868,.06),.05)): candle(p,e_)
sun=bpy.data.lights.new('moon','SUN'); sun.color=(.78,.86,1.); sun.energy=.004*K; sun.angle=.30; o=bpy.data.objects.new('moon',sun); sc.collection.objects.link(o); d=np.array([-.35,-.62,.55]); from mathutils import Vector; o.rotation_euler=Vector(bl(d)).to_track_quat('-Z','Y').to_euler(); LG['sky'].append(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background'] if 'Background' in t.nodes else t.nodes.new('ShaderNodeBackground'); tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'],sx.inputs[0]); cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.0; cr.color_ramp.elements[0].color=(.045,.050,.057,1); cr.color_ramp.elements[1].position=.30; cr.color_ramp.elements[1].color=(.0155,.0185,.0247,1); t.links.new(sx.outputs[2],cr.inputs[0]); t.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=SKY*K
def linkset(name,objs,state):
    c=bpy.data.collections.new(name)
    for o in {o.name:o for o in objs}.values(): c.objects.link(o)
    for co_ in c.collection_objects: co_.light_linking.link_state=state
    return c
G=lambda *n: [bpy.data.objects[k] for k in n]
near,box,mid,slabs=G('ash','andiron','fuel','coals','lintelbar'),G('firebox','archcore'),G('jambs','surround','mantel'),G('flags')
cA=linkset('llA',near+box+mid+slabs,'EXCLUDE'); sets=[(linkset('ll%d'%i,g,'INCLUDE'),f) for i,(g,f) in enumerate(((near,.065),(box,.12),(mid,.17),(slabs,1.)))]
for o in list(LG['fire']):
    if o.type!='LIGHT': continue
    o.light_linking.receiver_collection=cA
    for c_,f_ in sets: o2=o.copy(); o2.data=o.data.copy(); o2.data.energy*=f_; sc.collection.objects.link(o2); o2.light_linking.receiver_collection=c_; LG['fire'].append(o2)
shadeX=[o for o in (lampShade,) if o]; glow.light_linking.blocker_collection=linkset('noshade',shadeX+[o for o in bpy.data.objects if o.type=='MESH' and (o.matrix_world@__import__('mathutils').Vector(o.bound_box[0])-__import__('mathutils').Vector(bl((.78,1.5,1.12)))).length<.32 and max(o.dimensions)<.5],'EXCLUDE')
# ---------------- camera, render
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co
if a.cam: 
    v=[float(x) for x in a.cam.split(',')]; tgt=Vector(bl(v[3:6])); pos=Vector(bl(v[:3])); co.location=pos; co.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler(); fov=v[6] if len(v)>6 else 40
else: m=np.array(J['cam']['m']).reshape(4,4).T; co.matrix_world=Matrix((C@m).tolist()); fov=J['cam']['fov']
cd.sensor_fit='VERTICAL'; cd.angle_y=math.radians(fov); cd.clip_start=.02; cd.dof.use_dof=True; cd.dof.focus_distance=2.9; cd.dof.aperture_fstop=2.8; cd.sensor_height=24
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=a.spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.012; cy.adaptive_min_samples=min(48,a.spp); cy.use_denoising=False; cy.max_bounces=8; cy.diffuse_bounces=5; cy.glossy_bounces=4; cy.transmission_bounces=6; cy.transparent_max_bounces=12; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6*K; cy.use_light_tree=True
r=sc.render; r.resolution_x=a.w; r.resolution_y=a.h; r.resolution_percentage=100; r.use_persistent_data=True; i=r.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; sc.view_layers[0].cycles.denoising_store_passes=True; sc.render.film_transparent=False
if a.crop: v=[float(x) for x in a.crop.split(',')]; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=v
print('built',round(time.time()-T0,1),'verts',sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH')); os.makedirs(os.path.dirname(a.out),exist_ok=True)
# one render, every light kept apart
vl=sc.view_layers[0]; w.lightgroup='sky'
for g in LG:
    vl.lightgroups.add(name=g)
    for o in LG[g]: o.lightgroup=g
for o in bpy.data.objects:
    if o.name.split('.')[0] in ('fuel','coals'): o.lightgroup='fire'
    if o.type=='MESH' and any(m and m.node_tree and any(n.label=='FOG' for n in m.node_tree.nodes) for m in o.data.materials): o.lightgroup='sky'
if a.flame:   # depth of whatever stands in front of or behind the flames, finer than the picture, only around the opening
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); W2,H2=a.w*a.depth,a.h*a.depth; dp=np.full((H2,W2),1e9,np.float32); cs=[w2c(sc,co,Vector(bl((x,y,z)))) for x in (5.0,5.6) for y in (.24,1.28) for z in (1.1,2.1)]; x0,x1=[int(np.clip(f(c.x for c in cs),0,1)*W2) for f in (min,max)]; y0,y1=[int(np.clip(1-f(c.y for c in cs),0,1)*H2) for f in (max,min)]; dg=bpy.context.evaluated_depsgraph_get(); mw=co.matrix_world; o_=mw.translation; t2=math.tan(math.radians(fov)/2); R3=mw.to_3x3(); fw=R3@Vector((0,0,-1))
    for yy in range(y0,y1):
        for xx in range(x0,x1):
            d=(R3@Vector((((xx+.5)/W2*2-1)*t2*a.w/a.h,(1-(yy+.5)/H2*2)*t2,-1))).normalized(); hit,loc,*_=sc.ray_cast(dg,o_,d)
            if hit: dp[yy,xx]=(loc-o_).dot(fw)
    np.save(a.out+'_depth.npy',dp); print('depth',x0,x1,y0,y1,round(time.time()-T0,1))
t1=time.time(); r.filepath=a.out+'_lg.exr'; bpy.ops.render.render(write_still=True); print('render',round(time.time()-t1,1))
