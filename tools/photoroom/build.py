import sys, json, time; from paths import *
from lib import *; import argparse
S=WORK
A=argparse.ArgumentParser(); A.add_argument('--w',type=int,default=960); A.add_argument('--h',type=int,default=540); A.add_argument('--spp',type=int,default=48); A.add_argument('--groups',default='all'); A.add_argument('--out',default=S+'out/t'); A.add_argument('--rug',type=int,default=500000); A.add_argument('--cam',default=''); A.add_argument('--crop',default=''); A.add_argument('--flame',default=''); A.add_argument('--depth',type=int,default=2); a=A.parse_args(sys.argv[1:]); T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; R=np.random.default_rng(11)
from boards import boards; (None if os.path.exists(S+'tex/boards/roughness.jpg') else boards(S+'tex/boards/'))
import timber, paint; GEN=S+'tex/'; WALLT,FLOORT=timber.ready(GEN+'wall/','wall'),timber.ready(GEN+'floor/','floor'); paint.ready(GEN)
def dice(st,u32,has=1):
    """put the shared dice at a fixed place, so that one part of the room can change without changing the next"""
    R.bit_generator.state={'bit_generator':'PCG64','state':{'state':st,'inc':7937318808080196428804369945471644491},'has_uint32':has,'uinteger':u32}
J=json.load(open(S+'room.json')); BIN=open(S+'room.bin','rb').read()
m_=J['mats']; assert len(m_)>48 and m_[26]['key']=='rug' and all('tex' in m_[i] for i in (16,18,20,46,47,48)) and all(abs(m_[i]['color'][0]-.81)<.03 for i in (22,24,31,35)) and abs(m_[37]['color'][0]-.69)<.03,'the app lists its materials in another order now: look up the numbers used in this file (paintings 16 18 20, wax 22 24 31 35, rug 26, tea 30, paper 33 34, lamp shade 37, the reader 46 47 48) in room.json again'
K=256.; SKY=.05
def arr(e,t): return np.frombuffer(BIN,t,e[1],e[0])
def rc(): return (R.random(),R.random(),R.random(),1)
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
# ---------------- materials
fireB=bl((5.05,.62,1.6))
M=dict(
 floor=photo('floor',FLOORT,tint=(.84,1.01,1.22),gam=1.70,satv=.16,rough=(-.06,.98),coatpatch=True,edgecoat=True,var=.19,hue=.008,sat=.90,grime=.45,dust=.10,edge=.25,bevel=.0012,normal=1.2,coat=.20),
 plank=photo('plank',WALLT,tint=(1.,.95,.90),val=.98,satv=.20,rough=(.0,.96),var=.24,hue=.010,sat=.84,grime=.45,grime_scale=2.2,dust=.0,edge=.35,normal=1.35),
 panel=photo('panel',WALLT,tint=(1.,.90,.80),val=.70,satv=.12,rough=(-.04,.94),var=.15,hue=.006,sat=.84,grime=.55,dust=.0,edge=.45,normal=1.35),
 ceiling=photo('ceil',WALLT,tint=(1.,.92,.84),val=.60,satv=.18,rough=(.06,1.),var=.24,sat=.82,grime=.5,dust=0,edge=.2,normal=1.2),
 walnut=photo('walnut','woodDark',gam=1.8,tint=(8.3,7.7,6.1),rough=(.30,.80),var=.15,hue=.01,grime=.5,dust=.3,edge=.8,bevel=.004,normal=1.8,bump=.3),
 shelf=photo('shelf',WALLT,tint=(1.,.80,.60),val=.44,gam=1.15,rough=(-.10,.86),var=.10,hue=.006,sat=1.05,grime=.5,dust=.16,dustcol=(.26,.19,.12),edge=.45,bevel=.003,normal=1.2,wear=(.24,.15,.09)),
 rail=photo('rail',WALLT,tint=(1.,.88,.75),val=.50,gam=1.1,rough=(-.12,.80),var=.10,hue=.006,sat=.88,grime=.5,dust=.25,edge=.6,bevel=.003,normal=1.2),
 wood=photo('wood','wood',tint=(.50,.42,.36),rough=(.24,.66),var=.20,sat=.66,grime=.4,dust=.35,edge=.6,bevel=.004,bump=.15),
 beam=photo('beam','wood',tint=(.52,.42,.34),rough=(.35,.8),var=.1,sat=.8,val=.9,grime=.6,dust=.4,edge=.75,bevel=.008,bump=.35,bumps=40),
 hewn=photo('hewn',S+'tex/boards/',tint=(.62,.45,.33),val=2.2,rough=(.35,.85),var=.05,hue=.004,sat=.65,grime=.55,grime_scale=2.5,dust=.45,edge=.55,bevel=.007,normal=1.9,bump=.30,bumps=34,grain=(110,4,110)),
 woodDark=photo('woodDark','woodDark',gam=1.8,tint=(7.6,8.4,8.3),rough=(.35,.85),var=.20,hue=.02,grime=.5,dust=.3,edge=.9,bevel=.005,normal=1.8,bump=.35),
 brass=photo('brass','brass',tint=(.86,.72,.46),rough=(.12,.55),metal=1,var=.05,grime=.6,grime_scale=14,dust=.15,edge=.2,normal=.4),
 iron=photo('iron','iron',tint=(.55,.52,.50),rough=(.35,.8),metal=.7,var=.05,grime=.4,dust=.2,edge=.3,normal=.6),
 leather=photo('leather','leather',tint=(.85,.80,.76),rough=(.28,.62),var=.05,grime=.3,dust=.05,edge=0,normal=1.,bump=.3,bumps=22),
 cloth=photo('cloth','cloth',tint=(.86,.80,.70),rough=(.8,1),var=.05,grime=.2,dust=0,edge=0,normal=1.4,sheen=.5,scale=1.),
 blanket=photo('blanket','blanket',tint=(.80,.34,.26),rough=(.8,1),var=.08,grime=.2,dust=0,edge=0,normal=1.4,sheen=.7,sat=1.),
 split=photo('split','wood',tint=(1.20,1.30,1.04),val=1.7,rough=(.6,1.),var=.22,hue=.012,sat=.62,grime=.45,grime_scale=9,dust=.1,edge=0,normal=1.3),
 bark=photo('bark','bark',tint=(.70,.58,.49),rough=(.75,1),var=.35,sat=.55,grime=.5,dust=.15,edge=0,normal=2.0,bump=.5,bumps=90),
 endGrain=photo('end','endGrain',rings=9.,tint=(.70,.64,.54),rough=(.75,1),var=.30,sat=.55,grime=.55,grime_scale=20,dust=0,edge=0,normal=1.2),
 endsaw=photo('endsaw','endGrain',rings=34.,cracks=((.75,1.05),(3.35,.50),(5.0,.30)),tint=(.62,.45,.29),val=.62,rough=(.7,1),var=.08,sat=.75,grime=.6,grime_scale=7,dust=.10,edge=0,normal=1.2),
 brk=photo('brk',WALLT,tint=(1.,.82,.62),val=.50,gam=1.2,rough=(-.05,.88),var=.05,sat=.86,grime=.55,dust=.20,edge=.5,bevel=.006,normal=1.7),
 ceramic=flat('ceramic',(.62,.56,.47),.22), wax=flat('wax',(.86,.78,.62),.42,sss=.6,bump=.1,bumps=60), tea=flat('tea',(.03,.012,.004),.05),
 paint=None)
M['wall']=M['plank']; M['paper']=flat('paper',(.72,.66,.52),.9); M['roof']=M['woodDark']
def soot_near(s,pos,n1,c,soot):
    vd=s.n('ShaderNodeVectorMath',{'operation':'DISTANCE'}); s.set(vd,0,pos); s.set(vd,1,soot[0]); return s.mix(s.math('MULTIPLY',s.ramp(s.math('ADD',vd.outputs['Value'],s.math('MULTIPLY',s.math('SUBTRACT',n1,.5),.5)),soot[1],soot[1]*.3),soot[2]),c,(.012,.010,.009))
def mouth(s,pos,n1,n2,c):
    """smoke on the stones round the opening: black on the returns, a stain that licks round the edge and grows towards the top"""
    x,y,z=s.n('ShaderNodeSeparateXYZ',Vector=pos).outputs; j=s.math('MULTIPLY',s.math('SUBTRACT',n1,.5),1.); j2=s.math('MULTIPLY',s.math('SUBTRACT',n2,.5),.3); w=s.math('ADD',s.math('ABSOLUTE',s.math('ADD',y,1.6)),s.math('MULTIPLY',j,.10)); rise=s.ramp(z,.30,1.05,.012,.085); edge=s.ramp(s.math('SUBTRACT',s.math('SUBTRACT',w,.4425),rise),.0,-.05); top=s.math('MULTIPLY',s.ramp(s.math('ADD',z,s.math('MULTIPLY',j,.16)),1.24,1.12),s.ramp(w,.52,.36)); deep=s.math('MULTIPLY',s.ramp(s.math('ADD',x,s.math('MULTIPLY',j,.02)),5.066,5.084),s.math('MULTIPLY',s.ramp(w,.50,.46),s.ramp(z,1.24,1.14)))
    k=s.math('MAXIMUM',s.math('MULTIPLY',s.math('MAXIMUM',edge,top),.72),s.math('MULTIPLY',deep,s.ramp(z,.27,.55,.90,1.))); k=s.math('ADD',k,s.math('MULTIPLY',s.math('MULTIPLY',j2,k),s.math('SUBTRACT',1.,k)),clamp=True); return s.mix(k,c,(.0032,.0028,.0025)),s.math('MULTIPLY',s.math('SUBTRACT',1.,k),.4)
PAL=((.150,.143,.130),(.205,.176,.136),(.105,.107,.108),(.185,.140,.098),(.215,.200,.172),(.125,.120,.108),(.082,.088,.094),(.168,.150,.122))     # grey, buff, slate, rust, pale, dun, blue, sand
def stone_mat(name,soot=None,dust=.3,scale=1.,sat=.55,open_=False,val=1.):
    """field stones of several beds: every stone its own colour, iron stains, the photo's grain, grit"""
    s=N(name); g=s.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; at=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}); sp=s.n('ShaderNodeSeparateColor',Color=at.outputs[0]); off=s.n('ShaderNodeVectorMath',{'operation':'ADD'}); s.set(off,0,pos); v=s.n('ShaderNodeVectorMath',{'operation':'SCALE'}); s.set(v,0,at.outputs[0]); s.set(v,'Scale',9.); s.set(off,1,v.outputs[0]); P=off.outputs[0]
    n0=s.noise(pos,5.,6,.62); n1=s.noise(P,5*scale,6,.6,.6); n2=s.noise(P,38*scale,6,.7); n3=s.noise(P,210*scale,3,.6)
    cr=s.n('ShaderNodeValToRGB',Fac=sp.outputs[0]); cr.color_ramp.interpolation='CONSTANT'; e=cr.color_ramp.elements; e[0].color=PAL[0]+(1,); e[1].position=1/8; e[1].color=PAL[1]+(1,)
    for i_ in range(2,8): x=e.new(i_/8); x.color=PAL[i_]+(1,)
    c=s.mix(s.math('MULTIPLY',s.ramp(n1,.46,.72),s.ramp(sp.outputs[2],.15,.9,.15,.85)),cr.outputs[0],s.mix(1.,cr.outputs[0],(1.28,.93,.62),'MULTIPLY')); c=s.mix(s.ramp(n1,.44,.28,0,.45),c,s.mix(1.,c,(.62,.64,.67),'MULTIPLY'))
    uv=s.n('ShaderNodeUVMap').outputs[0]; hs=s.n('ShaderNodeHueSaturation',Color=s.img(TEX+'stone/color.jpg',uv)); s.set(hs,'Saturation',sat); s.set(hs,'Value',6.6); c=s.mix(.95,c,s.mix(1.,c,s.mix(1.,hs.outputs[0],(1.75,1.72,1.66),'DARKEN'),'MULTIPLY'))     # no chalk veins
    c=s.mix(s.ramp(n2,.38,.76,0,.55),c,s.mix(1.,c,(.45,.43,.41),'MULTIPLY')); c=s.mix(s.ramp(n3,.60,.76,0,.42),c,(.36,.34,.30)); c=s.mix(s.ramp(n3,.40,.27,0,.5),c,(.035,.033,.031)); b_=s.math('MULTIPLY',s.ramp(sp.outputs[1],0.,1.,.62,1.30),val); c=s.mix(1.,c,s.n('ShaderNodeCombineColor',Red=b_,Green=b_,Blue=b_).outputs[0],'MULTIPLY')
    if soot: c=soot_near(s,pos,n0,c,soot)
    c,spec=mouth(s,pos,n0,n2,c) if open_ else (c,.4)
    nz=s.n('ShaderNodeSeparateXYZ',Vector=g.outputs['Normal']).outputs[2]; c=s.mix(s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(nz,.5,.95),s.ramp(n0,.3,.7)),dust),c,(.30,.265,.22))
    nm=s.n('ShaderNodeNormalMap',{'uv_map':'UV'},Strength=1.1,Color=s.img(TEX+'stone/normal.jpg',uv,False)).outputs[0]; b=s.n('ShaderNodeBump',Strength=.75,Distance=.005,Height=s.math('ADD',n2,s.math('MULTIPLY',n3,.40)),Normal=nm); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',c); s.set(p,'Roughness',s.math('ADD',.60,s.math('MULTIPLY',n2,.34))); s.set(p,'Specular IOR Level',spec); s.set(p,'Normal',b.outputs[0]); return s.done(p.outputs[0])
def mortar_mat(soot):
    """old lime mortar: sand grains, damp and dirty patches"""
    s=N('mortar'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n0=s.noise(pos,5.,6,.62); n1=s.noise(pos,2.3,5,.6); n2=s.noise(pos,60.,5,.7); n3=s.noise(pos,520.,3,.7); c=s.mix(s.ramp(n1,.35,.65),(.150,.132,.106),(.235,.206,.162)); c=s.mix(s.ramp(n2,.42,.72,0,.6),c,s.mix(1.,c,(.52,.49,.45),'MULTIPLY')); c=s.mix(s.ramp(n3,.56,.70,0,.7),c,(.36,.31,.24)); c=s.mix(s.ramp(n3,.44,.32,0,.7),c,(.055,.047,.038)); c,spec=mouth(s,pos,n0,n2,soot_near(s,pos,n0,c,soot))
    p=s.n('ShaderNodeBsdfPrincipled',Roughness=.97,Specular_IOR_Level=spec); s.set(p,'Base Color',c); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.9,Distance=.009,Height=s.math('ADD',n2,s.math('MULTIPLY',n3,.22))).outputs[0]); return s.done(p.outputs[0])
