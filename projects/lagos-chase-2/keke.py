"""Lagos keke (three-wheeler), built in code from reference photos. No brand. Registers itself as W.Car kind 'keke'. Nose +Y, metres."""
import math, random, bpy
from mathutils import Vector
import world2 as V
from world2 import W, M, mat, light, MB
PI=math.pi
def grid(b,P,nu,nv,m,uv=None,skip=None,flip=False):
    """P(u,v) for u,v in 0..1 becomes a sheet. m is a material or a function of (u,v)."""
    for i in range(nu):
        for j in range(nv):
            u,v,u2,v2=i/nu,j/nv,(i+1)/nu,(j+1)/nv; c=((u+u2)/2,(v+v2)/2)
            if skip and skip(*c): continue
            q=[P(u,v),P(u2,v),P(u2,v2),P(u,v2)]; t=[(u,v),(u2,v),(u2,v2),(u,v2)]
            if flip: q=q[::-1]; t=t[::-1]
            b.quad(*q,m(*c) if callable(m) else m,t)
def tube(b,pts,r,m,n=8):
    for p,q in zip(pts,pts[1:]): b.cyl(p,q,r,r,m,n)
def weld(o,sub=0):
    """Joins the loose quads so shading is smooth and curved."""
    import bmesh
    q=bmesh.new(); q.from_mesh(o.data); bmesh.ops.remove_doubles(q,verts=q.verts,dist=.0006); q.to_mesh(o.data); q.free(); [setattr(p,'use_smooth',True) for p in o.data.polygons]
    k=o.modifiers.new('e','EDGE_SPLIT'); k.split_angle=math.radians(38); return o
def mix(a,b,u): return a+(b-a)*u
def table(T,z):
    """T: rows (z, values...). Smooth interpolation."""
    for a,b in zip(T,T[1:]):
        if z<=b[0]: u=max(0,(z-a[0])/(b[0]-a[0])); u=u*u*(3-2*u)*.5+u*.5; return [mix(p,q,u) for p,q in zip(a[1:],b[1:])]
    return T[-1][1:]
def outline(u,w,yb,yf,rc):
    """U shape seen from above: right side, round the back, left side. u 0..1"""
    s=yf-(yb+rc); a=rc*PI/2; f=2*(w-rc); T=2*s+2*a+f; d=u*T
    if d<s: return (w,yf-d)
    d-=s
    if d<a: t=d/rc; return (w-rc+rc*math.cos(t),yb+rc-rc*math.sin(t))
    d-=a
    if d<f: return (w-rc-d,yb)
    d-=f
    if d<a: t=d/rc; return (-(w-rc)-rc*math.sin(t),yb+rc-rc*math.cos(t))
    return (-w,yb+rc+d-a)
