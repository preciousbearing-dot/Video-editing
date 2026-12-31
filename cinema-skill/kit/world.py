"""Builds the city, the drawbridge, the cars and the materials. Units are metres, traffic drives along +Y on the right (+X)."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix
H=os.path.dirname(os.path.abspath(__file__)); T=H+'/assets/tex/'
BX=1000.  # the drawbridge set lives far away from the avenue
IMG={}
def img(n,raw=False):
    if n not in IMG:
        IMG[n]=bpy.data.images.load(T+n)
        if raw: IMG[n].colorspace_settings.name='Non-Color'
    return IMG[n]
def new(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=1,coat=0,sample=False,bump=0,scale=8):
    m,N,L,p=new(name); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.03
    if emit: p.inputs['Emission Color'].default_value=(*emit,1); p.inputs['Emission Strength'].default_value=es
    m.cycles.emission_sampling='AUTO' if sample else 'NONE'
    if bump:
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=6; c=N.new('ShaderNodeTexCoord'); L.new(c.outputs['Object'],t.inputs['Vector'])
        r=N.new('ShaderNodeMapRange'); L.new(t.outputs['Fac'],r.inputs['Value']); r.inputs['To Min'].default_value=.55; r.inputs['To Max'].default_value=1.25
        x=N.new('ShaderNodeVectorMath'); x.operation='SCALE'; x.inputs[0].default_value=col; L.new(r.outputs[0],x.inputs['Scale']); L.new(x.outputs[0],p.inputs['Base Color'])
        b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02; L.new(t.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    return m
def tex_emit(name,file,strength,rough=.06,floor=.0):
    """Picture seen through glass: the picture glows, the glass on top still mirrors the street."""
    m,N,L,p=new(name); t=N.new('ShaderNodeTexImage'); t.image=img(file); p.inputs['Base Color'].default_value=(.01,.012,.015,1); p.inputs['Roughness'].default_value=rough
    L.new(t.outputs['Color'],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=strength; m.cycles.emission_sampling='NONE'; return m
def road_mat(name,uv=True,wet=1.):
    m,N,L,p=new(name); co=N.new('ShaderNodeTexCoord'); L_=L.new
    a=N.new('ShaderNodeTexImage'); a.image=img('road.png'); h=N.new('ShaderNodeTexImage'); h.image=img('road_h.png',True)
    g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.33; n.inputs['Detail'].default_value=5; n.inputs['Roughness'].default_value=.55; L_(g.outputs['Position'],n.inputs['Vector'])
    pud=N.new('ShaderNodeMapRange'); pud.interpolation_type='SMOOTHSTEP'; L_(n.outputs['Fac'],pud.inputs['Value']); pud.inputs['From Min'].default_value=.47; pud.inputs['From Max'].default_value=.60
    r=N.new('ShaderNodeMix'); r.inputs[2].default_value=.27; r.inputs[3].default_value=.025; L_(pud.outputs[0],r.inputs[0])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=2.2; n2.inputs['Detail'].default_value=6; L_(g.outputs['Position'],n2.inputs['Vector'])
    r2=N.new('ShaderNodeMath'); r2.operation='MULTIPLY_ADD'; L_(n2.outputs['Fac'],r2.inputs[0]); r2.inputs[1].default_value=.16; L_(r.outputs[0],r2.inputs[2])
    r3=N.new('ShaderNodeMath'); r3.operation='SUBTRACT'; L_(r2.outputs[0],r3.inputs[0]); r3.inputs[1].default_value=.06; r3.use_clamp=True; L_(r3.outputs[0],p.inputs['Roughness'])
    dk=N.new('ShaderNodeMapRange'); L_(pud.outputs[0],dk.inputs['Value']); dk.inputs['To Min'].default_value=.62; dk.inputs['To Max'].default_value=.38
    s=N.new('ShaderNodeVectorMath'); s.operation='SCALE'; L_(a.outputs['Color'],s.inputs[0]); L_(dk.outputs[0],s.inputs['Scale']); L_(s.outputs[0],p.inputs['Base Color'])
    b=N.new('ShaderNodeBump'); b.inputs['Distance'].default_value=.006; L_(h.outputs['Color'],b.inputs['Height'])
    bs=N.new('ShaderNodeMapRange'); L_(pud.outputs[0],bs.inputs['Value']); bs.inputs['To Min'].default_value=.55; bs.inputs['To Max'].default_value=.03; L_(bs.outputs[0],b.inputs['Strength'])
    rp=N.new('ShaderNodeTexNoise'); rp.inputs['Scale'].default_value=7; rp.inputs['Detail'].default_value=2; L_(g.outputs['Position'],rp.inputs['Vector'])
    b2=N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.10; b2.inputs['Distance'].default_value=.02; L_(rp.outputs['Fac'],b2.inputs['Height']); L_(b.outputs[0],b2.inputs['Normal']); L_(b2.outputs[0],p.inputs['Normal'])
    p.inputs['IOR'].default_value=1.45; return m
def puff_mat():
    m,N,L,p=new('puff'); N.remove(p); o=N['Material Output']; t=N.new('ShaderNodeTexImage'); t.image=img('puff.png',True); oi=N.new('ShaderNodeObjectInfo')
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; L.new(t.outputs['Color'],a.inputs[0]); g=N.new('ShaderNodeMath'); g.operation='MULTIPLY'; g.inputs[1].default_value=2.6; L.new(oi.outputs['Alpha'],g.inputs[0]); L.new(g.outputs[0],a.inputs[1]); a.use_clamp=True
    d=N.new('ShaderNodeBsdfDiffuse'); tl=N.new('ShaderNodeBsdfTranslucent'); 
    for q in (d,tl): L.new(oi.outputs['Color'],q.inputs['Color'])
    mx=N.new('ShaderNodeMixShader'); L.new(d.outputs[0],mx.inputs[1]); L.new(tl.outputs[0],mx.inputs[2]); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(.8,.75,.85,1); em.inputs[1].default_value=.20; ad=N.new('ShaderNodeAddShader'); L.new(mx.outputs[0],ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1]); m.cycles.emission_sampling='NONE'; tr=N.new('ShaderNodeBsdfTransparent'); f=N.new('ShaderNodeMixShader')
    L.new(a.outputs[0],f.inputs[0]); L.new(tr.outputs[0],f.inputs[1]); L.new(ad.outputs[0],f.inputs[2]); L.new(f.outputs[0],o.inputs['Surface']); return m
class MB:
    """Collects boxes and quads, then becomes one mesh."""
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.mats=[]
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def quad(s,a,b,c,d,m,uv=((0,0),(1,0),(1,1),(0,1))):
        i=len(s.v); s.v+=[a,b,c,d]; s.f.append((i,i+1,i+2,i+3)); s.m.append(s.mi(m)); s.uv+=list(uv)
    def box(s,x0,y0,z0,x1,y1,z1,m,skip=''):
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));P=lambda i,j,k:((x0,x1)[i],(y0,y1)[j],(z0,z1)[k])
        for n,q in dict(b=((0,0,0),(0,1,0),(1,1,0),(1,0,0)),t=((0,0,1),(1,0,1),(1,1,1),(0,1,1)),s=((0,0,0),(1,0,0),(1,0,1),(0,0,1)),n=((1,1,0),(0,1,0),(0,1,1),(1,1,1)),w=((0,1,0),(0,0,0),(0,0,1),(0,1,1)),e=((1,0,0),(1,1,0),(1,1,1),(1,0,1))).items():
            if n not in skip: s.quad(*[P(*c) for c in q],m)
    def cyl(s,a,b,r0,r1,m,n=8):
        a,b=Vector(a),Vector(b); q=(b-a).to_track_quat('Z','Y'); R=[]
        for p,r in ((a,r0),(b,r1)): R.append([tuple(p+q@Vector((r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),0))) for i in range(n)])
        for i in range(n): j=(i+1)%n; s.quad(R[0][i],R[0][j],R[1][j],R[1][i],m)
    def obj(s,name,col=None,smooth=False):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(s.uv,np.float32).ravel())
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m)
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(s.f))
        me.update(); o=bpy.data.objects.new(name,me); (col or bpy.context.scene.collection).objects.link(o); return o
def inst(o,loc,rz=0,col=None,sc=1):
    q=bpy.data.objects.new(o.name+'_i',o.data); q.location=loc; q.rotation_euler=(0,0,rz); q.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc; (col or bpy.context.scene.collection).objects.link(q); return q
def light(kind,loc,e,col,rot=None,size=.1,spot=1.2,blend=.6,parent=None,col_=None):
    l=bpy.data.lights.new('L',kind); l.energy=e; l.color=col; 
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=spot; l.spot_blend=blend
    o=bpy.data.objects.new('L',l); o.location=loc
    if rot: o.rotation_euler=rot
    if parent: o.parent=parent
    (col_ or bpy.context.scene.collection).objects.link(o)
    if kind=='SPOT' and parent: o.visible_glossy=False
    return o
M={}
def materials():
    M.update(conc=mat('conc',(.16,.15,.14),.75,bump=.4,scale=2),conc2=mat('conc2',(.22,.17,.12),.8,bump=.4,scale=2),conc3=mat('conc3',(.09,.10,.12),.55,bump=.3,scale=2),
      pave=mat('pave',(.10,.095,.09),.33,bump=.5,scale=3),curb=mat('curb',(.24,.23,.21),.5,bump=.4,scale=5),steel=mat('steel',(.32,.34,.36),.35,.9),dark=mat('dark',(.012,.012,.013),.5),
      black=mat('black',(.008,.008,.01),.25,coat=.5),rooms=tex_emit('rooms','rooms.png',1.5),far=tex_emit('far','far.png',1.7,.35),shops=tex_emit('shops','shops.png',4.2),
      lamp=mat('lamp',(1,1,1),.5,emit=(1,.62,.28),es=60),white=mat('whiteL',(1,1,1),.5,emit=(1,.93,.82),es=30),red=mat('redL',(.3,0,0),.3,emit=(1,.03,.01),es=22),amber=mat('amberL',(.3,.1,0),.3,emit=(1,.42,.03),es=30),
      yellow=mat('danfo',(.85,.42,.01),.38,coat=.4,bump=.05,scale=3),glassd=mat('glassd',(.01,.012,.014),.04,coat=1),rubber=mat('rubber',(.012,.012,.012),.75),rim=mat('rim',(.35,.35,.37),.3,1),
      blueP=mat('blueP',(.03,.07,.16),.3,.4,coat=.7),silver=mat('silverP',(.35,.36,.38),.3,.7,coat=.7),greenP=mat('greenP',(.02,.12,.07),.4,coat=.3),tarp=mat('tarp',(.35,.36,.38),.6,bump=.2),redw=mat('redw',(.55,.02,.01),.4),whitew=mat('whitew',(.75,.75,.72),.4),
      leaf=mat('leaf',(.03,.10,.025),.45),bark=mat('bark',(.10,.075,.05),.8,bump=.6),road=road_mat('road'),puff=puff_mat(),drop=mat('drop',(.75,.8,.85),.08,emit=(.6,.7,.8),es=.12),spark=mat('spark',(1,.5,.1),.5,emit=(1,.42,.10),es=420))
    w,N,L,p=new('water'); p.inputs['Base Color'].default_value=(.002,.006,.009,1); p.inputs['Roughness'].default_value=.07; g=N.new('ShaderNodeNewGeometry'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.22; a.inputs['Detail'].default_value=7; L.new(g.outputs['Position'],a.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.55; b.inputs['Distance'].default_value=1.1; L.new(a.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); M['water']=w
def building(b,x,y0,y1,h,depth,R,side,shop=True):
    """Facade on the plane X=x looking towards -side. Recessed windows, slabs, pilasters, balconies, AC boxes, shops."""
    c=M[R.choice(['conc','conc2','conc3'])]; s=side; b.box(x+s*.35,y0,0,x+s*depth,y1,h,c); z=0; W=y1-y0
    def pane(ya,yb,za,zb,m,u,off=.3):
        X=x+s*off; P=[(X,yb,za),(X,ya,za),(X,ya,zb),(X,yb,zb)] if s>0 else [(X,ya,za),(X,yb,za),(X,yb,zb),(X,ya,zb)]; b.quad(*P,m,u)
    if shop:
        n=max(1,round(W/7)); w=W/n
        for i in range(n):
            k=R.randrange(12); u0=(k%4)/4; v1=1-(k//4)/3; pane(y0+i*w+.25,y0+(i+1)*w-.25,.12,4.6,M['shops'],((u0+.002,v1-.331),(u0+.248,v1-.331),(u0+.248,v1-.002),(u0+.002,v1-.002)),.22)
            b.box(x-s*.05,y0+i*w-.25,0,x+s*.4,y0+i*w+.25,4.8,c)
            if R.random()<.45: b.box(x-s*1.5,y0+i*w+.3,3.25,x+s*.3,y0+(i+1)*w-.3,3.33,M[R.choice(['dark','tarp','redw'])])
        b.box(x-s*.12,y0,4.65,x+s*.4,y1,5.1,c); z=5.1
    fh=3.3; bw=R.choice([2.6,3.1,3.8]); nb=max(2,round(W/bw)); bw=W/nb; style=R.randrange(3); fl=int((h-z-1)/fh)
    for f in range(fl):
        za=z+f*fh
        for i in range(nb):
            k=R.randrange(64); u0=(k%8)/8; v0=(k//8)/8; sill=.85 if style!=2 else .15
            pane(y0+i*bw+.2,y0+(i+1)*bw-.2,za+sill,za+fh-.4,M['rooms'],((u0,v0),(u0+.125,v0),(u0+.125,v0+.125),(u0,v0+.125)))
            if sill>.5: b.box(x+s*.08,y0+i*bw,za,x+s*.36,y0+(i+1)*bw,za+sill,c)
            q=R.random()
            if f<9 and q<.16: b.box(x-s*.42,y0+i*bw+.5,za+.15,x+s*.1,y0+i*bw+1.35,za+.72,M['tarp'])
            elif f<9 and q<.27 and style==1: 
                b.box(x-s*1.1,y0+i*bw+.1,za-.05,x+s*.3,y0+(i+1)*bw-.1,za+.1,c)
                for zz in (.4,.7,1.0): b.box(x-s*1.1,y0+i*bw+.1,za+zz,x-s*1.06,y0+(i+1)*bw-.1,za+zz+.04,M['steel'])
        b.box(x-s*(.12 if style else .3),y0,za+fh-.4,x+s*.36,y1,za+fh,c)
    if style<2:
        for i in range(nb+1): b.box(x-s*.1,y0+i*bw-.18,z,x+s*.36,y0+i*bw+.18,h,c)
    b.box(x-s*.3,y0,h-.9,x+s*.4,y1,h+.7,c)
    for _ in range(3): q=R.uniform(y0+1,y1-3); b.box(x+s*2,q,h,x+s*4.5,q+2.4,h+R.uniform(1,3.5),M['tarp'])
def palm():
    b=MB(); R=random.Random(5)
    for i in range(7): b.cyl((.09*i*.5,0,i*1.05),(.09*(i+1)*.5,0,(i+1)*1.05),.19-.012*i,.18-.012*i,M['bark'])
    t=Vector((.32,0,7.3))
    for k in range(17):
        a=k*2.4; up=R.uniform(.1,.9); L=R.uniform(2.3,3.1); pr=None; d=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-math.sin(a),math.cos(a),0))
        for i in range(12):
            u=i/11; p=t+d*L*u+Vector((0,0,up*L*u*.9-L*.95*u*u)); 
            if pr is not None and i>1:
                for s in (-1,1): w=.62*math.sin(math.pi*min(1,u*.9+.1))**.7; q=p+sd*s*w+Vector((0,0,-.28*w))+d*.18; b.quad(tuple(pr),tuple(pr+d*.09),tuple(q+d*.05),tuple(q),M['leaf'])
            pr=p
    o=b.obj('palm'); return o
def lamp_post():
    b=MB(); b.cyl((0,0,0),(0,0,8.2),.11,.07,M['steel']); b.cyl((0,0,8.2),(-2.1,0,8.7),.06,.05,M['steel']); b.box(-2.9,-.17,8.62,-2.0,.17,8.78,M['steel']); b.box(-2.85,-.13,8.59,-2.1,.13,8.62,M['lamp']); return b.obj('lamp')
def skyline(b,cx,cy,r0,r1,n,R,hmax=150,arc=(0,6.283),base=0):
    for _ in range(n):
        a=R.uniform(*arc); r=R.uniform(r0,r1); x=cx+r*math.cos(a); y=cy+r*math.sin(a)
        if abs(cx)<1 and (abs(x)<62 or (x>0 and abs(y)<48)): continue   # never build on the roads
        w=R.uniform(16,34); d=R.uniform(16,34); h=R.uniform(.12,1)**1.7*hmax+14; m=M['far']; k=R.randrange(64)/64; j=R.randrange(64)/64
        for P,Q in (((x-w/2,y-d/2),(x+w/2,y-d/2)),((x+w/2,y-d/2),(x+w/2,y+d/2)),((x+w/2,y+d/2),(x-w/2,y+d/2)),((x-w/2,y+d/2),(x-w/2,y-d/2))):
            U=round(math.hypot(Q[0]-P[0],Q[1]-P[1])/2.7)/64; V=round(h/3.2)/64; b.quad((*P,base),(*Q,base),(*Q,h),(*P,h),m,((k,j),(k+U,j),(k+U,j+V),(k,j+V)))
        b.quad((x-w/2,y-d/2,h),(x+w/2,y-d/2,h),(x+w/2,y+d/2,h),(x-w/2,y+d/2,h),M['dark'])
        if h>80: b.box(x-.3,y-.3,h,x+.3,y+.3,h+14,M['dark']); b.box(x-.6,y-.6,h+14,x+.6,y+.6,h+15.2,M['red'])
def avenue(col):
    R=random.Random(11); b=MB()
    def strip(x0,x1,y0,y1,z,m,flip=False,k=28.):
        for i in range(int(math.ceil((y1-y0)/k))):
            a=y0+i*k; e=min(y1,a+k); b.quad((x0,a,z),(x1,a,z),(x1,e,z),(x0,e,z),m,((0,0),(1,0),(1,(e-a)/k),(0,(e-a)/k)))
    strip(-7,7,-420,-10,0,M['road']); strip(-7,7,10,420,0,M['road'])
    b.quad((-7,-10,0),(7,-10,0),(7,10,0),(-7,10,0),M['road'],((.03,.0),(.2,.0),(.2,.05),(.03,.05)))
    for i in range(8): # cross street, texture turned 90 degrees
        x=7+i*28; b.quad((x,-7,0),(x+28,-7,0),(x+28,7,0),(x,7,0),M['road'],((1,0),(1,1),(0,1),(0,0)))
    for s in (-1,1): b.quad((7,s*7,0),(12,s*7,0),(12,s*10,0),(7,s*10,0),M['pave'])
    for s in (-1,1):
        for y0,y1 in ((-420,420),) if s<0 else ((-420,-10),(10,420)):
            b.box(s*7,y0,-.1,s*7.3,y1,.16,M['curb']); b.box(s*7.3,y0,-.1,s*14,y1,.15,M['pave'])
        y=-420
        while y<410:
            w=R.uniform(15,29); y1=min(y+w,420)
            if s>0 and y<10 and y1>-10:
                if y<-12: y1=-10
                else: y=10; continue
            building(b,s*12,y,y1,R.choice([14,18,24,31,42,58,74])*R.uniform(.9,1.15),R.uniform(16,24),R,s); y=y1+(R.choice([0,0,0,2.5]))
    for s in (-1,1): # cross street walls, simple towers with glowing windows
        x=12.
        while x<220:
            w=R.uniform(16,26); h=R.uniform(16,60); U=round(w/3.2)/8; V=round((h-5)/3.3)/8; k=R.randrange(8)/8; Y=s*10.
            P=[(x,Y,5),(x+w,Y,5),(x+w,Y,h),(x,Y,h)]; 
            if s<0: P=[P[1],P[0],P[3],P[2]]
            b.quad(*P,M['rooms'],((k,0),(k+U,0),(k+U,V),(k,V))); b.box(x,Y+s*.05,0,x+w,Y+s*18,h+1,M['conc3'],'s' if s>0 else 'n')
            n=max(1,round(w/7)); q=w/n
            for i in range(n):
                g=R.randrange(12); u0=(g%4)/4; v1=1-(g//4)/3; P=[(x+i*q+.2,Y-s*.02,.1),(x+(i+1)*q-.2,Y-s*.02,.1),(x+(i+1)*q-.2,Y-s*.02,4.6),(x+i*q+.2,Y-s*.02,4.6)]
                if s<0: P=[P[1],P[0],P[3],P[2]]
                b.quad(*P,M['shops'],((u0+.002,v1-.331),(u0+.248,v1-.331),(u0+.248,v1-.002),(u0+.002,v1-.002)))
            for f in range(int(h/3.3)): b.box(x,Y-s*.18,5+f*3.3-.25,x+w,Y+s*.1,5+f*3.3+.15,M['conc3'])
            x+=w
    skyline(b,0,0,150,420,120,R,170)
    b.obj('city',col); lp=lamp_post(); lp.hide_render=True; pm=palm(); pm.hide_render=True; q=MB()
    for i,y in enumerate(range(-406,410,28)):
        for s in (-1,1):
            yy=y+(14 if s>0 else 0)
            if abs(yy)<11 and s>0: continue
            o=inst(lp,(s*7.7,yy,0),0 if s>0 else math.pi,col); light('SPOT',(s*5.2,yy,8.5),2300,(1,.60,.27),size=.12,spot=2.3,blend=.7,col_=col)
            if i%2==0: inst(pm,(s*8.6,yy+9,.1),R.uniform(0,6),col,R.uniform(.75,1.05))
            # sagging cables between posts
            for c in range(3):
                pr=None
                for k in range(9): u=k/8; p=(s*(7.75+.12*c),yy+28*u,7.6-.35*c-1.1*4*u*(1-u)*(1+.2*c)); 
                pts=[(s*(7.75+.12*c),yy+28*k/8,7.6-.35*c-(1.0+.25*c)*4*(k/8)*(1-k/8)) for k in range(9)]
                for a,e in zip(pts,pts[1:]): q.cyl(a,e,.018,.018,M['dark'],4)
    # coloured spill from the shop signs, blade signs over the pavement
    for y in range(-410,415,19):
        for s in (-1,1):
            if s>0 and abs(y)<13: continue
            c=R.choice([(1,.25,.08),(1,.08,.4),(.1,.6,1),(.15,1,.55),(.6,.15,1),(1,.65,.2)]); light('AREA',(s*10.6,y,3.9),130,c,(0,s*1.0,0),3,col_=col)
            if R.random()<.6:
                m=mat('blade',(0,0,0),.4,emit=c,es=9); z=R.uniform(5.5,8); h=R.uniform(2.5,5.5); q.box(s*10.4,y-.12,z,s*11.6,y+.12,z+h,M['dark']); 
                for e in (-.15,.15): q.box(s*10.5,y+e-.015,z+.12,s*10.62,y+e+.015,z+h-.12,m); q.box(s*11.38,y+e-.015,z+.12,s*11.5,y+e+.015,z+h-.12,m)
                n=int(h/.8)
                for k in range(n): zz=z+.3+k*(h-.5)/n; q.box(s*10.75,y-.16,zz,s*11.25,y+.16,zz+.42,m)
    q.obj('street',col)
A=math.radians(10); LEAF=28.; GAP=30.; ZD=12.
def deck(y):
    """Road height on the bridge set. The gap itself returns water level."""
    c,s=math.cos(A),math.sin(A); L=LEAF*c
    if y<-L: return ZD
    if y<=0: return ZD+(y+L)*math.tan(A)
    if y<GAP: return 0.
    if y<GAP+L: return ZD+(GAP+L-y)*math.tan(A)
    return ZD
def bridge(col):
    R=random.Random(21); b=MB(); L=LEAF*math.cos(A); ZT=ZD+LEAF*math.sin(A); X=BX
    def slab(y0,z0,y1,z1,uvl):
        b.quad((X-7,y0,z0),(X+7,y0,z0),(X+7,y1,z1),(X-7,y1,z1),M['road'],((0,0),(1,0),(1,uvl),(0,uvl)))
        b.quad((X-8,y1,z1-1.1),(X+8,y1,z1-1.1),(X+8,y0,z0-1.1),(X-8,y0,z0-1.1),M['steel'])
        for s in (-1,1):
            b.quad(*[(X+s*8,y,z) for y,z in ((y0,z0-1.1),(y1,z1-1.1),(y1,z1+.15),(y0,z0+.15))],M['conc3']); b.quad((X+s*7,y0,z0+.14),(X+s*8,y0,z0+.14),(X+s*8,y1,z1+.14),(X+s*7,y1,z1+.14),M['pave']); b.quad(*[(X+s*7,y,z) for y,z in ((y0,z0),(y1,z1),(y1,z1+.14),(y0,z0+.14))],M['curb'])
            for h in (.55,.85,1.15): b.cyl((X+s*7.7,y0,z0+h),(X+s*7.7,y1,z1+h),.035,.035,M['steel'],5)
            n=int((y1-y0)/2)
            for i in range(n+1): u=i/max(1,n); b.box(X+s*7.7-.04,y0+(y1-y0)*u-.04,z0+(z1-z0)*u,X+s*7.7+.04,y0+(y1-y0)*u+.04,z0+(z1-z0)*u+1.2,M['steel'])
            for i in range(0,n+1,2): u=i/max(1,n); yy=y0+(y1-y0)*u; zz=z0+(z1-z0)*u; b.box(X+s*7.02,yy-.12,zz+.04,X+s*7.06,yy+.12,zz+.12,M['amber'])
    for i in range(12): slab(-L-28*(i+1),ZD,-L-28*i,ZD,1)
    slab(-L,ZD,0,ZT,1); slab(GAP,ZT,GAP+L,ZD,1)
    for i in range(16): slab(GAP+L+28*i,ZD,GAP+L+28*(i+1),ZD,1)
    for y,d in ((0,-1),(GAP,1)): # broken-off edge with teeth and warning stripes, girders under the leaves
        b.quad((X-8,y,ZT-1.1),(X+8,y,ZT-1.1),(X+8,y,ZT+.0),(X-8,y,ZT+.0),M['steel'])
        for i in range(16): b.box(X-7+i*.9,y,ZT-.16,X-6.55+i*.9,y-d*.35,ZT-.01,M['redw' if i%2 else 'whitew'])
        for s in (-1,1): b.box(X+s*7.7-.15,y-.15,ZT+1.2,X+s*7.7+.15,y+.15,ZT+1.5,M['red']); light('POINT',(X+s*7.4,y,ZT+1.6),220,(1,.04,.02),size=.15,col_=col)
        for s in (-5,0,5):
            y2=y+d*L; b.quad((X+s,y2,ZD-3),(X+s,y,ZT-1.6),(X+s,y,ZT-1.1),(X+s,y2,ZD-1.1),M['steel'])
    for y in (-L-4,GAP+L+4):
        for s in (-1,1): b.box(X+s*8.2,y-3,-2,X+s*11,y+3,ZD+9,M['conc']); b.box(X+s*8.6,y-2,ZD+4,X+s*11.05,y+2,ZD+7.5,M['rooms']); b.box(X+s*7.9,y-3.4,ZD+9,X+s*11.4,y+3.4,ZD+9.6,M['conc3']); b.box(X+s*9.3,y-.3,ZD+9.6,X+s*9.9,y+.3,ZD+10.4,M['red'])
        b.box(X-9,y-2.6,-2,X+9,y+2.6,ZD-2.5,M['conc'])
    # cable-stayed pylon further out, lit from below
    py=GAP+L+95
    for s in (-1,1):
        b.cyl((X+s*10,py,-2),(X+s*2.2,py,72),1.5,1.0,M['whitew'],10)
        for k in range(12):
            for d in (-1,1): b.cyl((X+s*7.9,py+d*(12+k*7.),ZD+.2),(X+s*(2.4+.1*k),py,68-k*2.6),.10,.10,M['whitew'],5)
        light('SPOT',(X+s*9,py-14,ZD+1),60000,(.25,.55,1),(math.radians(118),0,0),.4,1.0,col_=col); light('SPOT',(X+s*9,py-5,ZD+1),50000,(1,.25,.75),(math.radians(150),0,0),.4,1.1,col_=col)
    b.cyl((X-3.5,py,60),(X+3.5,py,60),.8,.8,M['whitew'],8); b.box(X-.5,py-.5,72,X+.5,py+.5,74,M['red'])
    b.quad((X-900,-900,0),(X+900,-900,0),(X+900,900,0),(X-900,900,0),M['water'])
    skyline(b,X,60,330,820,420,R,230); b.obj('bridge',col); lp=next(o for o in bpy.data.objects if o.name=='lamp')
    for i in range(-11,18):
        y=i*28+4; z=deck(y)
        if -L-2<y<GAP+L+2: continue
        s=1 if i%2 else -1; inst(lp,(X+s*7.8,y,z),0 if s>0 else math.pi,col); light('SPOT',(X+s*5.2,y,z+8.5),2300,(1,.62,.30),size=.12,spot=2.2,blend=.7,col_=col)
    for s in (-1,1): # work lights that rake across the gap so the airborne car is readable
        light('SPOT',(X+s*6,GAP+L+22,ZD+8.5),22000,(1,.80,.58),Vector((-s*6,-24,-6.5)).to_track_quat('-Z','Y').to_euler(),.3,.9,col_=col); light('SPOT',(X+s*9.6,-L-4,ZD+10.6),17000,(.75,.88,1),Vector((-s*8,L+16,-1)).to_track_quat('-Z','Y').to_euler(),.25,.8,col_=col); light('SPOT',(X+s*9.6,GAP+L+4,ZD+10.6),17000,(.75,.88,1),Vector((-s*8,-L-16,-1)).to_track_quat('-Z','Y').to_euler(),.25,.8,col_=col)
# ---------------------------------------------------------------- cars
SRC=None
def load_car():
    """Reads the concept car once: one body mesh (nose towards +Y) and four straightened wheels."""
    global SRC
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=H+'/assets/car.glb'); bpy.context.view_layer.update(); ob=[o for o in bpy.data.objects if o not in before]; R=Matrix.Rotation(math.pi,4,'Z')
    body=[];wheels={}
    for o in ob:
        if o.type!='MESH': continue
        n=o.parent.name if o.parent else ''
        if n.startswith('Wheel') and 'Pad' not in o.name: wheels.setdefault(n,[]).append(o)
        elif o.name!='License Plate': body.append(o)
    def join(lst,mw,name):
        v=[];f=[];mi=[];mats=[];uv=[];nr=[]; off=0; nm=[]
        for o in lst:
            me=o.data; m=mw@o.matrix_world; a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); mm=np.array(m); a=a@mm[:3,:3].T+mm[:3,3]; v.append(a)
            cn=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)@np.linalg.inv(mm[:3,:3]); cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9; nm.append(cn)
            for p in me.polygons:
                f.append([i+off for i in p.vertices]); q=me.materials[p.material_index] if me.materials else None
                if q not in mats: mats.append(q)
                mi.append(mats.index(q))
            off+=len(me.vertices)
        me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(v).tolist(),[],f); [me.materials.append(x) for x in mats]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[True]*len(f)); me.update(); me.normals_split_custom_set(np.concatenate(nm).tolist()); return me
    W={}
    for n,l in wheels.items():
        e=bpy.data.objects[n]; W[n]=(join(l,e.matrix_world.inverted(),n),(R@e.matrix_world.translation)) 
    SRC=dict(body=join(body,R,'carbody'),W=W)
    for n,(me,p) in W.items():
        a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); print('wheel',n,tuple(round(x,2) for x in p),a.min(0).round(2),a.max(0).round(2))
    for o in ob: bpy.data.objects.remove(o)
def paint(name,col,metal=.55,rough=.32,flake=True):
    m,N,L,p=new(name); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=1; p.inputs['Coat Roughness'].default_value=.02
    if flake:
        t=N.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value=900; c=N.new('ShaderNodeTexCoord'); L.new(c.outputs['Object'],t.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.06; b.inputs['Distance'].default_value=.001; L.new(t.outputs['Distance'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    return m
class Car:
    def __init__(s,kind,col):
        s.kind=kind; s.root=bpy.data.objects.new(kind,None); col.objects.link(s.root); s.body=bpy.data.objects.new(kind+'_b',None); col.objects.link(s.body); s.body.parent=s.root; s.wheels=[]; s.flash=[]; s.movers=[s.root,s.body]; s.lights=[]; s.r=.40
        getattr(s,'mk_'+('super' if kind in('hero','cop') else kind.split('_')[0]))(col)
    def add(s,o): o.parent=s.body; return o
    def wheel(s,me,p,front,col,r=None):
        h=bpy.data.objects.new('hub',None); h.location=p; h.parent=s.root; col.objects.link(h); w=bpy.data.objects.new('wheel',me); w.parent=h; col.objects.link(w); s.wheels.append((h,w,front)); s.movers+=[h,w]
    def mk_super(s,col):
        hero=s.kind=='hero'; me=SRC['body'].copy()
        P1=paint('p1'+s.kind,(.42,.004,.008) if hero else (.006,.008,.014),.6 if hero else .3); P2=mat('p2'+s.kind,(.008,.008,.009),.28,coat=.6) if hero else paint('p2c',(.62,.63,.64),0,.3,False)
        gl=mat('gl'+s.kind,(.006,.007,.009),.02,coat=1); hl=mat('hl'+s.kind,(1,1,1),.3,emit=(.82,.91,1),es=60); s.tail=mat('tl'+s.kind,(.3,0,0),.3,emit=(1,.025,.01),es=26); seat=mat('st'+s.kind,(.10,.01,.01),.6)
        for i,m in enumerate(me.materials):
            n=m.name if m else ''
            q=P1 if 'Paint 1' in n else P2 if 'Paint 2' in n else gl if n.startswith('Glass') else hl if 'Headlight' in n else s.tail if ('Brakelight' in n) else M['amber'] if 'Signal' in n else seat if 'Interior 3' in n else M['silver'] if 'Mirror' in n else M['redw'] if n.startswith('Brake') else M['dark']
            me.materials[i]=q
        o=bpy.data.objects.new('body',me); col.objects.link(o); s.add(o); s.half=(1.11,2.4)
        b=MB(); b.box(-.72,-1.905,.78,.72,-1.925,.80,s.tail) if hero else None
        if hero: b.box(-.5,2.28,.3,.5,2.33,.32,M['dark']); b.quad((-1.0,-1.75,1.12),(1.0,-1.75,1.12),(1.0,-1.45,1.17),(-1.0,-1.45,1.17),M['black']); b.quad((-1.0,-1.45,1.165),(1.0,-1.45,1.165),(1.0,-1.75,1.105),(-1.0,-1.75,1.105),M['black']); [b.box(x-.02,-1.7,.9,x+.02,-1.5,1.13,M['black']) for x in (-.7,.7)]
        else:
            s.fr=mat('fr',(.2,0,0),.2,emit=(1,.02,.01),es=1); s.fb=mat('fb',(0,0,.2),.2,emit=(.02,.12,1),es=1)
            b.box(-.62,-.12,1.15,.62,.12,1.19,M['dark'])
            for i in range(8): x=-.6+i*.15; b.box(x+.01,-.11,1.19,x+.14,.11,1.30,s.fr if i<4 else s.fb)
            for x in (-.42,.42): b.cyl((x,2.36,.25),(x,2.5,.72),.035,.035,M['steel']); b.box(x-.07,2.40,.60,x+.07,2.46,.66,s.fr if x<0 else s.fb)
            for z in (.32,.5,.70): b.cyl((-.62,2.46,z),(.62,2.46,z),.035,.035,M['steel'])
            b.box(-.9,-1.95,.55,-.5,-1.93,.6,s.fr); b.box(.5,-1.95,.55,.9,-1.93,.6,s.fb)
            s.Lr=light('POINT',(-.35,0,1.55),1,(1,.03,.015),size=.12,parent=s.body,col_=col); s.Lb=light('POINT',(.35,0,1.55),1,(.03,.16,1),size=.12,parent=s.body,col_=col)
        s.add(b.obj('kit',col))
        for x in (-.66,.66): s.lights.append(light('SPOT',(x,2.38,.62),900 if hero else 700,(.86,.93,1),(math.radians(86.5),0,x*.05),.06,.95,.75,s.body,col))
        light('AREA',(0,-2.0,.86),9,(1,.03,.015),(math.radians(-90),0,0),.9,parent=s.body,col_=col).visible_glossy=False
        if hero: light('AREA',(0,.2,.10),30,(1,.12,.06),(0,0,0),1.2,parent=s.body,col_=col)
        else: s.body.scale=(1.0,1.0,1.10)
        for n,(m0,p) in SRC['W'].items():
            m=m0.copy()
            for i,q in enumerate(m.materials):
                n2=q.name; m.materials[i]=M['rubber'] if 'Tire' in n2 else M['rim'] if n2 in('Rim2','Disc') else M['black']
            s.wheel(m,p,'Front' in n,col)
        s.zr=[p.z for _,p in SRC['W'].values()][0]
    def disc(s,r,w,col):
        b=MB(); n=28; R=lambda q,x:[(x,q*math.cos(i*2*math.pi/n),q*math.sin(i*2*math.pi/n)) for i in range(n)]
        A_,B,C,D=R(r,-w/2),R(r,w/2),R(r*.62,w/2),R(r*.62,-w/2); E_,G=R(r*.6,w/2-.03),R(0.02,w/2-.06)
        for i in range(n):
            j=(i+1)%n; b.quad(A_[i],B[i],B[j],A_[j],M['rubber']); b.quad(B[i],C[i],C[j],B[j],M['rubber']); b.quad(A_[j],D[j],D[i],A_[i],M['rubber'])
            b.quad(E_[i],G[i],G[j],E_[j],M['rim'] if i%4<2 else M['dark']); b.quad(E_[j],G[j],G[i],E_[i],M['rim'] if i%4<2 else M['dark'])
        return b.obj('disc',col,False)
    def shell(s,prof,wid,m,col,bev=.09,name='shell'):
        """Side profile (y,z) turned into a body with rounded edges. wid(z) gives the half width."""
        me=bpy.data.meshes.new(name); n=len(prof); v=[(x*wid(z),y,z) for x in (-1,1) for y,z in prof]; f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        me.from_pydata(v,[],f[:]); me.materials.append(m); me.update(); o=bpy.data.objects.new(name,me); col.objects.link(o)
        import bmesh; q=bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q,faces=q.faces); q.to_mesh(me); q.free()
        k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=3; k.limit_method='ANGLE'; k.angle_limit=.4; [setattr(p,'use_smooth',True) for p in me.polygons]; k.harden_normals=True; return s.add(o)
    def lampset(s,b,yf,yr,x,zf,zr):
        for q in (-x,x): b.box(q-.13,yf-.02,zf-.08,q+.13,yf+.03,zf+.08,M['white']); b.box(q-.09,yr-.03,zr-.16,q+.09,yr+.02,zr+.16,M['red'])
    def rig(s,col,r,ys,x,w=.24):
        d=s.disc(r,w,col); s.r=r; s.zr=r; me=d.data; bpy.data.objects.remove(d)
        for y in ys:
            for q in (-x,x):
                s.wheel(me,Vector((q,y,r)),y>0,col)
                if q<0: s.wheels[-1][1].scale=(-1,1,1)
    def mk_danfo(s,col):
        s.half=(.95,2.35); Y=M['yellow'] ; s.shell([(-2.3,.42),(2.25,.42),(2.34,.75),(2.25,1.12),(1.72,2.0),(1.4,2.12),(-2.2,2.12),(-2.32,1.9)],lambda z:.95 if z<1.2 else .95-.13*(z-1.2)/.92,Y,col,.12); b=MB(); g=M['glassd']
        for q in (-1,1):
            for y0,y1 in ((-2.05,-1.15),(-1.05,-.1),(0,.85)): b.quad(*[(q*(.965-.13*(z-1.2)/.92),y,z) for y,z in ((y0,1.25),(y1,1.25),(y1,1.88),(y0,1.88))],g)
            b.quad(*[(q*(.965-.13*(z-1.2)/.92),y,z) for y,z in ((.95,1.25),(1.95,1.25),(1.62,1.88),(.95,1.88))],g)
            for z in (.86,1.02): b.box(q*.952,-2.25,z,q*.963,2.2,z+.075,M['black'])
            b.box(q*1.0,1.55,1.25,q*1.2,1.62,1.5,M['black'])
        b.quad((-.80,2.215,1.22),(.80,2.215,1.22),(.72,1.76,1.95),(-.72,1.76,1.95),g); b.quad((.76,-2.335,1.28),(-.76,-2.335,1.28),(-.72,-2.33,1.85),(.72,-2.33,1.85),g); b.box(-.93,2.28,.45,.93,2.42,.62,M['black']); b.box(-.93,-2.42,.45,.93,-2.3,.62,M['black']); s.lampset(b,2.33,-2.34,.72,.86,.95)
        for x in (-.7,0,.7): b.cyl((x,-1.9,2.24),(x,.9,2.24),.025,.025,M['steel'],5)
        for y in (-1.9,-.95,0,.9): b.cyl((-.75,y,2.22),(.75,y,2.22),.025,.025,M['steel'],5)
        R=random.Random(3); [b.box(x,y,2.26,x+R.uniform(.35,.6),y+R.uniform(.4,.7),2.26+R.uniform(.2,.5),M[R.choice(['tarp','blueP','bark','redw'])]) for x,y in ((-.6,-1.7),(.05,-1.5),(-.5,-.8),(.1,-.5))]
        s.add(b.obj('danfo_kit',col)); s.rig(col,.33,(1.5,-1.4),.82); s.traffic_lights(col,2.4,.86,.7)
    def traffic_lights(s,col,y,z,x): 
        for q in (-x,x): s.lights.append(light('SPOT',(q,y,z),260,(1,.86,.66),(math.radians(84),0,0),.07,1.0,.8,s.body,col))
        light('AREA',(0,-s.half[1]-.05,.95),9,(1,.04,.02),(math.radians(-90),0,0),1.2,parent=s.body,col_=col)
    def mk_sedan(s,col):
        c=M[['blueP','silver','greenP','whitew'][int(s.kind.split('_')[1])%4]]; s.half=(.9,2.3)
        s.shell([(-2.25,.3),(2.25,.3),(2.33,.55),(2.2,.78),(1.05,.93),(-1.5,.98),(-2.25,.95),(-2.33,.6)],lambda z:.9 if z<.75 else .86,c,col,.10); s.shell([(1.0,.90),(.28,1.42),(-.95,1.45),(-1.72,.96)],lambda z:.82-.2*max(0,(z-.95)/.5),M['glassd'],col,.07); s.shell([(.24,1.405),(.2,1.45),(-.9,1.48),(-.98,1.43)],lambda z:.64,c,col,.02)
        b=MB(); s.lampset(b,2.27,-2.29,.68,.66,.78); b.box(-.5,-2.32,.45,.5,-2.29,.6,M['dark']); s.add(b.obj('sed_kit',col)); s.rig(col,.33,(1.4,-1.35),.80); s.traffic_lights(col,2.4,.64,.66)
    def mk_truck(s,col):
        s.half=(1.25,4.4); s.shell([(1.9,.6),(4.2,.6),(4.35,1.2),(4.2,1.7),(3.95,2.75),(1.9,2.85)],lambda z:1.15,M['blueP'],col,.12); s.shell([(-4.3,.95),(1.75,.95),(1.75,3.5),(-4.3,3.5)],lambda z:1.25,M['tarp'],col,.04); b=MB()
        b.quad((-1.0,4.24,1.75),(1.0,4.24,1.75),(.98,3.99,2.6),(-.98,3.99,2.6),M['glassd']); b.box(-1.1,-4.3,.6,1.1,4.0,.9,M['dark']); s.lampset(b,4.33,-4.32,.9,1.0,.78); 
        for i in range(9): b.box(-1.2+i*.27,-4.33,1.0,-1.17+i*.27,-4.3,3.45,M['steel'])
        for x in (-1.1,-.4,.4,1.1): b.box(x-.08,-4.34,3.3,x+.08,-4.31,3.38,M['red'])
        s.add(b.obj('truck_kit',col)); s.rig(col,.48,(3.1,-2.2,-3.3),.98,.3); s.traffic_lights(col,4.45,1.0,.9)
    def hide(s,h):
        for o in s.root.children_recursive: o.hide_render=h
