"""Damage that stays. Bodies are bent for real, paint is scraped to metal, a lamp dies, a bumper hangs, glass cracks.
Levels: hero 0 clean, 1 after the gap (light scrapes both sides), 2 after the ram. cop 0 clean, 1 after the ram.
Right side (+X) = wall side, left (-X) = police car side."""
import math, bpy, numpy as np
from mathutils import Matrix, Vector
from world2 import W, M, mat, MB
# dents: centre, radius, push, crumple size | scrape: side, y0,y1,z0,z1,strength
SPEC={('hero',1):dict(dents=[((1.10,.2,.62),(.30,.55,.10),(-.022,0,0),.006),((-1.10,-.9,.70),(.3,.4,.12),(.025,0,0),.008)],
                      scrape=[(1,-1.5,1.2,.58,.70,.50),(-1,-1.7,-.1,.62,.76,.55)]),
      ('hero',2):dict(dents=[((1.08,1.95,.55),(.42,.55,.34),(-.13,-.10,.03),.055),((1.12,.15,.55),(.34,.62,.24),(-.075,0,0),.022),((1.12,-1.45,.72),(.3,.42,.20),(-.07,.03,0),.030),((-1.12,.35,.58),(.34,.50,.24),(.13,0,.01),.034),((-1.08,1.75,.62),(.34,.40,.26),(.07,-.03,0),.030),((.35,2.05,.72),(.55,.42,.16),(0,-.03,.055),.022)],
                      scrape=[(1,-1.9,2.4,.30,.82,.68),(-1,-1.0,1.9,.42,.80,.56)],lamp=1,bumper=1,mirror=1,glass=1),
      ('cop',1):dict(dents=[((1.12,.9,.62),(.36,.70,.26),(-.12,0,0),.040),((1.0,2.1,.60),(.45,.45,.34),(-.12,-.12,.02),.055),((1.12,-1.2,.66),(.3,.5,.2),(-.05,0,0),.02)],scrape=[(1,-1.7,2.4,.36,.82,.64)],lamp=1,mirror=1)}
def vn(co,F):
    """area-weighted vertex normals"""
    n=np.zeros_like(co)
    for idx in F: a,b,c=co[idx[:,0]],co[idx[:,1]],co[idx[:,2]]; f=np.cross(b-a,c-a); [np.add.at(n,idx[:,k],f) for k in range(3)]
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def crumple(p,k):
    """sharp folds, not waves: ridged sums at three sizes"""
    o=0
    for i,(f,a) in enumerate(((9,1.),(19,.55),(41,.28))): q=np.sin(p[:,0]*f*1.1+p[:,1]*f*.9+i*2+k)*.6+np.sin(p[:,1]*f*1.3-p[:,2]*f*1.6+i+k*2)*.6+np.sin(p[:,2]*f*1.9+p[:,0]*f*.5-i)*.4; o=o+a*(1-2*np.abs(np.clip(q,-1,1)))
    return o
def bend(p,spec):
    p=p.copy(); w0=np.zeros(len(p)); 
    for i,(c,r,d,k) in enumerate(spec['dents']):
        w=np.exp(-(((p-np.array(c))/np.array(r))**2).sum(1)*1.1); d_=np.array(d); u=d_/np.linalg.norm(d_); flat=np.clip(w*1.35,0,1); p+=flat[:,None]*d_+(w*k*crumple(p,i))[:,None]*u; w0=np.maximum(w0,w)
    return p,w0
def scraped(name):
    """paint layers on top of an existing paint material, driven by the vertex value 'dmg'"""
    m=bpy.data.materials.get(name)
    if not m or m.get('scr'): return
    m['scr']=1; N,L=m.node_tree.nodes,m.node_tree.links; p=N['Principled BSDF']; at=N.new('ShaderNodeAttribute'); at.attribute_name='dmg'; tc=N.new('ShaderNodeTexCoord')
    def streak(sc,det):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; L.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=.62; L.new(mp.outputs[0],n.inputs['Vector']); return n
    a=streak((7,1.1,64),5); b=streak((3,2.2,9),4); s=N.new('ShaderNodeMath'); s.operation='MULTIPLY_ADD'; L.new(b.outputs['Fac'],s.inputs[0]); s.inputs[1].default_value=.8; L.new(a.outputs['Fac'],s.inputs[2])   # mean about .9
    v=N.new('ShaderNodeMath'); v.operation='MULTIPLY_ADD'; L.new(at.outputs['Fac'],v.inputs[0]); v.inputs[1].default_value=.52; L.new(s.outputs[0],v.inputs[2])
    def step(lo,hi): r=N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=lo; r.inputs['From Max'].default_value=hi; L.new(v.outputs[0],r.inputs['Value']); return r.outputs[0]
    pr,me=step(1.21,1.25),step(1.30,1.35); g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.02; L.new(at.outputs['Fac'],g.inputs[0])
    def gate(x): q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(x,q.inputs[0]); L.new(g.outputs[0],q.inputs[1]); return q.outputs[0]
    pr,me=gate(pr),gate(me); col=tuple(p.inputs['Base Color'].default_value); src=p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(pr,x.inputs[0]); x.inputs[6].default_value=col; src and L.new(src,x.inputs[6]); x.inputs[7].default_value=(.42,.41,.38,1); y=N.new('ShaderNodeMix'); y.data_type='RGBA'; L.new(me,y.inputs[0]); L.new(x.outputs[2],y.inputs[6]); y.inputs[7].default_value=(.36,.36,.37,1); L.new(y.outputs[2],p.inputs['Base Color'])
    def lay(sock,prv,mev):
        o=p.inputs[sock].default_value; q=N.new('ShaderNodeMix'); L.new(pr,q.inputs[0]); q.inputs[2].default_value=o; q.inputs[3].default_value=prv; z=N.new('ShaderNodeMix'); L.new(me,z.inputs[0]); L.new(q.outputs[0],z.inputs[2]); z.inputs[3].default_value=mev; L.new(z.outputs[0],p.inputs[sock])
    lay('Metallic',0,1); lay('Roughness',.75,.38); lay('Coat Weight',0,0)