def firebrick(name,base,red):
    """matt black with soot above and beside the fire; right behind the flames the soot has burnt off again"""
    s=N(name); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; sp=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]); x,y,z=s.n('ShaderNodeSeparateXYZ',Vector=pos).outputs; n1=s.noise(pos,7.,6,.66,.4); n2=s.noise(pos,45.,6,.7); n3=s.noise(pos,260.,3,.65)
    c=s.mix(sp.outputs[0],base,red); c=s.mix(1.,c,s.mix(n2,(.55,.52,.50),(1.35,1.3,1.25)),'MULTIPLY'); b_=s.ramp(sp.outputs[1],0,1,.65,1.25); c=s.mix(1.,c,s.n('ShaderNodeCombineColor',Red=b_,Green=b_,Blue=b_).outputs[0],'MULTIPLY')
    sq=lambda v,o,w: s.math('POWER',s.math('DIVIDE',s.math('ADD',v,-o),w),2.); d=s.math('SQRT',s.math('ADD',s.math('ADD',sq(y,-1.60,.27),sq(z,.47,.20)),sq(x,5.60,.23))); clean=s.ramp(s.math('ADD',d,s.math('MULTIPLY',s.math('SUBTRACT',n1,.5),1.5)),1.20,.30); clean=s.math('MULTIPLY',clean,s.math('ADD',.62,s.math('MULTIPLY',sp.outputs[2],.38)))
    low=s.math('MULTIPLY',s.ramp(s.math('ADD',z,s.math('MULTIPLY',s.math('SUBTRACT',n1,.5),.30)),.46,.27),.05); k=s.math('SUBTRACT',s.math('SUBTRACT',.997,s.math('MULTIPLY',clean,.15)),low); c=s.mix(k,c,s.mix(s.ramp(n2,.35,.7),(.0009,.0008,.0008),(.0040,.0034,.0030)))
    p=s.n('ShaderNodeBsdfPrincipled',Roughness=1.,Specular_IOR_Level=0.); s.set(p,'Base Color',c); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.8,Distance=.005,Height=s.math('ADD',n2,s.math('MULTIPLY',n3,.4))).outputs[0]); return s.done(p.outputs[0])
soot=(bl((5.1,1.16,1.6)),.62,.80); M['stone']=stone_mat('stone',soot); M['archstone']=M['jamb']=stone_mat('archstone',open_=True); M['flag']=stone_mat('flag',(bl((5.02,.25,1.6)),.62,.55),dust=.10,scale=.8,val=.80); M['mortar']=mortar_mat(soot); M['brick']=firebrick('brick',(.27,.185,.118),(.20,.105,.062)); M['brickjoint']=firebrick('brickjoint',(.22,.19,.15),(.20,.17,.13))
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
    if ks[0] in ('iron','brass','copper') and e0[0]>4.6 and e1[0]<5.07 and e1[1]<1.: return None                  # kettle, fire tools, rack posts
    if o['mats'][0] in (46,47,48): return None                                                                    # body: legs, slippers
    if J['geos'][o['geo']]['type']=='SphereGeometry' and J['mats'][o['mats'][0]]['name']=='MeshBasicMaterial': return None      # flame blobs, bulb
    if o['mats'][0]==5: return None
    if ks[0]=='woodDark' and e1[0]-e0[0]>3 and e0[1]>.1 and e1[1]<.67 and e1[2]<.03: return None   # wainscot sheet
    if ks[0]=='wood' and e0[1]<.12 and .5<e1[1]<.67 and e1[2]<.04: return None      # battens on the wainscot
    if 'wood' in str(ks[0]) and e0[0]>4.45 and e1[1]<.12 and e0[2]>.4 and e1[2]<2.8: return None
    return ks
cache={}
def extra(mi):
    m=J['mats'][mi]
    if mi in cache: return cache[mi]
    if 'tex' in m:
        s=N(f'x{mi}'); uv=s.n('ShaderNodeUVMap').outputs[0]; c=s.img((GEN+'oil.jpg' if mi==16 else HERE+f'art/oil{mi}.jpg' if mi in (18,20) else S+m['tex']),uv)
        p=s.n('ShaderNodeBsdfPrincipled'); 
        ro=.55; pos=s.n('ShaderNodeNewGeometry').outputs['Position']
        if mi==16:      # oil on canvas: relief of the strokes over the weave, old varnish that shines unevenly
            sx=s.n('ShaderNodeSeparateXYZ',Vector=uv); wv=lambda o_,k: s.math('POWER',s.math('ABSOLUTE',s.math('SINE',s.math('MULTIPLY',o_,k))),.7); cv=s.math('MULTIPLY',wv(sx.outputs[0],math.pi*620),wv(sx.outputs[1],math.pi*400)); hz_=s.img(GEN+'oil_h.png',uv,False); n1=s.noise(pos,9.,4,.6); h=s.math('ADD',s.math('MULTIPLY',hz_,1.),s.math('MULTIPLY',cv,.13)); bp=s.n('ShaderNodeBump',Strength=.75,Distance=.0016,Height=h).outputs[0]; s.set(p,'Normal',bp); s.set(p,'Coat Weight',s.ramp(n1,.25,.6,.45,.9)); s.set(p,'Coat Roughness',s.ramp(s.noise(pos,30.,4,.6),.3,.7,.20,.38)); s.set(p,'Coat Normal',s.n('ShaderNodeBump',Strength=.45,Distance=.0016,Height=h).outputs[0])
        elif mi in (18,20):     # old photographs behind glass
            h=s.n('ShaderNodeHueSaturation',Color=c); s.set(h,'Saturation',.10); s.set(h,'Value',.62); c=s.mix(1.,h.outputs[0],(1.,.84,.62),'MULTIPLY'); s.set(p,'Coat Weight',1.); s.set(p,'Coat Roughness',s.math('ADD',.02,s.math('MULTIPLY',s.ramp(s.noise(pos,22.,5,.65),.50,.75),.16))); ro=.8
        s.set(p,'Base Color',c); s.set(p,'Roughness',ro); r=s.done(p.outputs[0])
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
    k=ks[0]; bd=sawn(o,k)
    if k: man=MAN.get(k,{}); size=man.get('sizeM',1) if man.get('tileable',True) is not False else 1
    me.uv_layers.new(name='UV').data.foreach_set('uv',(uv[tri.ravel()]/size+(R.random(2) if k else 0)).astype(np.float32).ravel())
    if bd: me.uv_layers[0].data.foreach_set('uv',box_uv(w,tri).ravel()); ks=[bd]
    elif k=='woodDark' and (g['type'][:7]=='Rounded' or o['ext'][0][1]>2.52): ks=['walnut']      # picture frames, clock, beams
    if g['col']: cc=arr(g['col'][0],np.float32).reshape(-1,g['col'][1])[:,:3]; at=me.attributes.new('col','FLOAT_COLOR','CORNER'); at.data.foreach_set('color',np.c_[cc[tri.ravel()],np.ones(tri.size)].astype(np.float32).ravel())
    at=me.attributes.new('rnd','FLOAT_COLOR','FACE'); at.data.foreach_set('color',np.tile(np.float32(rc()),(len(tri),1)).ravel()); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); 
    if g['type'] in ('BoxGeometry',) and k in ('wood','woodDark','iron'): bmesh.ops.join_triangles(bm,faces=bm.faces,angle_face_threshold=.01,angle_shape_threshold=3.14)
    bm.to_mesh(me); bm.free()
    for q,mm in zip(o['mats'],ks): me.materials.append(M[mm] if mm and mm in M else extra(q))
    ob=bpy.data.objects.new(me.name,me); sc.collection.objects.link(ob); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(38))
    if g['type']=='BoxGeometry' and k in ('wood','woodDark'): b=ob.modifiers.new('b','BEVEL'); b.width=min(.004,min(ob.dimensions)*.2 if min(ob.dimensions)>0 else .001); b.segments=2; b.limit_method='ANGLE'; b.harden_normals=False
    return ob
def sawn(o,k):
    """bookcase and chair rail are cut from real boards"""
    e0,e1=o['ext']; return None if J['geos'][o['geo']]['type']!='BoxGeometry' or k not in ('wood','woodDark') else 'shelf' if e0[2]>-.02 and ((e1[2]<.35 and e1[0]<1.97) or e1[0]<.34) else 'rail' if (e0[1]>.65 and e1[1]<.72 and e0[2]>-.01) or (e1[1]<.12 and max(b-a for a,b in zip(e0,e1))>.7) else None
def box_uv(w,tri):
    """grain along the longest side of every face; a wide face is one wide plank, a whole wall of them is boards side by side"""
    p=np.stack([w[:,0],w[:,2],-w[:,1]],1)[tri]; e=p.reshape(-1,3); lo,hi=e.min(0),e.max(0); sz=hi-lo; out=np.zeros((len(tri),3,2)); nx=np.ptp(p,axis=1).argmin(1)
    for a_ in range(3):
        m_=nx==a_; u,v=sorted([i for i in range(3) if i!=a_],key=lambda i:-sz[i]); wd=sz[v]; row=int(RB.integers(40)); off=RB.random(); s_=max(1.,wd/.141) if wd<.45 else 1.
        out[m_]=np.stack([off+p[m_][...,u]/timber.LEN/s_,1-(row+(.5+(p[m_][...,v]-(lo+hi)[v]/2)/wd*.97 if wd<.45 else p[m_][...,v]/.141))/40],-1)
    return out.reshape(-1,2).astype(np.float32)
RB=np.random.default_rng(41); MAN=json.load(open(TEX+'manifest.json')); lampShade=None
for o in J['objs']:
    ks=keep(o)
    if ks is None: continue
    ob=bring(o,ks)
    if o['mats'][0]==37: lampShade=ob
    if o['path']=='창가 촛불': bpy.data.objects.remove(ob)       # the candle on the sill is made anew below
print('app geometry',round(time.time()-T0,1))
# ---------------- boards: floor, walls, ceiling; every one is its own slice of a trunk (timber.py)
BN=dict(wall=0,floor=0); IRON=[]; STAIN=[]
def cutboard(kind,axis_u,axis_v,width):
    """the next board of the atlas at its true size, turned either way"""
    rows=timber.KIND[kind][0]; BN[kind]+=1; row=BN[kind]*7%rows; off=RB.random(); fu,fv=RB.choice([-1,1],2)
    def f(q,w,sg):
        t=np.clip(q[:,axis_v]/width,-.5,.5)*.985 if w!=axis_v else .40+q[:,[i for i in (0,1,2) if i not in (axis_u,w)][0]]*2.
        return np.stack([off+fu*q[:,axis_u]/timber.LEN,np.broadcast_to(1-(row+.5+fv*t)/rows,len(q))],1)
    return f
def cup(ax,v,half,c): return lambda p: p+np.eye(3)[ax]*(c*((p[:,v]/half)**2-.4))[:,None]      # boards dry hollow
RS_=np.random.default_rng(61)
def nail(p,ax,sg,along,seed,wp,wf,cp=None,r=.0034,stain=.6):
    """hammered nail head flush with a board that is bent like slab(...,warp=wp,warpf=wf,seed=seed), and the rust that ran from it along the grain"""
    p=np.array(p,float); o3=[i for i in (0,1,2) if i not in (ax,along)][0]; E=np.eye(3)
    def on(q): d=np.stack([vnoise(q*wf+31*j+seed*7.3,seed+j) for j in range(3)],1)*wp; return q+d+(E[ax]*(cp[0]*(((q[:,o3]-cp[1])/cp[2])**2-.4))[:,None] if cp else 0)
    t=np.linspace(0,2*np.pi,11)[:-1]; tl=RB.normal(0,.10,2); V=[p-E[ax]*sg*.0012+r*1.0*(np.cos(t)[:,None]*E[along]+np.sin(t)[:,None]*E[o3])]
    for rr,h in ((1.,.0003),(.82,.0009),(.35,.0011)): c_,s_=np.cos(t)*r*rr,np.sin(t)*r*rr*RB.uniform(.9,1.1); V.append(p+c_[:,None]*E[along]+s_[:,None]*E[o3]+E[ax]*sg*(h+c_*tl[0]+s_*tl[1])[:,None])
    V=np.concatenate(V); V=on(V); i=np.arange(40).reshape(4,10); f=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4); f=np.concatenate([f,[[30,31,32,39],[32,33,38,39],[33,34,37,38],[34,35,36,37]]]); IRON.append((V,f))
    if stain: a_,b_=RB.uniform(.016,.045)*.50,RB.uniform(.007,.012)*.80; k_=RS_.random(); sh=RB.uniform(-.3,.3)*a_; q=p+np.array([[-a_+sh,-b_],[a_+sh,-b_],[a_+sh,b_],[-a_+sh,b_]])@np.stack([E[along],E[o3]])+E[ax]*sg*.0003; STAIN.append((on(q),float(np.clip(RB.normal(stain*.62,.20),.05,.8))*(k_>.42)))
b=B(); W,H,D=5.6,2.7,4.8; bw=.12; x=0.; k=0
while x<W-1e-3:      # floor boards run toward the window
    w=min(bw,W-x); z=-RB.random()*1.8
    while z<D:
        L=1.5+RB.random()*1.6; z0,z1=max(z,0),min(z+L,D)
        if z1-z0>.02:
            y_=-.012+RB.normal(0,.0005); g_=RB.uniform(.0008,.0022); cp=RB.normal(0,.0004); slab(b,(x+w/2,y_,(z0+z1)/2),(w-g_,.024,z1-z0-.0014),r=RB.uniform(.0006,.0011),n=(6,1,16),warp=.0009,warpf=1.6,seed=k,rnd=rc(),taper=cup(1,0,w/2,cp),uvmode=cutboard('floor',2,0,w))
            for zn in [z0+.022,z1-.022]+[v for v in np.arange(.31,D,.61) if z0+.09<v<z1-.09]:
                for s_ in (-1,1):
                    if w>.09 and 0<zn<D and zn<3.4: nail((x+w/2+s_*(w/2-.024)+RB.normal(0,.0025),y_+.012,zn+RB.normal(0,.004)),1,1,2,k,.0009,1.6,(cp,x+w/2,w/2),r=.0025,stain=.32)
            k+=1
        z+=L
    x+=w
