import bpy, bmesh, numpy as np, math, os
from mathutils import Matrix
from paths import *
# ---------- numpy noise
def _h(ix,iy,iz,s):
    n=(ix.astype(np.uint32)*np.uint32(374761393)+iy.astype(np.uint32)*np.uint32(668265263)+iz.astype(np.uint32)*np.uint32(2147483647)+np.uint32(s*1274126177&0xffffffff))
    n=(n^(n>>np.uint32(13)))*np.uint32(1274126177); n=n^(n>>np.uint32(16)); return (n&np.uint32(0xffffff)).astype(np.float32)/float(0xffffff)
def vnoise(p,s=0):
    p=np.asarray(p,np.float64); i=np.floor(p).astype(np.int64); f=(p-i).astype(np.float32); f=f*f*f*(f*(f*6-15)+10); r=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                w=(f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1])*(f[:,2] if dz else 1-f[:,2]); r=r+w*_h(i[:,0]+dx,i[:,1]+dy,i[:,2]+dz,s)
    return r*2-1
def fbm(p,s=0,o=4,g=.5):
    a=1.;r=0;t=0
    for k in range(o): r=r+a*vnoise(np.asarray(p)*2**k,s+k*17); t+=a; a*=g
    return r/t
# ---------- mesh builder. world coordinates are the app's (Y up); converted to Blender (Z up) at the end
class B:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.c=[];s.n=0;s.mi=[]
    def add(s,v,f,uv,col=(.5,.5,.5,1),mi=0):
        f=np.asarray(f,np.int64); s.v.append(np.asarray(v,np.float32)); s.f.append(f+s.n); s.uv.append(np.asarray(uv,np.float32).reshape(-1,2)); s.c.append(np.tile(np.float32(col),(len(f),1))); s.mi.append(np.full(len(f),mi)); s.n+=len(v)
    def obj(s,name,mats,merge=2e-5,smooth=35,weld=True):
        v=np.concatenate(s.v); f=np.concatenate(s.f); uv=np.concatenate(s.uv); c=np.concatenate(s.c); mi=np.concatenate(s.mi)
        w=np.stack([v[:,0],-v[:,2],v[:,1]],1)
        me=bpy.data.meshes.new(name); me.vertices.add(len(w)); me.vertices.foreach_set('co',w.ravel()); k=f.shape[1]
        me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(f),k,np.int32)); me.polygons.foreach_set('material_index',mi.astype(np.int32))
        me.uv_layers.new(name='UV').data.foreach_set('uv',uv.ravel()); a=me.attributes.new('rnd','FLOAT_COLOR','FACE'); a.data.foreach_set('color',c.astype(np.float32).ravel()); me.update(); 
        if weld:
            bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=merge); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); 
        if smooth and smooth<180: me.set_sharp_from_angle(angle=math.radians(smooth))
        for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
        o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def axis(L,r,n):
    r=min(r,L/2*.98); a=np.linspace(-L/2+r,L/2-r,max(2,n+1)); return np.concatenate([[-L/2,-L/2+r*.35],a,[L/2-r*.35,L/2]])