KM={}
def kmats():
    if KM: return KM
    # paint with road dirt climbing from below and small chips
    def dirty(name,col,rough,coat):
        m,N,L,p=W.new(name); tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; n.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],n.inputs['Vector'])
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0]); h=N.new('ShaderNodeMapRange'); L.new(sp.outputs[2],h.inputs['Value']); h.inputs['From Min'].default_value=.25; h.inputs['From Max'].default_value=.85; h.inputs['To Min'].default_value=.62; h.inputs['To Max'].default_value=.10
        a=N.new('ShaderNodeMath'); a.operation='ADD'; L.new(n.outputs['Fac'],a.inputs[0]); L.new(h.outputs[0],a.inputs[1]); r=N.new('ShaderNodeMapRange'); L.new(a.outputs[0],r.inputs['Value']); r.inputs['From Min'].default_value=.80; r.inputs['From Max'].default_value=1.45
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(r.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(.05,.034,.02,1); L.new(x.outputs[2],p.inputs['Base Color'])
        q=N.new('ShaderNodeMapRange'); L.new(r.outputs[0],q.inputs['Value']); q.inputs['To Min'].default_value=rough; q.inputs['To Max'].default_value=.62; L.new(q.outputs[0],p.inputs['Roughness']); p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.10
        n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=2.6; L.new(tc.outputs['Object'],n2.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.02; L.new(n2.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); return m
    cv,N,L,p=W.new('canvas'); tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=4.5; n.inputs['Detail'].default_value=3; n.inputs['Distortion'].default_value=1.2; L.new(tc.outputs['Object'],n.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.55; b.inputs['Distance'].default_value=.035; L.new(n.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); p.inputs['Base Color'].default_value=(.012,.012,.013,1); p.inputs['Roughness'].default_value=.36
    gl,N,L,p=W.new('kglass'); N.remove(p); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.04; t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.72,.76,.74,1); x=N.new('ShaderNodeMixShader'); f=N.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.5; L.new(f.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs['Surface']); ao=N.new('ShaderNodeOutputAOV'); ao.aov_name='puff'; ao.inputs['Value'].default_value=.3
    KM.update(y=dirty('kekeY',(.80,.36,.006),.30,.5),canvas=cv,glass=gl,chrome=mat('chrome',(.62,.62,.62),.14,1),seat=mat('kseat',(.10,.012,.010),.45,bump=.3,scale=9),lamp=mat('klamp',(1,1,1),.3,emit=(1,.86,.62),es=34),tail=mat('ktail',(.4,.005,.004),.2,emit=(1,.03,.012),es=5,coat=1),amb=mat('kamb',(.5,.14,.005),.25,emit=(1,.35,.02),es=1.2,coat=1),
      sg=V.texmat('ksg','keke_back.png',.16,.5),st=V.texmat('kst','keke_side.png',.05,.45),refl=mat('krefl',(.7,.02,.01),.3,emit=(1,.04,.02),es=.35),shirt=mat('kshirt',(.10,.16,.24),.8,bump=.5,scale=14),led=mat('kled',(.1,.2,1),.5,emit=(.12,.30,1),es=5))
    return KM
def mk_keke(s,col):
    K=kmats(); Y,CV,CH,BK,DK=K['y'],K['canvas'],K['chrome'],M['black'],M['dark']; s.half=(.66,1.34); s.lampm=K['lamp']
    b=MB()
    # ---- nose: rounded cowl, narrow at the bottom, wide at the windscreen
    NT=[(.30,.50,1.00,.60),(.42,.545,1.10,.61),(.58,.575,1.185,.62),(.78,.592,1.16,.63),(.93,.60,1.06,.64),(1.0,.60,1.01,.64)]
    def nose(u,v):
        a=PI*u; c,q=math.cos(a),math.sin(a); z0=.30+.235*math.exp(-(c/.52)**4); z=z0+(1-z0)*v; w,yf,yb=table(NT,z); return (w*abs(c)**.72*(1 if c>0 else -1),yb+(yf-yb)*q**.80,z)
    grid(b,nose,40,22,Y); grid(b,lambda u,v:tuple(p*k+d for p,k,d in zip(nose(u,v),(.94,1,1),(0,-.03,0))),24,8,DK,flip=True)
    grid(b,lambda u,v:tuple(x+d for x,d in zip(nose(u,.60+.045*v),(0,.004,0))),40,1,DK)     # shut line
    # ---- windscreen: thick yellow frame, dark rubber, glass
    def ws(u,v):
        w=mix(.60,.545,v); yc=mix(1.01,.60,v)-.0*v; ys=mix(.64,.40,v); z=1.0+.60*v; x=(u*2-1); k=max(0,1-abs(x)**2.6)**.62; return (w*math.copysign(abs(x)**.86,x),ys+(yc-ys)*k,z)
    def wm(u,v): return Y if (u<.085 or u>.915 or v<.09 or v>.88) else DK if (u<.105 or u>.895 or v<.12 or v>.855) else K['glass']
    grid(b,ws,38,24,wm)
    for (u0,v0,u1,v1) in ((.40,.13,.66,.50),(.655,.505,.52,.62)): tube(b,[tuple(q+d for q,d in zip(ws(u0,v0),(0,.022,0))),tuple(q+d for q,d in zip(ws(u1,v1),(0,.022,0)))],.007,DK,5)   # wiper
    # ---- floor, sills, front bulkhead
    b.box(-.56,-.45,.27,.56,.72,.33,DK)
    for q in (-1,1):
        b.box(q*.555,-.42,.25,q*.615,.70,.385,Y); b.box(q*.616,-.36,.30,q*.620,.62,.335,K['refl'])
        # lower side apron joining cowl and tub
        grid(b,lambda u,v,q=q:(q*(.60+.012*math.sin(PI*v)),mix(.66,.56-.24*(1-v)**2,u),mix(.33,1.0,v)),4,12,Y,flip=q<0)
    # ---- rear tub with wheel arches
    TT=[(.27,.555,-1.17),(.36,.625,-1.25),(.60,.655,-1.285),(.80,.65,-1.27),(.90,.635,-1.245)]; WY,WR=-.90,.285
    def tub(u,v): z=.27+.63*v; w,yb=table(TT,z); x,y=outline(u,w,yb,-.36,.24); return (x,y,z)
    def arch(u,v): x,y,z=tub(u,v); return abs(x)>.5 and (y-WY)**2+(z-.21)**2<WR*WR
    grid(b,tub,170,26,Y,skip=arch); grid(b,lambda u,v:(lambda p:(p[0]*.93,p[1]*.985,p[2]))(tub(u,v)),60,10,DK,skip=arch,flip=True)
    for q in (-1,1):
        P=[(q*.648,WY+(WR+.012)*math.cos(a),.21+(WR+.012)*math.sin(a)) for a in [mix(.16,PI-.16,i/16) for i in range(17)]]; tube(b,P,.021,BK,8)
        b.box(q*.655,-.62,.70,q*.662,-.38,.735,DK); b.box(q*.655,-1.10,.70,q*.662,-.72,.735,DK)   # vents
        b.quad(*[(q*.6655,y,z) for y,z in (((-1.02,.745),(-.40,.745),(-.40,.845),(-1.02,.845)) if q>0 else ((-.40,.745),(-1.02,.745),(-1.02,.845),(-.40,.845)))],K['st'])
    b.box(-.60,-1.335,.29,.60,-1.27,.40,BK); tube(b,[(-.55,-1.37,.345),(.55,-1.37,.345)],.022,CH)   # rear bumper
    # ---- black canvas hood: quarter panels, back, dome over three hoops
    HT=[(.88,.642,-1.255),(1.10,.632,-1.225),(1.35,.612,-1.17),(1.50,.592,-1.11)]
    def qp(u,v): z=.88+.62*v; w,yb=table(HT,z); x,y=outline(u,w,yb,-.40-.06*v,.24); k=.010*math.sin(v*9+u*30)*math.sin(PI*v); n=math.hypot(x,y+.8)+1e-6; return (x+k*x/n,y+k*(y+.8)/n,z)
    def hole(u,v): x,y,z=qp(u,v); return y<-1.05 and abs(x)<.27 and 1.27<z<1.45
    grid(b,qp,120,24,CV,skip=hole); b.quad((.29,-1.165,1.26),(-.29,-1.165,1.26),(-.29,-1.125,1.46),(.29,-1.125,1.46),K['glass'])
    for z,h in ((1.262,.012),(1.452,.012)): b.box(-.29,-1.205+(z-1.26)*.25,z-h,.29,-1.18+(z-1.26)*.25,z+h,BK)
    def ring(u):   # closed rounded outline of the roof
        a=2*PI*u; c,q=math.cos(a),math.sin(a); y0,hy=-.255,.905; e=.36; return (.597*math.copysign(abs(c)**e,c),y0+hy*math.copysign(abs(q)**e,q))
    def dome(u,v):
        x,y=ring(u); k=1-v; x*=k; y=-.29+(y+.29)*k; ed=1.50+.115*max(0,min(1,(y+.2)/.65)); top=1.735-.02*abs(y); z=ed+(top-ed)*(1-k**3.4); z+=.011*sum(math.exp(-((y-h)/.045)**2) for h in (-.95,-.42,.12))*min(1,(1-k)*4); return (x,y,z)
    grid(b,dome,84,16,CV)
    grid(b,lambda u,v:(lambda p,q:(p[0]*(1+.012*v),q[1],q[2]-.055*v))(dome(u,0),dome(u,0)),84,1,CV)     # hem
    # ---- posts and rails
    for q in (-1,1):
        tube(b,[(q*.60,.45,.38),(q*.575,.40,1.0),(q*.55,.36,1.56)],.020,BK); tube(b,[(q*.615,-.41,.36),(q*.60,-.43,1.0),(q*.58,-.46,1.52)],.022,BK); tube(b,[(q*.585,.36,1.50),(q*.585,-.46,1.49)],.016,BK)
        # mirror on a stalk
        tube(b,[(q*.585,.66,1.02),(q*.70,.76,1.10),(q*.73,.76,1.20)],.009,CH,6); b.box(q*.665,.735,1.18,q*.80,.765,1.33,BK); b.quad(*[(x,.733,z) for x,z in ((q*.675,1.19),(q*.79,1.19),(q*.79,1.32),(q*.675,1.32))][::1 if q>0 else -1],CH)
        # indicators and tail lamps
        x,y,z=nose(.5-q*.27,.60); b.cyl((x,y-.01,z),(x*1.03,y+.030,z),.040,.034,K['amb'],14); b.cyl((x*1.03,y+.030,z),(x*1.03,y+.040,z),.034,0,K['amb'],14)
        b.box(q*.50,-1.300,.60,q*.60,-1.262,.78,K['tail']); b.box(q*.49,-1.296,.56,q*.61,-1.260,.595,K['amb'])
    # ---- one round headlamp in a chrome ring
    b.cyl((0,1.10,.70),(0,1.215,.70),.125,.118,Y,28); b.cyl((0,1.212,.70),(0,1.236,.70),.118,.112,CH,28); b.cyl((0,1.236,.70),(0,1.236,.70),.112,.098,CH,28); b.cyl((0,1.238,.70),(0,1.242,.70),.098,.05,K['lamp'],28); b.cyl((0,1.242,.70),(0,1.243,.70),.05,.0,K['lamp'],28)
    # nose badge is plain: three chrome bars
    for i in range(3): p=nose(.5,.80+i*.04); b.box(-.09,p[1]-.01,p[2]-.006,.09,p[1]+.010,p[2]+.006,CH)
    # ---- inside: driver seat, bench, handlebar
    b.box(-.24,-.06,.33,.24,.30,.62,DK); b.box(-.25,-.08,.62,.25,.32,.71,K['seat']); b.box(-.23,-.13,.72,.23,-.07,1.02,K['seat'])
    b.box(-.57,-1.05,.33,.57,-.60,.62,DK); b.box(-.57,-1.05,.62,.57,-.56,.73,K['seat']); b.box(-.56,-1.13,.72,.56,-1.04,1.16,K['seat'])
    tube(b,[(0,.78,.40),(0,.60,.95)],.03,BK); tube(b,[(-.31,.50,1.0),(-.12,.60,.96),(.12,.60,.96),(.31,.50,1.0)],.014,CH); [b.cyl((q*.31,.50,1.0),(q*.42,.45,1.0),.021,.021,BK,8) for q in (-1,1)]
    b.box(-.50,.62,.93,.50,.80,1.0,BK)                                                          # small dash
    b.box(-.50,-.44,1.505,.50,-.425,1.515,K['led'])                                             # blue light strip, very Lagos
    # driver: dark shape against the glow, no face
    if not s.kind.endswith('p'):
        SK,SH=M['skin'],K['shirt']; b.cyl((0,.05,.70),(0,.08,.98),.17,.19,SH,14); b.cyl((0,.08,.98),(0,.10,1.20),.19,.13,SH,14); b.cyl((0,.10,1.19),(0,.115,1.26),.055,.052,SK,10)
        for z0,z1,r0,r1 in ((1.245,1.29,.055,.088),(1.29,1.37,.088,.100),(1.37,1.44,.100,.078),(1.44,1.475,.078,.0)): b.cyl((0,.125,z0),(0,.125,z1),r0,r1,SK if z0<1.37 else DK,14)
        for q in (-1,1): b.cyl((q*.19,.09,1.14),(q*.27,.24,.95),.055,.045,SH,9); b.cyl((q*.27,.24,.95),(q*.34,.47,1.0),.040,.030,SK,9); b.cyl((q*.09,.18,.74),(q*.14,.52,.70),.075,.065,DK,9); b.cyl((q*.14,.52,.70),(q*.14,.56,.36),.055,.045,DK,9)
    # back: hand-painted words on the canvas
    f=lambda u,v:(lambda p:(p[0],p[1]-.020,p[2]))((lambda z:(mix(-.44,.44,u),table(HT,z)[1],z))(.925+.30*v)); grid(b,f,8,6,K['sg'])
    o=weld(b.obj('keke',col)); s.add(o)
    # ---- wheels: one in front (turns), two behind
    g=MB(); n=30; w=.052; r=.21; Q=[(-w,.60),(-w*1.0,.86),(-w*.72,.975),(0,1.),(w*.72,.975),(w,.86),(w,.60),(w*.55,.57),(w*.40,.30),(w*.75,.18),(w*.75,0)]
    for (x0,r0),(x1,r1) in zip(Q,Q[1:]):
        for i in range(n): a,c=i*2*PI/n,(i+1)*2*PI/n; mt=M['rubber'] if min(r0,r1)>=.57 else M['rim']; F=lambda x,q,t:(x,q*r*math.cos(t),q*r*math.sin(t)); g.quad(F(x0,r0,a),F(x0,r0,c),F(x1,r1,c),F(x1,r1,a),mt); (mt is M['rim']) and g.quad(F(-x1,r1,a),F(-x1,r1,c),F(-x0,r0,c),F(-x0,r0,a),mt)
    d=weld(g.obj('kw',col)); me=d.data; mod=d.modifiers; bpy.data.objects.remove(d); s.r=.21; s.zr=.21
    for p,f in (((0,1.0,.21),True),((.555,-.90,.21),False),((-.555,-.90,.21),False)): s.wheel(me,Vector(p),f,col)
    # fork and mudguard ride with the front wheel
    k=MB(); k.X=None
    for q in (-1,1): k.cyl((q*.075,0,0),(q*.075,-.10,.36),.020,.022,BK,8)
    GP=lambda u,v:(lambda a,x:(x*.095,(.262-.03*x*x)*math.cos(a),(.262-.03*x*x)*math.sin(a)))(mix(.22,PI*.93,u),v*2-1); grid(k,GP,20,6,Y); grid(k,lambda u,v:tuple(q*.985 for q in GP(u,v)),20,6,DK,flip=True)
    fo=weld(k.obj('kfork',col)); fo.parent=s.wheels[0][0]
    # lights
    l=light('SPOT',(0,1.27,.70),190,(1,.84,.60),(math.radians(83),0,0),.05,.95,.8,s.body,col); s.lights.append(l)
    a=light('AREA',(0,-1.40,.70),3.2,(1,.04,.02),(math.radians(-90),0,0),.9,parent=s.body,col_=col); a.visible_glossy=False
    a=light('AREA',(0,-.40,1.49),2.6,(.20,.42,1),(0,0,0),.6,parent=s.body,col_=col); a.visible_glossy=False; a=light('POINT',(0,.55,1.30),.7,(1,.72,.42),size=.05,parent=s.body,col_=col)
W.Car.mk_keke=mk_keke