b.obj('floor',M['floor'])
def planks(b,plane,u0,u1,y0,y1,holes=(),pitch=.132,out=1,th=.02,mi=0,studs=.17):
    """horizontal boards on a wall. plane=('z',0,+1): wall at z=0 facing +z; u runs along x. nailed to studs 61 cm apart"""
    ax,pos,sg=plane; y=y0; k=int(RB.integers(1000)); U=0 if ax=='z' else 2; T=2-U
    while y<y1-1e-3:
        h=min(pitch*(.95+.10*RB.random()),y1-y); h=y1-y if y1-y-h<.03 else h; segs=[(u0,u1)]
        for (hu0,hu1,hy0,hy1) in holes:
            if y<hy1-.004 and y+h>hy0+.004: segs=[t for s in segs for t in ((s[0],min(s[1],hu0)),(max(s[0],hu1),s[1])) if t[1]-t[0]>.01]
        for s0,s1 in segs:
            u=s0-RB.random()*1.4
            while u<s1:
                L=1.7+RB.random()*1.5; u_=studs+.61*round((u+L-studs)/.61); L=max(u_-u,.6); a0,a1=max(u,s0),min(u+L,s1)       # joints fall on a stud
                if a1-a0>.015:
                    off=pos+sg*(th/2+RB.random()*.0035); mk=lambda uu,yy,tt: (uu,yy,tt) if ax=='z' else (tt,yy,uu); cp=sg*RB.normal(.0002,.0009); sz=mk(a1-a0-RB.uniform(.0008,.003),h-RB.uniform(.0022,.0044),th)
                    slab(b,mk((a0+a1)/2,y+h/2,off),sz,r=RB.uniform(.003,.0052),n=mk(max(4,int((a1-a0)/.07)),8,1),warp=.0014,warpf=2.2,seed=k,rnd=rc(),taper=cup(T,1,h/2,cp),uvmode=cutboard('wall',U,1,h))
                    for un in [a0+.021]*(a0>s0+.01)+[a1-.021]*(a1<s1-.01)+[v for v in np.arange(studs,u1,.61) if a0+.06<v<a1-.06]:
                        for s_ in (-1,1):
                            if h>.07 and RB.random()<.97: nail(mk(un+RB.normal(0,.0075),y+h/2+s_*(h/2-.027)+RB.normal(0,.003),off+sg*th/2),T,sg,U,k,.0014,2.2,(cp,y+h/2,h/2),r=RB.uniform(.0030,.0042))
                    k+=1
                u+=L
        y+=h
b=B()
planks(b,('z',-.012,1),1.95,5.60,.70,2.58,holes=[(1.90,3.53,.60,2.50)])
slab(b,(2.012,1.60,.010),(.112,1.80,.024),r=.004,n=(2,24,1),warp=.0012,warpf=2,seed=901,rnd=rc(),uvmode=cutboard('wall',1,0,.112))
planks(b,('x',W+.004,-1),0,.62,0.,2.58); planks(b,('x',W+.004,-1),2.58,D,.10,2.58,holes=[(3.02,4.08,0,2.13)],studs=2.78); planks(b,('z',D+.004,-1),.3,W,.1,2.58)
b.obj('planks',M['plank'])
b=B(); x=1.975
while x<5.59:
    w=min(.093+RB.uniform(-.006,.006),5.60-x); slab(b,(x+w/2,.395,.010+RB.normal(0,.0010)),(w-RB.uniform(.0012,.003),.57,.018),r=RB.uniform(.003,.005),n=(6,14,1),warp=.0011,warpf=3,seed=int(x*1000),rnd=rc(),taper=cup(2,0,w/2,RB.normal(0,.0007)),uvmode=cutboard('wall',1,0,w)); x+=w
b.obj('wainscot',M['panel'])
V=np.concatenate([v for v,_ in IRON]); b=B(); b.add(V,np.concatenate([f+40*i for i,(_,f) in enumerate(IRON)]),np.zeros((sum(len(f) for _,f in IRON)*4,2))); b.obj('nails',flat('nailiron',(.045,.036,.030),.48,.55,bump=.3,bumps=700),weld=False,smooth=40)
b=B(); b.add(np.concatenate([v for v,_ in STAIN]),np.arange(4*len(STAIN)).reshape(-1,4),np.tile(np.float32([[-1,-1],[1,-1],[1,1],[-1,1]]),(len(STAIN),1))); b.c=[np.float32([[q,0,0,1] for _,q in STAIN])]
s=N('rust'); q_=s.n('ShaderNodeSeparateXYZ',Vector=s.n('ShaderNodeUVMap').outputs[0]); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; rr=s.math('SQRT',s.math('ADD',s.math('POWER',s.math('ABSOLUTE',q_.outputs[0]),2.),s.math('POWER',s.math('ABSOLUTE',q_.outputs[1]),2.))); am=s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(s.math('ADD',rr,s.math('MULTIPLY',s.math('SUBTRACT',s.noise(pos,130.,4,.6),.5),.9)),.95,.10),.80),s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]).outputs[0])
mx=s.n('ShaderNodeMixShader'); s.set(mx,0,am); s.set(mx,1,s.n('ShaderNodeBsdfTransparent').outputs[0]); s.set(mx,2,s.n('ShaderNodeBsdfDiffuse',Color=(.020,.014,.010,1)).outputs[0]); b.obj('ruststains',s.done(mx.outputs[0]),weld=False,smooth=0); print('nails',len(IRON))
b=B(); slab(b,(3.775,.064,.021),(3.66,.128,.040),r=.005,n=(120,4,2),warp=.0016,warpf=1.3,seed=5,rnd=rc(),uvmode=cutboard('wall',0,1,.128)); b.obj('skirting',M['rail'])
# window reveal, dark backing behind every gap, ceiling boards, hewn beams
b=B(); slab(b,(W/2,-.1,D/2),(W+.6,.1,D+.6),n=(1,1,1),r=.001); slab(b,(-.06,H/2,D/2),(.1,H,D+.4),n=(1,1,1),r=.001); slab(b,(W+.08,H/2,D/2),(.1,H,D+.4),n=(1,1,1),r=.001); slab(b,(W/2,H/2,D+.08),(W+.4,H,.1),n=(1,1,1),r=.001)
for (x0,x1,y0,y1) in ((-.1,2.15,-.1,H),(3.45,W+.1,-.1,H),(2.15,3.45,-.1,.72),(2.15,3.45,2.42,H)): slab(b,((x0+x1)/2,(y0+y1)/2,-.17),(x1-x0,y1-y0,.27),n=(1,1,1),r=.001)
b.obj('backing',flat('backing',(.02,.015,.012),1.))
b=B(); x=0.; k=0
while x<W:
    w=min(.135,W-x); zb=RB.uniform(1.4,3.4)
    for z0,z1 in ((0,zb),(zb,D)): slab(b,(x+w/2,H+.01,(z0+z1)/2),(w-.003,.02,z1-z0-.002),r=.004,n=(4,1,24),warp=.002,warpf=1.4,seed=k+400,rnd=rc(),taper=cup(1,0,w/2,RB.normal(0,.0008)),uvmode=cutboard('wall',2,0,w)); k+=1
    x+=w
b.obj('ceiling',M['ceiling'])
# ---------------- chimney, hearth, firebox: masonry.py lays every stone and brick
dice(85185381541683638831245027256531166757,3329589240)
import masonry
def skip(n,u):
    """the parts below keep the random numbers they have always had"""
    R.bit_generator.advance(n); t=R.bit_generator.state; t['has_uint32'],t['uinteger']=1,u; R.bit_generator.state=t
b,bj,bm=B(),B(),B(); masonry.chimney(b,bj,bm)
for (z0,z1,y0,y1) in ((.63,1.10,0,H),(2.10,2.57,0,H),(1.10,2.10,1.14,H)): slab(bm,(5.385,(y0+y1)/2,(z0+z1)/2),(.47,y1-y0,z1-z0),n=(2,2,2),r=.004)
b.obj('chimney',M['stone'],smooth=42,weld=False); bj.obj('jambs',M['jamb'],smooth=42,weld=False)
b=B(); masonry.arch(b); masonry.sill(b); b.obj('surround',M['archstone'],smooth=42,weld=False)
b=B(); slab(b,(5.131,1.235,1.6),(.110,.195,1.25),r=.004,n=(4,6,40),disp=.004,freq=16); [slab(b,(5.122,.69,zc),(.09,.87,.112),r=.004,n=(6,80,8),disp=.004,freq=30) for zc in (1.09,2.11)]; b.obj('archcore',M['mortar'])
b=B(); slab(b,(5.105,1.128,1.6),(.085,.012,1.13),r=.002,n=(2,1,20),warp=.001); b.obj('lintelbar',flat('blackiron',(.018,.016,.015),.90,0.,bump=.5,bumps=200))
b,b2=B(),B(); masonry.hearth(b,b2,bm); b.obj('flags',M['flag'],smooth=42,weld=False); b2.obj('riser',M['stone'],smooth=42,weld=False); bm.obj('mortar',M['mortar'],smooth=60,weld=False)
b=B(); slab(b,(5.104,.10,1.59),(.992,.190,2.17),n=(2,2,2),r=.004); b.obj('hearthfill',M['mortar'])
b=B(); masonry.bricks(b); fb=lambda c,s: slab(b,c,s,r=.003,n=(4,4,4)); fb((5.39,.66,2.085),(.52,.9,.06)); fb((5.36,.235,1.6),(.6,.04,.98)); fb((5.4,1.14,1.6),(.6,.05,.98)); fb((5.64,.66,1.6),(.06,.9,.98)); fb((5.40,.66,1.105),(.44,.9,.06)); b.obj('firebox',[M['brick'],M['brickjoint']],smooth=42,weld=False)
skip(2368,361755331)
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
b=B(); n=0; g_=.002; z0_,z1_=2.440,2.722; nc=int((z1_-z0_)/g_); top=np.full(nc,.268); rl=np.random.default_rng(23); logs_=0
while logs_<60:
    kind=int(rl.choice([1,2,4,5],p=[.22,.34,.30,.14])); rad=rl.uniform(.029,.041) if kind==1 else rl.uniform(.047,.068); pts,brk,pith=section(kind,rad,logs_+7); best=None
    for ph in rl.uniform(0,2*np.pi,30):
        p2=pts@np.array([[math.cos(ph),math.sin(ph)],[-math.sin(ph),math.cos(ph)]]); lo_,hi_=p2.min(0),p2.max(0); w_=int(math.ceil((hi_[1]-lo_[1])/g_))+1   # p2: (height, z)
        if w_>=nc: continue
        col=np.clip(((p2[:,1]-lo_[1])/g_).astype(int),0,w_-1); bot=np.full(w_,np.inf); tp=np.full(w_,-np.inf); np.minimum.at(bot,col,p2[:,0]); np.maximum.at(tp,col,p2[:,0]); ok_=np.isfinite(bot); bot=np.interp(np.arange(w_),np.flatnonzero(ok_),bot[ok_]); tp=np.interp(np.arange(w_),np.flatnonzero(ok_),tp[ok_])
        for s0 in range(0,nc-w_,3):
            seg=top[s0:s0+w_]; gap=seg-bot; h_=gap.max(); void=np.mean(h_-gap); at=np.flatnonzero(gap>h_-.0015); cz=-lo_[1]/g_; stable=(at.min()<cz-2) and (at.max()>cz+2)
            sc_=h_+tp.max()+1.5*void+(0 if stable else .05)
            if best is None or sc_<best[0]: best=(sc_,h_,s0,p2,brk,pith@np.array([[math.cos(ph),math.sin(ph)],[-math.sin(ph),math.cos(ph)]]),bot,tp,w_,-lo_[1])
    _,h_,s0,p2,brk_,pi2,bot,tp,w_,oz=best
    if h_+tp.max()>.725: break
    top[s0:s0+w_]=h_+tp+.0012; L_=rl.uniform(.33,.385); piece(b,np.array([4.839+rl.normal(0,.008),h_,z0_+s0*g_+oz]),L_,p2,brk_,pi2,rad,rl.normal(0,.012),rl.normal(0,.008),logs_+3); logs_+=1
print('firewood',logs_)
b2=b; b=B()      # wrought iron cradle: two hoops with curled ends on ball feet, the bars between them
for x_ in (4.715,4.985):
    zc_,hw_=2.581,.152; a_=np.linspace(0,np.pi*1.35,14); cu=lambda sg: [(x_+.0006*math.sin(q*3),.795+.021*math.sin(q),zc_+sg*(hw_+.021-.021*math.cos(q)*(1-.18*q/4.2))) for q in a_]
    pipe(b,cu(-1)[::-1]+[(x_+.0015*math.sin(y_*9),y_,zc_-hw_+.0012*math.sin(y_*13+x_)) for y_ in np.linspace(.77,.300,12)]+[(x_,.272,zc_-hw_+.010),(x_,.264,zc_-hw_+.032)]+[(x_,.2635,z_) for z_ in np.linspace(zc_-hw_+.06,zc_+hw_-.06,5)]+[(x_,.264,zc_+hw_-.032),(x_,.272,zc_+hw_-.010)]+[(x_-.0012*math.sin(y_*11),y_,zc_+hw_+.0012*math.sin(y_*8)) for y_ in np.linspace(.300,.77,12)]+cu(1),.0058,10)
    for sg in (-1,1): lathe(b,[(0,0),(.0075,.0015),(.0105,.0075),(.0075,.0135),(0,.015)],(x_,.2505,zc_+sg*(hw_-.028)),14)
for z_,y_ in ((2.445,.274),(2.717,.274),(2.429,.52),(2.733,.52)):
    pipe(b,[(x_,y_,z_+.0008*math.sin(x_*40)) for x_ in np.linspace(4.700,5.000,7)],.0045,10)
    for x_ in (4.700,5.000): lathe(b,[(0,-.0058),(.0045,-.004),(.0060,0),(.0045,.004),(0,.0058)],(x_,y_,z_),10)
b.obj('rackrail',M['iron']); b=b2; rk=np.random.default_rng(8)
for i in range(9): pts,brk,pith=section(int(rk.choice([2,4,4])),rk.uniform(.010,.017),200+i); a_=rk.random()*6.28; ro_=np.array([[math.cos(a_),math.sin(a_)],[-math.sin(a_),math.cos(a_)]]); piece(b,np.array([4.70+rk.normal(0,.03),.2505+.010+(.017 if i>5 else 0),2.20+(i%6)*.026+(.012 if i>5 else 0)]),rk.uniform(.17,.27),pts@ro_,brk,pith@ro_,.014,rk.normal(.12,.13 if i<6 else .4),rk.normal(0,.01),300+i)      # kindling
b.obj('logpile',[M['bark'],M['endGrain'],M['split']],smooth=50)
dice(149538840279070222780773443542430677270,361755331)
def ember_mat(name):
    """charcoal. the geometry knows how hot and how ashy each spot is: glow runs from dark red to orange, ash covers what has cooled"""
    s=N(name); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; sp=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]); n60=s.noise(pos,75.,5,.65); n9=s.noise(pos,330.,4,.6); h=s.math('MULTIPLY',sp.outputs[0],s.ramp(n60,.22,.66,.45,1.12),clamp=True)
    cr=s.n('ShaderNodeValToRGB',Fac=h); e=cr.color_ramp.elements; e[0].position=.05; e[0].color=(0,0,0,1); e[1].position=1.; e[1].color=(1.,.33,.040,1)
    for p_,c_ in ((.22,(.018,.0011,.0001)),(.45,(.16,.0125,.0007)),(.72,(.58,.092,.0055))): x=e.new(p_); x.color=c_+(1,)
    ash=s.math('MULTIPLY',s.ramp(s.math('ADD',sp.outputs[1],s.math('MULTIPLY',s.math('SUBTRACT',n60,.5),1.1)),.25,.95),.92); c=s.mix(n60,(.006,.0055,.005),(.022,.019,.017)); c=s.mix(ash,c,s.mix(n9,(.085,.079,.073),(.25,.238,.223)))
    p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',c); s.set(p,'Roughness',.95); s.set(p,'Specular IOR Level',.06); s.set(p,'Emission Color',cr.outputs[0]); s.set(p,'Emission Strength',GLOW*K); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.9,Distance=.004,Height=s.math('ADD',n60,s.math('MULTIPLY',n9,.35))).outputs[0]); return s.done(p.outputs[0])