FACES=[(0,1,2),(1,2,0),(2,0,1)]
def slab(b,c,size,r=.004,n=(4,4,4),disp=0,freq=3,seed=0,uvs=1.,uvo=(0,0),uva=0,rnd=(.5,.5,.5,1),rot=None,warp=0,warpf=2,mi=0,uvmode=None,taper=None,octv=4,grain=None):
    """rounded, noise-worn box. uva: which axis the texture's U runs along on every face"""
    size=np.asarray(size,float); r=min(r,size.min()/2*.98); ax=[axis(size[i],r,n[i]) for i in range(3)]; H=size/2-r
    for k,(w,u,v) in enumerate(FACES):
        for sg in (-1,1):
            A,Bb=np.meshgrid(ax[u],ax[v],indexing='ij'); p=np.zeros((A.size,3)); p[:,w]=sg*size[w]/2; p[:,u]=A.ravel(); p[:,v]=Bb.ravel(); q=p.copy()
            inn=np.clip(p,-H,H); d=p-inn; nn=d/np.linalg.norm(d,axis=1,keepdims=True); p=inn+nn*r
            wp=p+np.asarray(c)
            if warp: p=p+np.stack([vnoise(wp*warpf+31*j+seed*7.3,seed+j) for j in range(3)],1)*warp
            if disp:
                sp=wp*freq+seed*3.7
                if grain is not None: sp=sp*np.asarray(grain)
                p=p+nn*(disp*fbm(sp,seed,octv))[:,None]
            if taper is not None: p=taper(p)
            if rot is not None: p=p@rot.T
            p=p+np.asarray(c); na,nb=len(ax[u]),len(ax[v]); i=np.arange(na*nb).reshape(na,nb); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
            if sg<0: f=f[:,::-1]
            # uv in metres/size, U along uva where possible
            if u==uva: U,V=q[:,u],q[:,v]
            elif v==uva: U,V=q[:,v],q[:,u]
            else: U,V=q[:,u],q[:,v]
            if uvmode: UV=uvmode(q,w,sg)
            else: UV=np.stack([U/uvs+uvo[0],V/uvs+uvo[1]+k*.13],1)
            b.add(p,f,UV[f].reshape(-1,2),rnd,mi(w,sg) if callable(mi) else mi)
def lathe(b,pts,c,seg=48,rnd=(.5,.5,.5,1),uvs=.5,mi=0,wob=0,seed=0):
    pts=np.asarray(pts,float); t=np.linspace(0,2*np.pi,seg+1); P=[];U=[]; l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))])
    for i,(r,y) in enumerate(pts): P.append(np.stack([np.cos(t)*r,np.full_like(t,y),np.sin(t)*r],1)); U.append(np.stack([t/(2*np.pi)*2*np.pi*pts[:,0].max()/uvs,np.full_like(t,l[i]/uvs)],1))
    P=np.concatenate(P); U=np.concatenate(U)
    if wob: k=wob*fbm(P*18+seed,seed,3); R=np.maximum(np.hypot(P[:,0],P[:,2]),1e-6); P[:,0]*=1+k/R; P[:,2]*=1+k/R
    n=seg+1; i=np.arange(len(pts)*n).reshape(-1,n); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); b.add(P+np.asarray(c),f,U[f].reshape(-1,2),rnd,mi)
def tube(b,path,r,seg=10,rnd=(.5,.5,.5,1),uvs=.3,mi=0,closed=False):
    path=np.asarray(path,float); T=np.gradient(path,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; up=np.array([0,1.,0]); N=np.cross(T,up); bad=np.linalg.norm(N,axis=1)<.2; N[bad]=np.cross(T[bad],[1.,0,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); M=np.cross(T,N); r=np.broadcast_to(np.asarray(r,float),(len(path),)); t=np.linspace(0,2*np.pi,seg+1)
    P=(path[:,None]+(np.cos(t)[None,:,None]*N[:,None]+np.sin(t)[None,:,None]*M[:,None])*r[:,None,None]).reshape(-1,3); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); U=np.stack([np.tile(t/(2*np.pi)*2*np.pi*r.max()/uvs,len(path)),np.repeat(l/uvs,seg+1)],1)
    n=seg+1; i=np.arange(len(path)*n).reshape(-1,n); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); b.add(P,f,U[f].reshape(-1,2),rnd,mi)