def cracked(name):
    """star crack: radiating lines with a white crushed centre, low on the driver's opposite side"""
    m=bpy.data.materials[name].copy(); m.name=name+'crk'; N,L=m.node_tree.nodes,m.node_tree.links; p=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); c=(.34,1.02,.95); sb=N.new('ShaderNodeVectorMath'); sb.operation='SUBTRACT'; sb.inputs[1].default_value=c; L.new(tc.outputs['Object'],sb.inputs[0]); ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(sb.outputs[0],ln.inputs[0])
    sp=N.new('ShaderNodeSeparateXYZ'); L.new(sb.outputs[0],sp.inputs[0]); an=N.new('ShaderNodeMath'); an.operation='ARCTAN2'; L.new(sp.outputs[0],an.inputs[0]); L.new(sp.outputs[1],an.inputs[1])
    cb=N.new('ShaderNodeCombineXYZ'); L.new(an.outputs[0],cb.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='POWER'; L.new(ln.outputs['Value'],q.inputs[0]); q.inputs[1].default_value=.55; L.new(q.outputs[0],cb.inputs[1]); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.1,2.2,1); L.new(cb.outputs[0],mp.inputs[0]); vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=1; L.new(mp.outputs[0],vo.inputs['Vector'])
    r=N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'],r.inputs['Value']); r.inputs['From Min'].default_value=.010; r.inputs['From Max'].default_value=.028; r.inputs['To Min'].default_value=1; r.inputs['To Max'].default_value=0
    f=N.new('ShaderNodeMapRange'); L.new(ln.outputs['Value'],f.inputs['Value']); f.inputs['From Min'].default_value=.18; f.inputs['From Max'].default_value=.62; f.inputs['To Min'].default_value=1; f.inputs['To Max'].default_value=0; k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(r.outputs[0],k.inputs[0]); L.new(f.outputs[0],k.inputs[1])
    h=N.new('ShaderNodeMapRange'); L.new(ln.outputs['Value'],h.inputs['Value']); h.inputs['From Min'].default_value=.03; h.inputs['From Max'].default_value=.075; h.inputs['To Min'].default_value=1; h.inputs['To Max'].default_value=0; a=N.new('ShaderNodeMath'); a.operation='MAXIMUM'; L.new(k.outputs[0],a.inputs[0]); L.new(h.outputs[0],a.inputs[1])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(a.outputs[0],x.inputs[0]); x.inputs[6].default_value=tuple(p.inputs['Base Color'].default_value); x.inputs[7].default_value=(.75,.80,.82,1); L.new(x.outputs[2],p.inputs['Base Color']); y=N.new('ShaderNodeMix'); L.new(a.outputs[0],y.inputs[0]); y.inputs[2].default_value=.02; y.inputs[3].default_value=.55; L.new(y.outputs[0],p.inputs['Roughness']); z=N.new('ShaderNodeMix'); L.new(a.outputs[0],z.inputs[0]); z.inputs[2].default_value=1; z.inputs[3].default_value=0; L.new(z.outputs[0],p.inputs['Coat Weight']); return m
def submesh(me,keep,name):
    """copy of a mesh with only the chosen faces, keeping materials, normals and the dmg value"""
    import bmesh; m=me.copy(); m.name=name; b=bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.faces[i] for i in np.nonzero(~keep)[0]],context='FACES'); b.to_mesh(m); b.free(); return m