GLOW=.55; M['char']=ember_mat('charlog'); b,b2=B(),B(); masonry.fuel(b,b2); b.obj('fuel',M['char'],smooth=50,weld=False); b2.obj('coals',ember_mat('coal'),smooth=40,weld=False); skip(2094,361755331)
g=110; u=np.linspace(-1,1,g); UU,VV=np.meshgrid(u,u,indexing='ij'); q=np.stack([UU.ravel()*6,VV.ravel()*11,0*UU.ravel()],1); hgt=.2555+.012*np.exp(-(UU**2+VV**2)*2.2)+(.007*fbm(q,5)+.004*np.abs(fbm(q*4,6,3))).reshape(g,g); P=np.stack([5.37+UU*.225,hgt,1.6+VV*.45],-1).reshape(-1,3); i=np.arange(g*g).reshape(g,g); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); b=B(); b.add(P,f,np.zeros((f.size,2)))
s=N('ash'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n1=s.noise(pos,16.,5,.65); n2=s.noise(pos,190.,4,.7); p=s.n('ShaderNodeBsdfPrincipled',Roughness=1.,Specular_IOR_Level=.1); s.set(p,'Base Color',s.mix(s.ramp(n1,.36,.62),s.mix(n2,(.02,.018,.017),(.10,.094,.088)),s.mix(n2,(.20,.19,.175),(.42,.40,.375)))); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=1.,Distance=.004,Height=n2).outputs[0]); b.obj('ash',s.done(p.outputs[0]),smooth=180)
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
def sawn(end,ua,rest,pith):
    """the two sawn ends show their rings, 5 mm apart round a pith that is not quite in the middle"""
    return lambda q,w,sg: np.stack([.5+(q[:,ua]-pith[0])/.36,.5+(q[:,1]-pith[1])/.36],1) if w==end else rest(q,w,sg)
def corbel_uv(row):
    """a short piece of a board, grain running into the wall"""
    def f(q,w,sg): va,wd=(1,.20) if w==2 else (2,.14); return np.stack([.21+.13*row+q[:,0]/timber.LEN,1-(row+.5+.985*np.clip(q[:,va]/wd,-.5,.5))/timber.KIND['wall'][0]],1)
    return f
def hew(p):
    """axe cuts in steps along the beam and a few long drying cracks"""
    p=p.copy(); c=p[:,2]/.14+1.2*vnoise(np.stack([p[:,2]*2.3,0*p[:,0],0*p[:,0]],1),5)+.5*p[:,1]/.115+40; i=np.floor(c); f=c-i; h=lambda k,s_: (np.sin(k*12.9898+s_*78.233)*43758.5453)%1; fr=np.clip((-p[:,0]-.10)/.05,0,1); un=np.clip((-p[:,1]-.03)/.025,0,1)
    d=.003*h(i,1)+(h(i,2)-.5)*.008*(f-.5)+(h(i,3)-.5)*.05*p[:,1]
    for z0,y0,L,dp in ((-.55,.016,.95,.012),(.30,-.014,1.2,.014),(.85,.022,.45,.009),(-.95,-.02,.35,.008)): e=np.clip(1-((p[:,2]-z0)/(L/2))**2,0,1); d=d+dp*e*np.exp(-((p[:,1]-y0-.006*np.sin(p[:,2]*7+z0*5))/.0025)**2)
    p[:,0]+=fr*d; p[:,1]+=un*(.003*h(i,4)+(h(i,5)-.5)*.008*(f-.5)); return p
b=B(); sz=(.31,.115,2.28); slab(b,(4.985,1.40,1.6),sz,r=.007,n=(24,46,260),disp=.0022,freq=14,grain=(3,3,.25),octv=6,warp=.007,warpf=1.8,taper=hew,uvmode=sawn(2,0,beam_uv(4,.13,2,sz),(.03,-.02)),mi=lambda w,sg: 1 if w==2 else 0,seed=9,rnd=(.5,.5,.5,1))
for zc,rw in ((.75,7),(2.45,12)):
    sz=(.215,.20,.115); q_=lambda p: np.stack([p[:,0],np.where((p[:,1]<0)&(p[:,0]<.02),p[:,1]+np.clip((.02-p[:,0])/.13,0,1)**1.7*.105*(-p[:,1]/.10),p[:,1]),p[:,2]],1); slab(b,(5.01,1.245,zc),sz,r=.007,n=(30,26,14),disp=.0028,freq=9,grain=(.4,3,3),octv=5,warp=.004,warpf=3,uvmode=sawn(0,2,corbel_uv(rw+4),(.02,.045)),mi=lambda w,sg: 1 if w==0 else 2,taper=q_,seed=int(zc*100),rnd=rc())
b.obj('mantel',[M['hewn'],M['endsaw'],M['brk']],smooth=60)
# ---------------- rug: real pile
from PIL import Image
im=np.asarray(Image.open(S+J['mats'][26]['tex']).convert('RGB')).astype(np.float32)/255; im=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4); print('rug tex',im.shape)
kk=im.shape[1]/1400; hw=im.shape[1]//2; a0,p0=87*kk,84.85*kk; p1=(hw-a0)/7.5; X=np.arange(hw); n_=np.floor((X-a0)/p1+.5); u_=(X-a0)/p1-n_; n_=np.where((n_>=7)&(u_>0),n_-2,n_); src=np.clip(np.where(X<a0,X,a0+(n_+u_)*p0),0,hw-1).astype(int)   # 16 rosettes at one even step instead of two colliding in the middle
for y0,y1 in ((41,127),(836,921)): s_=slice(round(y0*kk),round(y1*kk)); im[s_]=np.concatenate([im[s_][:,src],im[s_][:,::-1][:,src][:,::-1]],1)
rx0,rx1,rz0,rz1=1.14,4.44,1.35,3.65; RG=np.random.default_rng(17); b=B(); slab(b,((rx0+rx1)/2,.0035,2.5),(3.30,.006,2.30),r=.002,n=(60,1,50),warp=.002,warpf=1.5,rnd=rc()); b.obj('rugbase',flat('rugbase',(.05,.025,.018),1.))
if a.rug:
    st_=math.sqrt(3.292*2.292/(2*a.rug)); gx,gz=np.meshgrid(np.arange(rx0+.004,rx1-.004,st_),np.arange(rz0+.004,rz1-.004,st_),indexing='ij'); n=gx.size; px=gx.ravel()+RG.uniform(-.42,.42,n)*st_; pz=gz.ravel()+RG.uniform(-.30,.30,n)*st_     # knots sit in rows, two ends each
    kn_=.0029; qq=np.stack([px*4.,0*px,pz*4.],1); uu=((np.floor(px/kn_)+.5)*kn_-rx0+.0035*vnoise(qq,21)+.0012*vnoise(qq*7,23))/3.3; vv=((np.floor(pz/kn_*.86)+.5)*kn_/.86-rz0+.0035*vnoise(qq,22)+.0012*vnoise(qq*7,24))/2.3; ih,iw=im.shape[:2]; col=im[np.clip((vv*ih).astype(int),0,ih-1),np.clip((uu*iw).astype(int),0,iw-1)]
    q=np.stack([px,0*px,pz],1); wear=.5+.5*fbm(q*1.1,71,4); abr=vnoise(np.stack([0*px,0*px,pz*7],1),5)+.6*vnoise(np.stack([px*.4,0*px,pz*46],1),15); g=col.mean(1,keepdims=True); col=g+(col-g)*.84; col=col*(.80+.34*wear)[:,None]*(1+.10*abr)[:,None]*(1+RG.normal(0,.10,n))[:,None]; col=np.clip(col*np.array([.92,.93,.98])+.005*wear[:,None],.004,.75)
    ln=.0056*(.66+.44*wear)*(1+RG.normal(0,.07,n)); lean=np.array([-.0017,.0005])+.0016*np.stack([vnoise(q*2.1,6)+.45*vnoise(q*17,8),vnoise(q*1.9,7)+.45*vnoise(q*17,9)],1)+RG.normal(0,.0006,(n,2)); base=np.stack([px,-pz,np.full(n,.0055)],1); mid=base+np.c_[lean[:,0]*.35,-lean[:,1]*.35,ln*.6]; tip=base+np.c_[lean[:,0],-lean[:,1],ln]      # the nap lies one way
    hc=bpy.data.hair_curves.new('pile'); hc.add_curves([3]*n); hc.attributes['position'].data.foreach_set('vector',np.stack([base,mid,tip],1).astype(np.float32).ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.float32([.52,.50,.33])*min(st_,.0045),n)); ca=hc.attributes.new('tuft','FLOAT_COLOR','CURVE'); ca.data.foreach_set('color',np.c_[col,np.ones(n)].astype(np.float32).ravel())
    s=N('wool'); at=s.n('ShaderNodeAttribute',{'attribute_name':'tuft'}); hi=s.n('ShaderNodeHairInfo').outputs['Intercept']; p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.ramp(hi,0.,.8,.55,0.),at.outputs[0],(.01,.006,.005))); s.set(p,'Roughness',.80); s.set(p,'Sheen Weight',.3); hc.materials.append(s.done(p.outputs[0])); ho=bpy.data.objects.new('pile',hc); sc.collection.objects.link(ho)
    # fringe: the warp threads of the rug, knotted once, 9-12 cm, trodden and tangled
    fr=[]; fc=[]; ts=np.array([0,.05,.09,.13,.26,.42,.58,.74,.88,1.])
    for ex,sg in ((rx0,-1),(rx1,1)):
        b=B(); slab(b,(ex+sg*.004,.0040,2.5),(.012,.0055,2.29),r=.002,n=(2,1,400),disp=.0012,freq=160,seed=3,rnd=rc()); b.obj('rugend',flat('rugend',(.40,.33,.235),.95,bump=1.,bumps=420))      # flat woven end the threads hang from
        for zz in np.arange(rz0+.008,rz1-.006,.0092):
            zz+=RG.normal(0,.0010); 
            if RG.random()<.025: continue
            L=RG.normal(.094,.010)*(.55 if RG.random()<.05 else 1); an=RG.normal(0,.13)+.55*vnoise(np.array([[ex,0,zz*2.3]]),3)[0]+.35*vnoise(np.array([[ex,0,zz*9]]),4)[0]; bd_=RG.normal(0,.55)+.6*vnoise(np.array([[ex,0,zz*5]]),7)[0]; ln_=RG.uniform(.4,1.5); tc_=np.array([.47,.395,.285])*np.clip(RG.normal(1,.12),.7,1.3)*np.array([1,1+RG.normal(0,.02),1+RG.normal(0,.06)]); lift=max(RG.normal(0,.004),0)
            for j in range(17):
                ph_=2*np.pi*j/17+RG.normal(0,.2); l_=L*RG.uniform(.72,1.06); w1,w2=RG.normal(0,1,2); sp_=RG.normal(0,.0050)*ln_; rad=np.where(ts<.11,.0021,.0017+.0036*np.clip(ts-.13,0,1)); th_=an+bd_*ts+.16*w1*np.sin(ts*5+w2)*ts; dx_=np.concatenate([[0],np.cumsum(np.diff(ts)*np.cos(th_[1:]))])*l_; dz_=np.concatenate([[0],np.cumsum(np.diff(ts)*np.sin(th_[1:]))])*l_
                hy=.0012+np.maximum(0,.0030*np.exp(-ts*7)+rad*(.55+.55*math.sin(ph_))*np.where(ts<.13,1.25,np.clip(1.1-ts,.12,1)))+lift*np.sin(np.pi*ts)**2+np.where(np.abs(ts-.09)<.03,.0012,0); fr.append(np.stack([ex+sg*(.006+dx_),hy,zz+dz_+rad*math.cos(ph_)*(1.25 if j%2 else .8)+sp_*ts**2],1)); fc.append(tc_*RG.uniform(.80,1.15))
    fr=np.array(fr); m_=len(ts); hc=bpy.data.hair_curves.new('fringe'); hc.add_curves([m_]*len(fr)); w=np.stack([fr[...,0],-fr[...,2],fr[...,1]],-1); hc.attributes['position'].data.foreach_set('vector',w.astype(np.float32).ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.float32([.0006,.0006,.0007,.0006,.00055,.0005,.0005,.00045,.0004,.0003]),len(fr))); ca=hc.attributes.new('tuft','FLOAT_COLOR','CURVE'); ca.data.foreach_set('color',np.c_[np.array(fc),np.ones(len(fc))].astype(np.float32).ravel())
    s=N('cotton'); at=s.n('ShaderNodeAttribute',{'attribute_name':'tuft'}); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n1=s.noise(pos,7.,4,.6); hi=s.n('ShaderNodeHairInfo').outputs['Intercept']; p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.math('ADD',s.ramp(n1,.42,.75,0,.55),s.ramp(hi,.55,1.,0,.28),clamp=True),at.outputs[0],(.17,.125,.082))); s.set(p,'Roughness',.9); hc.materials.append(s.done(p.outputs[0])); ho=bpy.data.objects.new('fringe',hc); sc.collection.objects.link(ho); print('pile',n,'fringe',len(fr))
print('rug',round(time.time()-T0,1))
# ---------------- willow basket, woven for real, with a knitted throw that hangs over its rim
def willow():
    s=N('willow'); g=s.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; sp=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]); uv=s.n('ShaderNodeUVMap').outputs[0]; st=s.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'}); s.set(st,0,uv); s.set(st,1,(150.,4.,1.)); fib=s.noise(st.outputs[0],1.,4,.6); n1=s.noise(pos,9.,4,.6); n2=s.noise(pos,60.,4,.65)
    c=s.mix(sp.outputs[0],(.235,.158,.090),(.335,.255,.165)); c=s.mix(s.ramp(sp.outputs[1],.55,1.,0,.75),c,(.130,.078,.042)); c=s.mix(s.ramp(sp.outputs[2],.80,.95,0,.6),c,(.215,.195,.150)); c=s.mix(s.ramp(fib,.35,.75,0,.45),c,s.mix(1.,c,(.45,.38,.32),'MULTIPLY')); c=s.mix(s.ramp(s.math('ADD',n1,s.math('MULTIPLY',s.math('SUBTRACT',n2,.5),.5)),.45,.75,0,.6),c,s.mix(1.,c,(.42,.36,.30),'MULTIPLY'))
    p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',c); s.set(p,'Roughness',s.math('ADD',.40,s.math('MULTIPLY',n2,.35))); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.55,Distance=.0012,Height=s.math('ADD',fib,s.math('MULTIPLY',n2,.7))).outputs[0]); return s.done(p.outputs[0])
