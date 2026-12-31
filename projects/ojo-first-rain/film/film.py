"""film.py: every shot of the OJO film except the splash (splash.py). 24 fps, 552 frames, shots listed in SHOTS.
film.py [--frames a-b | --list 3,60] [--step 3] [--scale 60] [--samples 28] [--every i/n] [--out dir]"""
import sys,os,time,math,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, world as W, crown as C
from world import fbm,ss
from mathutils import Vector,Matrix
a=argparse.ArgumentParser(); a.add_argument('--frames',default='0-573'); a.add_argument('--list'); a.add_argument('--step',type=int,default=1); a.add_argument('--scale',type=int,default=60); a.add_argument('--samples',type=int,default=28); a.add_argument('--out',default='out'); a.add_argument('--every',default='0/1'); a.add_argument('--take',default='',help='force a take past its end, for dissolves'); a=a.parse_args()
FPS=24; SHOTS=[('A',0,101),('D',101,272),('E',272,343),('H',343,574)]
fr=[int(x) for x in a.list.split(',')] if a.list else list(range(int(a.frames.split('-')[0]),int(a.frames.split('-')[1])+1,a.step)); shot=lambda f: next(x for x in SHOTS if x[1]<=f<x[2]) if a.take in('','S') else next(s for s in SHOTS if (s[0]==a.take if a.take else s[1]<=f<s[2])); i,n=map(int,a.every.split('/')); fr=fr[i::n]; os.makedirs(a.out,exist_ok=True)
sc=None; S={}   # S: things alive in the current shot
e=lambda t:t*t*(3-2*t); lerp=lambda p,q,t:Vector(p).lerp(Vector(q),t)
# lightning: (film second, strength). Every flash has a flicker and a tail; thunder in the sound follows these.
BOLTS=[(8.72,.75),(9.95,.45),(10.62,1.),(11.55,.45),(13.35,.7),(14.95,.25),(17.50,1.)]
def flash(f):
    t=f/FPS; v=0
    for b,s in BOLTS:
        q=t-b
        if q>=0: v+=s*(math.exp(-q*22)+.75*math.exp(-max(0,q-.12)*16)*(q>.12)+.22*math.exp(-q*3.2))
    if t>=17.5: q=t-17.5; v+=.8*math.exp(-max(0,q-.29)*13)*(q>.29)+.30*math.exp(-q*2.2)
    return v
# ---------- weather and light
def weather(kind):
    w=bpy.context.scene.world.node_tree; ramp=[x for x in w.nodes if x.type=='VALTORGB'][0].color_ramp.elements; cols={'storm':[(.050,.052,.058),(.030,.035,.044),(.019,.025,.036),(.010,.015,.025)],'clear':[(.95,.50,.24),(.50,.33,.24),(.13,.155,.185),(.045,.075,.115)]}
    if kind in cols:
        for x,c in zip(ramp,cols[kind]): x.color=(*c,1)
    g=[x for x in w.nodes if x.type=='VECT_MATH' and x.operation=='SCALE']; k={'dry':1.,'storm':0.,'clear':1.25}[kind]
    for x in g: x.inputs[0].default_value=[q*k for q in x.inputs[0].default_value]
    S['bg']=w.nodes['Background'].inputs[1]; S['bg0']=S['bg'].default_value*(1.5 if kind=='storm' else 1.); s=bpy.data.objects['sun'].data; s.energy*={'dry':1.,'storm':.045,'clear':.95}[kind]
    if kind=='storm': s.color=(.6,.75,1)
def wetmat(M,k=1.):
    m=M['clay'].node_tree; p=[x for x in m.nodes if x.type=='BSDF_PRINCIPLED'][0]; p.inputs['Roughness'].default_value=.9-.55*k; p.inputs['Specular IOR Level'].default_value=.5
    for x in [x for x in m.nodes if x.type=='VALTORGB'][0].color_ramp.elements: x.color=[c*(1-.42*k) for c in x.color[:3]]+[1]
def pool(M,level):
    t=W.NT('pool'); p=t.n('BsdfPrincipled'); p.inputs['Base Color'].default_value=(.075,.024,.010,1); t.set(p,Roughness=.035,Specular_IOR_Level=.6); g=t.n('NewGeometry'); mp=t.n('Mapping'); t.l(g.outputs['Position'],mp.inputs[0]); n=t.n('TexNoise'); t.set(n,Scale=1.7,Detail=3.); t.l(mp.outputs[0],n.inputs['Vector']); b=t.n('Bump'); t.set(b,Strength=.16,Distance=.12); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],p.inputs['Normal']); t.l(p.outputs[0],t.out.inputs[0]); S['pool']=mp
    return W.mesh('pool',[(-900,-900,level),(900,-900,level),(900,900,level),(-900,900,level)],[(0,1,2,3)],[t.m],smooth=False)
# ---------- rain
def rainmat():
    t=W.NT('rain'); g=t.n('BsdfGlass'); t.set(g,IOR=1.33,Roughness=.05); em=t.n('Emission'); em.inputs[0].default_value=(.62,.74,.95,1); S['rainglow']=em.inputs[1]; em.inputs[1].default_value=.10; ad=t.n('AddShader'); t.l(g.outputs[0],ad.inputs[0]); t.l(em.outputs[0],ad.inputs[1]); tr=t.n('BsdfTransparent'); m=t.n('MixShader'); m.inputs[0].default_value=.55; t.l(tr.outputs[0],m.inputs[1]); t.l(ad.outputs[0],m.inputs[2]); t.l(m.outputs[0],t.out.inputs[0]); return t.m
def capsule():
    a_=np.linspace(0,2*np.pi,8,endpoint=False); z=np.array([-.5,-.46,-.3,.3,.46,.5]); r=np.array([.05,.6,1,.8,.4,.03]); return np.stack([np.outer(r,np.cos(a_)),np.outer(r,np.sin(a_)),np.repeat(z[:,None],8,1)],-1).reshape(-1,3),W.gridfaces(6,8,True)
NEAR={'E':21,'U':12,'F':10,'G':8,'H':10}
def rain(f,m,n,box,v=62.,L=1.3,rad=.012,seed=2,wind=(.10,.03),amount=1.):
    R=np.random.RandomState(seed); x0,x1,y0,y1,z1=box; P=np.stack([R.uniform(x0,x1,n),R.uniform(y0,y1,n),R.uniform(0,z1,n)],1); vv=v*R.uniform(.85,1.2,n); P=P[:int(n*amount)]; vv=vv[:int(n*amount)]; z=(P[:,2]-vv*f/FPS)%z1; P[:,0]+=(z1-z)*-wind[0]; P[:,1]+=(z1-z)*wind[1]; V,Fc=capsule(); cy=CAMP(f); keep=np.linalg.norm(P*[1,1,0]+[0,0,1]*z[:,None]-np.array(cy),axis=1)>{'E':15,'D':20,'H':10}.get(shot(f)[0],9); P=P[keep]; z=z[keep]; l=L*vv[keep]/v; q=V[None]*np.stack([np.full(len(z),rad)]*2+[l],1)[:,None]; q[:,:,0]+=q[:,:,2]*wind[0]; q=q+np.stack([P[:,0],P[:,1],z],1)[:,None]; o=W.mesh('rain',q.reshape(-1,3),(Fc[None]+(np.arange(len(z))*48)[:,None,None]).reshape(-1,4),[m]); o.visible_shadow=False; o.visible_diffuse=False; return o
