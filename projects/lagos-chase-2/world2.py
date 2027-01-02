"""Lagos 2 sets: Oshodi (origin) and Third Mainland style bridge (geo.B). Reuses cars, materials and mesh tools of ../lagos-chase/world.py."""
import bpy, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix
D0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1,os.path.join(D0,'..','lagos-chase'))
import world as W, geo as G
from world import MB, M, mat, light, inst, new
T2=D0+'/assets/tex/'
def I2(n):
    if n not in W.IMG: W.IMG[n]=bpy.data.images.load(T2+n)
    return W.IMG[n]
class TB(MB):
    """Mesh builder with a transform, so detailed props can be written flat and placed anywhere."""
    def __init__(s): super().__init__(); s.X=None
    def at(s,x=0,y=0,z=0,yaw=0,sc=1): s.X=(x,y,z,math.cos(yaw)*sc,math.sin(yaw)*sc,sc); return s
    def quad(s,a,b,c,d,m,uv=((0,0),(1,0),(1,1),(0,1))):
        if s.X:
            x,y,z,k,q,h=s.X; f=lambda p:(x+k*p[0]-q*p[1],y+q*p[0]+k*p[1],z+h*p[2]); a,b,c,d=f(a),f(b),f(c),f(d)
        MB.quad(s,a,b,c,d,m,uv)