b=B(); cx,cz=2.0,1.25; ns=26; rb=np.random.default_rng(29); sr=lambda: (rb.random(),rb.random(),rb.random(),1)
prof=lambda y: .178+.045*np.sin(min(y/.30,1)*1.5)
sa=2*np.pi*np.arange(ns)/ns+rb.normal(0,.018,ns)
for th in sa:
    for off in (-.0042,.0042): pipe(b,[((cx+prof(y)*math.cos(th+off/.2+.004*math.sin(y*21+th*7))),y+.004,cz+prof(y)*math.sin(th+off/.2+.004*math.sin(y*21+th*7))) for y in np.linspace(0,.31,16)],.0032*rb.uniform(.85,1.12),8,sr())
y=.010; j=0
while y<.305:      # each round is woven from three rods of their own colour and thickness
    r0=rb.uniform(.0036,.0054); th0=rb.random()*6.28; cutt=np.sort(rb.random(2))*4+1.; ed_=[th0,th0+cutt[0],th0+cutt[1],th0+2*np.pi]; wv=rb.random()*6.28
    for e0,e1 in zip(ed_[:-1],ed_[1:]):
        t=np.linspace(e0-.10,e1+.10,max(int((e1-e0)*32),14)); f_=np.interp(t%(2*np.pi),np.r_[sa[-1]-2*np.pi,sa,sa[0]+2*np.pi],np.arange(-1,ns+1)); s_=np.cos(np.pi*f_)*(1 if j%2 else -1); e_=np.clip(np.minimum(t-t[0],t[-1]-t)/.10,0,1); rr=prof(y)+.0068*s_*(.75+.25*e_)-(1-e_)*.004; rq=r0*rb.uniform(.90,1.10)*(.72+.28*e_)*(1+.06*np.sin(t*7+wv)); pipe(b,np.stack([cx+rr*np.cos(t),y+.0016*np.sin(t*3+wv)+.0007*np.sin(t*11+j),cz+rr*np.sin(t)],1),rq,8,sr(),uvs=.3)
    y+=r0*1.86; j+=1
t=np.linspace(0,2*np.pi,520)
for q in range(4): ph=q*np.pi/2; pipe(b,np.stack([cx+(prof(.3)+.0085*np.cos(t*17+ph)*(1+.12*np.sin(t*5+q)))*np.cos(t),.314+.0085*np.sin(t*17+ph)+.0015*np.sin(t*3+q),cz+(prof(.3)+.0085*np.cos(t*17+ph))*np.sin(t)],1),.0050*rb.uniform(.88,1.1),8,sr())
b.obj('basket',willow(),smooth=180)
# the throw: a flat knitted cloth, bunched up inside, one end folded out over the rim. (A,Bc): place on the cloth in metres
A_,Bc=np.meshgrid(np.arange(-.250,.418,.00125),np.arange(-.215,.215,.00125),indexing='ij'); sh=A_.shape; q=np.stack([A_.ravel()*5.5,Bc.ravel()*5.5,0*A_.ravel()],1); ea=np.array([math.cos(1.02),0,math.sin(1.02)]); eb=np.array([-ea[2],0,ea[0]]); Rr=.232; n1=vnoise(q*.55,3).reshape(sh); n2=vnoise(q*1.1+7,5).reshape(sh); fd=1-np.abs(np.sin(Bc*21+1.9*n1+A_*4)); fd2=1-np.abs(np.sin((A_*.75+Bc*.55)*19+2.4*n2))
b_=Bc*(.92+.05*n1); ar=np.sqrt(np.maximum(Rr**2-b_**2,.004)); e=A_-ar; bump_=.034*(1-fd**1.5)+.024*(1-fd2**1.5)+.026*n1+.014*n2; rho=np.hypot(A_,Bc); dome=.352-.9*np.clip(rho-.05,0,1)**2; tuck=np.clip((rho-.165)/.035,0,1)*(A_<ar-.02)*np.clip((ar-.02-A_)/.05,0,1); near=np.clip(1-np.abs(e+.01)/.075,0,1); ytop=.3345
X=np.minimum(A_,ar); Yh=(dome+bump_-.075*tuck)*(1-near)+near*(ytop+.42*np.maximum(bump_,0)); rt=.016; ph=np.clip(e/rt,0,np.pi/2); dn=np.maximum(e-rt*np.pi/2,0); sway=np.clip(dn/.10,0,1); X=X+np.where(e>0,rt*np.sin(ph)+(.25+.75*sway)*(.013*np.sin(Bc*34+2.6*n1+A_*3)+.007*np.sin(Bc*71+3.*n2)+.007*n2+.008),0); Yh=np.where(e>0,ytop+.42*np.maximum(bump_,0)*np.clip(1-dn/.05,0,1)-rt*(1-np.cos(ph))-dn*(1+.10*n1+.55*Bc),Yh); ro=np.hypot(X,b_); lim=np.where(e>0,9.,.205); sc_=np.minimum(1,lim/np.maximum(ro,1e-6)); b2_=b_*np.where(e>0,1-.10*sway,1)
P=np.array([cx,0,cz])+(X*sc_)[...,None]*ea+(b2_*sc_)[...,None]*eb+Yh[...,None]*np.array([0,1.,0])
du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); nn=np.cross(dv,du); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)+1e-9; nn*=np.sign((nn*np.array([0,1.,0])).sum(-1,keepdims=True).mean())
wl,co_=.0092,.0070; ww=Bc/wl+.12*n2; fr_=ww-np.floor(ww); rib=np.abs(np.sin(np.pi*ww))**.65; cs_=A_/co_+1.15*np.abs(fr_-.5); st_=.5+.5*np.sin(2*np.pi*cs_); hem=np.clip((np.maximum(np.abs(Bc)/.215,(A_-.0)/.418)-.955)/.01,0,1); knit=(.0032*rib*(.50+.50*st_))*(1-hem)+hem*(.0016*np.abs(np.sin(np.pi*A_/co_)))*1.; P=P+nn*knit[...,None]
i=np.arange(A_.size).reshape(sh); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); uv=np.stack([A_.ravel(),Bc.ravel()],1); b=B(); b.add(P.reshape(-1,3),f,uv[f].reshape(-1,2),rc())
s=N('knit'); uv_=s.n('ShaderNodeSeparateXYZ',Vector=s.n('ShaderNodeUVMap').outputs[0]); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n1_=s.noise(pos,320.,4,.7); n2_=s.noise(pos,34.,4,.6); band=s.math('MULTIPLY',s.ramp(uv_.outputs[0],.334,.336),s.ramp(uv_.outputs[0],.366,.364)); band2=s.math('MULTIPLY',s.ramp(uv_.outputs[0],.309,.311),s.ramp(uv_.outputs[0],.322,.320)); c=s.mix(s.ramp(n2_,.35,.7),(.185,.138,.088),(.260,.198,.130)); c=s.mix(s.math('MAXIMUM',band,band2),c,(.105,.026,.020)); c=s.mix(s.ramp(n1_,.45,.75,0,.55),c,s.mix(1.,c,(.45,.42,.40),'MULTIPLY')); 
p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',c); s.set(p,'Roughness',.95); s.set(p,'Sheen Weight',.45); s.set(p,'Sheen Roughness',.5); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.5,Distance=.0012,Height=n1_).outputs[0]); knitM=s.done(p.outputs[0]); b.obj('basketwool',knitM,smooth=180,weld=False)
hp=[]      # tassels along the hanging hem
for jj in range(6,sh[1]-6,7):
    h0=P[-1,jj]; d0=eb*rb.normal(0,.12)+ea*rb.normal(.05,.08)-np.array([0,1.,0]); hp+=[np.stack([h0+d0*q*.052*l1+(eb*w1+ea*w2)*.0028*(q>0)*(1+1.2*q)+rb.normal(0,.0009,3) for q in (0,.1,.35,.7,1.)]) for w1,w2,l1 in np.c_[rb.normal(0,1,(12,2)),rb.uniform(.75,1.05,12)]]
hp=np.array(hp); hc=bpy.data.hair_curves.new('tassels'); hc.add_curves([5]*len(hp)); hc.attributes['position'].data.foreach_set('vector',np.stack([hp[...,0],-hp[...,2],hp[...,1]],-1).astype(np.float32).ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.full(len(hp)*5,.0007,np.float32)); hc.materials.append(flat('tassel',(.17,.14,.11),.95)); ho=bpy.data.objects.new('tassels',hc); sc.collection.objects.link(ho)
nf=34000; fi=rb.integers(2,sh[0]-2,nf); fj=rb.integers(2,sh[1]-2,nf); p0=P[fi,fj]; d_=nn[fi,fj]*rb.uniform(.4,1.,(nf,1))+rb.normal(0,.75,(nf,3)); d_/=np.linalg.norm(d_,axis=1,keepdims=True); l_=rb.uniform(.0025,.0085,(nf,1)); d2=d_+rb.normal(0,.7,(nf,3)); p1_=p0+d_*l_*.5; p2_=p1_+d2*l_*.4; fz=np.stack([p0,p1_,p2_],1); fz=np.stack([fz[...,0],-fz[...,2],fz[...,1]],-1); hc=bpy.data.hair_curves.new('fuzz'); hc.add_curves([3]*nf); hc.attributes['position'].data.foreach_set('vector',fz.astype(np.float32).ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.full(nf*3,.00005,np.float32)); hc.materials.append(flat('fuzz',(.24,.205,.16),.95)); ho=bpy.data.objects.new('fuzz',hc); sc.collection.objects.link(ho)
# ---------------- copper kettle and fire tools
def copper():
    s=N('kettle'); g=s.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; nz=s.n('ShaderNodeSeparateXYZ',Vector=g.outputs['Normal']).outputs[2]; ht=s.n('ShaderNodeSeparateXYZ',Vector=pos).outputs[2]; n1=s.noise(pos,16.,5,.62,.4); n2=s.noise(pos,70.,5,.65,.6); n3=s.noise(pos,260.,3,.6)
    vs=s.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'}); s.set(vs,0,pos); s.set(vs,1,(22.,22.,420.)); rub=s.noise(vs.outputs[0],1.,3,.6)      # rubbed round and round with a cloth
    tar=s.math('MULTIPLY',s.ramp(s.math('ADD',n1,s.math('MULTIPLY',s.math('SUBTRACT',n2,.5),.5)),.44,.66),.62); soot_=s.math('MULTIPLY',s.ramp(s.math('ADD',ht,s.math('MULTIPLY',s.math('SUBTRACT',n1,.5),.07)),.318,.252),.92)
    c=s.mix(tar,(.90,.46,.30),(.44,.185,.095)); c=s.mix(s.ramp(n2,.60,.76,0,.35),c,(.30,.13,.085)); c=s.mix(soot_,c,(.030,.022,.018)); r=s.math('ADD',.13,s.math('ADD',s.math('MULTIPLY',tar,.22),s.math('ADD',s.math('MULTIPLY',s.ramp(n2,.42,.70),.11),s.math('MULTIPLY',rub,.07)))); r=s.math('ADD',r,s.math('MULTIPLY',soot_,.4),clamp=True)
    p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',c); s.set(p,'Roughness',r); s.set(p,'Metallic',s.math('SUBTRACT',1.,s.math('MULTIPLY',soot_,.85))); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.22,Distance=.003,Height=s.math('ADD',s.noise(pos,24.,2,.5),s.math('MULTIPLY',n3,.05))).outputs[0]); return s.done(p.outputs[0])
kc=np.array([4.80,.250,1.13]); M['kettle']=copper(); M['brassOld']=photo('brassOld','brass',tint=(.60,.47,.28),rough=(.24,.60),metal=1,var=.05,grime=.75,grime_scale=26,dust=0,edge=0,normal=.4); b=B()
body=[(0,.002),(.080,.002),(.0845,.000),(.0875,.0015),(.0880,.0045),(.0868,.0075),(.0885,.011)]+[(.0885+.0215*math.sin(q)**.85,.011+.046*(q/(np.pi/2))) for q in np.linspace(.12,np.pi/2,9)]+[(.110*math.cos(q)**.62*(1-.02*q)+.0,.057+.068*math.sin(q)) for q in np.linspace(.10,1.22,14)]+[(.0525,.1262),(.0505,.1285),(.0505,.1335),(.0520,.1350),(.0520,.1368),(.0495,.1375)]
lathe(b,body,kc,128,wob=.0007,seed=4)
lathe(b,[(.0498,.1370),(.0490,.1385),(.0470,.1398),(.040,.1440),(.029,.1482),(.0165,.1505),(.0085,.1512),(.0055,.1525)],kc,80,wob=.0002,seed=6); dk=np.array([-.1452,0,-.158]); dk/=np.linalg.norm(dk); sk=np.array([-dk[2],0,dk[0]]); at=lambda r_,y_,s_=0.: kc+dk*r_+sk*s_+np.array([0,y_,0])
sp_=np.array([(.080,.040),(.098,.044),(.116,.053),(.131,.068),(.143,.088),(.153,.110),(.164,.131),(.178,.148),(.194,.159),(.207,.164)]); u=np.linspace(0,1,40); from scipy.interpolate import CubicSpline; cs_=CubicSpline(np.linspace(0,1,len(sp_)),sp_); path=[at(*cs_(q)) for q in u]; rs=np.interp(u,[0,.10,.25,.5,.8,.97,1.],[.030,.027,.0215,.0150,.0112,.0104,.0118])
tube(b,path,rs,28); tube(b,path[:-14:-1],np.r_[.0118,rs[:-14:-1][1:]-.0016],28); tube(b,[at(.1035+.0022*i,.0460+.0012*i) for i in range(5)],[.0246,.0264,.0262,.0248,.0232],28)      # spout: swan neck, open mouth, soldered collar
b.obj('kettle',M['kettle'],smooth=50); b=B(); hr=.0715; lathe(b,[(.0045,.1515),(.0040,.156),(.0050,.1585),(.0095,.1620),(.0118,.1665),(.0112,.1715),(.0070,.1755),(0,.1765)],kc,28)
arch=[at(sg_*hr*math.cos(q)**.72*(1.03 if q>.1 else 1),.120+.128*math.sin(q)) for sg_,qs in ((-1,np.linspace(.02,np.pi/2,20)),(1,np.linspace(np.pi/2,.02,20)[1:])) for q in qs]; pipe(b,arch,.0040,12)
for sg_ in (-1,1):       # riveted lugs
    tl=.52*sg_; ro_=np.stack([dk*math.cos(tl)+np.array([0,-math.sin(tl),0]),dk*math.sin(tl)+np.array([0,math.cos(tl),0]),sk],1); c_=at(sg_*.0730,.1130); slab(b,c_+ro_[:,1]*.0030,(.026,.0042,.021),r=.0019,n=(5,1,5),rot=ro_,rnd=rc()); lathe(b,[(0,-.0072),(.0040,-.0065),(.0062,-.0030),(.0066,0),(.0062,.0030),(.0040,.0065),(0,.0072)],at(sg_*.0722,.1215),16)
    for s_ in (-.0066,.0066): V0=len(b.v); lathe(b,[(.0030,0),(.0027,.0011),(.0015,.0018),(0,.0020)],(0,0,0),12); q_=b.v[V0]; b.v[V0]=(q_@ro_.T+c_+ro_[:,1]*.0050+sk*s_+ro_[:,0]*.0060*sg_).astype(np.float32)