SPL=None
def splashlets(f,m,n,area_,level,seed=3,life=9,sc_=.34):
    """little crowns where rain lands, cut from the same physics as the big one"""
    global SPL
    if SPL is None:
        vx=C.VX; C.VX=.055; SPL=[]
        for t in np.linspace(.0012,.021,life): v,q=C.water(t); SPL.append((v,q))
        C.VX=vx
    R=np.random.RandomState(seed); x0,x1,y0,y1=area_; X=R.uniform(x0,x1,(n,12)); Y=R.uniform(y0,y1,(n,12)); ph=R.randint(0,life*3,n); rot=R.uniform(0,6.283,n); s=sc_*R.uniform(.5,1.15,n); V=[];F=[];k=0
    for j in range(n):
        q=f+ph[j]; c=(q//(life*3))%12; g=q%(life*3)
        if g>=life: continue
        x,y=X[j,c],Y[j,c]; lx,ly=x-W.BOT[0],y-W.BOT[1]
        if abs(lx)<4 and abs(ly)<2.6: continue
        z=max(level,float(GH(np.array([x]),np.array([y]))[0])); v,q_=SPL[g]; co,si=math.cos(rot[j]),math.sin(rot[j]); fade=1. if g<life-3 else (life-g)/4; V.append(np.stack([(v[:,0]*co-v[:,1]*si)*s[j]+x,(v[:,0]*si+v[:,1]*co)*s[j]+y,np.maximum(v[:,2]*fade,-.02)*s[j]+z],1)); F.append(q_+k); k+=len(v)
    if V: return W.mesh('spl',np.concatenate(V),np.concatenate(F),[m])
GH=lambda x,y:W.height(x,y)[0]
# ---------- water on the glass (bottle's own coordinates)
def beads(m,root,n=1500,seed=5,clear=False):
    R=np.random.RandomState(seed); sv,sf=W.ico(3); V=[];F=[]; k=0
    for j in range(n):
        r=min(.013+.020*R.pareto(2.3),.15); q=R.rand()
        if q<.74: p=(R.uniform(-2.35,2.35),-W.HD-.002,R.uniform(1.2,W.HT-.55)); s=(1,.42,1.12)
        elif q<.86: p=(R.choice([-1,1])*(W.HW+.002),R.uniform(-.5,.5),R.uniform(1.2,W.HT-.55)); s=(.42,1,1.12)
        else: p=(R.uniform(-2.7,2.7),R.uniform(-1.2,1.2),W.HT+.002); s=(1.15,1.15,.45)
        if q>=.86 and math.hypot(p[0],p[1])<1.35: continue
        if clear and q<.74 and abs(p[0])<2.15 and 2.85<p[2]<5.05 and r>.022: continue
        V.append(sv*r*np.array(s)*(1+.10*R.randn(3))+p); F.append(sf+k); k+=len(sv)
    o=W.mesh('beads',np.concatenate(V),np.concatenate(F),[m]); o.parent=root; return o
def rivulets(f,m,root,n=13,seed=9,rate=1.,side=False):
    R=np.random.RandomState(seed); sv,sf=W.ico(3); V=[];F=[];k=0
    for j in range(n):
        x0=R.uniform(-2.2,2.2); x0=(2.64+.04*x0/2.2 if x0>0 else -2.28+.10*x0/2.2) if side else x0; wg=.4 if side else 1.; T=R.uniform(1.6,3.6); t=((f/FPS*rate+R.uniform(0,T))%T)/T; r=R.uniform(.07,.125); top=W.HT-.6; sl=t+.035*math.sin(t*31+j); z=top-(top-1.0)*max(0,min(1,sl))**1.35; wx=lambda zz:x0+wg*(.16*math.sin(zz*1.3+j*2)+.05*math.sin(zz*4.1+j))
        V.append(sv*r*np.array([.95,.55,1.35])+[wx(z),-W.HD,z]); F.append(sf+k); k+=len(sv); zz=z+r
        while zz<min(top,z+3.2):
            u=(zz-z)/3.2; q=r*(.62*(1-u)**.8+.10)*(1+.35*math.sin(zz*13+j)); V.append(sv*np.array([q,q*.35,.085])+[wx(zz),-W.HD,zz]); F.append(sf+k); k+=len(sv); zz+=.075 if u<.55 else .075+.16*(u-.5)*4*(.4+.6*R.rand())
    o=W.mesh('riv',np.concatenate(V),np.concatenate(F),[m]); o.parent=root; return o
# ---------- the green shoot
SH=(2.75,-7.6)
def leafmat():
    t=W.NT('leaf'); p=t.n('BsdfPrincipled'); at=t.n('Attribute',attribute_name='vein'); mx=t.n('MixRGB'); mx.inputs[1].default_value=(.105,.30,.022,1); mx.inputs[2].default_value=(.30,.52,.10,1); t.l(at.outputs['Fac'],mx.inputs[0]); t.l(mx.outputs[0],p.inputs['Base Color']); t.set(p,Roughness=.30,Specular_IOR_Level=.55); tl=t.n('BsdfTranslucent'); tl.inputs[0].default_value=(.42,.78,.07,1); m=t.n('MixShader'); m.inputs[0].default_value=.46; t.l(p.outputs[0],m.inputs[1]); t.l(tl.outputs[0],m.inputs[2]); t.l(m.outputs[0],t.out.inputs[0]); return t.m
def tube(P,r):
    P=np.asarray(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.cross(T,[0,1,0.01]); U/=np.linalg.norm(U,axis=1)[:,None]; B=np.cross(T,U); a_=np.linspace(0,2*np.pi,20,endpoint=False); return (P[:,None]+np.asarray(r)[:,None,None]*(np.cos(a_)[None,:,None]*U[:,None]+np.sin(a_)[None,:,None]*B[:,None])).reshape(-1,3),W.gridfaces(len(P),20,True)
def shoot(g,m,mw,sway=0.,size=1.):
    """g 0..1: a seedling comes up bent over like a hook, straightens, then opens its two leaves"""
    if g<=.02: return []
    z0=float(GH(np.array([SH[0]]),np.array([SH[1]]))[0])-.25; H=(.25+2.35*e(min(1,g/.85)))*size; hook=math.pi*.93*(1-e(min(1,max(0,(g-.18)/.55)))); n=60; s=np.linspace(0,1,n); ang=hook*ss(.55,1.,s)+.10*np.sin(s*3)+sway*s; ds=H/n; x=np.cumsum(np.sin(ang))*ds; z=np.cumsum(np.cos(ang))*ds; P=np.stack([x+SH[0],np.full(n,SH[1])+.05*np.sin(s*4),z+z0],1); r=(.082-.022*s)*size; V,F=tube(P,r); out=[W.mesh('stem',V,F,[m],attrs={'vein':np.full(len(V),.75)})]
    d=np.array([math.sin(ang[-1]),0,math.cos(ang[-1])]); tip=P[-1]; op=e(min(1,max(0,(g-.50)/.5))); L=(.55+.75*op)*size; Vn=[];Fn=[];at=[];k=0
    for sd in(-1,1):
        th=sd*(.05+.86*op); u=np.linspace(0,1,34); v=np.linspace(-1,1,25); U,Q=np.meshgrid(u,v,indexing='ij'); w=.40*L*np.sin(np.pi*U**.72)**.85*(1-.12*U); bend=(.55*op)*U**1.6; along=np.stack([np.cos(th+sd*bend)*0+0*U,0*U,0*U],-1); a0=math.atan2(d[0],d[2])+th; ax=np.sin(a0+sd*bend); az=np.cos(a0+sd*bend); nx=np.cos(a0+sd*bend)*sd; nz=-np.sin(a0+sd*bend)*sd; cup=-(.20+.25*(1-op))*w*Q**2+.012*np.sin(U*26+abs(Q)*7)*(1-abs(Q))
        cx=np.cumsum(np.concatenate([np.zeros((1,25)),ax[1:]*np.diff(u)[:,None]]),0)*L; cz=np.cumsum(np.concatenate([np.zeros((1,25)),az[1:]*np.diff(u)[:,None]]),0)*L; X=tip[0]+cx-nx*cup; Z=tip[2]+cz-nz*cup; Y=tip[1]+Q*w+sd*.01; Vn.append(np.stack([X,Y,Z],-1).reshape(-1,3)); Fn.append(W.gridfaces(34,25)+k); k+=34*25; at.append((np.exp(-(Q/.07)**2)+.45*np.exp(-((np.abs(np.sin(U*17-abs(Q)*4.2)))/.16)**2)*(1-abs(Q))).clip(0,1).ravel())
    out.append(W.mesh('leaves',np.concatenate(Vn),np.concatenate(Fn),[m],attrs={'vein':np.concatenate(at)}))
    if op>.3:
        sv,sf=W.ico(3); R=np.random.RandomState(4); D=[]; A_=np.concatenate(Vn); q=[A_[R.randint(len(A_))] for _ in range(26)]; D=np.concatenate([sv*R.uniform(.018,.055)*np.array([1,1,.7])+p+[0,0,.02] for p in q]); out.append(W.mesh('dew',D,np.concatenate([sf+i_*len(sv) for i_ in range(26)]),[mw]))
    T_=Matrix.Translation((SH[0],SH[1],0)); T_=T_@Matrix.Rotation(math.radians(-38),4,'Z')@T_.inverted()
    for o in out: o.matrix_world=T_
    return out
CR=np.random.RandomState(6); cn=240; ca=CR.uniform(0,6.283,cn); cr=np.abs(CR.normal(0,.36,cn)); cs=np.minimum(.018+.022*CR.pareto(2.2,cn),.14)
def crumbs(g,M):
    up=.42*ss(0,.16,g)*np.exp(-(cr/.42)**2); out_=ss(.08,.30,g)*.32*np.exp(-cr/.4); x=SH[0]+(cr+out_)*np.cos(ca); y=SH[1]+(cr+out_)*np.sin(ca); z=GH(x,y)+up*(1-.55*ss(.2,.5,g))+cs*.4; return W.grains(np.stack([x,y,z],1),cs,M['earth'],'crumbs',4,2,attrs=np.full(cn,.7))
# ---------- drifting dust
def puffmat(col=(.36,.115,.05),tr_=(.50,.17,.075)):
    t=W.NT('puff'); d=t.n('BsdfDiffuse'); d.inputs[0].default_value=(*col,1); tl=t.n('BsdfTranslucent'); tl.inputs[0].default_value=(*tr_,1); m=t.n('MixShader'); m.inputs[0].default_value=.65; t.l(d.outputs[0],m.inputs[1]); t.l(tl.outputs[0],m.inputs[2]); tr=t.n('BsdfTransparent'); o=t.n('MixShader'); t.l(tr.outputs[0],o.inputs[1]); t.l(m.outputs[0],o.inputs[2]); at=t.n('Attribute',attribute_name='al'); u=t.n('Attribute',attribute_name='rad'); g=t.n('NewGeometry'); n=t.n('TexNoise'); t.set(n,Scale=.32,Detail=7.,Roughness=.6); t.l(g.outputs['Position'],n.inputs['Vector']); r=t.n('MapRange'); r.interpolation_type='SMOOTHSTEP'; t.set(r,From_Min=1.,From_Max=0.); t.l(u.outputs['Fac'],r.inputs['Value']); c=t.n('MapRange'); t.set(c,From_Min=.38,From_Max=.70); t.l(n.outputs[0],c.inputs['Value']); p=t.n('Math',operation='MULTIPLY'); t.l(r.outputs[0],p.inputs[0]); t.l(c.outputs[0],p.inputs[1]); q=t.n('Math',operation='MULTIPLY'); t.l(p.outputs[0],q.inputs[0]); t.l(at.outputs['Fac'],q.inputs[1]); t.l(q.outputs[0],o.inputs[0]); t.l(o.outputs[0],t.out.inputs[0]); return t.m
def drift(f,m,cam,n=46,al=.34,speed=5.,area_=(-34,34,-26,60),size=(3,8),z=(.4,2.6),seed=7):
    R=np.random.RandomState(seed); x0,x1,y0,y1=area_; w=x1-x0; x=x0+(R.uniform(0,w,n)+speed*R.uniform(.7,1.3,n)*f/FPS)%w; y=R.uniform(y0,y1,n); zz=R.uniform(*z,n); s=R.uniform(*size,n); ed=ss(0,.18,(x-x0)/w)*(1-ss(.82,1,(x-x0)/w)); c=cam.rotation_quaternion.to_matrix(); RX=np.array(c@Vector((1,0,0))); RY=np.array(c@Vector((0,1,0))); ring=np.linspace(0,2*np.pi,20,endpoint=False); q=np.array([[0,0]]+[[math.cos(t),math.sin(t)] for t in ring]); P=np.stack([x,y,zz],1); V=P[:,None]+s[:,None,None]*(q[None,:,:1]*RX*1.5+q[None,:,1:]*RY*.6); fc=np.array([[0,k+1,(k+1)%20+1] for k in range(20)]); o=W.mesh('drift',V.reshape(-1,3),(fc[None]+(np.arange(n)*21)[:,None,None]).reshape(-1,3),[m],attrs={'al':np.repeat(al*ed*R.uniform(.5,1,n),21),'rad':np.tile([0]+[1]*20,n)}); o.visible_shadow=False; o.visible_diffuse=False; return o
def strikepass(f,seed,x=43,y=300,top=54,h=112):
    """The strike alone, razor sharp, everything else cut out of it. Red: the main channel. Green: its branches, thinner and dimmer as they split."""
    R=np.random.RandomState(seed); ch=[([],[],[0]),([],[],[0])]
    def path(p,q,rough,n):
        P=[np.array(p,float),np.array(q,float)]; amp=np.linalg.norm(P[1]-P[0])*rough
        for _ in range(n): P=[z for u,v in zip(P[:-1],P[1:]) for z in (u,(u+v)/2+R.normal(0,amp,3)*[1,.1,.45])]+[P[-1]]; amp*=.55
        return np.array(P)
    def add(c,P,w0,w1): v,q=tube(P,np.linspace(w0,w1,len(P))); V,F,k=ch[c]; V.append(v); F.append(q+k[0]); k[0]+=len(v)
    def twig(p,d,w,dep):
        L=np.linalg.norm(d); P=path(p,p+d,.085,6 if dep else 5); add(1,P,w,w*.25)
        if dep:
            for j in R.choice(np.arange(6,len(P)-6),R.randint(2,5),replace=False): a_=math.atan2(d[0],-d[2])+R.choice([-1,1])*R.uniform(.25,.75); l=L*R.uniform(.25,.55); twig(P[j],np.array([math.sin(a_)*l,0,-math.cos(a_)*l]),w*.6,dep-1)
    M_=path((top,y,h),(x,y,-6),.075,8); add(0,M_,.17,.13)
    for j in sorted(R.choice(np.arange(12,190),8,replace=False)): a_=R.choice([-1,1])*R.uniform(.35,.95); l=R.uniform(14,40)*(1-j/330); twig(M_[j],np.array([math.sin(a_)*l,0,-math.cos(a_)*l]),.085,2)
    for i,(V,F,k) in enumerate(ch):
        t=W.NT(f'sp{i}'); m=t.n('Emission'); m.inputs[0].default_value=(1,0,0,1) if i==0 else (0,1,0,1); t.l(m.outputs[0],t.out.inputs[0]); live(W.mesh(f'strike{i}',np.concatenate(V),np.concatenate(F),[t.m]))
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.name.startswith('strike'): o.is_holdout=True
        if o.name.startswith('bolt'): o.hide_render=True
    sc_=bpy.context.scene; sc_.render.film_transparent=True; sc_.camera.data.dof.use_dof=False
def bolt(f,seed=2,x=34,y=300,top=None,w=.13,h=150,rough=.16,br=5):
    fl=flash(f)
    if fl<.12: return None
    if 'bm' not in S: t=W.NT('bolt'); m_=t.n('Emission'); m_.inputs[0].default_value=(.72,.82,1,1); t.l(m_.outputs[0],t.out.inputs[0]); S['bm']=t.m; S['bk']=m_.inputs[1]
    S['bk'].default_value=26*fl; R=np.random.RandomState(seed); V=[];F=[];k=0
    def arm(p,q,w,dep):
        nonlocal k
        P=[np.array(p,float),np.array(q,float)]; amp=np.linalg.norm(P[1]-P[0])*rough
        for _ in range(6): P=[z for u,v in zip(P[:-1],P[1:]) for z in (u,(u+v)/2+R.normal(0,amp,3)*[1,.2,.5])]+[P[-1]]; amp*=.52
        P=np.array(P); v,q_=tube(P,w*np.linspace(1,.4,len(P))); V.append(v); F.append(q_+k); k+=len(v)
        if dep:
            for j in R.choice(np.arange(8,50),br,replace=False): d=np.array([R.uniform(-1,1)*34,0,-R.uniform(14,40)])*(.6 if dep==1 else 1); arm(P[j],P[j]+d,w*.45,dep-1)
    arm((x-9 if top is None else top,y,120 if top is None else h),(x,y,-6),w,2); o=W.mesh('bolt',np.concatenate(V),np.concatenate(F),[S['bm']]); o.visible_diffuse=False; return o
# ---------- the first drop and the start of the rain
IX,IY=-.05,-13.2; H1=W.height
def H2(x,y,extra=None): h,c=H1(x,y); k=1-ss(1.6,3.4,np.hypot(x-IX,(y-IY)*np.where(y<IY,.7,1))); return h,c*(1-k)
Z0=float(H1(np.array([IX]),np.array([IY]))[0][0])
def dish(x,y,h,w): x=np.asarray(x); y=np.asarray(y); r_=np.hypot(x-IX,(y-IY)*np.where(y<IY,.7,1)); k=1-ss(1.6,3.4,r_+.5*fbm(x,y,3,3)); return h*(1-k)+k*(Z0+.022*fbm(x*3,y*3,4,2)-.03*(1-ss(.2,1.4,r_))),w
_v=np.array([.26+.62*float(ss(10,34,x)) for x in np.arange(0,80,.25)]); _V=np.concatenate([[0],np.cumsum(_v)*.25])
def dropz(g): return Z0+.25+float(np.interp(max(0,168-g),np.arange(len(_V))*.25,_V))
_u=np.arange(0,4.5,1/480); _t=np.cumsum(1/np.interp(_u,[0,.75,1.5,4],[84,80,34,30]))/480; REAL=lambda u:float(np.interp(u,_u,_t))
# after the first drop: silence, one, two, then they come (frame, x, y, size)
FIRST=[(184,.9,-17.9,.62),(190,-1.6,-8.6,.70),(194,4.0,-11.6,.55),(196,-4.4,-17.4,.66),(198,-5.2,-12.6,.60),(200,2.6,-7.6,.7),(201,5.2,-15.9,.6),(203,-6.0,-9.5,.66),(204,3.6,-19.4,.6),(205,-3.4,-20.2,.7)]
def _plate(x,y):
    R=np.random.RandomState(int(abs(x*100)+abs(y*10))); X=x+R.uniform(-1.2,1.2,300); Y=y+R.uniform(-1.2,1.2,300); c=np.max([H2(X+dx,Y+dy)[1] for dx in(-.9,0,.9) for dy in(-.9,0,.9)],0); c+=.02*np.hypot(X-x,Y-y); i=int(c.argmin()); return float(X[i]),float(Y[i])
FIRST=[(fx,*_plate(x,y),sz*1.35) for fx,x,y,sz in FIRST]
def wetnodes(M):
    nt=M['earth'].node_tree; N=nt.nodes; L=nt.links; g=N.new('ShaderNodeNewGeometry'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=6; L.new(g.outputs['Position'],no.inputs['Vector'])
    def mth(op,x,y,clamp=False): m=N.new('ShaderNodeMath'); m.operation=op; m.use_clamp=clamp; [L.new(q,m.inputs[k]) if hasattr(q,'links') else setattr(m.inputs[k],'default_value',q) for k,q in enumerate((x,y))]; return m.outputs[0]
    nz=mth('MULTIPLY',no.outputs[0],1.1); S['wr']=[]; tot=None
    for fx,x,y,sz in [(168,IX,IY,1)]+FIRST:
        z=float(H2(np.array([x]),np.array([y]))[0][0]); d=N.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(x,y,z); L.new(g.outputs['Position'],d.inputs[0]); v=N.new('ShaderNodeValue'); v.outputs[0].default_value=-9; S['wr'].append((fx,sz,v.outputs[0])); q=mth('MULTIPLY',mth('SUBTRACT',mth('ADD',v.outputs[0],nz),d.outputs['Value']),3.6,True); tot=q if tot is None else mth('MAXIMUM',tot,q)
    S['soak']=[]
    for sc_ in (.95,1.7,.58):    # every other drop leaves its own dark spot, until the ground is soaked
        vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=sc_; L.new(g.outputs['Position'],vo.inputs['Vector']); se=N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'],se.inputs[0]); v=N.new('ShaderNodeValue'); v.outputs[0].default_value=-1; S['soak'].append(v.outputs[0]); age=mth('MULTIPLY',mth('SUBTRACT',v.outputs[0],se.outputs[0]),2.2,True); q=mth('MULTIPLY',mth('SUBTRACT',mth('ADD',mth('MULTIPLY',age,.95),mth('MULTIPLY',mth('SUBTRACT',no.outputs[0],.5),.5)),vo.outputs['Distance']),7.,True); tot=mth('MAXIMUM',tot,mth('MULTIPLY',q,mth('GREATER_THAN',age,.001)))
    for l in [l for l in L if l.from_node.type=='ATTRIBUTE' and l.from_node.attribute_name=='wet']: t=l.to_socket; L.remove(l); L.new(tot,t)
RG=np.random.RandomState(5); ng=6000; gr=.55+4.6*RG.rand(ng)**1.25; ga=RG.uniform(0,6.283,ng); gs=np.minimum(.013+.024*RG.pareto(3,ng),.13); gv=70*(np.exp(-gr/1.5)+.05)*RG.uniform(.15,1.25,ng); go=RG.uniform(8,46,ng)*np.exp(-gr/2.5); _gx,_gy=IX+gr*np.cos(ga),IY+gr*np.sin(ga); GJ=dish(_gx,_gy,H2(_gx,_gy)[0],0)[0]
pa=RG.uniform(0,6.283,120); pr=RG.uniform(1.4,2.4,120); pv=RG.uniform(1.3,3.4,120); pz=RG.uniform(.15,1.7,120); ps=RG.uniform(.6,1.25,120); pk=RG.uniform(.4,1,120)
def burst(u,cam):
    e_=1-math.exp(-u*2.2); r_=pr+pv*e_/1.1; sz=ps*(.35+1.35*e_); al=.50*pk*float(ss(0,.12,u))*math.exp(-u*1.1); c=cam.rotation_quaternion.to_matrix(); RX=np.array(c@Vector((1,0,0))); RY=np.array(c@Vector((0,1,0))); ring=np.linspace(0,2*np.pi,20,endpoint=False); q=np.array([[0,0]]+[[math.cos(t),math.sin(t)] for t in ring]); P=np.stack([IX+r_*np.cos(pa),IY+r_*np.sin(pa),Z0+pz*e_*1.1+sz*.3],1); V=P[:,None]+sz[:,None,None]*(q[None,:,:1]*RX+q[None,:,1:]*RY); fc=np.array([[0,k+1,(k+1)%20+1] for k in range(20)]); o=W.mesh('burst',V.reshape(-1,3),(fc[None]+(np.arange(120)*21)[:,None,None]).reshape(-1,3),[S['pm2']],attrs={'al':np.repeat(al,21),'rad':np.tile([0]+[1]*20,120)}); o.visible_shadow=False; o.visible_diffuse=False; return o
SVI,SFI=W.ico(3)
def takeD(f,M):
    st=float(ss(180,222,f)); fl=flash(f); full=float(ss(200,226,f)); u=(f-168)/FPS; t=REAL(max(0,u))
    for x,c0,c1 in zip(S['ramp'],S['rc'],((.050,.052,.058),(.030,.035,.044),(.019,.025,.036),(.010,.015,.025))): x.color=[p*(1-st)+q*st for p,q in zip(c0[:3],c1)]+[1]
    for x,c0 in zip(S['gl'],S['gc']): x.inputs[0].default_value=[q*(1-st) for q in c0]
    s=bpy.data.objects['sun'].data; s.energy=S['sun0']*(1-.96*st); S['bg'].default_value=S['bg1']*(1+.9*st)*(1+3.2*fl); S['fl'].data.energy=1+230000*fl*st; S['ff'].data.energy=1+210000*st+70000*fl*st; S['amb'].data.energy=2600*float(ss(214,250,f))
    for o_ in S['root'].children_recursive: o_.hide_render=f<204
    zd=dropz(f)
    for q,(ox,oy,oz) in zip(S['st'],((-7,4.2,1.5),(7,3.2,.8))): b_=max(zd,Z0+1.); q.location=(IX+ox,IY+oy,b_+oz); q.rotation_euler=(Vector((IX,IY,b_))-q.location).to_track_quat('-Z','Y').to_euler(); q.data.energy=1000*(1-.8*st)
    S['po'].location.z=1.2+1.5*float(ss(212,268,f)); lev=-3+S['po'].location.z
    for fx,sz,v in S['wr']: g=(f-fx)/FPS; v.default_value=-9 if g<0 else (-.42+float(C.base(min(t,.04)))) if sz==1 else -.50+sz*1.75*(1-math.exp(-g*3.5))
    for v in S['soak']: v.default_value=-.2+1.75*float(ss(196,250,f))
    if f<168:
        w=.05*math.sin(f*.62)*math.exp(-(f-101)/70.); o=W.mesh('drop',W.ico(6)[0]*.25*np.array([1.02+w,1.02+w,.96-2*w]),W.ico(6)[1],[M['water']])
        for q in (0,2,1): o.location=(IX,IY,dropz(f+(q-1))); o.keyframe_insert('location',frame=q)
        live(o); bpy.context.scene.frame_set(1); R=np.random.RandomState(3); P=np.stack([R.uniform(-3,3,260),R.uniform(-17,-9,260),R.uniform(0,50,260)],1); live(W.grains(P,R.uniform(.004,.014,260),M['earth'],'motes',3,1))
    else:
        if t<.0445: v,q=C.water(max(t,2e-4)); v=v.copy(); v[:,2]*=1-float(ss(.030,.044,t)); live(W.mesh('water',v+[IX,IY,Z0],q,[M['water']]))
        V=[];F=[];k=0
        for p,r_,w in C.droplets(min(t,.12)): V.append(SVI*r_*np.array([1-w/2,1-w/2,1+w])+p+[IX,IY,Z0]); F.append(SFI+k*len(SVI)); k+=1
        if V: live(W.mesh('drops',np.concatenate(V),np.concatenate(F),[M['water']]))
        if u<1.7: live(burst(max(u,.02),S['cam']))
    g=np.minimum(np.maximum(t-.0011*gr,0),2*gv/981.); rr=gr+go*g; live(W.grains(np.stack([IX+rr*np.cos(ga),IY+rr*np.sin(ga),GJ+gs*.4+np.maximum(gv*g-490.5*g*g,0)],1),gs,M['earth'],'jump',2,1))
    vx=C.VX; C.VX=.034
    for fx,x,y,sz in FIRST:
        z=float(H2(np.array([x]),np.array([y]))[0][0])
        if fx-7<=f<fx: V,Fc=capsule(); live(W.mesh('fall',V*[.075,.075,1.5]+[x,y,z+.7+(fx-f-.5)*2.6],Fc,[M['water']]))
        elif fx<=f<fx+17: v,q=C.water(.0011+.0021*(f-fx)); live(W.mesh('hit',v*[sz,sz,sz*(1 if f-fx<11 else (17-(f-fx))/7)]+[x,y,max(z,lev)],q,[M['water']]))
    C.VX=vx
    if full>0: rq_=rain(f,S['rm'],2600,(-34,34,-40,34,100),v=170,L=5.,rad=.042,wind=(.06,.03),amount=full); S['rainglow'].default_value=.34+.8*fl; live(rq_)
    if f>202: live(splashlets(f,M['water'],int(20+430*full),(-24,24,-36,28),lev,seed=3,sc_=.62))
    if f>206: live(rivulets(f,M['water'],S['root'],8))
# ---------- shots
CAMP=lambda f:tuple(S['cam'].location)
out3=lambda t,p=3.:1-(1-min(1,max(0,t)))**p      # fast start, long soft landing: the luxury move
def pol(az,el,d,c=(0,0,3)): az,el=math.radians(az),math.radians(el); return (c[0]+d*math.cos(el)*math.sin(az),c[1]-d*math.cos(el)*math.cos(az),c[2]+d*math.sin(el))
from scipy.interpolate import PchipInterpolator as PCH
glide=lambda x:(lambda u:u*u*u*(u*(u*6-15)+10))(min(1.,max(0.,x)))     # starts and stops without a jolt
def keys(f,K):
    """smooth path through keyed values, no overshoot, no sudden stops"""
    t=[k[0] for k in K]; f=min(max(f,t[0]),t[-1]); return tuple(float(PCH(t,[k[1][q] for k in K])(f)) for q in range(len(K[0][1])))
def CAM(k,f):
    """Four long takes. The bottle is the anchor in each; the camera never turns back on itself."""
    if k=='A':      # from the sky down to the thirsty ground, along it, then up to the sky, waiting. No bottle.
        x,y,z,pit,yaw,roll=keys(f,[(0,(-9,-24,104,88,24,12)),(30,(-8,-25,56,74,16,7)),(55,(-6.0,-22,9.5,27,5,1)),(74,(-4.2,-14,3.3,8,0,0)),(88,(-3.2,-8.5,2.9,-2,-3,0)),(101,(-2.6,-5.2,3.1,-13,-5,0)),(110,(-2.4,-4.2,3.2,-16,-6,0))]); a_,b_=math.radians(pit),math.radians(yaw); d=(math.cos(a_)*math.sin(b_),math.cos(a_)*math.cos(b_),-math.sin(a_)); fd=min(z/max(.05,math.sin(max(.02,a_))),130) if pit>4 else 30
        if pit<30: fd=min(fd,24)
        return (x,y,z),(x+d[0]*10,y+d[1]*10,z+d[2]*10),(x+d[0]*fd,y+d[1]*fd,z+d[2]*fd),math.radians(roll),.03
    if k=='D':      # fall with the first drop, watch it land from above, then climb as the sky opens
        zd=dropz(f); el,d,ro=keys(f,[(101,(3,6.0,0)),(114,(6,5.5,0)),(146,(66,6.6,4)),(170,(60,17.5,7)),(188,(62,18.5,9)),(215,(72,44,13)),(250,(79,92,18)),(272,(80,106,21)),(280,(80,109,22))]); w=glide((f-196)/70.); tz=max(zd,Z0+.35*float(ss(160,172,f))); c=(IX*(1-w),IY*(1-w)-3.5*w,tz)
        return pol(-6+10*glide((f-101)/170.),el,d,c),c,(c[0],c[1],tz+(.7 if f>168 else 0)*(1-w)),math.radians(ro),.004+.06*float(ss(205,230,f))
    if k=='E':      # race low along the wet earth to the glow, arrive at amber behind wet, muddy glass
        x,y,z,tx,ty,tz=keys(f,[(268,(3.4,-50,6.4,1.2,-10,1.2)),(286,(2.7,-35,4.3,.8,-3,1.7)),(304,(1.7,-22,3.3,.45,-1.7,2.75)),(318,(.7,-17.2,3.2,.30,-1.7,3.25)),(343,(-1.3,-16.0,3.6,.10,-1.7,3.35)),(357,(-1.9,-15.7,3.7,.05,-1.7,3.4))]); fo=float(ss(290,308,f)); near=Vector((x,y,z))+(Vector((tx,ty,.2))-Vector((x,y,z))).normalized()*15
        return (x,y,z),(tx,ty,tz),tuple(near.lerp(Vector((tx,-1.85,tz)),fo)),math.radians(-3.5*(1-float(ss(276,312,f)))),.02+.05*(1-float(ss(290,315,f)))
    if k=='H':      # one rise and pull back: the shoot, then the bottle, then the name
        p=keys(f,[(343,(SH[0]-4.6,SH[1]-15.8,2.0)),(380,(SH[0]-3.4,SH[1]-18.6,4.0)),(425,(-2.75,-44.5,6.6)),(573,(-2.3,-48.0,6.8))]); q=keys(f,[(343,(SH[0]-.35,SH[1],.75)),(380,(SH[0]-.45,SH[1]+1.5,1.85)),(425,(.33,0,6.9)),(573,(.35,0,7.05))]); o=keys(f,[(343,(SH[0],SH[1],.5)),(380,(SH[0],SH[1]-.1,1.6)),(414,(0,-1.7,3.6)),(573,(0,-1.7,4))]); return p,q,o,0,.010
def DZ(f): t=min(1.05,max(0,(f-101)/56)); return 7.3-3.2*(t**1.15*.9+t*.1)-1.0*max(0,(f-150.5)/6.5)**2
def shoot_cam(k,f):
    c=S['cam']; c.animation_data_clear(); c.rotation_mode='QUATERNION'; pq=None
    for i_ in (0,2,1):
        g=f+(i_-1); g=min(max(g,next(x[1] for x in SHOTS if x[0]==k)-.0),573); aim(*CAM(k,g),g); q=c.rotation_quaternion.copy()
        if pq is not None and q.dot(pq)<0: c.rotation_quaternion=-q
        pq=c.rotation_quaternion.copy(); c.keyframe_insert('location',frame=i_); c.keyframe_insert('rotation_quaternion',frame=i_)
    bpy.context.scene.frame_set(1); bpy.context.scene.render.use_motion_blur=True; bpy.context.scene.render.motion_blur_shutter=.45
def aim(p,q,focus,roll=0.,shake=0.,f=0):
    nz=lambda s:math.sin(f*.23+s)*.5+math.sin(f*.41+s*2.3)*.3+math.sin(f*.71+s*3.1)*.2; c=S['cam']; p=Vector(p)+Vector((nz(1),nz(4),nz(7)))*shake; c.location=p; c.rotation_quaternion=(Vector(q)-p).to_track_quat('-Z','Y')@Matrix.Rotation(roll+shake*.012*nz(9),4,'Z').to_quaternion(); c.data.dof.focus_distance=(Vector(focus)-p).length
def begin(k):
    global S; S={}; bpy.ops.wm.read_factory_settings(use_empty=True); W.setup(a.samples,a.scale); s=bpy.context.scene; s.render.use_persistent_data=True; s.cycles.transparent_max_bounces=128; M=W.materials(); S['M']=M; wet=k in 'UEFGHI'; W.GLOW={'E':1.6,'U':1.9,'F':1.9,'G':1.7,'H':2.3,'I':2.3}.get(k,2.3)
    W.sky(*{'A':(-24.,13.),'E':(-19.,11.),'I':(-15.,9.)}.get(k,(-19.,11.))); weather('storm' if k in 'UEFG' else 'clear' if k in 'HI' else 'dry')
    if wet: wetmat(M)
    ex=(lambda x,y,h,w:(h,np.clip(.86+.7*fbm(x*.25,y*.25,4,3),.35,1.))) if wet else None
    if k=='D': ex=dish; wetnodes(M)
    W.height=H2 if k=='D' else H1
    W.ground(M['earth'],ex); W.scatter(M['earth'],n=42000 if k=='A' else 26000,extra=ex,calm=(lambda x,y:1-ss(1.6,3.4,np.hypot(x-IX,y-IY))) if k=='D' else None,far=(-4,2,40) if k=='A' else None)
    root,_=(None,0) if k=='A' else W.bottle([M[q] for q in('glass','ls','lt','air','clay','brass')],dustk=.10 if k=='H' else .22); S['wash']=W.mudsheet(root) if root else None
    if k=='E':
        for q_ in [x for x in M['earth'].node_tree.nodes if x.type=='BSDF_PRINCIPLED']: q_.inputs['Specular IOR Level'].default_value=.07
    S['root']=root
    if root: S['card']=[x for x in bpy.data.objects if x.name.startswith('card')][0].data.materials[0].node_tree; S['cardk']=[x for x in S['card'].nodes if x.type=='MATH' and x.operation=='MULTIPLY'][0].inputs[1]
    lens={'A':46,'D':88,'E':60,'H':88}[k]; N={'D':26,'H':11,'U':20,'A':16,'B':9,'C':26,'E':44,'F':9,'G':11,'H':11,'I':10}[k]; S['cam']=W.camera((0,-40,6),(0,0,4),lens,(0,0,4),N); m=W.area; S['live']=[]
    if k=='U':
        for px,py,pw in((0,-3.2,1500),(3.9,1.2,700),(-3.9,1.2,700)): L_=bpy.data.lights.new('glow','POINT'); L_.energy=pw*(1. if k=='A' else .8); L_.color=(1,.50,.16); L_.shadow_soft_size=.8; o_=bpy.data.objects.new('glow',L_); bpy.context.scene.collection.objects.link(o_); o_.location=(px,py,1.6); o_.visible_glossy=False; o_.visible_transmission=False
    if k=='A': L_=bpy.data.lights.new('fill','SUN'); L_.energy=1.5; L_.color=(1,.80,.62); L_.angle=.35; o_=bpy.data.objects.new('fill',L_); bpy.context.scene.collection.objects.link(o_); o_.rotation_euler=Vector((.35,.9,-.75)).to_track_quat('-Z','Y').to_euler()
    if k in 'B': m((14,9,9),(0,0,4),(3,14),9000,(1,.72,.45)); m((-13,-16,12),(0,0,4),(12,12),2600,(.75,.82,1))
    if k=='C': m((14,9,9),(0,0,4),(3,14),9000,(1,.72,.45)); m((-13,-16,12),(0,0,4),(12,12),2600,(.75,.82,1)); m((-7,-9,7),(0,-13.2,6),(1.0,7),420,(1,.8,.6)); m((7,-10,6),(0,-13.2,5),(1.0,7),360,(.8,.88,1))
    if k=='F': m((3,8,9),(4,-14,0),(8,8),5200,(1,.60,.36)); m((-4,-24,12),(4,-14,0),(9,9),1900,(1,.70,.50)); S['fl']=m((-20,34,30),(0,0,3),(20,20),1,(.72,.84,1)); S['ff']=m((16,-24,26),(0,0,3),(16,16),1,(.9,.85,.85))
    if k in 'UEG': dm=.22 if k=='U' else 1.; m((13,10,11),(0,0,4),(3,16),7000*dm,(.62,.78,1)); m((-14,7,10),(0,0,4),(2.5,14),4200*dm,(.62,.78,1)); m((-12,-18,14),(0,0,4),(14,14),1500,(.6,.75,1)); S['fl']=m((-20,34,30),(0,0,3),(20,20),1,(.72,.84,1)); S['ff']=m((16,-24,26),(0,0,3),(16,16),1,(.72,.84,1))
    if k in 'HI': m((14,9,9),(0,0,4),(3,14),8000,(1,.76,.50)); m((-13,-16,12),(0,0,4),(12,12),2300,(.72,.83,1))
    if k=='E': WL=[m((3,8,9),(2,-12,0),(8,8),2300,(1,.58,.34)),m((-4,-24,12),(2,-12,0),(9,9),1000,(1,.70,.50))]
    if k=='E':
        for q_ in WL: q_.visible_transmission=False; q_.visible_glossy=False; q_.visible_camera=False
    if wet:
        S['level']=-.30; S['po']=pool(M,-.30); S['rm']=rainmat(); beads(M['water'],root,2300 if k=='E' else 1500,clear=k=='H')
    if k in 'ABD': S['pm']=puffmat()
    if k=='D':
        S['st']=[m((-7,-9,7),(0,-13.2,6),(1.0,7),420,(1,.8,.6)),m((7,-10,6),(0,-13.2,5),(1.0,7),360,(.8,.88,1))]; S['fl']=m((-26,40,90),(0,0,0),(40,40),1,(.72,.84,1)); S['ff']=m((26,-30,110),(0,0,0),(40,40),1,(.72,.84,1)); S['fl'].visible_glossy=S['ff'].visible_glossy=False; S['level']=-.30; S['po']=pool(M,-3.); S['rm']=rainmat(); S['pm2']=puffmat()
        L_=bpy.data.lights.new('g','POINT'); L_.energy=0; L_.color=(1,.50,.16); L_.shadow_soft_size=1.; o_=bpy.data.objects.new('g',L_); bpy.context.scene.collection.objects.link(o_); o_.location=(0,-3.4,2.2); o_.visible_glossy=False; S['amb']=o_
        S['sun0']=bpy.data.objects['sun'].data.energy; S['bg1']=S['bg'].default_value; w_=bpy.context.scene.world.node_tree; S['ramp']=list([x for x in w_.nodes if x.type=='VALTORGB'][0].color_ramp.elements); S['rc']=[tuple(x.color) for x in S['ramp']]; S['gl']=[x for x in w_.nodes if x.type=='VECT_MATH' and x.operation=='SCALE']; S['gc']=[tuple(x.inputs[0].default_value) for x in S['gl']]
    if k in 'HI': S['lm']=leafmat()
    if k=='H': S['fl']=m((30,60,45),(0,0,3),(20,20),1,(.72,.84,1)); S['ff']=m((-18,-26,26),(0,0,3),(16,16),1,(.72,.84,1)); S['fl'].visible_camera=S['ff'].visible_camera=False; w_=bpy.context.scene.world.node_tree; S['ramp']=list([x for x in w_.nodes if x.type=='VALTORGB'][0].color_ramp.elements); S['rc']=[tuple(x.color) for x in S['ramp']]; S['gl']=[x for x in w_.nodes if x.type=='VECT_MATH' and x.operation=='SCALE']; S['gc']=[tuple(x.inputs[0].default_value) for x in S['gl']]; S['sun0']=bpy.data.objects['sun'].data.energy
    if k=='H': m((SH[0]-4,SH[1]+3,5),(SH[0],SH[1],1.5),(1.5,4),420,(1,.88,.6))
def live(o):
    for q in (o if isinstance(o,list) else [o]):
        if q: S['live'].append(q)
def step(k,f):
    s0,s1=next((x[1],x[2]) for x in SHOTS if x[0]==k); t=(f-s0)/(s1-s0-1); M=S['M']
    shoot_cam(k,f)
    if k=='E': S['cam'].data.dof.aperture_fstop=(34-22*float(ss(296,318,f)))/100.; S['cam'].data.lens=46+36*float(glide((f-280)/40.))
    if k=='A': S['cam'].data.dof.aperture_fstop=.14
    if k=='D': S['cam'].data.lens=88-46*glide((f-148)/88.); S['cam'].data.dof.aperture_fstop=.30-.12*float(ss(146,172,f))
    for o in S['live']: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    S['live']=[]; fl=flash(f)
    if k=='E': S['po'].location.z=-1.5*(1-float(ss(262,300,f)))
    if S['root']: S['wash'].default_value={'D':.62,'E':.36+.54*float(ss(300,352,f)),'H':.90+1.05*float(ss(394,420,f))}.get(k,2.)
    if k=='H':
        fl=fl if f>=418 else 0.; cl=float(ss(392,416,f)*(1-ss(446,500,f)))   # the sky darkens for the name, strikes, then the gold light returns
        for x,c0,c1 in zip(S['ramp'],S['rc'],((.115,.075,.062),(.050,.044,.050),(.022,.026,.037),(.009,.013,.022))): x.color=[p*(1-cl)+q*cl for p,q in zip(c0[:3],c1)]+[1]
        for x,c0 in zip(S['gl'],S['gc']): x.inputs[0].default_value=[q*(1-.93*cl) for q in c0]
        bpy.data.objects['sun'].data.energy=S['sun0']*(1-.72*cl)
        S['fl'].data.energy=1+210000*fl; S['ff'].data.energy=1+9000*fl; S['bg'].default_value=S['bg0']*(1+2.6*fl); S['cardk'].default_value=W.GLOW*(1+.75*fl); S['cam'].data.dof.aperture_fstop=(11+31*float(ss(398,417,f))-24*float(ss(436,466,f)))/100.
    if 'fl' in S and k not in 'DH': S['fl'].data.energy=1+105000*fl; S['ff'].data.energy=1+13000*fl; S['bg'].default_value=S['bg0']*(1+3.2*fl); S['cardk'].default_value=W.GLOW*(1+1.1*fl); S['rainglow'].default_value=.10+.55*fl
    if 'pool' in S: S['pool'].inputs[1].default_value=(f*.035,f*.05,f*.11)
    if k=='A': live(drift(f,S['pm'],S['cam']))
    if k=='B': live(drift(f,S['pm'],S['cam'],14,.16,2.2,(-9,9,-9,-3),(1,2.4),(1,5)))
    if k=='C':
        z=DZ(f); w=.075*math.sin(f*.62)*math.exp(-t*.6); v,q=W.ico(6); r=.25*np.array([1.03+w,1.03+w,.95-2*w]); live(W.mesh('drop',v*r+[-.05,-13.2,z],q,[M['water']]))
        R=np.random.RandomState(3); P=np.stack([R.uniform(-1.6,1.6,60),R.uniform(-16,-8,60),(R.uniform(0,9,60)+.3*np.sin(f*.05+np.arange(60)))+1.5],1); live(W.grains(P,R.uniform(.004,.012,60),M['earth'],'motes',3,1))
    if k=='U': live(rain(f,S['rm'],1500,(-26,26,-26,26,66),v=130,L=2.6,rad=.014)); live(splashlets(f,M['water'],190,(-15,15,-15,15),S['level'])); live(rivulets(f,M['water'],S['root'],11))
    if k=='E':
        live(rain(f,S['rm'],1300,(-22,22,-34,44,26),L=1.6,wind=(.16,-.10))); live(splashlets(f,M['water'],240,(-8,14,-38,2),S['level'],seed=8,sc_=.42)); live(rivulets(f,M['water'],S['root'],15))
        if f<292: live(bolt(f,2,-34))
    if k=='D': takeD(f,M)
    if k=='F': live(rain(f,S['rm'],900,(-16,20,-26,30,18),seed=4)); live(splashlets(f,M['water'],230,(-7,14,-24,6),S['level'],seed=8,sc_=.40)); live(rivulets(f,M['water'],S['root'],9))
    if k=='G': live(rain(f,S['rm'],260,(-12,12,-6,5,18),rad=.009,L=1.6,seed=6)); live(rivulets(f,M['water'],S['root'],17,rate=.8))
    if k=='H':
        g=.98*e(min(1,max(0,(f-s0-2)/44.)))**.9; live(crumbs(g,M)); live(shoot(g if f<392 else 1.,S['lm'],M['water'],(.03*math.sin(f*.3) if f<392 else .03*math.sin(392*.3)*math.exp(-(f-392)/30.)+.03*math.sin((f-392)*.08))-.10*float(ss(452,520,f))*(f<522)+(f>=522)*.13*math.exp(-(f-522)/9)*math.sin((f-522)*.75-.9))); live(rain(f,S['rm'],110,(-10,12,-12,24,16),v=40,L=.7,seed=11,amount=float(1-ss(362,412,f)))); live(rivulets(f,M['water'],S['root'],5,rate=.35,side=True))
        k='I'
        if 418<=f<450: b_=bolt(f,8,47,300,top=62,w=.2,h=112,rough=.075,br=3); live(b_); setattr(b_,'visible_camera',False) if b_ else None   # the glass and pools reflect it; the sky's own bolt is the strike pass
    if k=='I' and f>=399:
        # the last drip: hangs from the leaf, lets go, the leaf springs back, the drop lands
        global TIP
        d0,d1=522,531; v,q_=W.ico(3); lv=next(o for o in S['live'] if o.name.startswith('leaves')); m_=lv.data; c=np.empty(len(m_.vertices)*3,np.float32); m_.vertices.foreach_get('co',c); c=np.array([lv.matrix_world@Vector(p) for p in c.reshape(-1,3)[[33*25+12,34*25+33*25+12]]]); tp=c[c[:,0].argmin()]
        if f<d0: g=ss(420,520,f); TIP=tp; live(W.mesh('drip',v*np.array([.15,.15,.15+.05*g])*(.45+.55*g)+tp+[0,0,-.10*g],q_,[M['water']]))
        else:
            if TIP is None: TIP=tp
            gz=float(GH(np.array([TIP[0]]),np.array([TIP[1]]))[0]); u=(f-d0)/(d1-d0)
            if f<d1: live(W.mesh('drip',v*np.array([.135,.135,.175])+[TIP[0],TIP[1],TIP[2]-.12+(gz-TIP[2]+.12)*u*u],q_,[M['water']]))
            elif f<d1+14: vx=C.VX; C.VX=.026; v,q_=C.water(.0012+.0017*(f-d1)); C.VX=vx; g=f-d1; live(W.mesh('drip',v*[.42,.42,.55*(1 if g<8 else (14-g)/7)]+[TIP[0],TIP[1],gz-.01],q_,[M['water']]))
TIP=None
cur=None
for f in fr:
    p=f'{a.out}/{a.take+"_" if a.take else ""}{f:04d}.exr'
    if os.path.exists(p): continue
    k=shot(f)[0]; t0=time.time()
    if k!=cur: begin(k); cur=k
    step(k,f); strikepass(f,int(os.environ.get('SEED','4'))) if a.take=='S' else None; bpy.context.scene.render.filepath=p; b=time.time()-t0; bpy.ops.render.render(write_still=True); print(f'FRAME {f} {k} build {b:.0f}s total {time.time()-t0:.0f}s',flush=True)
