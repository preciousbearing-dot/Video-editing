"""splash.py --frames 0-59 [--list 3,20] [--scale 50] [--samples 24] [--out dir] [--every 0/2]
One raindrop falls (bottle upside down inside it), hits the dust, throws a crown. Water is a distance field rebuilt every frame."""
import sys,os,time,math,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, world as W
from world import fbm,ss
from mathutils import Vector
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter1d
a=argparse.ArgumentParser(); a.add_argument('--frames',default='0-59'); a.add_argument('--list'); a.add_argument('--scale',type=int,default=50); a.add_argument('--samples',type=int,default=24); a.add_argument('--out',default='out'); a.add_argument('--every',default='0/1'); a=a.parse_args()
FPS=24; HIT=14; IX,IY=-.35,-10.5; G=3.3; RD=.44; VF=10.5
fr=[int(x) for x in a.list.split(',')] if a.list else list(range(int(a.frames.split('-')[0]),int(a.frames.split('-')[1])+1)); i,n=map(int,a.every.split('/')); fr=fr[i::n]; os.makedirs(a.out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); W.setup(a.samples,a.scale); bpy.context.scene.cycles.transparent_max_bounces=160; bpy.context.scene.render.use_persistent_data=True; M=W.materials(); W.sky()
# earth gets a wet patch that grows with time, done in the shader so the heavy ground mesh never changes
nt=M['earth'].node_tree; N=nt.nodes; L=nt.links
geo=N.new('ShaderNodeNewGeometry'); ds=N.new('ShaderNodeVectorMath'); ds.operation='DISTANCE'; L.new(geo.outputs['Position'],ds.inputs[0]); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=6; L.new(geo.outputs['Position'],no.inputs['Vector']); WR=N.new('ShaderNodeValue'); WR.outputs[0].default_value=-9
def mth(op,x,y): m=N.new('ShaderNodeMath'); m.operation=op; [L.new(q,m.inputs[k]) if hasattr(q,'links') else setattr(m.inputs[k],'default_value',q) for k,q in enumerate((x,y))]; return m.outputs[0]
wet=N.new('ShaderNodeMapRange'); wet.inputs['From Min'].default_value=0; wet.inputs['From Max'].default_value=.28; L.new(mth('SUBTRACT',mth('ADD',WR.outputs[0],mth('MULTIPLY',no.outputs[0],1.1)),ds.outputs['Value']),wet.inputs['Value'])
for l in [l for l in L if l.from_node.type=='ATTRIBUTE' and l.from_node.attribute_name=='wet']: t=l.to_socket; L.remove(l); L.new(wet.outputs[0],t)
Z0=float(W.height(np.array([IX]),np.array([IY]))[0][0]); 
def dish(x,y,h,w):
    x=np.asarray(x); y=np.asarray(y)
    r=np.hypot(x-IX,(y-IY)*np.where(y<IY,.42,1)); k=1-ss(1.6,3.4,r+.5*fbm(x,y,3,3)); return h*(1-k)+k*(Z0+.03*fbm(x*3,y*3,4,2)-.05*(1-ss(.2,1.4,r))),w
_h=W.height
def H2(x,y,extra=None):
    h,c=_h(x,y); r=np.hypot(x-IX,(y-IY)*np.where(y<IY,.42,1)); k=1-ss(1.6,3.4,r); return h,c*(1-k)