b.obj('kettlebrass',M['brassOld'],smooth=50); b=B(); ag=np.array(arch); mid_=ag[11:-11]; l_=np.linspace(-1,1,len(mid_)); pipe(b,mid_,.0062+.0032*np.sqrt(np.clip(1-l_**2,0,1))**.7,16,uvs=.2); b.obj('kettlegrip',flat('grip',(.055,.028,.014),.38,bump=.25,bumps=90))
b=B(); tc=np.array([4.955,.2505,.800]); lathe(b,[(0,.020),(.018,.020),(.026,.017),(.060,.0150),(.066,.0125),(.092,.0105),(.098,.008),(.102,.003),(.102,0),(0,0)],tc,64,wob=.0006,seed=2); lathe(b,[(.0125,.018),(.0095,.030),(.0066,.040),(.0066,.300),(.0095,.306),(.0110,.313),(.0095,.320),(.0066,.326),(.0062,.560),(.0100,.566),(.0125,.575),(.0100,.584),(.0060,.590),(.0058,.665),(.0090,.672)],tc,24)
pipe(b,[tc+np.array([0,.700+.030*math.sin(q),.026*math.cos(q)]) for q in np.linspace(-np.pi/2,1.5*np.pi,28)],.0050,10); TL=[(.0,.066),(1.62,.064),(3.10,.066),(4.70,.064)]; bt=B(); bb=B()
for i_,(an,rr) in enumerate(TL):
    d_=np.array([math.cos(an+.35),0,math.sin(an+.35)]); e_=np.array([-d_[2],0,d_[0]]); pipe(b,[tc+d_*q+np.array([0,.575+.012*math.sin(q/.066*2.6)-(.014 if q>.07 else 0)*0,0]) for q in np.linspace(.004,rr,8)]+[tc+d_*(rr+.012)+np.array([0,.586,0]),tc+d_*(rr+.016)+np.array([0,.600,0])],.0040,8); f_=tc+d_*rr; lean=np.array([d_[0]*.010,0,d_[2]*.010]); L0=.050 if i_!=2 else .155
    pipe(b,[f_+lean*(1-q)*1.+np.array([0,L0+(.590-L0)*q,0]) for q in np.linspace(0,1,8)],.0042,10); hb=f_+np.array([0,.590,0]); lathe(bt,[(.0042,-.006),(.0078,-.003),(.0082,.002),(.0056,.007),(.0060,.012),(.0078,.026),(.0088,.045),(.0080,.066),(.0062,.084),(.0056,.090),(.0084,.094),(.0088,.098),(.0060,.102),(.0072,.107),(.0098,.114),(.0092,.121),(.0050,.126),(0,.127)],hb,24)
    ft=f_+lean
    if i_==0: pipe(b,[ft+np.array([0,.052,0]),ft+np.array([0,.030,0]),ft+np.array([0,.012,0])+e_*.002],[.0042,.0040,.0012],10); pipe(b,[ft+np.array([0,.060,0]),ft+np.array([0,.052,0])+e_*.012,ft+np.array([0,.052,0])+e_*.026,ft+np.array([0,.062,0])+e_*.034],[.0042,.0042,.0034,.0012],10)      # poker
    elif i_==1:       # shovel: a dished pan
        U_,V_=np.meshgrid(np.linspace(-1,1,17),np.linspace(0,1,19),indexing='ij'); hw_=.044*(.62+.38*np.clip(V_*3,0,1)**.6); P=ft+(U_*hw_)[...,None]*e_+(-V_*.115+.118)[...,None]*np.array([0,1,0])+(.010*np.abs(U_)**3+.012*np.clip(1-V_*5,0,1)*(1-U_**2)*0+.006*V_**2)[...,None]*d_; i=np.arange(17*19).reshape(17,19); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); b.add(P.reshape(-1,3),f,np.zeros((f.size,2))); b.add(P.reshape(-1,3)+d_*.0012,f[:,::-1],np.zeros((f.size,2)))
    elif i_==2:       # brush
        lathe(b,[(.0045,.172),(.012,.166),(.0145,.150),(.0145,.138),(0,.138)],ft,20); rb_=np.random.default_rng(3)
        for q in range(420): r0_,a0_=.0135*math.sqrt(rb_.random()),rb_.random()*6.28; k_=rb_.uniform(1.4,2.2); v_=np.array([math.cos(a0_),0,math.sin(a0_)]); l_=rb_.uniform(.090,.108); pipe(bb,[ft+v_*r0_+np.array([0,.140,0]),ft+v_*r0_*(1+k_*.35)+np.array([0,.140-l_*.5,0]),ft+v_*r0_*(1+k_)+rb_.normal(0,.002,3)+np.array([0,.140-l_,0])],.00055,4)
    else:             # tongs
        for sg in (-1,1): pipe(b,[ft+np.array([0,.30,0])+e_*.002*sg,ft+np.array([0,.20,0])+e_*.013*sg,ft+np.array([0,.10,0])+e_*.017*sg,ft+np.array([0,.030,0])+e_*.008*sg,ft+np.array([0,.018,0])+e_*.003*sg],[.0032,.0032,.0032,.0036,.0050],8)
b.obj('firetools',flat('toolblack',(.022,.020,.019),.46,.35,bump=.35,bumps=260),smooth=45); bt.obj('toolgrips',M['brassOld'],smooth=40); bb.obj('bristles',flat('bristle',(.10,.070,.045),.75),weld=False,smooth=180)
# ---------------- signs of life
def mug(b,c,r=.040,h=.092,rnd=None):
    lathe(b,[(0,0),(r*.9,0),(r,.006),(r*1.02,h*.5),(r*1.0,h),(r*.95,h+.002),(r*.90,h-.004),(r*.90,.012),(0,.010)],c,64,rnd or rc()); t=np.linspace(-1.25,1.25,18); pipe(b,[(c[0]+math.cos(.6)*(r+.028*math.cos(x)-.002),c[1]+h*.5+.030*math.sin(x),c[2]+math.sin(.6)*(r+.028*math.cos(x)-.002)) for x in t],.0052,12)
b=B(); mug(b,(4.72,.252,1.88)); b.obj('mug2',M['ceramic'],smooth=50); b=B(); lathe(b,[(0,0),(.0355,0)],(4.72,.252+.070,1.88),48); b.obj('tea2',M['tea'])
b=B()                                     # matchbox, spilled matches, a few books lying on the mantel, a closed book on the hearth
slab(b,(4.93,1.470,2.52),(.036,.015,.056),r=.001,n=(2,2,2),rot=np.array(Matrix.Rotation(.4,3,'Y')),rnd=rc()); b.obj('matchbox',flat('matchbox',(.36,.09,.05),.7))
b=B()
for i in range(4): an=R.random()*3; tube(b,[(4.90+R.random()*.03,1.4605,2.44+i*.012),(4.90+.045*math.cos(an),1.4605,2.44+i*.012+.045*math.sin(an))],.0011,6)
b.obj('matches',flat('match',(.62,.48,.30),.9))
cols=[(.058,.015,.012),(.030,.045,.030),(.040,.045,.075),(.16,.11,.055)]
def book(c,sz,yaw,col,seed):
    ro=np.array(Matrix.Rotation(yaw,3,'Y')); b=B(); w,h,d=sz
    for sy in (-1,1): slab(b,np.array(c)+ro@np.array([0,sy*(h/2-.0015),0]),(w,.003,d),r=.0012,n=(10,1,14),rot=ro,warp=.0008,seed=seed,rnd=rc())
    slab(b,np.array(c)+ro@np.array([-w/2+.002,0,0]),(.004,h,d),r=.002,n=(1,6,14),rot=ro,rnd=rc()); s=N('cover%d'%seed); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n=s.noise(pos,24,5,.6); e=s.n('ShaderNodeBevel',{'samples':4},Radius=.003); dt=s.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'}); s.set(dt,0,e.outputs[0]); s.set(dt,1,s.n('ShaderNodeNewGeometry').outputs['Normal']); w_=s.ramp(dt.outputs['Value'],.98,.8); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.math('MULTIPLY',w_,.6),s.mix(s.ramp(n,.4,.75,0,.5),tuple(col),tuple(v*.45 for v in col)),(.34,.27,.18))); s.set(p,'Roughness',.72); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.3,Distance=.001,Height=s.noise(pos,1100,2)).outputs[0]); b.obj('cover',s.done(p.outputs[0])); b=B(); slab(b,np.array(c)+ro@np.array([.002,0,0]),(w-.008,h-.006,d-.008),r=.001,n=(2,30,2),rot=ro,disp=.0006,freq=1,grain=(1,900,1)); b.obj('pages',M['paper'])
book((4.70,.270,1.56),(.142,.034,.21),-.30,cols[0],1); book((4.97,1.475,1.36),(.13,.030,.19),.12,cols[1],2); book((4.965,1.503,1.365),(.12,.026,.18),-.22,cols[2],3)
def shelf_books():
    s=N('bookcloth'); uv=s.n('ShaderNodeUVMap').outputs[0]; c=s.img(GEN+'spines.jpg',uv); g_=s.img(GEN+'spines_g.png',uv,False); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n=s.noise(pos,40.,5,.65); e=s.n('ShaderNodeBevel',{'samples':4},Radius=.003); dt=s.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'}); s.set(dt,0,e.outputs[0]); s.set(dt,1,s.n('ShaderNodeNewGeometry').outputs['Normal']); w_=s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(dt.outputs['Value'],.985,.80),s.ramp(n,.3,.6)),.5); at=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0])
    gl=s.ramp(g_,.35,.75); wo=s.n('ShaderNodeSeparateXYZ',Vector=pos); sn=lambda o_: s.math('SINE',s.math('MULTIPLY',o_,2*math.pi/.0011)); weave=s.math('MULTIPLY',sn(s.math('ADD',wo.outputs[0],wo.outputs[1])),sn(wo.outputs[2])); hs=s.n('ShaderNodeHueSaturation',Color=c); s.set(hs,'Value',s.math('ADD',.62,s.math('MULTIPLY',at.outputs[1],.55))); s.set(hs,'Saturation',s.math('ADD',.85,s.math('MULTIPLY',at.outputs[2],.35)))
    p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(w_,hs.outputs[0],(.26,.20,.13))); s.set(p,'Metallic',s.math('MULTIPLY',gl,.85)); s.set(p,'Roughness',s.math('SUBTRACT',s.math('ADD',.56,s.math('MULTIPLY',n,.35)),s.math('MULTIPLY',gl,.30))); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.30,Distance=.0006,Height=s.math('ADD',weave,s.math('MULTIPLY',s.noise(pos,900.,3,.6),1.4))).outputs[0]); cm=s.done(p.outputs[0])
    cb,pb=B(),B(); r_=np.random.default_rng(77); left={0:[],1:[]}
    def one(c,sz,ang,seed):   # c: middle of the foot of the spine edge; stands upright, spine to the room
        w,h,d=sz; ro=np.array(Matrix.Rotation(ang,3,'Z')); off=lambda v: np.array(c)+ro@np.array(v,float); cl=(r_.random(),r_.random(),r_.random(),1); th=0 if w<.028 else 1
        if not left[th]: left[th]=list(r_.permutation(24)+24*th)
        id_=int(left[th].pop()); ci,cj=id_%12,id_//12; U=lambda q: (ci+q*.8)/12; Vv=lambda q: 1-(cj+1-np.clip(q,.004,.996))/4; pl=lambda q,w_a,sg: np.stack([np.full(len(q),(ci+.90)/12)+q[:,2]*.03,Vv(q[:,1]/h+.5)],1)
        for sg in (-1,1): slab(cb,off((sg*(w/2-.0013),h/2,-d/2)),(.0026,h,d),r=.0011,n=(1,12,8),rot=ro,warp=.0008,seed=seed,rnd=cl,uvmode=pl)
        t=np.linspace(-1,1,13); ys=np.linspace(0,h,40); Y_,T_=np.meshgrid(ys,t,indexing='ij'); v_=Y_/h; band=sum(np.exp(-((v_-(1-q))/.0085)**2) for q in (.16,.34,.52,.70,.86)) if id_ in LEATH else 0
        P=np.stack([w/2*T_,Y_,(.0058 if w>.02 else .0036)*np.sqrt(np.maximum(1-T_**2,0))+.0007*vnoise(np.stack([T_.ravel()*2,Y_.ravel()*30,np.full(520,seed)],1),seed).reshape(40,13)+.0016*band*(1-T_**4)-.0014*np.exp(-np.minimum(v_,1-v_)*h/.0035)*(1-.5*np.abs(T_))],-1).reshape(-1,3)@ro.T+np.array(c)
        i=np.arange(40*13).reshape(40,13); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); uv_=np.stack([np.tile(U((t+1)/2*.985+.0075),40),np.repeat(Vv(ys/h),13)],1); cb.add(P,f,uv_[f].reshape(-1,2),cl)
        slab(pb,off((0,h/2-.0005,-d/2-.001)),(w-.005,h-.008,d-.006),r=.001,n=(6,2,2),rot=ro,disp=.0005,freq=1,grain=(900,1,1),rnd=rc())
    k=0
    for y,x0,x1,gap in ((.45,.42,1.88,.12),(.80,.36,1.62,.08),(1.15,.38,1.90,.10),(1.50,.36,1.52,.1),(1.85,.40,1.86,.12)):
        x=x0
        while x<x1-.02:
            w=float(np.clip(r_.lognormal(math.log(.027),.38),.012,.058)); h=float(np.clip(r_.choice([.185,.205,.225,.25],p=[.25,.35,.28,.12])+r_.normal(0,.006),.165,.28)); d=h*r_.uniform(.62,.74); lean=r_.normal(0,.010)
            if r_.random()<gap*.45: x+=r_.uniform(.015,.05); lean=r_.uniform(.06,.16)
            one((x+w/2,y+.001+abs(math.sin(lean))*w/2,.252+r_.normal(0,.009)-.012*(r_.random()<.12)),(w,h,d),lean,k); x+=w+.0010+abs(math.sin(lean))*h*.55; k+=1
        yy=y+.001
        if x1<1.7:      # a lying stack at the free end, backs to the room
            for j in range(3):
                w,h,d=r_.uniform(.020,.036),r_.uniform(.19,.22),r_.uniform(.14,.16); n0,n1=len(cb.v),len(pb.v); one((0,0,0),(w,h,d),0,k); ro=np.array(Matrix.Rotation(-np.pi/2,3,'Z')); ry=np.array(Matrix.Rotation(r_.normal(0,.10),3,'Y')); c0=np.array([1.775+r_.normal(0,.008),yy+w/2,.225+r_.normal(0,.012)])      # top of the back to the right
                for bb_,m0 in ((cb,n0),(pb,n1)):
                    for q in range(m0,len(bb_.v)): bb_.v[q]=((bb_.v[q]-np.array([0,h/2,0]))@ro.T@ry.T+c0).astype(np.float32)
                yy+=w+.0008; k+=1
    cb.obj('shelfcovers',cm,smooth=40); pb.obj('shelfpages',M['paper'],smooth=40); print('books',k)