def pipe(b,path,r,seg=10,rnd=(.5,.5,.5,1),uvs=.3,mi=0):
    """like tube, for bent rods: the ring is carried along the path without a twist, and both ends are closed"""
    path=np.asarray(path,float); T=np.gradient(path,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; r=np.broadcast_to(np.asarray(r,float),(len(path),)); n0=np.cross(T[0],np.eye(3)[np.abs(T[0]).argmin()]); n0/=np.linalg.norm(n0); Q=[]; t=np.linspace(0,2*np.pi,seg+1)
    for i in range(len(path)): n0=n0-T[i]*(n0@T[i]); n0=n0/np.linalg.norm(n0); m0=np.cross(T[i],n0); Q.append(path[i]+r[i]*(np.cos(t)[:,None]*n0+np.sin(t)[:,None]*m0))
    Q=[np.repeat(path[:1],seg+1,0)]+Q+[np.repeat(path[-1:],seg+1,0)]; l=np.concatenate([[0,0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); l=np.r_[l,l[-1]]; P=np.concatenate(Q); U=np.stack([np.tile(t*r.max()/uvs,len(Q)),np.repeat(l/uvs,seg+1)],1); n=seg+1; i=np.arange(len(P)).reshape(-1,n); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); b.add(P,f,U[f].reshape(-1,2),rnd,mi)
# ---------- materials
class N:
    """tiny node helper"""
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('ShaderNodeOutputMaterial')
    def n(s,t,props=None,**inp):
        x=s.t.nodes.new(t)
        for k,v in (props or {}).items(): setattr(x,k,v)
        for k,v in inp.items(): s.set(x,k.replace('_',' '),v)
        return x
    def set(s,x,k,v):
        i=x.inputs[k] if not str(k).isdigit() else x.inputs[int(k)]
        if hasattr(v,'node'): s.t.links.new(v,i)
        else: i.default_value=v
    def math(s,op,a,b=None,c=None,clamp=False):
        x=s.t.nodes.new('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
        for i,v in enumerate((a,b,c)):
            if v is not None: s.set(x,i,v)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; x.clamp_factor=True; I=[i for i in x.inputs if i.type=='RGBA']
        s.set(x,0,f)
        for i,v in zip(I,(a,b)):
            if hasattr(v,'node'): s.t.links.new(v,i)
            else: i.default_value=tuple(v)+((1,) if len(v)==3 else ())
        return [o for o in x.outputs if o.type=='RGBA'][0]
    def noise(s,co,scale,detail=4,rough=.55,dist=0,dim='3D'): return s.n('ShaderNodeTexNoise',{'noise_dimensions':dim},Vector=co,Scale=scale,Detail=detail,Roughness=rough,Distortion=dist).outputs['Fac' if 'Fac' in s.t.nodes[-1].outputs else 0]
    def ramp(s,f,a,b,c0=0.,c1=1.): x=s.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'}); s.set(x,'Value',f); s.set(x,'From Min',a); s.set(x,'From Max',b); s.set(x,'To Min',c0); s.set(x,'To Max',c1); return x.outputs[0]
    def img(s,path,uv,srgb=True,interp='Cubic'): 
        im=bpy.data.images.load(path,check_existing=True); im.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; x=s.n('ShaderNodeTexImage',{'interpolation':interp},Vector=uv); x.image=im; return x.outputs[0]
    def done(s,sh,disp=None): s.t.links.new(sh,s.out.inputs[0]); return s.m
def photo(name,key,tint=(1,1,1),scale=1.,rough=(0.,1.),normal=1.,sat=1.,val=1.,var=.25,hue=.02,grime=.35,grime_scale=3.,dust=.25,edge=.35,bevel=.0025,metal=0,coat=0,sheen=0,bump=0,bumps=60,file=None,soot=None,dustcol=(.30,.26,.21),wear=None,grain=None,spec=None,coatpatch=False,uvscale=None,gam=1.,rings=0,cracks=(),edgecoat=False,satv=.35):
    """photo texture + per-piece colour variation + grime in hollows + dust on top + worn edges + smudged gloss"""
    s=N(name); uv=s.n('ShaderNodeUVMap').outputs[0]; mp=s.n('ShaderNodeMapping',Vector=uv,Scale=uvscale or (scale,scale,scale)).outputs[0]; g=s.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; a=s.n('ShaderNodeAttribute',{'attribute_name':'rnd'}); sp=s.n('ShaderNodeSeparateColor',Color=a.outputs[0])
    d=key if key[0]=='/' else TEX+key+'/'; col=s.img(file or d+'color.jpg',mp)
    if gam!=1: col=s.n('ShaderNodeGamma',Color=col,Gamma=gam).outputs[0]
    hsv=s.n('ShaderNodeHueSaturation',Color=col); s.set(hsv,'Hue',s.math('ADD',.5,s.math('MULTIPLY',s.math('SUBTRACT',sp.outputs[0],.5),hue*2))); s.set(hsv,'Saturation',s.math('ADD',sat,s.math('MULTIPLY',s.math('SUBTRACT',sp.outputs[2],.5),satv))); s.set(hsv,'Value',s.math('MULTIPLY',val,s.math('ADD',1-var,s.math('MULTIPLY',sp.outputs[1],2*var)))); c=s.mix(1.,hsv.outputs[0],tint,'MULTIPLY')
    if rings:   # growth rings round the pith (uv .5,.5; bark at .485), darker heart
        vd_=s.n('ShaderNodeVectorMath',{'operation':'DISTANCE'}); s.set(vd_,0,uv); s.set(vd_,1,(.5,.5,0.)); rr_=s.math('ADD',s.math('DIVIDE',vd_.outputs['Value'],.485),s.math('MULTIPLY',s.math('SUBTRACT',s.noise(pos,24.,3),.5),.09)); fr_=s.math('FRACT',s.math('MULTIPLY',rr_,rings)); late=s.math('MULTIPLY',s.ramp(fr_,.30,.90),s.ramp(fr_,1.,.93)); c=s.mix(s.math('MULTIPLY',late,.55),c,s.mix(1.,c,(.42,.33,.26),'MULTIPLY')); c=s.mix(s.ramp(rr_,.52,.36,0,.7),c,s.mix(1.,c,(.66,.50,.38),'MULTIPLY'))
    if cracks:  # a sawn end dries and splits from the pith outwards: (angle, how far) pairs
        su=s.n('ShaderNodeSeparateXYZ',Vector=uv).outputs; an_=s.math('ADD',s.math('ARCTAN2',s.math('SUBTRACT',su[1],.5),s.math('SUBTRACT',su[0],.5)),s.math('MULTIPLY',s.math('SUBTRACT',s.noise(pos,38.,4,.7),.5),.75))
        for a0,l0 in cracks: q_=s.math('SUBTRACT',an_,a0); d_=s.math('MULTIPLY',s.math('ABSOLUTE',s.math('SINE',q_)),rr_); k_=s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(d_,.016,.004),s.ramp(s.math('COSINE',q_),.0,.1)),s.math('MULTIPLY',s.ramp(rr_,.03,.12),s.ramp(rr_,l0,l0*.75))); c=s.mix(s.math('MULTIPLY',k_,.92),c,(.010,.007,.005))
    n1=s.noise(pos,grime_scale,6,.62); n2=s.noise(pos,grime_scale*7,5,.6,.4)
    gm=s.math('MULTIPLY',s.ramp(n1,.42,.72),grime); c=s.mix(gm,c,s.mix(1.,c,(.32,.27,.22),'MULTIPLY'))
    r=s.img(d+'roughness.jpg',mp,False) if os.path.exists(d+'roughness.jpg') else .6; r=s.math('ADD',rough[0],s.math('MULTIPLY',r,rough[1]-rough[0]))
    r=s.math('ADD',r,s.math('MULTIPLY',s.math('SUBTRACT',n2,.5),.28),clamp=True)
    if grain: gv=s.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'}); s.set(gv,0,pos); s.set(gv,1,grain); gn=s.noise(gv.outputs[0],1.,3,.6); r=s.math('ADD',r,s.math('MULTIPLY',s.math('SUBTRACT',gn,.5),.55),clamp=True)
    nm=None
    if normal and os.path.exists(d+'normal.jpg'): x=s.n('ShaderNodeNormalMap',{'uv_map':'UV'},Strength=normal,Color=s.img(d+'normal.jpg',mp,False)); nm=x.outputs[0]
    if bump:
        bn=s.math('ADD',s.noise(pos,bumps,5,.6),s.math('MULTIPLY',s.noise(pos,bumps*.18,4,.55),1.6)); x=s.n('ShaderNodeBump',Strength=bump,Distance=.004,Height=bn); 
        if nm: s.set(x,'Normal',nm)
        nm=x.outputs[0]
    if edge:
        bv=s.n('ShaderNodeBevel',{'samples':4},Radius=bevel*1.6); dt=s.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'}); s.set(dt,0,bv.outputs[0]); s.set(dt,1,g.outputs['Normal']); e=s.math('MULTIPLY',s.ramp(dt.outputs['Value'],.985,.80),s.ramp(n2,.38,.62)); e=s.math('MULTIPLY',e,edge); c=s.mix(e,c,s.mix(.55,c,wear or (.42,.32,.22))); r=s.math('ADD',r,s.math('MULTIPLY',e,-.12),clamp=True)
    if soot: # darkening near the fire opening: soot=(centre xyz blender, radius, amount)
        vd=s.n('ShaderNodeVectorMath',{'operation':'DISTANCE'}); s.set(vd,0,pos); s.set(vd,1,soot[0]); k=s.math('MULTIPLY',s.ramp(s.math('ADD',vd.outputs['Value'],s.math('MULTIPLY',s.math('SUBTRACT',n1,.5),.5)),soot[1],soot[1]*.25),soot[2]); c=s.mix(k,c,(.012,.010,.009)); r=s.math('ADD',r,s.math('MULTIPLY',k,.3),clamp=True)
    if dust:
        nz=s.n('ShaderNodeSeparateXYZ',Vector=g.outputs['Normal']).outputs[2]; k=s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(nz,.55,.95),s.ramp(n1,.25,.65)),dust); c=s.mix(k,c,dustcol); r=s.math('ADD',r,s.math('MULTIPLY',k,.6),clamp=True)
    p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',c); s.set(p,'Roughness',r); s.set(p,'Metallic',metal)
    if nm: s.set(p,'Normal',nm)
    if spec is not None: s.set(p,'Specular IOR Level',spec)
    if coat:
        cw=s.math('MULTIPLY',s.ramp(s.noise(pos,1.7,3),.42,.62),coat) if coatpatch else coat
        if edgecoat: cw=s.math('MULTIPLY',cw,s.ramp(s.img(d+'roughness.jpg',mp,False),.86,.70))     # the varnish is gone from the edges of the boards
        s.set(p,'Coat Weight',cw); s.set(p,'Coat Roughness',.28)
    if sheen: s.set(p,'Sheen Weight',sheen); s.set(p,'Sheen Roughness',.45)
    return s.done(p.outputs[0])
def flat(name,col,rough=.6,metal=0,em=None,emI=0,sss=0,alpha=1,trans=0,bump=0,bumps=80,sheen=0):
    s=N(name); p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',tuple(col)+(1,)); s.set(p,'Roughness',rough); s.set(p,'Metallic',metal)
    if em: s.set(p,'Emission Color',tuple(em)+(1,)); s.set(p,'Emission Strength',emI)
    if sss: s.set(p,'Subsurface Weight',sss); s.set(p,'Subsurface Radius',(.02,.009,.004)); s.set(p,'Subsurface Scale',1.)
    if trans: s.set(p,'Transmission Weight',trans)
    if sheen: s.set(p,'Sheen Weight',sheen)
    if bump: pos=s.n('ShaderNodeNewGeometry').outputs['Position']; s.set(p,'Normal',s.n('ShaderNodeBump',Strength=bump,Distance=.002,Height=s.noise(pos,bumps,5,.6)).outputs[0])
    return s.done(p.outputs[0])
def emit(name,col,strength):
    s=N(name); return s.done(s.n('ShaderNodeEmission',Color=tuple(col)+(1,),Strength=strength).outputs[0])
def bl(p): return (p[0],-p[2],p[1])