def texmat(name,file,emit=0.,rough=.4,base=.8):
    m,N,L,p=new(name); t=N.new('ShaderNodeTexImage'); t.image=I2(file); p.inputs['Roughness'].default_value=rough
    L.new(t.outputs['Color'],p.inputs['Base Color']); L.new(t.outputs['Color'],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit; m.cycles.emission_sampling='NONE'; return m
def lampmat(name,col,es):
    """Brightness comes from the object's own colour, so every lamp can be switched alone."""
    m,N,L,p=new(name); o=N.new('ShaderNodeObjectInfo'); k=N.new('ShaderNodeSeparateColor'); L.new(o.outputs['Color'],k.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=es; L.new(k.outputs[0],q.inputs[0])
    p.inputs['Base Color'].default_value=(.05,.05,.05,1); p.inputs['Emission Color'].default_value=(*col,1); L.new(q.outputs[0],p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
def zinc(name,col,rust):
    m,N,L,p=new(name); g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.55; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.7; L.new(g.outputs['Position'],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.40; e[0].color=(*col,1); e[1].position=.62; e[1].color=(*rust,1); L.new(n.outputs['Fac'],r.inputs[0]); L.new(r.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; p.inputs['Metallic'].default_value=.25
    w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=1.6; L.new(g.outputs['Position'],w.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.05; L.new(w.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); return m
def beammat():
    """Searchlight shaft: glow that thins with distance and towards the edges."""
    m,N,L,p=new('beam'); N.remove(p); o=N['Material Output']; oi=N.new('ShaderNodeObjectInfo'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; uv=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'],sp.inputs[0])
    f=N.new('ShaderNodeMath'); f.operation='SUBTRACT'; f.inputs[0].default_value=1; L.new(lw.outputs['Facing'],f.inputs[1]); f2=N.new('ShaderNodeMath'); f2.operation='POWER'; f2.inputs[1].default_value=2.2; L.new(f.outputs[0],f2.inputs[0])
    d=N.new('ShaderNodeMapRange'); L.new(sp.outputs[1],d.inputs['Value']); d.inputs['To Min'].default_value=1; d.inputs['To Max'].default_value=.10
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; L.new(f2.outputs[0],a.inputs[0]); L.new(d.outputs[0],a.inputs[1]); b=N.new('ShaderNodeMath'); b.operation='MULTIPLY'; L.new(a.outputs[0],b.inputs[0]); L.new(oi.outputs['Alpha'],b.inputs[1])
    e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(.78,.90,1,1); L.new(b.outputs[0],e.inputs[1]); t=N.new('ShaderNodeBsdfTransparent'); s=N.new('ShaderNodeAddShader'); L.new(e.outputs[0],s.inputs[0]); L.new(t.outputs[0],s.inputs[1]); L.new(s.outputs[0],o.inputs['Surface']); m.cycles.emission_sampling='NONE'; return m
ZN=[];WALL=[]
def worn(name,col,under,cut):
    """old road paint: chipped to concrete, tyre-blackened low down, mud splashed"""
    m,N,L,p=new(name); g=N.new('ShaderNodeNewGeometry')
    def nz_(sc,d): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=.68; L.new(g.outputs['Position'],n.inputs['Vector']); return n.outputs['Fac']
    a,b=nz_(6.5,9),nz_(1.3,5); r=N.new('ShaderNodeMapRange'); L.new(a,r.inputs['Value']); r.inputs['From Min'].default_value=cut+.03; r.inputs['From Max'].default_value=cut+.07
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(r.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*under,1); d=N.new('ShaderNodeMapRange'); L.new(b,d.inputs['Value']); d.inputs['From Min'].default_value=.35; d.inputs['From Max'].default_value=.68; d.inputs['To Min'].default_value=1.; d.inputs['To Max'].default_value=.42; v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; L.new(x.outputs[2],v.inputs[0]); L.new(d.outputs[0],v.inputs['Scale']); L.new(v.outputs[0],p.inputs['Base Color'])
    q=N.new('ShaderNodeMapRange'); L.new(b,q.inputs['Value']); q.inputs['To Min'].default_value=.22; q.inputs['To Max'].default_value=.62; L.new(q.outputs[0],p.inputs['Roughness']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.5; u.inputs['Distance'].default_value=.012; u.invert=True; L.new(r.outputs[0],u.inputs['Height']); w=N.new('ShaderNodeBump'); w.inputs['Strength'].default_value=.35; w.inputs['Distance'].default_value=.02; L.new(a,w.inputs['Height']); L.new(u.outputs[0],w.inputs['Normal']); L.new(w.outputs[0],p.inputs['Normal']); return m
GUST=[]     # value sockets: for each of three passing cars its x, y and strength; then the clock
def ripples(m,water=None):
    """adds small wind waves to every wet surface of material m, strongest just behind each passing car and close to its lane"""
    N,L=m.node_tree.nodes,m.node_tree.links; p=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0])
    def op(o,a,b=None,c=None):
        q=N.new('ShaderNodeMath'); q.operation=o
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if hasattr(v,'links'): L.new(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    val=lambda n:(lambda q:(setattr(q,'name',n),q.outputs[0])[1])(N.new('ShaderNodeValue')); amp=None; clk=val('clk')
    for i in range(3):
        d=op('SUBTRACT',val('gy%d'%i),sp.outputs[1]); fr=op('SMOOTH_MIN',op('MAXIMUM',op('DIVIDE',op('ADD',d,1.5),4.),0.),1.,.1); tail=op('EXPONENT',op('DIVIDE',op('MAXIMUM',d,0.),-72.)); lt=op('DIVIDE',1.,op('ADD',1.,op('POWER',op('DIVIDE',op('SUBTRACT',sp.outputs[0],val('gx%d'%i)),4.2),2.))); a=op('MULTIPLY',op('MULTIPLY',op('MULTIPLY',fr,tail),lt),val('gs%d'%i)); amp=a if amp is None else op('ADD',amp,a)
    def wave(sx,sy,sp_,det):
        c=N.new('ShaderNodeCombineXYZ'); L.new(op('MULTIPLY',sp.outputs[0],sx),c.inputs[0]); L.new(op('MULTIPLY_ADD',sp.outputs[1],sy,op('MULTIPLY',clk,-sp_)),c.inputs[1]); n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; L.new(c.outputs[0],n.inputs['Vector']); L.new(op('MULTIPLY',clk,1.6),n.inputs['W']); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=det; return n.outputs['Fac']
    h=op('ADD',wave(5,17,13.,2),op('MULTIPLY',wave(14,38,22.,1),.45)); b=N.new('ShaderNodeBump'); b.inputs['Distance'].default_value=.020; L.new(op('MINIMUM',op('ADD',op('MULTIPLY',amp,1.),.012),1.),b.inputs['Strength']); L.new(h,b.inputs['Height']); old=p.inputs['Normal'].links[0].from_socket; L.new(old,b.inputs['Normal']); L.new(b.outputs[0],p.inputs['Normal']); GUST.append(m)
def set_gust(cars,t,clock):
    """cars: list of (x,y,strength) for up to three passing cars"""
    for m in GUST:
        N=m.node_tree.nodes; N['clk'].outputs[0].default_value=clock
        for i in range(3): x,y,s=cars[i] if i<len(cars) else (0,-9999,0); N['gx%d'%i].outputs[0].default_value=x; N['gy%d'%i].outputs[0].default_value=y; N['gs%d'%i].outputs[0].default_value=s
def kerbwater(m):
    """rain water that has nowhere to go collects along the kerb by the parked keke"""
    N,L=m.node_tree.nodes,m.node_tree.links; mr=next(n for n in N if n.type=='MAP_RANGE'); src=mr.inputs['Value'].links[0].from_socket; g=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0])
    def rng(k,a,b,c,d): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; L.new(sp.outputs[k],q.inputs['Value']); [setattr(q.inputs[n],'default_value',v) for n,v in (('From Min',a),('From Max',b),('To Min',c),('To Max',d))]; return q.outputs[0]
    o=None
    for q in (rng(0,3.6,5.4,0,1),rng(1,4,9,0,1),rng(1,19,25,1,0)):
        if o is None: o=q
        else: z=N.new('ShaderNodeMath'); z.operation='MULTIPLY'; L.new(o,z.inputs[0]); L.new(q,z.inputs[1]); o=z.outputs[0]
    z=N.new('ShaderNodeMath'); z.operation='MULTIPLY_ADD'; L.new(o,z.inputs[0]); z.inputs[1].default_value=.20; L.new(src,z.inputs[2]); L.new(z.outputs[0],mr.inputs['Value'])
def wetdirt():
    """trodden earth after rain: lumps, tyre ruts along the road, standing water in the low places"""
    m,N,L,p=new('wetdirt'); g=N.new('ShaderNodeNewGeometry')
    def noise(sc,det,mp=None):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; ad=N.new('ShaderNodeVectorMath'); L.new(g.outputs['Position'],ad.inputs[0]); ad.inputs[1].default_value=(float(os.environ.get('MUD','52')),0,0); src=ad.outputs[0]
        if mp: q=N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=mp; L.new(src,q.inputs[0]); src=q.outputs[0]
        L.new(src,n.inputs['Vector']); return n.outputs['Fac']
    def ma(a,k,c): q=N.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; L.new(a,q.inputs[0]); q.inputs[1].default_value=k; L.new(c,q.inputs[2]); return q.outputs[0]
    lo,ru,hi=noise(.62,3),noise(1.,3,(2.6,.16,1)),noise(9,9); h=ma(ru,.8,lo)
    # one puddle placed by hand, where the camera sees the billboard in it: a soft hollow, the noise gives it its ragged edge
    mp=N.new('ShaderNodeMapping'); mp.vector_type='POINT'; mp.inputs['Location'].default_value=(-8.05/.85,-27.0/1.25,0); mp.inputs['Scale'].default_value=(1/.85,1/1.25,0); L.new(g.outputs['Position'],mp.inputs[0]); le=N.new('ShaderNodeVectorMath'); le.operation='LENGTH'; L.new(mp.outputs[0],le.inputs[0]); ho=N.new('ShaderNodeMapRange'); ho.interpolation_type='SMOOTHSTEP'; L.new(le.outputs['Value'],ho.inputs['Value']); ho.inputs['From Min'].default_value=.25; ho.inputs['From Max'].default_value=1.35; ho.inputs['To Min'].default_value=-.42; ho.inputs['To Max'].default_value=0; h=ma(ho.outputs[0],1.,h)
    w=N.new('ShaderNodeMapRange'); w.interpolation_type='SMOOTHSTEP'; L.new(h,w.inputs['Value']); w.inputs['From Min'].default_value=.76; w.inputs['From Max'].default_value=.83     # 0 water, 1 earth
    r=N.new('ShaderNodeMapRange'); L.new(w.outputs[0],r.inputs['Value']); r.inputs['To Min'].default_value=.03; r.inputs['To Max'].default_value=.50; L.new(r.outputs[0],p.inputs['Roughness'])
    c=N.new('ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].position=.3; e[0].color=(.030,.019,.011,1); e[1].position=.7; e[1].color=(.105,.070,.042,1); L.new(hi,c.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(w.outputs[0],x.inputs[0]); x.inputs[6].default_value=(.018,.012,.008,1); L.new(c.outputs[0],x.inputs[7]); L.new(x.outputs[2],p.inputs['Base Color'])
    k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(w.outputs[0],k.inputs[0]); k.inputs[1].default_value=.9; b=N.new('ShaderNodeBump'); b.inputs['Distance'].default_value=.06; L.new(k.outputs[0],b.inputs['Strength']); L.new(ma(hi,.5,h),b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); return m
def materials2():
    W.IMG['puff.png']=I2('puff2.png'); W.IMG['puff.png'].colorspace_settings.name='Non-Color'; W.materials(); w_=M['water'].node_tree.nodes; [setattr(n.inputs['Scale'],'default_value',1.3) for n in w_ if n.type=='TEX_NOISE']; [(setattr(n.inputs['Strength'],'default_value',.5),setattr(n.inputs['Distance'],'default_value',.13)) for n in w_ if n.type=='BUMP']; W.IMG['road.png']=I2('road2.png'); M['road2']=W.road_mat('road2'); q_=[n for n in M['road2'].node_tree.nodes if n.type=='MAP_RANGE']; q_[1].inputs['To Min'].default_value=.80; q_[1].inputs['To Max'].default_value=.60; q_[0].inputs['From Min'].default_value=.50; q_[0].inputs['From Max'].default_value=.74
    M['mud0']=wetdirt(); kerbwater(M['road2']); ripples(M['mud0']); ripples(M['road2'])
    ZN[:]=[zinc('zn%d'%i,c,r) for i,(c,r) in enumerate((((.20,.075,.04),(.10,.03,.015)),((.17,.16,.15),(.16,.07,.035)),((.10,.06,.045),(.20,.08,.04)),((.26,.25,.24),(.17,.10,.06)),((.05,.09,.13),(.12,.06,.04))))]
    M.update(kw=worn('kw',(.62,.61,.56),(.115,.092,.066),.50),kb=worn('kb',(.014,.014,.015),(.105,.090,.070),.60),lampW=lampmat('lampW',(.90,1,.86),260),lampO=lampmat('lampO',(1,.56,.22),150),beam=beammat(),mud=mat('mud',(.055,.042,.028),.55,bump=.9,scale=1.2),
      grass=mat('grass',(.022,.042,.014),.8,bump=1,scale=5),plaster=mat('plaster',(.30,.24,.17),.8,bump=.6,scale=1.5),plaster2=mat('plaster2',(.16,.20,.20),.8,bump=.6,scale=1.5),wood=mat('wood',(.085,.05,.03),.8,bump=.7,scale=6),
      canopy=mat('canopy',(.03,.10,.30),.35,bump=.2,scale=4),win=mat('win',(.1,.05,.02),.4,emit=(1,.58,.24),es=7),winc=mat('winc',(.1,.1,.1),.4,emit=(.75,.9,1),es=5),bulb=mat('bulb',(1,1,1),.5,emit=(1,.78,.48),es=70),tiny=mat('tiny',(1,1,1),.5,emit=(1,.55,.22),es=9),tinyw=mat('tinyw',(1,1,1),.5,emit=(.85,.95,1),es=7),
      um1=mat('um1',(.55,.05,.03),.6),um2=mat('um2',(.03,.16,.42),.6),um3=mat('um3',(.60,.42,.04),.6),um4=mat('um4',(.05,.30,.12),.6),skin=mat('skin',(.045,.024,.015),.5),cl1=mat('cl1',(.30,.28,.24),.8),cl2=mat('cl2',(.05,.07,.18),.8),cl3=mat('cl3',(.28,.05,.04),.8),
      ad1=texmat('ad1','ad1.png',3.2),ad2=texmat('ad2','ad2.png',2.6),sg1=texmat('sg1','sign1.png',.75),sg2=texmat('sg2','sign2.png',.75),sg3=texmat('sg3','sign3.png',.75),sl1=texmat('sl1','slogan1.png'),sl2=texmat('sl2','slogan2.png'),rt1=texmat('rt1','route1.png',1.2),rt2=texmat('rt2','route2.png',1.2),dial=texmat('dial','dial.png',2.2),
      leather=mat('leather',(.014,.013,.013),.42,coat=.15,bump=.12,scale=140),skid=mat('skid',(.004,.004,.004),.16))
    WALL[:]=[M['plaster'],M['plaster2'],M['conc2'],M['wood'],M['conc']]
def house(b,R,x,y,yaw,w,d,h,z0=0,stilts=False,lit=.35):
    """Low house, ridge along its length, zinc roof with overhang."""
    b.at(x,y,z0,yaw); wm=R.choice(WALL); rm=R.choice(ZN); q=R.uniform(.5,1.3)
    b.box(-w/2,-d/2,1.1 if stilts else 0,w/2,d/2,h,wm,'bt'); o=.45
    if R.random()<.75:
        for s in (-1,1): P=[(s*(w/2+o),-d/2-o,h-.15),(s*(w/2+o),d/2+o,h-.15),(0,d/2+o,h+q),(0,-d/2-o,h+q)]; b.quad(*(P if s>0 else P[::-1]),rm)
        for s in (-1,1): b.quad((-w/2,s*d/2,h),(w/2,s*d/2,h),(0,s*d/2,h+q),(0,s*d/2,h+q),wm)
    else: b.quad((-w/2-o,-d/2-o,h),(w/2+o,-d/2-o,h),(w/2+o,d/2+o,h+q),(-w/2-o,d/2+o,h+q),rm)
    if stilts:
        for sx in (-1,0,1):
            for sy in (-1,1): b.box(sx*w*.45-.07,sy*d*.45-.07,-1.5,sx*w*.45+.07,sy*d*.45+.07,1.2,M['wood'],'bt')
    if R.random()<lit:
        m=M['win'] if R.random()<.8 else M['winc']; s=R.choice((-1,1)); a=R.uniform(-.3,.1)*w; z=(1.2 if stilts else 0)+.9
        b.quad((a,s*(d/2+.02),z),(a+1,s*(d/2+.02),z),(a+1,s*(d/2+.02),z+1),(a,s*(d/2+.02),z+1),m); s=R.choice((-1,1)); b.quad((s*(w/2+.02),-.6,z),(s*(w/2+.02),.5,z),(s*(w/2+.02),.5,z+1),(s*(w/2+.02),-.6,z+1),m)
    b.X=None
def lamp(kind,arms=1,H=11.):
    """Pole only; the glowing head is its own object so it can be switched."""
    b=MB(); b.cyl((0,0,0),(0,0,H),.13,.08,M['steel']); b.box(-.25,-.25,0,.25,.25,.6,M['conc'])
    for s in ((-1,1) if arms==2 else (-1,)): b.cyl((0,0,H-.05),(s*2.2,0,H+.45),.06,.05,M['steel']); b.box(s*1.9,-.2,H+.42,s*3.0,.2,H+.58,M['steel'])
    o=b.obj('pole'+kind); o.hide_render=True; q=MB()
    for s in ((-1,1) if arms==2 else (-1,)): q.box(s*1.85,-.24,H+.20,s*3.05,.24,H+.42,M['lamp'+kind]); q.box(s*2.0,-.12,H+.58,s*2.9,.12,H+.64,M['lamp'+kind])
    g=q.obj('head'+kind); g.hide_render=True; return o,g
LAMPS=[]   # dict(set, s=position along the road, L=[lights], g=head object, e=full energy)
PLACES=[]
def person(b,R,x,y,z=0):
    q=(x,y,z,R.uniform(0,6.28),R.uniform(.92,1.06)); getattr(b,'skip',0) or PLACES.append(q); b=TB(); b.at(*q); c=M[R.choice(['cl1','cl2','cl3','um3','um4','plaster2'])]; t=M[R.choice(['dark','cl2','cl1'])]; k=R.uniform(-.12,.12)
    for s in (-1,1): b.cyl((s*.10,s*k,0),(s*.09,0,.86),.065,.09,t,7); b.cyl((s*.23,s*k*1.2,.86),(s*.20,0,1.42),.04,.055,M['skin'],6)
    b.cyl((0,0,.82),(0,0,1.2),.17,.19,c,9); b.cyl((0,0,1.2),(0,0,1.48),.21,.12,c,9); b.cyl((0,0,1.47),(0,0,1.56),.055,.055,M['skin'],7); b.cyl((0,0,1.54),(0,0,1.66),.085,.11,M['skin'],9); b.cyl((0,0,1.66),(0,0,1.78),.11,.05,M['dark'],9); b.X=None
def stall(b,R,x,y,yaw,lights):
    b.at(x,y,.12,yaw); b.box(-1.0,-.5,0,1.0,.5,.78,M['wood']); u=M[R.choice(['um1','um2','um3','um4'])]; b.cyl((0,.3,0),(0,.3,2.35),.025,.025,M['steel'],5); n=10; r=1.55
    for i in range(n): a,c=i*2*math.pi/n,(i+1)*2*math.pi/n; b.quad((0,.3,2.62),(0,.3,2.62),(r*math.cos(c),.3+r*math.sin(c),2.12),(r*math.cos(a),.3+r*math.sin(a),2.12),u if i%2 else M['kw'])
    for i in range(16): p=(R.uniform(-.85,.85),R.uniform(-.4,.4)); w=R.uniform(.07,.16); b.box(p[0]-w,p[1]-w,.78,p[0]+w,p[1]+w,.78+R.uniform(.08,.34),M[R.choice(['um1','um3','um4','amber' if i==0 else 'kw','cl3'])])
    b.box(-.06,.24,1.92,.06,.36,2.04,M['bulb']); b.X=None; lights.append((x,y,2.0))
def truss(b,p,q,h,w,m,n):
    p,q=Vector(p),Vector(q); d=(q-p); s=Vector((d.y,-d.x,0)).normalized()*w/2; up=Vector((0,0,h))
    for o in (s,-s):
        b.cyl(p+o,q+o,.10,.10,m,6); b.cyl(p+o+up,q+o+up,.10,.10,m,6)
        for i in range(n+1):
            a=p+d*i/n+o; b.cyl(a,a+up,.055,.055,m,5)
            if i<n: e=p+d*(i+1)/n+o; b.cyl(a if i%2 else a+up,e+up if i%2 else e,.045,.045,m,5)
    b.quad(tuple(p+s),tuple(q+s),tuple(q-s),tuple(p-s),M['steel']); b.quad(tuple(p+s*1.1+up*1.25),tuple(q+s*1.1+up*1.25),tuple(q-s*1.1+up*1.25),tuple(p-s*1.1+up*1.25),M['canopy'])
def lattice(b,x,y,H,w0,w1,m,n=9,r=.12):
    P=lambda k,i:(x+(w0+(w1-w0)*k/n)*(1,1,-1,-1)[i%4],y+(w0+(w1-w0)*k/n)*(1,-1,-1,1)[i%4],H*k/n)
    for k in range(n):
        for i in range(4): b.cyl(P(k,i),P(k+1,i),r,r,m,5); b.cyl(P(k,i),P(k+1,i+1),r*.5,r*.5,m,4); b.cyl(P(k,i+1),P(k+1,i),r*.5,r*.5,m,4); b.cyl(P(k+1,i),P(k+1,i+1),r*.5,r*.5,m,4)
def kerb(b,P,s0,s1,x0,x1,h,step=1.0,z=0.):
    """Black and white painted blocks that follow any path P(s,x,z)."""
    n=int((s1-s0)/step)
    for i in range(n):
        a=s0+i*step; e=a+step; m=M['kw' if i%2 else 'kb']; q=lambda s,x,zz:P(s,x,zz)
        b.quad(q(a,x0,h),q(a,x1,h),q(e,x1,h),q(e,x0,h),m); b.quad(q(a,x0,z),q(a,x0,h),q(e,x0,h),q(e,x0,z),m); b.quad(q(e,x1,z),q(e,x1,h),q(a,x1,h),q(a,x1,z),m)
def roadstrip(b,P,s0,s1,x0,x1,step=7.,z=0.):
    n=max(1,round((s1-s0)/step)); 
    for i in range(n): a=s0+(s1-s0)*i/n; e=s0+(s1-s0)*(i+1)/n; b.quad(P(a,x0,z),P(a,x1,z),P(e,x1,z),P(e,x0,z),M['road2'],((0,(a/28)%1),(1,(a/28)%1),(1,(a/28)%1+(e-a)/28),(0,(a/28)%1+(e-a)/28)))
def gantry(b,P,s,face,panels,x0=-7.9,x1=7.9):
    """face=-1: read by drivers going +s."""
    for x in (x0,x1): a=P(s,x,0); b.cyl(a,(a[0],a[1],a[2]+7.4),.17,.15,M['steel'],8)
    for z in (6.2,7.2): b.cyl(P(s,x0,z),P(s,x1,z),.09,.09,M['steel'],6)
    for (cx,m) in panels:
        w=2.9; o=face*.22; q=[P(s+o,cx-w,5.75),P(s+o,cx+w,5.75),P(s+o,cx+w,7.95),P(s+o,cx-w,7.95)]
        if face>0: q=[q[1],q[0],q[3],q[2]]
        b.quad(*q,M[m]); q=[P(s+o*.7,cx-w-.05,5.7),P(s+o*.7,cx+w+.05,5.7),P(s+o*.7,cx+w+.05,8.),P(s+o*.7,cx-w-.05,8.)]; b.quad(*q,M['dark'])
DANFO=None
def danfo_mesh(cars_col):
    """Bakes the detailed danfo into one mesh, so dozens can be parked."""
    global DANFO
    c=W.Car('danfo_9',cars_col); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); v=[];f=[];mi=[];uv=[];ms=[];off=0
    for o in list(c.root.children_recursive):
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); me=e.to_mesh(); mw=o.matrix_world.copy(); v+=[tuple(mw@x.co) for x in me.vertices]; L=me.uv_layers.active
        for p in me.polygons:
            f.append([i+off for i in p.vertices]); m=me.materials[p.material_index]
            if m not in ms: ms.append(m)
            mi.append(ms.index(m)); uv+=[tuple(L.data[i].uv) if L else (0,0) for i in p.loop_indices]
        off+=len(me.vertices); e.to_mesh_clear()
    me=bpy.data.meshes.new('danfo_park'); me.from_pydata(v,[],f); [me.materials.append({M['white']:M['kw'],M['red']:M['redw']}.get(m,m)) for m in ms]; me.polygons.foreach_set('material_index',mi); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(uv,np.float32).ravel()); me.update()
    for o in list(c.root.children_recursive)+[c.root]: bpy.data.objects.remove(o)
    DANFO=bpy.data.objects.new('danfo_park',me)
_old=W.Car.mk_danfo
def mk_danfo(s,col):
    _old(s,col); b=MB(); k=int(s.kind.split('_')[1])%2; hw=lambda z:.95-.13*(z-1.2)/.92 if z>1.2 else .95
    # open sliding door on the kerb side with a warm cabin behind it, door panel pushed back
    x=lambda z,o:hw(z)+o; b.quad(*[(x(z,.018),y,z) for y,z in ((-.12,.55),(.92,.55),(.92,1.95),(-.12,1.95))],M['dark']); b.quad(*[(x(z,.024),y,z) for y,z in ((-.02,1.28),(.84,1.28),(.84,1.82),(-.02,1.82))],M['win'])
    b.box(.99,-1.25,.55,1.04,-.18,1.24,M['yellow']); b.box(.955,-1.25,1.84,1.0,-.18,1.95,M['yellow']); 
    for y in (.1,.5): b.box(.62,y,.95,.94,y+.28,1.45,M['um1'])
    b.box(-.62,1.45,2.10,.62,1.58,2.36,M['black']); b.quad((.6,1.59,2.12),(-.6,1.59,2.12),(-.6,1.59,2.34),(.6,1.59,2.34),M['rt1' if k else 'rt2'])
    b.quad((-.72,-2.347,1.06),(.72,-2.347,1.06),(.72,-2.347,1.24),(-.72,-2.347,1.24),M['sl1' if k else 'sl2']); b.quad((.66,2.30,1.10),(-.66,2.30,1.10),(-.66,2.262,1.22),(.66,2.262,1.22),M['sl2' if k else 'sl1'])
    b.box(-.96,2.36,.40,.96,2.50,.60,M['kw']); b.box(-.90,-2.50,.40,.96,-2.36,.60,M['kw']); b.box(-.5,2.335,.70,.5,2.36,.96,M['black'])
    for q in (-1,1): b.cyl((q*.72,2.33,.86),(q*.72,2.40,.86),.17,.17,M['steel'],16)
    R=random.Random(k+4)
    for _ in range(9): y=R.uniform(-2.1,1.9); z=R.uniform(.5,.8); q=R.choice((-1,1)); b.box(q*.951,y,z,q*.957,y+R.uniform(.1,.5),z+R.uniform(.03,.10),M[R.choice(['bark','kw','redw'])])
    s.add(b.obj('danfo2',col))
W.Car.mk_danfo=mk_danfo
def O(s,x=0,z=0): return (x,s,z)
def oshodi(col,cars_col):
    R=random.Random(41); b=TB(); danfo_mesh(cars_col); bl=[]
    for c in (0,G.OTHER+2.0): 
        roadstrip(b,O,-420,700,c-7,c+7,28)
        kerb(b,O,-260,620,c+7,c+7.35,.22); kerb(b,O,-260,620,c-7.35,c-7,.22)
    b.box(-8.25,-420,0,-7.35,700,.2,M['conc']); b.box(-7.98,-420,.2,-7.62,700,.95,M['conc'])     # median and barrier
    b.quad((7.3,-420,.1),(40,-420,.1),(40,700,.1),(7.3,700,.1),M['mud0']); b.quad((-55,-420,.1),(-22.9,-420,.1),(-22.9,700,.1),(-55,700,.1),M['mud']); b.quad((-900,-900,-.05),(900,-900,-.05),(900,1500,-.05),(-900,1500,-.05),M['mud'])
    for _ in range(420): x=R.choice((R.uniform(8,13),R.uniform(-30,-23.5))); y=R.uniform(-250,600); w=R.uniform(.3,1.3); b.at(x,y,-2. if 7<x<15 and -4<y<40 else .1,R.random()*3); b.quad((-w,-w,.0),(w,-w,.0),(w*.7,w,.10),(-w*.7,w,.12),M['grass'] if R.random()<.6 else M['tarp'])
    b.X=None
    # footbridge: truss deck over both carriageways, lattice towers with cables, climbing ramps
    for fy in (0.,300.):
        b.box(-6.6,fy+1.75,8.9,7.0,fy+1.9,14.1,M['dark']); b.quad((7.0,fy+1.95,9.0),(-6.6,fy+1.95,9.0),(-6.6,fy+1.95,14.0),(7.0,fy+1.95,14.0),M['ad2' if fy else 'ad1']); b.box(-6.6,fy-1.9,8.9,7.0,fy-1.75,14.1,M['dark']); b.quad((-6.6,fy-1.95,9.0),(7.0,fy-1.95,9.0),(7.0,fy-1.95,14.0),(-6.6,fy-1.95,14.0),M['ad1' if fy else 'ad2'])
        k=M['kb']; truss(b,(-31,fy,7.2),(15,fy,7.2),1.25,3.2,k,23)
        for x in (-29.5,-7.8,13.5):
            lattice(b,x,fy-2.4,15 if x!=-7.8 else 17,.75,.28,k,9,.085); lattice(b,x,fy+2.4,15 if x!=-7.8 else 17,.75,.28,k,9,.085)
        for sy in (-1.7,1.7):
            for a,h in ((-29.5,15),(-7.8,17),(13.5,15)):
                for e in (-24,-19,-14,-11,-4,0,4,9):
                    if abs(e-a)<13: b.cyl((a,fy+sy*1.4,h-.3),(e,fy+sy,8.4),.03,.03,k,4)
        for x,d in ((16.6,1),(16.6,-1),(-32.6,1),(-32.6,-1)): truss(b,(x,fy,7.2),(x,fy+d*36,.4),1.2,2.4,k,18)
        for i in range(12): x=R.uniform(-24,10); person(b,R,x,fy+R.uniform(-1,1),7.25)
        for i in range(8): b.box(-26+i*5.2,fy-.05,9.55,-25+i*5.2,fy+.05,9.6,M['winc'])
    gantry(b,O,-150,-1,[(-3.4,'sg1'),(3.4,'sg3')]); gantry(b,lambda s,x,z:(x-15.6,s,z),395,1,[(0,'sg2')]); gantry(b,O,360,-1,[(0,'sg1')]); 
    # terminal: long rounded building, wrap-round billboard, concrete fins, blue canopies
    tx,ty,L_,rr=52.,95.,120.,15.; pts=[]
    for i in range(25): a=-math.pi/2-math.pi*i/24; pts.append((tx-0+rr*math.cos(a),ty+rr*0+rr*math.sin(a)) if 0 else (tx+rr*math.cos(math.pi+math.pi*i/24),ty+rr*math.sin(math.pi+math.pi*i/24)))
    pts=[(tx-rr,ty+L_)]+pts+[(tx+rr,ty+L_)]
    for (a,c) in zip(pts,pts[1:]):
        l=math.hypot(c[0]-a[0],c[1]-a[1]); n=max(1,round(l/3.4))
        for i in range(n):
            p=[a[0]+(c[0]-a[0])*i/n,a[1]+(c[1]-a[1])*i/n]; q=[a[0]+(c[0]-a[0])*(i+1)/n,a[1]+(c[1]-a[1])*(i+1)/n]
            b.quad((*p,0),(*q,0),(*q,4.2),(*p,4.2),M['shops'],((i%4/4+.01,.02),(i%4/4+.24,.02),(i%4/4+.24,.32),(i%4/4+.01,.32)))
            for f in range(3): z=4.6+f*3.6; k=R.randrange(8)/8; j=R.randrange(8)/8; b.quad((*p,z),(*q,z),(*q,z+2.9),(*p,z+2.9),M['rooms'],((k,j),(k+.125,j),(k+.125,j+.125),(k,j+.125)))
        for z0,z1,o in ((4.1,4.7,1.03),(7.4,8.3,1.0),(11.0,11.9,1.0),(14.6,16.2,1.03)): f=lambda p:(tx+(p[0]-tx)*o,ty+(p[1]-ty)*(o if p[1]<ty else 1)); b.quad((*f(a),z0),(*f(c),z0),(*f(c),z1),(*f(a),z1),M['conc'])
    b.box(tx-rr,ty,14.6,tx+rr,ty+L_,14.8,M['conc3']); 
    for i in range(12): a0=math.pi+math.pi*i/12; a1=a0+math.pi/12; b.quad((tx,ty,14.7),(tx,ty,14.7),(tx+rr*math.cos(a0),ty+rr*math.sin(a0),14.7),(tx+rr*math.cos(a1),ty+rr*math.sin(a1),14.7),M['conc3'])
    n=22; r2=rr+1.1   # curved billboard round the nose, second one along the long wall
    for i in range(n): a0=math.pi*.93+math.pi*.80*i/n; a1=math.pi*.93+math.pi*.80*(i+1)/n; P=lambda a:(tx+r2*math.cos(a),ty+r2*math.sin(a)); b.quad((*P(a0),5.4),(*P(a1),5.4),(*P(a1),15.6),(*P(a0),15.6),M['ad1'],((i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)))
    b.quad((tx-rr-.6,ty+62,6),(tx-rr-.6,ty+32,6),(tx-rr-.6,ty+32,15.4),(tx-rr-.6,ty+62,15.4),M['ad2']); light('AREA',(tx-rr-3,ty-8,9),2600,(1,.55,.25),(0,math.radians(75),math.radians(20)),9,col_=col); light('AREA',(tx-rr-3,ty+47,9),1300,(.4,.9,.85),(0,math.radians(75),0),12,col_=col)
    for i in range(7): b.box(tx-rr-3+i*1.5,ty+72,0,tx-rr-2.6+i*1.5,ty+80,26+3*math.sin(i*.6),M['conc'])
    for y in range(int(ty)-30,int(ty+L_),13): b.quad((21,y,4.6),(32,y,5.4),(32,y+11.5,5.4),(21,y+11.5,4.6),M['canopy']); [b.cyl((x,y+yy,0),(x,y+yy,4.8),.07,.07,M['steel'],6) for x in (22,31) for yy in (1,10)]; b.box(23,y+5.5,4.55,30,y+5.7,4.62,M['winc']); light('AREA',(26,y+6,4.4),230,(.8,.93,1),None,5,col_=col)
    for y in range(-240,600,3): 
        if abs(y)>4: b.cyl((14.2,y,0),(14.2,y,1.5),.05,.05,M['kw'],5); b.cyl((14.2,y,1.3),(14.2,y+3,1.3),.02,.02,M['kw'],4)
    # roadside blocks and the endless low roofs
    for s,x,y0,y1 in ((1,36,-300,55),(-1,-40,-300,640),(1,70,230,640)):
        y=y0
        while y<y1: w=R.uniform(9,20); W.building(b,x,y,y+w,R.choice([8.6,8.6,11.9,11.9,15.2]),R.uniform(9,14),R,s); y+=w+R.choice([0,.6,2.5,5])
    for gx in range(-560,560,13):
        for gy in range(-330,900,12):
            x=gx+R.uniform(-3,3); y=gy+R.uniform(-3,3)
            if -57<x<(56 if y<62 else 86): continue
            if x>0 and 60<y<230 and x<90: continue
            if R.random()<.10: continue
            house(b,R,x,y,R.choice((0,math.pi/2))+R.uniform(-.12,.12),R.uniform(6,11),R.uniform(8,14),R.uniform(2.9,4.2)+(3.2 if R.random()<.14 else 0),lit=.42)
    for _ in range(230): x=R.choice((-1,1))*R.uniform(60,400); y=R.uniform(-250,800); light('POINT',(x,y,6.5),R.choice((900,1500,2600)),R.choice(((1,.58,.25),(1,.62,.3),(.8,.95,1))),size=.3,col_=col)
    # market life
    nb=TB(); nb.skip=1; clear=lambda x,y: x>0 and x<14.2 and ROAD[0]<y<ROAD[1]     # keep the featured roadside free of random stalls and people
    for i in range(46): x,y,a=R.uniform(9.6,13.0),-120+i*8.6+R.uniform(-2,2),math.pi/2+R.uniform(-.3,.3); stall(nb if clear(x,y) else b,R,x,y,a,[] if clear(x,y) else bl)
    for i in range(34): stall(b,R,R.uniform(-29,-25.5),-140+i*11+R.uniform(-3,3),-math.pi/2+R.uniform(-.3,.3),bl)
    for i in range(190): x=R.choice((R.uniform(8.4,13.8),R.uniform(17,33),R.uniform(-30,-24))); y=R.uniform(-130,380); person(nb if clear(x,y) else b,R,x,y,.1)
    for (x,y,z) in bl[::2]: light('POINT',(x,y,z),55,(1,.74,.42),size=.08,col_=col)
    for x,ys in ((18.6,range(-120,60,3)),(23.5,range(66,215,3)),(28.5,range(66,215,3)),(-34.5,range(-110,260,3))):
        for y in ys:
            if R.random()<.85: o=inst(DANFO,(x+R.uniform(-.3,.3),y,.1),math.pi/2*R.choice((1,-1))+R.uniform(-.07,.07),col)
    # power lines
    for x,h in ((15.4,9.5),(-24.2,9.),(-37,9.5)):
        for y in range(-260,620,32):
            b.cyl((x,y,0),(x+R.uniform(-.2,.2),y,h),.14,.10,M['wood'],7); b.box(x-1.1,y-.06,h-.7,x+1.1,y+.06,h-.55,M['wood'])
            for c in range(5):
                xx=x-1+c*.5; sg=R.uniform(.7,1.5); pr=None
                for k in range(9): u=k/8; p=(xx,y+32*u,h-.5-(c%2)*.4-sg*4*u*(1-u)); pr and b.cyl(pr,p,.016,.016,M['dark'],3); pr=p
            for c in range(2): b.cyl((x,y,h-.8),(x+(12 if x>0 else -8),y+R.uniform(-9,9),R.uniform(6,8)),.014,.014,M['dark'],3)
    for y in range(-245,610,38):    # service wires and bulb strings slung right across the road
        for c in range(4):
            pr=None; h0,h1,sg=R.uniform(8.2,9.4),R.uniform(8.2,9.4),R.uniform(.5,1.3); y1=y+R.uniform(-5,5)
            for k in range(13):
                u=k/12; p=(15.4-39.6*u,y+(y1-y)*u+c*.35,h0+(h1-h0)*u-sg*4*u*(1-u)); pr and b.cyl(pr,p,.02,.02,M['dark'],3); pr=p
                if c==0 and k%2==0 and (y//38)%2: b.box(p[0]-.07,p[1]-.07,p[2]-.2,p[0]+.07,p[1]+.07,p[2]-.04,M['bulb'])
    b.obj('oshodi',col); roadside(col); import people; people.crowd(PLACES,col); po,he=lamp('O',2,11.)
    for i,y in enumerate(range(-300,620,30)):
        inst(po,(-7.8,y,.9),0,col); g=inst(he,(-7.8,y,.9),0,col); g.color=(1,1,1,1); L=[light('SPOT',(-7.8+s*2.45,y,12.1),9500,(1,.60,.27),size=.14,spot=2.45,blend=.7,col_=col) for s in (-1,1)]; LAMPS.append(dict(set='oshodi',s=y,L=L,g=g,e=9500))
    horizon(col,0,200,900,2600,1300,R)
def horizon(col,cx,cy,r0,r1,n,R,z=0,arc=(0,6.283),towers=26):
    """Far city: thousands of tiny lights, a few towers, nothing that reads as a skyscraper wall."""
    b=MB()
    for _ in range(n):
        a=R.uniform(*arc); r=math.sqrt(R.uniform(r0*r0,r1*r1)); x,y=cx+r*math.cos(a),cy+r*math.sin(a); h=z+R.uniform(2,16); w=.00045*r*R.uniform(.5,1.3); t=Vector((-math.sin(a),math.cos(a),0))*w; m=M['tiny' if R.random()<.72 else 'tinyw']
        b.quad(tuple(Vector((x,y,h))-t),tuple(Vector((x,y,h))+t),tuple(Vector((x,y,h+2*w))+t),tuple(Vector((x,y,h+2*w))-t),m)
    for _ in range(towers):
        a=R.uniform(*arc); r=R.uniform(r0*1.1,r1); x,y=cx+r*math.cos(a),cy+r*math.sin(a); w=R.uniform(18,30); h=R.uniform(22,85); k=R.randrange(64)/64
        for P,Q in (((x-w/2,y-w/2),(x+w/2,y-w/2)),((x+w/2,y-w/2),(x+w/2,y+w/2)),((x+w/2,y+w/2),(x-w/2,y+w/2)),((x-w/2,y+w/2),(x-w/2,y-w/2))): b.quad((*P,z),(*Q,z),(*Q,h),(*P,h),M['far'],((k,k),(k+.14,k),(k+.14,k+h/210),(k,k+h/210)))
        b.box(x-.8,y-.8,h,x+.8,y+.8,h+2,M['red'])
    b.obj('horizon',col)
def bridge(col):
    R=random.Random(77); b=TB(); P2=lambda s,x,z=0:G.B(s,x+G.OTHER,z)
    for P in (G.B,P2):
        roadstrip(b,P,-700,2900,-7,7,14)
        for x0,x1 in ((-7.45,-7.0),(7.0,7.45)): kerb(b,P,-700,2900,x0,x1,.92)
        n=257
        for i in range(n):
            a=-700+i*14.; e=a+14; b.quad(P(a,-7.6,-.1),P(a,-7.6,-1.7),P(e,-7.6,-1.7),P(e,-7.6,-.1),M['conc']); b.quad(P(e,7.6,-.1),P(e,7.6,-1.7),P(a,7.6,-1.7),P(a,7.6,-.1),M['conc']); b.quad(P(e,-7.6,-1.7),P(a,-7.6,-1.7),P(a,7.6,-1.7),P(e,7.6,-1.7),M['conc3'])
            for x0,x1 in ((-7.6,-7.),(7.,7.6)): b.quad(P(a,x0,-.02),P(a,x1,-.02),P(e,x1,-.02),P(e,x0,-.02),M['conc'])
        for i in range(120):    # short thick piers on wide caps
            s=-690+i*30; x,y,_=P(s,0); b.at(x,y,0,G.Byaw(s)); b.box(-7.2,-1.1,4.9,7.2,1.1,5.9,M['conc']); [b.cyl((q,0,.8),(q,0,5.),.95,.95,M['conc'],14) for q in (-4.4,4.4)]; b.box(-7.4,-2.2,-1.,7.4,2.2,1.15,M['conc']); b.box(-7.42,-2.22,-1.,7.42,2.22,.5,M['mud']); b.X=None
    # upper ramp
    RP=lambda s,x,z=0:G.ramp(s,x,z); roadstrip(b,RP,-250,250,-4.4,4.4,7); [kerb(b,RP,-250,250,x0,x1,.92) for x0,x1 in ((-4.85,-4.4),(4.4,4.85))]
    for i in range(72): a=-250+i*7; e=a+7; b.quad(RP(a,-4.9,.0),RP(a,-4.9,-1.4),RP(e,-4.9,-1.4),RP(e,-4.9,.0),M['conc']); b.quad(RP(e,4.9,.0),RP(e,4.9,-1.4),RP(a,4.9,-1.4),RP(a,4.9,.0),M['conc']); b.quad(RP(e,-4.9,-1.4),RP(a,-4.9,-1.4),RP(a,4.9,-1.4),RP(e,4.9,-1.4),M['conc3'])
    for u in range(-240,250,30):
        x,y,z=RP(u,0,-1.4); xx=x-G.BX
        if -26<xx<9: continue
        b.cyl((x,y,-1),(x,y,z-.7),1.0,1.0,M['conc'],14); b.at(x,y,z,G.math.radians(52)+u/190.); b.box(-4.3,-.9,-.9,4.3,.9,0,M['conc']); b.X=None
    b.quad((G.BX-1800,-1600,0),(G.BX+1800,-1600,0),(G.BX+1800,3200,0),(G.BX-1800,3200,0),M['water'])
    for _ in range(420):    # swamp islands with reeds by the ramps
        x=G.BX+R.choice((R.uniform(11,170),R.uniform(-210,-29))); y=R.uniform(-720,-215); w=R.uniform(2,9); n=13; rr=[w*R.uniform(.55,1.1) for _ in range(n)]; b.at(x,y,0,R.random()*3); f=lambda k,q,z:(rr[k%n]*q*math.cos(k*2*math.pi/n),rr[k%n]*q*.7*math.sin(k*2*math.pi/n),z)
        for k in range(n): b.quad((0,0,.16),(0,0,.16),f(k,1,-.12),f(k+1,1,-.12),M['mud'])
        for _ in range(int(9*w)):
            k,q=R.randrange(n),R.random()**.6*.9; c=f(k,q,0); h=R.uniform(.7,2.1); d=R.uniform(-.5,.5); e=R.uniform(-.5,.5); g=R.uniform(.03,.07); b.quad((c[0]-g,c[1]-g,-.05),(c[0]+g,c[1]+g,-.05),(c[0]+d,c[1]+e,h),(c[0]+d,c[1]+e,h),M['grass'])
    b.X=None
    lattice(b,G.BX+62,-300,58,5.5,.9,M['steel'],14,.20); [b.cyl((G.BX+62-q,-300,z),(G.BX+62+q,-300,z+.4),.16,.16,M['steel'],5) for z,q in ((40,9),(47,8),(54,6))]; b.box(G.BX+61.6,-300.4,58,G.BX+62.4,-299.6,59,M['red'])
    for z,q in ((40,9),(47,8),(54,6)):
        for s in (-1,1):
            for d in (-1,1):
                pr=None
                for k in range(13): u=k/12; p=(G.BX+62+s*q+d*60*u,-300+d*330*u,z-14*4*u*(1-u)); pr and b.cyl(pr,p,.035,.035,M['dark'],3); pr=p
    # waterside settlement on stilts, log rafts, canoes
    lt=[]
    for i in range(2300):
        s=R.uniform(-190,1350); d=52+abs(R.gauss(0,150)); 
        if d>430: continue
        edge=38+22*math.sin(s*.013)+16*math.sin(s*.041+1); x,y,_=G.B(s,edge+d); house(b,R,x,y,R.choice((0,math.pi/2))+G.Byaw(s)+R.uniform(-.25,.25),R.uniform(4.5,8.5),R.uniform(6,10),R.uniform(3.3,4.4),z0=.1,stilts=True,lit=.5)
        if i%26==0: lt.append((x,y,6.5))
    for (x,y,z) in lt: light('POINT',(x,y,z),R.choice((700,1200,2000)),R.choice(((1,.55,.22),(1,.60,.28),(1,.50,.18),(.85,.95,1))),size=.25,col_=col)
    for i in range(150):
        s=R.uniform(-150,1300); x,y,_=G.B(s,R.uniform(26,85)); a=R.uniform(0,6.28); b.at(x,y,.05,a)
        if i%3: 
            n=R.randint(5,12)
            for k in range(n): b.cyl((-n*.28+k*.56,-4+R.uniform(-.5,.5),.05),(-n*.28+k*.56,4+R.uniform(-.5,.5),.05),.24,.22,M['bark'],6)
        else:
            for q in (-1,1): b.quad((q*.45,-2.4,.45),(q*.12,-2.4,-.1),(q*.12,2.4,-.1),(q*.45,2.4,.45),M['wood']); b.quad((q*.45,2.4,.45),(q*.12,2.4,-.1),(0,3.7,.4),(0,3.7,.7),M['wood']); b.quad((q*.45,-2.4,.45),(q*.12,-2.4,-.1),(0,-3.7,.4),(0,-3.7,.7),M['wood'])
            if R.random()<.5: b.box(-.06,.8,.9,.06,.92,1.05,M['bulb'])
    # lit board on its own legs in the lagoon, just past the place where he vanishes: the later advert can zoom into it
    x,y,_=G.B(712,17.5); ya=G.Byaw(712); b.at(x,y,0,ya); [b.cyl((q,0,-1),(q,0,14.5),.42,.36,M['conc'],14) for q in (-3.2,3.2)]; b.box(-8.2,.05,13.6,8.2,.45,20.2,M['dark']); b.quad((-8.,.0,13.8),(8.,.0,13.8),(8.,.0,20.),(-8.,.0,20.),M['ad1']); b.X=None; light('AREA',tuple(Vector(G.B(706,17.5))+Vector((0,0,9.5))),900,(1,.55,.25),(math.radians(75),0,ya+math.pi),7,col_=col).name='boardL'
    b.X=None; b.obj('bridge2',col)
    po,he=lamp('W',1,10.5)
    def put(P,s,x,yaw,tag,e=15000):
        p=P(s,x); q=P(s,x*.62) if x else p; inst(po,p,yaw,col); g=inst(he,p,yaw,col); g.color=(1,1,1,1); LAMPS.append(dict(set='bridge',s=s,tag=tag,L=[light('SPOT',(q[0],q[1],p[2]+10.8),e,(.90,1,.84),size=.16,spot=2.5,blend=.7,col_=col)],g=g,e=e))
    for i in range(103): s=-690+i*35; put(G.B,s,7.75,G.Byaw(s),'a'); put(P2,s,-7.75,G.Byaw(s)+math.pi,'b')
    for u in range(-230,250,33): put(RP,u,5.05,math.radians(52)+u/190.,'r',11000)
    horizon(col,G.BX-300,900,1700,3300,2300,R,0,towers=30)
ROAD=(8.,36.); SUYA=(10.35,20.9)
def cap(b,p,q,r0,r1,m,n=12):
    """limb with round ends"""
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); b.cyl(p,q,r0,r1,m,n)
    for c,r,e in ((p,r0,-d),(q,r1,d)):
        for k in range(4): a0,a1=k*math.pi/8,(k+1)*math.pi/8; b.cyl(c+e*r*math.sin(a0),c+e*r*math.sin(a1),r*math.cos(a0),max(.0005,r*math.cos(a1)),m,n)
def body(col,x,y,z,yaw,cloth,robe=False,arm=(0,0),capm=None,basin=False,name='man'):
    """A person good enough for five metres, at night, from behind or in shadow. No face."""
    from keke import weld
    b=TB(); S=M['skin']; t=M['cl2']
    if robe:
        L=[(.16,.24,.17),(.60,.215,.15),(.95,.205,.145),(1.25,.215,.135),(1.42,.17,.10),(1.49,.07,.065)]; n=22
        for (z0,w0,d0),(z1,w1,d1) in zip(L,L[1:]):
            for i in range(n): f=lambda q,w,d,zz:(w*(1+.05*math.sin(q*7)*(zz<1))*math.cos(q),d*(1+.07*math.sin(q*7+1)*(zz<1))*math.sin(q),zz); a,c=i*2*math.pi/n,(i+1)*2*math.pi/n; b.quad(f(a,w0,d0,z0),f(c,w0,d0,z0),f(c,w1,d1,z1),f(a,w1,d1,z1),cloth)
        for s in (-1,1): cap(b,(s*.09,.0,.18),(s*.09,.02,.05),.045,.04,S); b.box(s*.05,-.06,0,s*.14,.16,.045,M['bark'])
    else:
        for s in (-1,1): cap(b,(s*.10,0,.86),(s*.105,.03,.47),.085,.062,t); cap(b,(s*.105,.03,.47),(s*.11,-.02,.10),.058,.042,t); b.box(s*.06,-.07,0,s*.155,.17,.07,M['kw'])
        cap(b,(0,0,.90),(0,.0,1.12),.150,.145,cloth,16); cap(b,(-.07,0,1.28),(.07,0,1.28),.135,.135,cloth,14); b.cyl((0,0,1.05),(0,0,1.33),.150,.150,cloth,16)
    for s,h in ((-1,arm[0]),(1,arm[1])):     # h: 0 hanging, 1 reaching forward, 2 up to the head
        sh_=(s*.20,0,1.36); el,ha={0:((s*.255,-.03,1.08),(s*.26,.05,.84)),1:((s*.25,.10,1.12),(s*.17,.36,1.10)),2:((s*.36,.05,1.55),(s*.25,.05,1.84))}[h]; cap(b,sh_,el,.055,.046,cloth); cap(b,el,ha,.040,.030,S); cap(b,ha,tuple(Vector(ha)+(Vector(ha)-Vector(el)).normalized()*.08),.036,.026,S)
    b.cyl((0,0,1.45),(0,.01,1.56),.052,.050,S,12)
    H=[(1.52,.03),(1.545,.062),(1.59,.083),(1.65,.095),(1.70,.096),(1.75,.085),(1.785,.058),(1.80,.0)]
    for (z0,r0),(z1,r1) in zip(H,H[1:]): b.cyl((0,.02,z0),(0,.02,z1),r0,r1,S if z0<1.69 or not capm else capm,16)
    if capm: b.cyl((0,.02,1.70),(0,.02,1.80),.102,.092,capm,16); b.cyl((0,.02,1.80),(0,.02,1.805),.092,0,capm,16)
    if basin:   # sachet water in a wide basin on the head
        R=random.Random(9); b.cyl((0,.02,1.81),(0,.02,1.97),.20,.31,M['blueP'],22); b.cyl((0,.02,1.95),(0,.02,1.955),.30,.0,M['blueP'],22)
        for _ in range(34): a,r_=R.random()*6.28,R.random()**.5*.25; h=1.96+.10*(1-r_/.28)+R.uniform(0,.03); w=R.uniform(.05,.07); b.box(r_*math.cos(a)-w,.02+r_*math.sin(a)-w*.7,h-.02,r_*math.cos(a)+w,.02+r_*math.sin(a)+w*.7,h+.02,M['pure'])
    o=weld(b.obj(name,col)); o.location=(x,y,z); o.rotation_euler=(0,0,yaw); return o
def roadside(col):
    """Shot 1-2: suya grill, hawker, bulbs on a wire, small generator, bench. x 8 to 14, y 8 to 36."""
    from keke import tube
    M.update(coal=mat('coal',(.03,.02,.02),.9,emit=(1,.20,.02),es=16,bump=1,scale=30),meat=mat('meat',(.11,.030,.012),.38,coat=.5,bump=.8,scale=40),paper=mat('paper',(.50,.48,.42),.8,bump=.2,scale=5),pure=mat('pure',(.55,.68,.75),.12,coat=1),robe=mat('robe',(.42,.40,.35),.8,bump=.5,scale=9),onion=mat('onion',(.34,.03,.10),.35),tom=mat('tom',(.55,.03,.01),.25,coat=.6),wbulb=mat('wbulb',(1,1,1),.5,emit=(1,.70,.36),es=130))
    b=TB(); sx,sy=SUYA; b.at(sx,sy,.1,.25)
    for i in range(14):    # half drum
        a,c=math.pi+math.pi*i/14,math.pi+math.pi*(i+1)/14; f=lambda q,y,r=.30:(r*math.cos(q)*1.15,y,.92+r*math.sin(q)*.9); b.quad(f(a,-.62),f(a,.62),f(c,.62),f(c,-.62),M['bark']); b.quad(f(c,-.62,.285),f(c,.62,.285),f(a,.62,.285),f(a,-.62,.285),M['dark'])
        for y in (-.62,.62): b.quad((0,y,.92),(0,y,.92),f(a,y),f(c,y),M['bark'])
    b.quad((-.31,-.6,.86),(.31,-.6,.86),(.31,.6,.86),(-.31,.6,.86),M['coal'])
    for x in (-.28,.28):
        for y in (-.5,.5): b.cyl((x*1.1,y*1.05,0),(x*.8,y,.80),.017,.017,M['steel'],6)
    R=random.Random(12)
    for i in range(26):    # sticks leaning round the fire
        y=-.56+i*.045; s=1 if i%2 else -1; p=Vector((s*.34,y,.95)); q=Vector((s*.05,y+R.uniform(-.01,.01),1.10)); b.cyl(p,q+(q-p)*.25,.004,.004,M['wood'],4); [cap(b,p+(q-p)*u,p+(q-p)*(u+.12),.026,.024,M['meat'],7) for u in (.18,.38,.58,.78)]
    b.at(sx-.15,sy+1.45,.1,.25); b.box(-.45,-.55,.72,.45,.55,.76,M['wood']); [b.cyl((x,y,0),(x,y,.72),.025,.025,M['wood'],5) for x in (-.4,.4) for y in (-.5,.5)]; b.quad((-.38,-.45,.765),(.30,-.48,.765),(.34,.40,.765),(-.36,.44,.765),M['paper'])
    for i in range(18): cap(b,(R.uniform(-.3,.25),R.uniform(-.4,.4),.81),(R.uniform(-.3,.25)*.98,R.uniform(-.4,.4),.812),.001,.001,M['paper'],4) if 0 else b.cyl((lambda u,v:((u,v,.77)))(*(q:=(R.uniform(-.32,.28),R.uniform(-.42,.42)))),(q[0],q[1],.77+R.uniform(.045,.07)),R.uniform(.032,.045),.018,M[R.choice(['onion','tom','tom'])],9)
    b.at(12.6,24.4,.1,.5); b.box(-.32,-.22,.10,.32,.22,.46,M['redw']); b.box(-.25,-.24,.16,.05,-.22,.38,M['dark']); tube(b,[(-.36,-.24,.05),(-.36,-.24,.52),(.36,-.24,.52),(.36,-.24,.05)],.016,M['black']); tube(b,[(-.36,.24,.05),(-.36,.24,.52),(.36,.24,.52),(.36,.24,.05)],.016,M['black']); b.cyl((.32,.1,.3),(.46,.1,.3),.05,.05,M['steel'],10)
    b.at(12.2,16.6,.1,.3); b.box(-.75,-.16,.42,.75,.16,.47,M['wood']); [b.box(x-.04,-.14,0,x+.04,.14,.42,M['wood']) for x in (-.6,.6)]
    b.X=None; P=[(9.0,13.5,3.1),(12.9,17.6,2.9),(12.9,24.6,3.0),(9.4,33.5,3.2)]; [b.cyl((x,y,.1),(x,y,z),.035,.03,M['wood'],7) for x,y,z in P]; bulbs=[]
    for p,q in zip(P,P[1:]):      # each length of wire hangs from its two poles and can swing
        c=MB(); n=9; pr=None; p,q=Vector(p),Vector(q); bl_=[]
        for k in range(n*3+1):
            u=k/(n*3); w=(q-p)*u-Vector((0,0,.55*4*u*(1-u)*.75)); pr is not None and c.cyl(pr,w,.006,.006,M['dark'],4); pr=w
            if k%3==1: c.cyl(w,w-Vector((0,0,.05)),.012,.016,M['dark'],6); [c.cyl(w-Vector((0,0,z0)),w-Vector((0,0,z1)),r0,r1,M['wbulb'],10) for z0,z1,r0,r1 in ((.05,.08,.014,.030),(.08,.115,.030,.030),(.115,.14,.030,.0))]; bl_.append(w-Vector((0,0,.17)))
        o=c.obj('bulbspan',col); o.location=p; d=(q-p).normalized(); o['axis']=tuple(d); o['ang']=math.atan2(d.y,d.x)+math.pi/2; [light('POINT',w,34,(1,.70,.38),size=.04,parent=o,col_=col) for w in bl_[::3]]
    for _ in range(420): x=R.uniform(7.5,14); y=R.uniform(6,36); w=R.uniform(.012,.05); b.at(x,y,.1,R.random()*3); b.cyl((0,0,-.01),(0,0,w*.7),w,w*.5,M['conc2' if R.random()<.5 else 'mud'],6)     # stones
    b.X=None; from keke import weld; weld(b.obj('roadside',col))
    light('POINT',(sx,sy,1.22),13,(1,.30,.07),size=.22,col_=col)

def helicopter(col):
    root=bpy.data.objects.new('heli',None); col.objects.link(root); b=MB(); n=18; pr=[(-2.6,.32),(-2.0,.85),(-1.0,1.12),(.3,1.18),(1.4,1.02),(2.2,.62),(2.6,.05)]; dk=mat('heliP',(.008,.012,.022),.25,coat=1)
    for (y0,r0),(y1,r1) in zip(pr,pr[1:]):
        for i in range(n): a,c=i*2*math.pi/n,(i+1)*2*math.pi/n; f=lambda y,r,q:(r*math.cos(q)*.92,y,r*math.sin(q)); b.quad(f(y0,r0,a),f(y0,r0,c),f(y1,r1,c),f(y1,r1,a),M['glassd'] if y0>=.3 and math.sin(a+.1)>-.35 else dk)
    b.cyl((0,-2.2,.35),(0,-7.6,.75),.36,.14,dk,10); b.quad((0,-7.9,.4),(0,-7.0,.6),(0,-7.5,2.1),(0,-8.1,2.1),dk); b.box(-1.1,-6.9,.68,1.1,-6.5,.74,dk); b.cyl((0,0,1.1),(0,0,1.75),.16,.10,dk,8)
    for s in (-1,1): b.cyl((s*1.05,-1.7,-1.55),(s*1.05,2.0,-1.55),.05,.05,dk,6); [b.cyl((s*1.05,y,-1.55),(s*.6,y,-.8),.04,.04,dk,5) for y in (-1,1)]
    b.box(-.96,-.3,-.35,-.9,-.1,-.2,M['red']); b.box(.9,-.3,-.35,.96,-.1,-.2,mat('grnL',(0,.2,0),.3,emit=(.05,1,.2),es=25)); b.box(-.08,-7.95,2.1,.08,-7.8,2.2,M['whitew']); b.cyl((0,1.5,-1.0),(0,1.9,-1.25),.24,.28,M['black'],12)
    o=b.obj('heliB',col,True); o.parent=root; r=MB(); 
    for k in range(4): a=k*math.pi/2; c,s=math.cos(a),math.sin(a); f=lambda u,v:(c*u-s*v,s*u+c*v,1.78); r.quad(f(.2,-.14),f(5.3,-.14),f(5.3,.14),f(.2,.14),dk)
    ro=r.obj('rotor',col); ro.parent=root; q=MB(); q.cyl((0,1.75,-1.22),(0,2.0,-1.42),.26,.26,mat('lens',(1,1,1),.4,emit=(.86,.94,1),es=2600),16); q.quad((-.18,1.83,-1.58),(.18,1.83,-1.58),(.18,2.12,-1.26),(-.18,2.12,-1.26),M['lens'] if 'lens' in M else bpy.data.materials['lens']); q=q.obj('lens',col); q.parent=root; return root,ro
def beam(col):
    b=MB(); n=48
    for i in range(n): a,c=i*2*math.pi/n,(i+1)*2*math.pi/n; b.quad((.012*math.cos(a),.012*math.sin(a),0),(.012*math.cos(c),.012*math.sin(c),0),(math.cos(c),math.sin(c),-1),(math.cos(a),math.sin(a),-1),M['beam'],((0,0),(1,0),(1,1),(0,1)))
    o=b.obj('beam',col,True); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; L=light('SPOT',(0,0,0),1,(.84,.93,1),size=.18,spot=.12,blend=.18,col_=col); return o,L
def cockpit(col):
    """Driver's place, left-hand drive. Origin = car origin, nose +Y. Dash, wheel, pillars, mirror, wet windscreen."""
    root=bpy.data.objects.new('cock',None); col.objects.link(root); b=TB(); le=M['leather']; x0=-.36
    for (y0,z0),(y1,z1) in zip([(.42,.40),(.50,.62),(.58,.69),(.80,.715),(1.25,.70)],[(.50,.62),(.58,.69),(.80,.715),(1.25,.70),(1.6,.62)]): b.quad((-.85,y0,z0),(.85,y0,z0),(.85,y1,z1),(-.85,y1,z1),le)
    for i in range(14):    # hood over the dial
        a,c=math.pi*i/14,math.pi*(i+1)/14; f=lambda q,y,r:(x0+r*math.cos(q),y,.665+r*.62*math.sin(q)); b.quad(f(a,.50,.20),f(c,.50,.20),f(c,.78,.19),f(a,.78,.19),le); b.quad(f(a,.50,.20),f(c,.50,.20),f(c,.50,.178),f(a,.50,.178),M['black'])
    b.quad((x0-.15,.60,.60),(x0+.15,.60,.60),(x0+.15,.66,.765),(x0-.15,.66,.765),M['dial'],((0,.1),(1,.1),(1,.95),(0,.95)))
    b.quad((-.03,.505,.50),(.27,.505,.50),(.27,.56,.645),(-.03,.56,.645),M['black']); b.box(.0,.545,.62,.24,.549,.624,M['redL2'] if 'redL2' in M else M['amber'])
    for s in (-1,1): # pillars and roof edge
        P=[(s*.88,1.28,.70),(s*.66,.10,1.29)]; b.cyl(P[0],P[1],.040,.046,M['dark'],10); b.box(s*.80,-.6,.3,s*.95,.9,.66,le)
        b.cyl(P[1],(s*.62,-.5,1.32),.045,.05,M['dark'],8)
    b.cyl((-.66,.10,1.29),(.66,.10,1.29),.035,.035,M['dark'],10); b.quad((-.66,.10,1.30),(.66,.10,1.30),(.62,-.6,1.34),(-.62,-.6,1.34),le); b.quad((-.85,1.6,.63),(.85,1.6,.63),(.8,2.3,.50),(-.8,2.3,.50),bpy.data.materials.get('p1hero') or M['redw'])
    o=b.obj('dash',col,True); o.parent=root
    # steering wheel (own object: it turns); hands stay below the frame, modelled gloves looked fake
    w=bpy.data.objects.new('steer',None); w.parent=root; w.location=(x0,.33,.60); w.rotation_euler=(math.radians(66),0,0); col.objects.link(w); r=MB(); n=48; rr=.168
    for i in range(n):
        a,c=i*2*math.pi/n,(i+1)*2*math.pi/n
        for j in range(8): p,q=j*math.pi/4,(j+1)*math.pi/4; f=lambda A,B:((rr+.0165*math.cos(B))*math.cos(A),(rr+.0165*math.cos(B))*math.sin(A),.0165*math.sin(B)); r.quad(f(a,p),f(c,p),f(c,q),f(a,q),le if i%24>1 else M['redw'])
    for a in (0,math.pi,-math.pi/2): r.cyl((.03*math.cos(a),.03*math.sin(a),-.012),(.16*math.cos(a),.16*math.sin(a),0),.018,.012,M['dark'],8)
    r.cyl((0,0,-.03),(0,0,.012),.052,.045,le,24); q=r.obj('wheel7',col,True); q.parent=w
    # rear mirror: a real mirror
    m,N,L,p=new('mirror'); p.inputs['Base Color'].default_value=(.9,.9,.9,1); p.inputs['Metallic'].default_value=1; p.inputs['Roughness'].default_value=.015
    k=bpy.data.objects.new('mir',None); k.parent=root; k.location=(-.08,.50,1.105); col.objects.link(k); eye=Vector((x0,-.22,.985)); d=((eye-k.location).normalized()+Vector((.0,-1,-.01)).normalized()).normalized(); k.rotation_mode='QUATERNION'; k.rotation_quaternion=d.to_track_quat('Z','Y'); r=MB(); r.quad((-.118,-.03,.012),(.118,-.03,.012),(.118,.03,.012),(-.118,.03,.012),m); r.box(-.126,-.037,-.02,.126,.037,.0115,M['black']); o=r.obj('mirO',col); o.parent=k
    r=MB(); r.cyl((-.08,.51,1.115),(-.08,.34,1.205),.010,.012,M['dark'],8); o=r.obj('mirS',col); o.parent=root
    # windscreen: thin wet glass, hanging drops
    m,N,L,p=new('screen'); N.remove(p); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); f=N.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.25; L.new(f.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs['Surface']); r=MB(); S=lambda u,v:(u*(.88-.22*v),1.28-1.18*v,.70+.59*v+.03*(1-u*u)*math.sin(v*math.pi)); 
    for i in range(10):
        for j in range(8): u,v=-1+i*.2,j/8; r.quad(S(u,v),S(u+.2,v),S(u+.2,v+.125),S(u,v+.125),m)
    o=r.obj('screen',col,True); o.parent=root; o.visible_shadow=False
    m,N,L,p=new('bead'); p.inputs['Base Color'].default_value=(1,1,1,1); p.inputs['Transmission Weight'].default_value=1; p.inputs['IOR'].default_value=1.33; p.inputs['Roughness'].default_value=0; R=random.Random(6); r=TB()
    for i in range(520):
        u,v=R.uniform(-.98,.98),R.random(); p_=S(u,v); z=R.uniform(.0012,.0042)*(1.4 if R.random()<.1 else 1); r.at(*p_,0,z)
        for a in range(6):
            q,c=a*math.pi/3,(a+1)*math.pi/3
            for h0,h1 in ((-1,-.3),(-.3,.5),(.5,1)): f=lambda A,h:(math.sqrt(max(0,1-h*h))*math.cos(A),math.sqrt(max(0,1-h*h))*math.sin(A)*.5,h*1.25); r.quad(f(q,h0),f(c,h0),f(c,h1),f(q,h1),m)
    o=r.obj('beads',col,True); o.parent=root; o.visible_shadow=False
    R=random.Random(21); r=MB(); cm=mat('crack',(.75,.8,.82),.35,emit=(.7,.8,.9),es=.10); u0,v0=-.08,.40     # star crack right of his view, from the gap
    for i in range(15):
        a=i*6.283/15+R.uniform(-.15,.15); u,v=u0,v0; n_=R.randint(3,7)
        for j in range(n_):
            l=R.uniform(.03,.055); a+=R.uniform(-.22,.22); u2,v2=u+l*math.cos(a),v+l*math.sin(a)*.8
            if not(-.97<u2<.97 and .02<v2<.98): break
            r.cyl(tuple(Vector(S(u,v))+Vector((0,-.004,.0))),tuple(Vector(S(u2,v2))+Vector((0,-.004,.0))),.0011*(1-j/n_*.7),.0011*(1-(j+1)/n_*.7),cm,4); u,v=u2,v2
    for q in (.022,.048):
        for i in range(12):
            if R.random()<.75: a,c=i*.5236,(i+1)*.5236; r.cyl(tuple(Vector(S(u0+q*math.cos(a),v0+q*.8*math.sin(a)))+Vector((0,-.004,0))),tuple(Vector(S(u0+q*math.cos(c),v0+q*.8*math.sin(c)))+Vector((0,-.004,0))),.0009,.0009,cm,4)
    o=r.obj('crack',col); o.parent=root; o.visible_shadow=False
    gl=light('AREA',(x0,.45,.74),.9,(1,.35,.2),(math.radians(200),0,0),.2,parent=root,col_=col); gl.visible_glossy=False; light('AREA',(.1,.30,1.2),.0,(.5,.65,1),None,.5,parent=root,col_=col)
    a=light('AREA',(-.75,-.15,1.15),4.5,(.75,.9,1),(0,math.radians(-55),0),.35,parent=root,col_=col); a.visible_camera=False; a.visible_glossy=False; return root,w