LEATH=set(np.load(GEN+'spines_kind.npy').tolist()); shelf_books()
# reading glasses on the hearth book: dark horn rims towards the reader, arms open behind them
b=B(); bl2=B(); g0=np.array([4.705,.2885,1.575]); to=np.array([3.05-g0[0],0,3.75-g0[2]]); to/=np.linalg.norm(to); ay=math.atan2(to[0],to[2])+.40; fz=np.array([math.sin(ay),0,math.cos(ay)]); fx=np.array([fz[2],0,-fz[0]]); tilt=.10; fy=np.array([0,math.cos(tilt),0])-fz*math.sin(tilt); pt=lambda x_,y_,z_: g0+fx*x_+fy*(y_+.0205)+fz*(z_+.045)
t=np.linspace(0,2*np.pi,57); sq=lambda c_,p_: np.sign(c_)*np.abs(c_)**p_; rim=lambda sg,k: [pt(sg*.0325+sq(math.cos(q),.80)*.0238*k,sq(math.sin(q),.80)*.0188*k-.0012*sg*0,-.0022*(sg*sq(math.cos(q),.80)+0)*sg) for q in t]
for sg in (-1,1):
    pipe(b,rim(sg,1.),np.interp(np.sin(t),[-1,0,1],[.00155,.0019,.0024]),10); v=np.array(rim(sg,.965)[:-1]); cen=v.mean(0); n_=len(v); rg=[cen+(v-cen)*q+fz*(.0024*(1-q*q)) for q in (1.,.8,.55,.3,.08)]; bk=[q_-fz*.0018 for q_ in rg]
    for L_,rv in ((rg,1),(bk,-1)): V=np.concatenate(L_); i=np.arange(5*n_).reshape(5,n_); f=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4)[:,::rv]; bl2.add(V,f,np.zeros((f.size,2)))
    i=np.arange(n_); V=np.concatenate([rg[0],bk[0]]); bl2.add(V,np.stack([i,i+n_,(i+1)%n_+n_,(i+1)%n_],-1),np.zeros((4*n_,2)))
    pipe(b,[pt(sg*.0560,.0085,-.001),pt(sg*.0605,.0090,-.004),pt(sg*.0630,.0088,-.012),pt(sg*.0640,.0070,-.050),pt(sg*.0635,.0045,-.085),pt(sg*.0625,-.0040,-.104),pt(sg*.0610,-.0150,-.118),pt(sg*.0600,-.0190,-.124)],[.0022,.0024,.0021,.0016,.0016,.0019,.0019,.0012],10)
pipe(b,[pt(-.0098,.0045,-.0002),pt(-.0055,.0078,.0008),pt(0,.0088,.0012),pt(.0055,.0078,.0008),pt(.0098,.0045,-.0002)],[.0017,.0019,.0020,.0019,.0017],10); s=N('horn'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.ramp(s.noise(pos,170.,3,.6),.50,.64),(.012,.007,.005),(.13,.045,.012))); s.set(p,'Roughness',.22); s.set(p,'Coat Weight',.4); b.obj('glasses',s.done(p.outputs[0]),smooth=180)
s=N('lens'); g_=s.n('ShaderNodeBsdfGlass',Color=(.97,.985,.975,1),Roughness=0.,IOR=1.52); tr=s.n('ShaderNodeBsdfTransparent',Color=(.92,.94,.93,1)); lp=s.n('ShaderNodeLightPath'); mx=s.n('ShaderNodeMixShader'); s.set(mx,0,s.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray'])); s.set(mx,1,g_.outputs[0]); s.set(mx,2,tr.outputs[0]); bl2.obj('lenses',s.done(mx.outputs[0]),smooth=40)
# wood chips, ash specks and bark crumbs in front of the fire
b=B()
for i in range(260): 
    if R.random()<.7: p=(4.60+R.beta(2,2)*.44,.2535,1.1+R.random()*1.6)
    else: p=(4.30+R.random()*.24,.004,1.2+R.random()*1.5)
    s_=R.uniform(.0015,.007)*np.array([1.,.35,R.uniform(1,3.2)]); slab(b,p,s_,r=.0006,n=(1,1,1),rot=np.array(Matrix.Rotation(R.random()*6.3,3,'Y')),rnd=rc())
b.obj('chips',M['bark'])
# ---------------- window: sash, old glass, frost, snow, a spruce wood at blue hour (outside.py)
dice(94636095378745081240061118437781123083,361755331)
import outside; print('before the window',round(time.time()-T0,1)); RW=np.random.default_rng(77); SKYC=((0.,(.0600,.0478,.0386)),(.10,(.0468,.0375,.0304)),(.24,(.0303,.0246,.0204)),(.45,(.0185,.0152,.0131)),(1.,(.0121,.0101,.0092)))      # sky by height; the eye, used to firelight, sees these greys as blue
wr=lambda: tuple(RW.random(3))+(1,)
b=B()       # the frame the glazing bars sit in, a shadow gap away from the casing, and the weathered lining outside the glass
for c_,s_,u_ in (((2.1705,1.57,-.119),(.036,1.692,.050),1),((3.4295,1.57,-.119),(.036,1.692,.050),1),((2.8,.7440,-.119),(1.222,.046,.050),0),((2.8,2.4020,-.119),(1.222,.034,.050),0),((2.8,1.57025,-.0985),(1.222,.0525,.045),0)): slab(b,c_,s_,r=.005,n=(3,40,3) if u_ else (40,3,3),warp=.0007,warpf=3,disp=.0003,freq=30,uvs=.8,uva=u_,uvo=(RW.random(),RW.random()),seed=950,rnd=wr())
for c_,s_,u_ in (((2.138,1.57,-.228),(.030,1.76,.160),1),((3.462,1.57,-.228),(.030,1.76,.160),1),((2.8,2.432,-.228),(1.36,.030,.160),0),((2.8,.7075,-.250),(1.46,.030,.215),0)): slab(b,c_,s_,r=.004,n=(2,30,4) if u_ else (30,2,4),warp=.0012,warpf=3,uvs=.8,uva=u_,uvo=(RW.random(),RW.random()),seed=960,rnd=wr())
b.obj('sash',M['woodDark'],smooth=50)
b=B(); lathe(b,[(0,0),(.013,0),(.014,.003),(.008,.005),(.0065,.010),(.0085,.013),(.0085,.016),(0,.017)],(2.795,1.5960,-.092),20)     # sash fastener on the meeting rail, two lifts below
tube(b,[(2.795,1.608,-.088),(2.808,1.609,-.082),(2.826,1.608,-.077),(2.838,1.606,-.076)],np.array([.0045,.0036,.0034,.0052]),10); slab(b,(2.795,1.5960,-.090),(.046,.003,.018),r=.001,n=(2,1,2))
for x_ in (2.372,3.228): slab(b,(x_,.746,-.0925),(.040,.018,.003),r=.001,n=(2,2,1)); tube(b,[(x_+q*.013,.741-.004*(1-q*q),-.090+.013*(1-q*q)) for q in np.linspace(-1,1,9)],.0024,8)
b.obj('sashBrass',M['brass'],smooth=60)
# every pane: two smooth sheets that share the same slow waves; the thickness changes a little, so the wood behind swims by a pixel or two
b=B(); PX=((2.185,2.575),(2.592,3.008),(3.025,3.415)); PY=((.763,1.136),(1.154,1.549),(1.591,1.986),(2.004,2.389)); g=44
for k in range(12):
    (x0,x1),(y0,y1)=PX[k//4],PY[k%4]; UU,VV=np.meshgrid(np.linspace(0,1,g),np.linspace(0,1,g),indexing='ij'); X=x0+(x1-x0)*UU; Y=y0+(y1-y0)*VV; q=np.stack([X.ravel(),Y.ravel(),0*X.ravel()+k*3.7],1); tx,ty=RW.normal(0,.0022,2); an=RW.uniform(-.35,.35)+(RW.random()<.3)*1.57; sw=np.stack([(q[:,0]*math.cos(an)+q[:,1]*math.sin(an))*13.,(q[:,1]*math.cos(an)-q[:,0]*math.sin(an))*4.,q[:,2]],1)
    bow=(.00030*vnoise(q*np.array([8.,8.,1]),60)).reshape(g,g)+tx*(X-(x0+x1)/2)+ty*(Y-(y0+y1)/2); th=.003+(.00008*vnoise(sw,61)).reshape(g,g); i=np.arange(g*g).reshape(g,g); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    for m_ in (0,1): ff_=f if m_==0 else f[:,::-1]; UV=np.stack([(k%4+.004+.992*UU.ravel())/4,1-(k//4+1-.004-.992*VV.ravel())/3],1); b.add(np.stack([X,Y,-.1195+bow-m_*th],-1).reshape(-1,3),ff_,UV[ff_].reshape(-1,2),wr(),m_)
def glass_mat(name,frost=None):
    s=N(name); g_=s.n('ShaderNodeBsdfGlass',Color=(.95,.98,.97,1),Roughness=0.,IOR=1.45); tr=s.n('ShaderNodeBsdfTransparent',Color=(.93,.965,.955,1)); lp=s.n('ShaderNodeLightPath'); mx=s.n('ShaderNodeMixShader'); s.set(mx,0,s.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray'])); s.set(mx,1,g_.outputs[0]); s.set(mx,2,tr.outputs[0])
    if frost is None: return s.done(mx.outputs[0])
    h_,w_=frost.shape; im=bpy.data.images.new('frost',w_,h_,float_buffer=True,is_data=True); im.pixels.foreach_set(np.repeat(np.float32(frost[::-1]).ravel(),4)); im.update(); x=s.n('ShaderNodeTexImage',{'interpolation':'Cubic'},Vector=s.n('ShaderNodeUVMap').outputs[0]); x.image=im       # ice crystals: most light passes through them scattered, a little comes back
    ft=s.n('ShaderNodeBsdfTranslucent',Color=(.86,.90,.94,1)); fd=s.n('ShaderNodeBsdfDiffuse',Color=(.42,.58,.82,1)); fm=s.n('ShaderNodeMixShader'); s.set(fm,0,.45); s.set(fm,1,ft.outputs[0]); s.set(fm,2,fd.outputs[0]); fin=s.n('ShaderNodeMixShader'); s.set(fin,0,s.math('MULTIPLY',x.outputs[0],.72)); s.set(fin,1,mx.outputs[0]); s.set(fin,2,fm.outputs[0]); return s.done(fin.outputs[0])
b.obj('pane',[glass_mat('glassIn',outside.frost()),glass_mat('glassOut')],smooth=180,weld=False); print('glass',round(time.time()-T0,1))
def snow_mat():
    s=N('snow'); pos=s.n('ShaderNodeNewGeometry').outputs['Position']; n1=s.noise(pos,28.,4,.55); n2=s.noise(pos,420.,4,.7); n3=s.noise(pos,1500.,2,.6); h_=s.math('ADD',s.math('MULTIPLY',n1,.7),s.math('ADD',s.math('MULTIPLY',n2,.34),s.math('MULTIPLY',n3,.12))); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(s.ramp(n2,.35,.7),(.20,.30,.47),(.27,.39,.58))); s.set(p,'Roughness',.8); s.set(p,'Subsurface Weight',.25); s.set(p,'Subsurface Radius',(.008,.012,.018)); s.set(p,'Subsurface Scale',1.); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.8,Distance=.006,Height=h_).outputs[0]); return s.done(p.outputs[0])
def ledge(b,x0,x1,z0,z1,y,h,seed,corner=.02,n=(120,14)):
    """snow that settled on a ledge outside the glass: heaped in the corners, leaning on the pane at z1, falling away towards z0"""
    uu=np.linspace(0,1,n[0]); vv=np.linspace(0,1,n[1]); UU,VV=np.meshgrid(uu,vv,indexing='ij'); X=x0+(x1-x0)*UU; Z=z0+(z1-z0)*VV; q=np.stack([X.ravel()*7,Z.ravel()*7,0*X.ravel()+seed],1); H_=h*(.62+.75*fbm(q,seed,4).reshape(X.shape))+corner*(np.exp(-(X-x0)/.035)*RW.uniform(.3,1)+np.exp(-(x1-X)/.035)*RW.uniform(.3,1)); Y=y+np.maximum(H_,.0015)*np.clip(VV*1.02+.02,0,1)**.45+.0012*fbm(q*9,seed+3,3).reshape(X.shape)
    X=np.concatenate([X,X[:,-1:]],1); Z=np.concatenate([Z,Z[:,-1:]+.0004],1); Y=np.concatenate([Y,Y[:,-1:]*0+y-.002],1); i=np.arange(X.size).reshape(X.shape); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); b.add(np.stack([X,Y,Z],-1).reshape(-1,3),f,np.zeros((f.size,2)))
b=B(); ledge(b,2.154,3.446,-.40,-.150,.7235,.085,3,.030,(420,50))
for j,yy in enumerate((1.157,1.594,2.007)):
    for i in range(3): ledge(b,PX[i][0]+.004,PX[i][1]-.004,-.150,-.1262,yy,.011,20+i+3*j,.016)
b.obj('drift',snow_mat(),smooth=180)
# the ground: a small clearing, then the wood climbs away into the haze
def gy(x,z): x,z=np.atleast_1d(x),np.atleast_1d(z); q=np.stack([x*.16,z*.16,0*x],1); return -.40+.9*fbm(q,51,5)+.05*fbm(q*7.+3,52,3)+np.maximum(-z-10,0)*.055
g=400; UU,VV=np.meshgrid(np.linspace(-1,1,g),np.linspace(0,1,g),indexing='ij'); Z=-.9-199*VV**2.2; X=2.8+UU*(14-.62*Z); i=np.arange(g*g).reshape(g,g); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); bG=B(); bG.add(np.stack([X.ravel(),gy(X.ravel(),Z.ravel()),Z.ravel()],-1),f,np.zeros((f.size,2)))
def foggy(m,start=22.,scale=85.):
    """the air between: with distance everything goes over into the colour of the sky just above the horizon"""
    t=m.node_tree; out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=out.inputs[0].links[0].from_socket; cam=t.nodes.new('ShaderNodeCameraData'); d=t.nodes.new('ShaderNodeMapRange'); d.inputs['From Min'].default_value=start; d.inputs['From Max'].default_value=start+scale; d.inputs['To Max'].default_value=-1.; d.clamp=False; t.links.new(cam.outputs['View Distance'],d.inputs[0]); dc=t.nodes.new('ShaderNodeMath'); dc.operation='MINIMUM'; dc.inputs[1].default_value=0.; t.links.new(d.outputs[0],dc.inputs[0]); d=dc; e=t.nodes.new('ShaderNodeMath'); e.operation='EXPONENT'; t.links.new(d.outputs[0],e.inputs[0]); i=t.nodes.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1.; t.links.new(e.outputs[0],i.inputs[1]); em=t.nodes.new('ShaderNodeEmission'); em.label='FOG'; em.inputs['Color'].default_value=SKYC[1][1]+(1,); em.inputs['Strength'].default_value=SKY*K; mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(i.outputs[0],mx.inputs[0]); t.links.new(src,mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0]); return m