W.height=H2; ds.inputs[1].default_value=(IX,IY,Z0)
W.ground(M['earth'],dish); W.scatter(M['earth'],extra=dish,calm=lambda x,y:1-ss(2.,4.,np.hypot(x-IX,(y-IY)*np.where(y<IY,.35,1)))); W.bottle([M[k] for k in('glass','ls','lt','air','clay','brass')])
W.area((14,9,9),(0,0,4),(3,14),9000,(1,.72,.45)); W.area((-13,-16,12),(0,0,4),(12,12),2600,(.75,.82,1)); W.area((IX-7,IY+3,5),(IX,IY,Z0+1),(1.0,6),520,(1,.8,.6)); W.area((IX+7,IY+2,4),(IX,IY,Z0+1),(1.0,6),420,(.8,.88,1))
CAM=Vector((-.9,-35.5,Z0+4.6)); cam=W.camera(CAM,(.12,0,Z0+3.35),80,(IX,IY,Z0+1),13)
# ---------- crown, in local cm around the impact point
R0=np.random.RandomState(21); NF=17; FA=(np.arange(NF)+R0.uniform(-.3,.3,NF))*2*np.pi/NF; FS=R0.uniform(.55,1.25,NF); PT=R0.uniform(.42,.95,NF)
NP=2048; PH=np.linspace(-np.pi,np.pi,NP,endpoint=False); wr=lambda d:(d+np.pi)%(2*np.pi)-np.pi
FP=sum(FS[i]*np.exp(-(wr(PH-FA[i])/.085)**2) for i in range(NF)); LN=gaussian_filter1d(R0.randn(NP),70,mode='wrap'); LN/=abs(LN).max(); LM=gaussian_filter1d(R0.randn(NP),24,mode='wrap'); LM/=abs(LM).max()
VX=.025; gx=np.arange(-3.1,3.1,VX,dtype=np.float32); gz=np.arange(-.3,4.7,VX,dtype=np.float32); X,Y=np.meshgrid(gx,gx,indexing='ij'); RH=np.hypot(X,Y)[...,None]; PI=(((np.arctan2(Y,X)+np.pi)/(2*np.pi)*NP).astype(int)%NP); ZZ=gz[None,None]
def smin(a,b,k): h=np.maximum(k-abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
crownH=lambda u:2.75*(u/.72)*np.exp(1-u/.72)*(1-.25*ss(1.2,2.0,u)); crownR=lambda u:.32+1.25*(1-np.exp(-u*2.5))
def rimpt(i,u):
    k=int((FA[i]+np.pi)/(2*np.pi)*NP)%NP; h=crownH(u)*(1+.09*LN[k]+.13*FP[k]); R=crownR(u); rb=.80*R; r=(rb+(.50*R)*1.0)*(1+.04*LN[k]); return r,h
def water(u):
    H=max(crownH(u),.02); R=crownR(u); hp=(H*(1+.09*LN+.13*FP)).astype(np.float32); HP=hp[PI][...,None]; LNg=LN[PI][...,None].astype(np.float32); q=np.clip(ZZ/HP,0,1); rs=(.80*R+.50*R*q**1.7)*(1+.04*LNg+.018*LM[PI][...,None].astype(np.float32)*q); rs=rs+.012*np.sin(ZZ*9-u*14+3*LNg)*(1-q)
    slope=.85*R*q**.7/HP; th=(.030+.055*(1-q)**3); d=abs(RH-rs)/np.sqrt(1+slope**2)-th; d=np.maximum(d,ZZ-HP)
    fpg=np.minimum(FP[PI][...,None],1.3).astype(np.float32); rt=.80*R+.50*R; rt=rt*(1+.04*LNg+.018*LM[PI][...,None].astype(np.float32)); rim=np.sqrt((RH-rt)**2+(ZZ-HP)**2)-(.045+.040*fpg)*min(1,u*6+.2); d=smin(d,rim.astype(np.float32),.07)
    pool=np.maximum(ZZ-(.05+.018*np.cos(RH*9-u*18)*np.exp(-RH*.6)),RH-R*.92*(1+.05*LNg)); d=smin(d,pool.astype(np.float32),.16)
    def ball(c,r,k,c2=None,r2=None):
        lo=[max(0,int((min(c[j],(c2 or c)[j])-r-.25-(gx[0] if j<2 else gz[0]))/VX)) for j in range(3)]; hi=[int((max(c[j],(c2 or c)[j])+r+.25-(gx[0] if j<2 else gz[0]))/VX)+1 for j in range(3)]; s=tuple(slice(l,max(l+1,h)) for l,h in zip(lo,hi)); xx=gx[s[0]][:,None,None]; yy=gx[s[1]][None,:,None]; zz=gz[s[2]][None,None]
        if 0 in(xx.size,yy.size,zz.size): return
        if c2 is None: e=np.sqrt((xx-c[0])**2+(yy-c[1])**2+(zz-c[2])**2)-r
        else:
            v=np.subtract(c2,c); t=np.clip(((xx-c[0])*v[0]+(yy-c[1])*v[1]+(zz-c[2])*v[2])/(v@v+1e-9),0,1); e=np.sqrt((xx-c[0]-t*v[0])**2+(yy-c[1]-t*v[1])**2+(zz-c[2]-t*v[2])**2)-(r*(1-t)+r2*t)
        d[s]=smin(d[s],e.astype(np.float32),k)
    if u<.12: ball((0,0,RD-VF*u*.55),RD,.12)
    for i in range(NF):
        r,h=rimpt(i,u); g=min(1,u*3)*FS[i]; ln=.52*g*(1 if u<PT[i] else max(.12,1-(u-PT[i])*3.2)); up=.62-.75*ss(.7,1.7,u); c=(r*math.cos(FA[i]),r*math.sin(FA[i]),h); t=(c[0]+ln*.7*math.cos(FA[i]),c[1]+ln*.7*math.sin(FA[i]),h+ln*up)
        ball(c,.068,.09,t,.036+.012*FS[i]); 
        if u<PT[i]: ball(t,(.055+.045*FS[i])*min(1,u*4),.05)
    j=ss(1.0,1.9,u)
    if j>0: tp=3.1*j*(1-.12*j); ball((0,0,-.1),.34,.35,(.03,.02,tp),.075); ball((.03,.02,tp+.02),.145,.07)
    d[:,:,0]=1; v,f,_,_=marching_cubes(d,0,spacing=(VX,)*3); v+=np.array([gx[0],gx[0],gz[0]]); return v+np.array([IX,IY,Z0]),f[:,::-1]
# free droplets: finger tips after they pinch off, plus fine spray
DR=[]
for i in range(NF):
    r,h=rimpt(i,PT[i]); ln=.52*FS[i]*min(1,PT[i]*3); up=.62-.75*float(ss(.7,1.7,PT[i])); c=np.array([(r+.7*ln)*math.cos(FA[i]),(r+.7*ln)*math.sin(FA[i]),h+ln*up]); o=np.array([math.cos(FA[i]),math.sin(FA[i]),0]); DR.append((PT[i],c,o*R0.uniform(.5,.95)+[0,0,R0.uniform(.7,1.7)*(1.15-PT[i]*.6)],.055+.045*FS[i]))
for i in range(95):
    u0=R0.uniform(.04,.8)**1.2; k=R0.uniform(-np.pi,np.pi); r=crownR(u0)*1.3; h=crownH(u0); o=np.array([math.cos(k),math.sin(k),0]); DR.append((u0,o*r+[0,0,h],o*R0.uniform(.5,2.2)+[0,0,R0.uniform(.6,2.9)],R0.uniform(.012,.05)))
SV,SF=W.ico(3)
def droplets(u):
    V=[];F=[];k=0
    for u0,c,v,r in DR:
        g=u-u0
        if g<0: continue
        p=c+v*g-np.array([0,0,.5*G*g*g])
        if p[2]<0: continue
        w=.14*math.exp(-g*1.5)*math.sin(g*16+r*90); V.append(SV*r*np.array([1-w/2,1-w/2,1+w])+p+[IX,IY,Z0]); F.append(SF+k*len(SV)); k+=1
    return (np.concatenate(V),np.concatenate(F)) if V else None
# jumping dust: grains in a ring, launched as the shock reaches them, and soft lit puffs
RG=np.random.RandomState(5); ng=7000; gr=.7+6.0*RG.rand(ng)**1.1; ga=RG.uniform(0,6.283,ng); gs=np.minimum(.013+.024*RG.pareto(3,ng),.13); gv=(4.3*np.exp(-gr/2.3)+.35)*RG.uniform(.15,1.25,ng); go=RG.uniform(.2,1.1,ng)*np.exp(-gr/5); gu=.035*gr
def dust(u):
    g=np.maximum(u-gu,0); T=2*gv/G; g=np.minimum(g,T); r=gr+go*g; x=IX+r*np.cos(ga); y=IY+r*np.sin(ga); return np.stack([x,y,GH+gs*.4+np.maximum(gv*g-.5*G*g*g,0)],1)
GH=None; _x=IX+gr*np.cos(ga); _y=IY+gr*np.sin(ga); hh,cc=W.height(_x,_y); GH=dish(_x,_y,hh,0*hh)[0]
def puffmat():
    t=W.NT('puff'); d=t.n('BsdfDiffuse'); d.inputs[0].default_value=(.36,.115,.05,1); tl=t.n('BsdfTranslucent'); tl.inputs[0].default_value=(.50,.17,.075,1); m=t.n('MixShader'); m.inputs[0].default_value=.65; t.l(d.outputs[0],m.inputs[1]); t.l(tl.outputs[0],m.inputs[2]); tr=t.n('BsdfTransparent'); o=t.n('MixShader'); t.l(tr.outputs[0],o.inputs[1]); t.l(m.outputs[0],o.inputs[2]); at=t.n('Attribute',attribute_name='al'); u=t.n('Attribute',attribute_name='rad'); g=t.n('NewGeometry'); n=t.n('TexNoise'); t.set(n,Scale=1.5,Detail=7.,Roughness=.6); t.l(g.outputs['Position'],n.inputs['Vector']); r=t.n('MapRange'); r.interpolation_type='SMOOTHSTEP'; t.set(r,From_Min=1.,From_Max=0.); t.l(u.outputs['Fac'],r.inputs['Value']); c=t.n('MapRange'); t.set(c,From_Min=.36,From_Max=.68); t.l(n.outputs[0],c.inputs['Value']); p=t.n('Math',operation='MULTIPLY'); t.l(r.outputs[0],p.inputs[0]); t.l(c.outputs[0],p.inputs[1]); q=t.n('Math',operation='MULTIPLY'); t.l(p.outputs[0],q.inputs[0]); t.l(at.outputs['Fac'],q.inputs[1]); t.l(q.outputs[0],o.inputs[0]); t.l(o.outputs[0],t.out.inputs[0]); return t.m
PM=puffmat(); np_=120; pa=RG.uniform(0,6.283,np_); pr=RG.uniform(1.4,2.4,np_); pv=RG.uniform(1.3,3.4,np_); pz=RG.uniform(.15,1.7,np_); ps=RG.uniform(.6,1.25,np_); pk=RG.uniform(.4,1,np_)
CR=cam.rotation_euler.to_matrix(); RX=np.array(CR@Vector((1,0,0))); RY=np.array(CR@Vector((0,1,0))); ring=np.linspace(0,2*np.pi,20,endpoint=False); q_=np.array([[0,0]]+[[math.cos(t),math.sin(t)] for t in ring]); rr_=np.array([0]+[1]*20)
def puffs(u):
    if u<=.02: return None
    e=1-np.exp(-u*2.2); r=pr+pv*e/1.1; sz=ps*(.35+1.35*e); z=Z0+pz*e*1.1+sz*.30; al=.40*pk*(1-.72*ss(.25,-.5,np.sin(pa)))*ss(.0,.12,u)*np.exp(-u*.85); P=np.stack([IX+r*np.cos(pa),IY+r*np.sin(pa),z],1); V=P[:,None]+sz[:,None,None]*(q_[None,:,:1]*RX+q_[None,:,1:]*RY); f=np.array([[0,k+1,(k+1)%20+1] for k in range(20)]); return V.reshape(-1,3),(f[None]+(np.arange(np_)*21)[:,None,None]).reshape(-1,3),np.repeat(al,21),np.tile(rr_,np_)
live=[]
for f in fr:
    p=f'{a.out}/{f:04d}.exr'
    if os.path.exists(p): continue
    t0=time.time()
    for o in live: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    live=[]; u=(f-HIT)/FPS; WR.outputs[0].default_value=-9 if u<0 else -.35+crownR(u)*1.0+.25*u
    if u<0:
        w=.05*math.sin(f*1.1); live.append(W.mesh('drop',W.ico(5)[0]*RD*np.array([1.03+w,1.03+w,.95-w])+[IX,IY,Z0+RD-VF*u],W.ico(5)[1],[M['water']]))
    else:
        v,F=water(max(u,.012)); live.append(W.mesh('water',v,F,[M['water']])); d=droplets(u)
        if d: live.append(W.mesh('drops',*d,[M['water']]))
        z=puffs(u)
        if z: o=W.mesh('puff',z[0],z[1],[PM],attrs={'al':z[2],'rad':z[3]}); o.visible_shadow=False; o.visible_diffuse=False; live.append(o)
    live.append(W.grains(dust(u),gs,M['earth'],'jump',2,1))
    s=u if u>0 else 0; k=.05*math.exp(-s*5)*(u>=0); cam.location=CAM+Vector((k*math.sin(f*2.6)+.004*f,.012*f,k*math.cos(f*3.1)))
    bpy.context.scene.render.filepath=p; b=time.time()-t0; bpy.ops.render.render(write_still=True); print(f'FRAME {f} build {b:.0f}s total {time.time()-t0:.0f}s',flush=True)