def fit(car,level,col):
    """builds the damaged version of a super/cop body. Returns the list of objects that make it up."""
    kind='hero' if car.kind=='hero' else 'cop'; spec=SPEC[(kind,level)]; o0=next(o for o in car.body.children if o.name.startswith('body') and not o.get('lv')); me=o0.data.copy(); nv=len(me.vertices)
    p=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',p); p=p.reshape(-1,3).astype(np.float64); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',T); T=[T.reshape(-1,3)]
    q,w=bend(p,spec); n0,n1=vn(p,T),vn(q,T); cn=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); d=(n1-n0)[li]*np.clip(w[li]*4,0,1)[:,None]; cn=cn+d; cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9
    me.vertices.foreach_set('co',q.astype(np.float32).ravel()); me.update(); me.normals_split_custom_set(cn.tolist())
    a=np.zeros(nv)
    s1=lambda x,lo,hi,e:np.clip((x-lo)/e+.5,0,1)*np.clip((hi-x)/e+.5,0,1)
    for (sd,y0,y1,z0,z1,st) in spec['scrape']: a=np.maximum(a,st*s1(p[:,1],y0,y1,.35)*s1(p[:,2],z0,z1,.09)*np.clip((p[:,0]*sd-.62)/.25,0,1)*np.clip(np.abs(n0[:,0])*2.2+.25,0,1))
    a=np.maximum(a,np.clip(w-.40,0,1)*.62); at=me.attributes.new('dmg','FLOAT','POINT'); at.data.foreach_set('value',a.astype(np.float32))
    for n in ('p1'+car.kind,'p2'+car.kind,'p2c'): scraped(n)
    names=[m.name for m in me.materials]
    for i,m in enumerate(me.materials):
        if m.name.startswith('p2c'): scraped(m.name)
        if spec.get('glass') and m.name.startswith('gl'+car.kind): me.materials[i]=cracked(m.name)
    nf=len(me.polygons); c=np.empty(nf*3,np.float32); me.polygons.foreach_get('center',c); c=c.reshape(-1,3); mi=np.empty(nf,np.int32); me.polygons.foreach_get('material_index',mi); keep=np.ones(nf,bool); out=[]
    if spec.get('lamp'):
        dead=mat('hldead'+car.kind,(.16,.17,.18),.22,bump=.8,scale=60); me.materials.append(dead); hl=[i for i,n in enumerate(names) if n.startswith('hl')]; k=np.isin(mi,hl)&(c[:,0]>0); mi[k]=len(me.materials)-1; me.polygons.foreach_set('material_index',mi)
    if spec.get('mirror'): keep&=~((c[:,0]>1.0)&(c[:,1]>.12)&(c[:,1]<.62)&(c[:,2]>.86))
    if spec.get('bumper'):
        cut=.10+.05*np.sin(c[:,2]*41)+.03*np.sin(c[:,2]*97); bp=(c[:,1]>2.02+.05*np.sin(c[:,0]*23))&(c[:,2]<.50+.02*np.sin(c[:,0]*31))&(c[:,0]>cut); keep&=~bp
        b=bpy.data.objects.new('bumper',submesh(me,bp,'bumper')); col.objects.link(b); pv=Vector((.12,2.25,.40)); b.matrix_parent_inverse=Matrix(); b.location=pv; b.data.transform(Matrix.Translation(-pv)); b.rotation_euler=(math.radians(5),math.radians(11),math.radians(-9)); b.parent=car.body; out.append(b); car.bumper=b
        r=MB(); r.box(.10,1.93,.20,.98,2.0,.60,M['dark']); r.box(.12,2.02,.36,.90,2.09,.45,M['steel']); [r.box(.2+i*.1,2.0,.24,.215+i*.1,2.03,.56,M['steel']) for i in range(7)]; r.cyl((.30,2.05,.42),(.62,2.26,.12),.010,.008,M['black'],6); r.cyl((.55,2.05,.50),(.70,2.30,.22),.007,.007,M['redw'],5); g=r.obj('gap',col); g.parent=car.body; out.append(g)
    if not keep.all(): me=submesh(me,keep,'dm')
    o=bpy.data.objects.new('body_d%d'%level,me); o['lv']=level; col.objects.link(o); o.parent=car.body; out.insert(0,o)
    for ob in out: ob['lv']=level
    return out
def install(car,levels,col):
    kit=[o for o in car.body.children if o.type=='MESH' and not o.name.startswith('body')]; base=[o for o in car.body.children if o.name.startswith('body')]
    for o in base: o['lv']=0
    car.dm={0:base}
    for l in levels: car.dm[l]=fit(car,l,col)
    if car.kind.startswith('cop'):     # the push bar takes the hit too
        o=kit[0]; m=o.data.copy(); p=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',p); p=p.reshape(-1,3); k=np.clip((p[:,1]-1.9)/.5,0,1)*np.clip((p[:,0]+.4)/1.0,0,1); p[:,1]-=.10*k; p[:,2]-=.07*k*(p[:,0]>0); p[:,0]-=.05*k; m.vertices.foreach_set('co',p.ravel()); m.update(); q=bpy.data.objects.new('kit_d',m); col.objects.link(q); q.parent=car.body; q['lv']=1; car.dm[1].append(q); car.dm[0]=base+[o]
    car.level=0
def show(car,level):
    """only the chosen version is visible; the right headlamp dies from hero 2 / cop 1"""
    if not hasattr(car,'dm'): return
    for l,obs in car.dm.items():
        for o in obs: o.hide_render=l!=level
    car.dead=(car.kind=='hero' and level>=2) or (car.kind!='hero' and level>=1); car.level=level