def needle_mat(name,cols):
    s=N(name); rn=s.n('ShaderNodeSeparateColor',Color=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}).outputs[0]); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(rn.outputs[0],cols[0],cols[1])); s.set(p,'Roughness',.6); s.set(p,'Specular IOR Level',.25); return foggy(s.done(p.outputs[0]))
def snowy():
    s=N('snowOut'); g_=s.n('ShaderNodeNewGeometry'); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',s.mix(g_.outputs['Backfacing'],(.84,.825,.80),(.030,.036,.030))); s.set(p,'Roughness',.8); s.set(p,'Normal',s.n('ShaderNodeBump',Strength=.6,Distance=.004,Height=s.noise(g_.outputs['Position'],55,5,.6)).outputs[0]); return foggy(s.done(p.outputs[0]))      # from below one sees the twigs, not the snow
snowOut=snowy(); needM=needle_mat('needles',((.012,.021,.014),(.030,.043,.025))); barkM=foggy(flat('firbark',(.040,.032,.027),.95,bump=1.,bumps=60)); bG.obj('ground',snowOut,smooth=180,weld=False)
def tree(name,seed,h,lod):
    T=outside.spruce(seed,h,lod); me=B(); V,F,c_=T['needles']; me.add(V,F,np.zeros((F.size,2))); me.c=[c_]
    if len(T['twigs'][0]): V,F=T['twigs']; me.add(V,F,np.zeros((F.size,2)),mi=1)
    o_=[me.obj(name+'n',[needM,barkM],smooth=0,weld=False)]; b=B(); tube(b,*T['trunk'],8 if lod else 12); o_.append(b.obj(name+'t',barkM,smooth=60)); b=B(); V,F=T['snow']; b.add(V,F,np.zeros((F.size,2))); o_.append(b.obj(name+'s',snowOut,smooth=180,weld=False))
    for o in o_: o.location=(0,900,0)
    return o_
protos=[[tree('fir%d%d'%(l_,i),10*l_+i,7.-.4*i,l_) for i in range(n_)] for l_,n_ in enumerate((2,3,4))]; print('trees',round(time.time()-T0,1),flush=True)
def plant(x,z,s_,lod,k):
    loc=bl((x,float(gy(x,z)[0])-.10*s_,z)); rot=(RW.normal(0,.018),RW.normal(0,.018),RW.random()*6.3); sz=s_*RW.uniform(.94,1.14)
    for q in protos[lod][k%len(protos[lod])]: o=bpy.data.objects.new('f',q.data); o.scale=(s_,s_,sz); o.rotation_euler=rot; o.location=loc; sc.collection.objects.link(o)
pts=[]; at_=lambda a,t: (3.05+a*t,3.75-t)          # by direction (sideways per metre of depth) and depth from the eye
for a_,t_,s_,lod,k in ((-.222,15.5,1.22,0,0),(.121,16.,1.02,0,1),(-.085,27.,1.30,0,1),(-.146,22.5,.62,0,0),(.052,25.,.74,0,0),(.008,35.,1.18,1,0),(-.040,20.5,.24,1,1),(.030,18.5,.17,1,2),(.092,31.,1.35,1,1),(-.30,20.,1.4,1,2),(.19,22.,1.3,1,0)): x_,z_=at_(a_,t_); pts.append((x_,z_)); plant(x_,z_,s_,lod,k)
for n_,t0_,t1_,gap,s0_,s1_,lod in ((26,33.,56.,2.5,.95,1.75,1),(230,56.,170.,2.6,1.35,2.5,2)):
    c_=0; tries=0
    while c_<n_ and tries<20000:
        tries+=1; t_=math.sqrt(RW.uniform(t0_**2,t1_**2)); x_,z_=at_(RW.uniform(-.36,.23),t_)
        if all((x_-p[0])**2+(z_-p[1])**2>(gap*(1+t_/120))**2 for p in pts): pts.append((x_,z_)); plant(x_,z_,RW.uniform(s0_,s1_),lod,int(RW.integers(99))); c_+=1
b=B(); rb=np.random.default_rng(9)       # a few bare birch saplings that stand out of the snow in the clearing
for a_,t_,h_ in ((.058,16.6,1.9),(.066,17.1,1.2),(-.026,18.2,1.5),(.031,21.,2.4)):
    x_,z_=at_(a_,t_); y_=float(gy(x_,z_)[0])-.05; q=np.linspace(0,1,12); bx,bz=rb.normal(0,.16,2); st=lambda q: np.stack([x_+bx*h_*q**1.6+.012*np.sin(q*9+a_*50),y_+h_*q,z_+bz*h_*q**1.6],-1); tube(b,st(q),(.0045+.0055*h_)*(1-q)**.8+.002,6)
    for j in range(int(11*h_)):
        u=rb.uniform(.18,.95); an=j*2.4+rb.normal(0,.4); l=.42*h_**.6*(1.05-u)*rb.uniform(.6,1.2)+.05; d_=np.array([math.cos(an),rb.uniform(.7,1.5),math.sin(an)]); d_/=np.linalg.norm(d_); q=np.linspace(0,1,7); p=st(np.array([u]))+np.outer(q*l,d_)+np.outer(l*.22*q*q,[0,1,0])+.012*rb.normal(0,1,(7,3))*q[:,None]*l*2; tube(b,p,.0042*(1-q)+.0017,5)
        for m_ in (2,4): e_=outside.unit(d_+rb.normal(0,.55,3)); tube(b,p[m_]+np.outer(np.linspace(0,l*.42,4),e_),np.linspace(.0024,.0013,4),4)
b.obj('sapling',foggy(flat('birch',(.055,.042,.036),.8)),smooth=60,weld=False)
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
pointl('bulb',(.78,1.56,1.12),(1.,.60,.29),4.,.22,'lamp')
glow=pointl('shadeglow',(.78,1.57,1.12),(1.,.50,.20),3.0,.20,'lamp')     # what the linen shade lets through, as one soft ball of light
oil=pointl('oil',(3.895,.86,4.126),(1.,.52,.22),.9,.075,'lamp')          # the small oil lamp on the table beside the reader
def candle(p,e=.16,ghost=True):
    b=B(); lathe(b,[(0,0),(.0032,.004),(.0046,.011),(.0036,.021),(.0014,.031),(0,.036)],p,20); s=N('cf'); y=s.n('ShaderNodeSeparateXYZ',Vector=s.n('ShaderNodeNewGeometry').outputs['Position']).outputs[2]; k=s.ramp(y,p[1]+.001,p[1]+.009); s_=s.n('ShaderNodeEmission',Color=s.mix(k,(.10,.12,.55),(1.,.45,.11)),Strength=s.math('ADD',.5*K,s.math('MULTIPLY',k,8.*K))); o=b.obj('cflame',s.done(s_.outputs[0]),smooth=180); o.visible_diffuse=False; o.visible_shadow=False; LG['candle'].append(o); l_=pointl('cl',(p[0],p[1]+.018,p[2]),(1.,.36,.085),e,.010,'candle'); l_.visible_glossy=l_.visible_transmission=ghost      # ghost: the ball of light itself shows in mirrors; beside a window pane only the flame may
b=B()
for (cx_,cy_,cz_,cr_,nd_) in ((4.970,1.832,.820,.012,5),(4.970,1.742,1.020,.012,4)):
    for j in range(nd_): an=R.random()*6.28; L_=R.uniform(.015,.065 if cr_>.02 else .05); t_=np.linspace(0,1,9); w_=R.uniform(.0016,.0030)*(1.3 if cr_>.02 else 1); tube(b,[(cx_+math.cos(an+.06*math.sin(q*4))*(cr_-.0004),cy_+.001-L_*q,cz_+math.sin(an+.06*math.sin(q*4))*(cr_-.0004)) for q in t_],w_*np.array([.75,1,.95,.8,.75,.75,.85,1.15,.5]),8)
b.obj('drips',M['wax'],smooth=180)
SC=(2.735,.862,.105)       # the candle on the sill: clear of the glazing bar, its mirror image in the pane beside it
b=B(); lathe(b,[(0,0),(.050,0),(.058,.010),(.055,.012),(.046,.004),(.034,.005),(.034,.022),(0,.022)],(SC[0],.720,SC[2])); b.obj('dish',M['brass'],smooth=50)
b=B(); lathe(b,[(0,.741),(.0315,.741),(.0325,.745),(.0322,.80),(.0318,.850),(.0316,.8625),(.0305,.8650),(.0290,.8640),(.0268,.8585),(.0235,.8560),(.012,.8552),(0,.8550)],(SC[0],0,SC[2]),64,wob=.0011,seed=8)
for j in range(10): an=RW.random()*6.28; L_=.014+.075*RW.random()**1.6; w_=RW.uniform(.0017,.0034); q=np.linspace(0,1,12); rr_=np.where(q<.08,.0308,.0321); an_=an+.05*np.sin(q*4+j); tube(b,np.stack([SC[0]+np.cos(an_)*rr_,.8652-L_*q,SC[2]+np.sin(an_)*rr_],1),w_*np.array([.5,.9,1,.9,.8,.72,.7,.7,.75,.95,1.2,.55]),10)       # runs of wax over the rim
b.obj('sillwax',flat('tallow',(.88,.74,.56),.42,sss=.6,bump=.1,bumps=60),smooth=180)
b=B(); tube(b,[(SC[0],.853,SC[2]),(SC[0]+.0003,.861,SC[2]),(SC[0]+.0012,.8675,SC[2]+.0004),(SC[0]+.0030,.8720,SC[2]+.0008)],np.array([.0011,.0011,.0010,.0007]),8); b.obj('sillwick',flat('wick',(.02,.015,.012),.9),smooth=180)
for p,e_ in (((4.971,1.838,.82),.16),((4.971,1.748,1.02),.16),((SC[0],.868,SC[2]),.05)): candle(p,e_,p[0]>4)
sun=bpy.data.lights.new('moon','SUN'); sun.color=(.78,.86,1.); sun.energy=.004*K; sun.angle=.30; o=bpy.data.objects.new('moon',sun); sc.collection.objects.link(o); d=np.array([-.35,-.62,.55]); from mathutils import Vector; o.rotation_euler=Vector(bl(d)).to_track_quat('-Z','Y').to_euler(); LG['sky'].append(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background'] if 'Background' in t.nodes else t.nodes.new('ShaderNodeBackground'); tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'],sx.inputs[0]); cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation='B_SPLINE'
for i,(p_,c_) in enumerate(SKYC): el=cr.color_ramp.elements[i] if i in (0,) else cr.color_ramp.elements.new(p_) if i<len(SKYC)-1 else cr.color_ramp.elements[-1]; el.position=p_; el.color=c_+(1,)
mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.2,2.2,9.); mp.inputs['Rotation'].default_value=(.10,.06,0); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6; nz.inputs['Detail'].default_value=5.; nz.inputs['Roughness'].default_value=.55; mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=.32; mr.inputs['From Max'].default_value=.70; mr.inputs['To Min'].default_value=.86*SKY*K; mr.inputs['To Max'].default_value=1.24*SKY*K       # thin high cloud
t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],nz.inputs['Vector']); t.links.new(nz.outputs[0],mr.inputs['Value']); t.links.new(sx.outputs[2],cr.inputs[0]); t.links.new(cr.outputs[0],bg.inputs[0]); t.links.new(mr.outputs[0],bg.inputs[1])
def linkset(name,objs,state):
    c=bpy.data.collections.new(name)
    for o in {o.name:o for o in objs}.values(): c.objects.link(o)
    for co_ in c.collection_objects: co_.light_linking.link_state=state
    return c
G=lambda *n: [bpy.data.objects[k] for k in n]
near,box,mid,slabs=G('ash','andiron','fuel','coals','lintelbar'),G('firebox','archcore'),G('jambs','surround','mantel'),G('flags')
cA=linkset('llA',near+box+mid+slabs,'EXCLUDE'); sets=[(linkset('ll%d'%i,g,'INCLUDE'),f) for i,(g,f) in enumerate(((near,.22),(box,.40),(mid,.40),(slabs,1.)))]
for o in list(LG['fire']):
    if o.type!='LIGHT': continue
    o.light_linking.receiver_collection=cA
    for c_,f_ in sets: o2=o.copy(); o2.data=o.data.copy(); o2.data.energy*=f_; sc.collection.objects.link(o2); o2.light_linking.receiver_collection=c_; LG['fire'].append(o2)
shadeX=[o for o in (lampShade,) if o]; glow.light_linking.blocker_collection=linkset('noshade',shadeX+[o for o in bpy.data.objects if o.type=='MESH' and (o.matrix_world@__import__('mathutils').Vector(o.bound_box[0])-__import__('mathutils').Vector(bl((.78,1.5,1.12)))).length<.32 and max(o.dimensions)<.5],'EXCLUDE')
# ---------------- camera, render
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; SY=0.
if a.cam: 
    v=[float(x) for x in a.cam.split(',')]; tgt=Vector(bl(v[3:6])); pos=Vector(bl(v[:3])); co.location=pos; co.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler(); fov=v[6] if len(v)>6 else 40
else:
    from view import view; R_,o_,fov,SY=view(J); m=np.eye(4); m[:3,:3]=R_; m[:3,3]=o_; co.matrix_world=Matrix((C@m).tolist()); cd.shift_y=SY/(2*math.tan(math.radians(fov)/2))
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
if a.flame and a.depth:   # depth of whatever stands in front of or behind the flames, finer than the picture, only around the opening
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); W2,H2=a.w*a.depth,a.h*a.depth; dp=np.full((H2,W2),1e9,np.float32); cs=[w2c(sc,co,Vector(bl((x,y,z)))) for x in (5.0,5.6) for y in (.24,1.28) for z in (1.1,2.1)]; x0,x1=[int(np.clip(f(c.x for c in cs),0,1)*W2) for f in (min,max)]; y0,y1=[int(np.clip(1-f(c.y for c in cs),0,1)*H2) for f in (max,min)]; dg=bpy.context.evaluated_depsgraph_get(); mw=co.matrix_world; o_=mw.translation; t2=math.tan(math.radians(fov)/2); R3=mw.to_3x3(); fw=R3@Vector((0,0,-1))
    for yy in range(y0,y1):
        for xx in range(x0,x1):
            d=(R3@Vector((((xx+.5)/W2*2-1)*t2*a.w/a.h,(1-(yy+.5)/H2*2)*t2+SY,-1))).normalized(); hit,loc,*_=sc.ray_cast(dg,o_,d)
            if hit: dp[yy,xx]=(loc-o_).dot(fw)
    np.save(a.out+'_depth.npy',dp); print('depth',x0,x1,y0,y1,round(time.time()-T0,1))
if not a.spp: sys.exit()
t1=time.time(); r.filepath=a.out+'_lg.exr'; bpy.ops.render.render(write_still=True); print('render',round(time.time()-t1,1))
