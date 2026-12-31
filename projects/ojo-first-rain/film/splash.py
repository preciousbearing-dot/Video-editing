"""splash.py --frames 0-65 [--list 3,20] [--scale 50] [--samples 24] [--out dir] [--every 0/2]
One raindrop falls (bottle upside down inside it), hits the dust, throws a crown. Water is a distance field rebuilt every frame."""
import sys,os,time,math,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, world as W
from world import fbm,ss
from mathutils import Vector,Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter1d
a=argparse.ArgumentParser(); a.add_argument('--frames',default='0-65'); a.add_argument('--list'); a.add_argument('--scale',type=int,default=50); a.add_argument('--samples',type=int,default=24); a.add_argument('--out',default='out'); a.add_argument('--every',default='0/1'); a.add_argument('--step',type=int,default=1); a.add_argument('--film',action='store_true'); a=a.parse_args()
FPS=24; HIT=16; IX,IY=-.05,-13.2; G=981.; RD=.25
fr=[int(x) for x in a.list.split(',')] if a.list else list(range(int(a.frames.split('-')[0]),int(a.frames.split('-')[1])+1,a.step)); i,n=map(int,a.every.split('/')); fr=fr[i::n]; os.makedirs(a.out,exist_ok=True)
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
    r=np.hypot(x-IX,(y-IY)*np.where(y<IY,.42,1)); k=1-ss(1.6,3.4,r+.5*fbm(x,y,3,3)); return h*(1-k)+k*(Z0+.022*fbm(x*3,y*3,4,2)-.03*(1-ss(.2,1.4,r))),w
_h=W.height
def H2(x,y,extra=None):
    h,c=_h(x,y); r=np.hypot(x-IX,(y-IY)*np.where(y<IY,.42,1)); k=1-ss(1.6,3.4,r); return h,c*(1-k)
W.height=H2; ds.inputs[1].default_value=(IX,IY,Z0)
W.ground(M['earth'],dish); W.scatter(M['earth'],extra=dish,calm=lambda x,y:1-ss(2.,4.,np.hypot(x-IX,(y-IY)*np.where(y<IY,.35,1)))); W.bottle([M[k] for k in('glass','ls','lt','air','clay','brass')])
W.area((14,9,9),(0,0,4),(3,14),9000,(1,.72,.45)); W.area((-13,-16,12),(0,0,4),(12,12),2600,(.75,.82,1)); W.area((IX-7,IY+3,5),(IX,IY,Z0+1),(1.0,6),520,(1,.8,.6)); W.area((IX+7,IY+2,4),(IX,IY,Z0+1),(1.0,6),420,(.8,.88,1))
CAM=Vector((-.9,-35.5,Z0+5.6)); cam=W.camera(CAM,(.12,0,Z0+3.0),77,(IX,IY-.6,Z0+1),19)
# ---------- water: crown.py, real physics. screen time u -> real time: about 75x slow motion, easing to 38x as it settles
import crown as C
SL=lambda u:np.interp(u,[-3,-.08,.10,1.15,1.7,2.6],[95,95,90,88,84,80])
_u=np.arange(-3,2.6,1/960); _t=np.cumsum(1/SL(_u))/960; _t-=np.interp(0,_u,_t); real=lambda u:float(np.interp(u,_u,_t))
SV,SF=W.ico(3)
def droplets(t):
    V=[];F=[];k=0
    for p,r,w in C.droplets(t): V.append(SV*r*np.array([1-w/2,1-w/2,1+w])+p+[IX,IY,Z0]); F.append(SF+k*len(SV)); k+=1
    return (np.concatenate(V),np.concatenate(F)) if V else None
# jumping dust: grains in a ring, launched as the shock reaches them, and soft lit puffs
RG=np.random.RandomState(5); ng=7000; gr=.55+4.6*RG.rand(ng)**1.25; ga=RG.uniform(0,6.283,ng); gs=np.minimum(.013+.024*RG.pareto(3,ng),.13); gv=62*(np.exp(-gr/1.5)+.05)*RG.uniform(.15,1.25,ng); go=RG.uniform(8,46,ng)*np.exp(-gr/2.5); gu=.0011*gr
def dust(u):
    g=np.maximum(u-gu,0); T=2*gv/G; g=np.minimum(g,T); r=gr+go*g; x=IX+r*np.cos(ga); y=IY+r*np.sin(ga); return np.stack([x,y,GH+gs*.4+np.maximum(gv*g-.5*G*g*g,0)],1)
GH=None; _x=IX+gr*np.cos(ga); _y=IY+gr*np.sin(ga); hh,cc=W.height(_x,_y); GH=dish(_x,_y,hh,0*hh)[0]
def puffmat():
    t=W.NT('puff'); d=t.n('BsdfDiffuse'); d.inputs[0].default_value=(.36,.115,.05,1); tl=t.n('BsdfTranslucent'); tl.inputs[0].default_value=(.50,.17,.075,1); m=t.n('MixShader'); m.inputs[0].default_value=.65; t.l(d.outputs[0],m.inputs[1]); t.l(tl.outputs[0],m.inputs[2]); tr=t.n('BsdfTransparent'); o=t.n('MixShader'); t.l(tr.outputs[0],o.inputs[1]); t.l(m.outputs[0],o.inputs[2]); at=t.n('Attribute',attribute_name='al'); u=t.n('Attribute',attribute_name='rad'); g=t.n('NewGeometry'); n=t.n('TexNoise'); t.set(n,Scale=1.5,Detail=7.,Roughness=.6); t.l(g.outputs['Position'],n.inputs['Vector']); r=t.n('MapRange'); r.interpolation_type='SMOOTHSTEP'; t.set(r,From_Min=1.,From_Max=0.); t.l(u.outputs['Fac'],r.inputs['Value']); c=t.n('MapRange'); t.set(c,From_Min=.36,From_Max=.68); t.l(n.outputs[0],c.inputs['Value']); p=t.n('Math',operation='MULTIPLY'); t.l(r.outputs[0],p.inputs[0]); t.l(c.outputs[0],p.inputs[1]); q=t.n('Math',operation='MULTIPLY'); t.l(p.outputs[0],q.inputs[0]); t.l(at.outputs['Fac'],q.inputs[1]); t.l(q.outputs[0],o.inputs[0]); t.l(o.outputs[0],t.out.inputs[0]); return t.m
PM=puffmat(); np_=120; pa=RG.uniform(0,6.283,np_); pr=RG.uniform(1.4,2.4,np_); pv=RG.uniform(1.3,3.4,np_); pz=RG.uniform(.15,1.7,np_); ps=RG.uniform(.6,1.25,np_); pk=RG.uniform(.4,1,np_)
CR=cam.rotation_euler.to_matrix(); RX=np.array(CR@Vector((1,0,0))); RY=np.array(CR@Vector((0,1,0))); ring=np.linspace(0,2*np.pi,20,endpoint=False); q_=np.array([[0,0]]+[[math.cos(t),math.sin(t)] for t in ring]); rr_=np.array([0]+[1]*20)
def puffs(u):
    if u<=.02: return None
    e=1-np.exp(-u*2.2); r=pr+pv*e/1.1; sz=ps*(.35+1.35*e); z=Z0+pz*e*1.1+sz*.30; al=.52*pk*(1-.72*ss(.25,-.5,np.sin(pa)))*ss(.0,.12,u)*np.exp(-u*.85); P=np.stack([IX+r*np.cos(pa),IY+r*np.sin(pa),z],1); V=P[:,None]+sz[:,None,None]*(q_[None,:,:1]*RX+q_[None,:,1:]*RY); f=np.array([[0,k+1,(k+1)%20+1] for k in range(20)]); return V.reshape(-1,3),(f[None]+(np.arange(np_)*21)[:,None,None]).reshape(-1,3),np.repeat(al,21),np.tile(rr_,np_)
live=[]
# one unbroken take, film frames 101-201: beside the falling drop, easing back as it falls, there when it lands
_s=np.array([.26-.215*float(ss(7,30,x)) for x in np.arange(0,80,.25)]); _S=np.concatenate([[0],np.cumsum(_s)*.25])
def dropz(g): return Z0+RD+float(np.interp(max(0,168-g),np.arange(len(_S))*.25,_S))
gl=lambda x:(lambda u:u*u*u*(u*(u*6-15)+10))(min(1.,max(0.,x)))
def pose(g):
    w=gl((g-120)/54.); d=5.35*(27.5/5.35)**w*(1-.10*gl((g-166)/50.)); z=dropz(g); tz=z*(1-w)+(Z0+3.75-.35*gl((g-166)/50.))*w; tgt=Vector((IX+(.13-IX)*w,IY,tz)); return Vector((tgt.x-.30-.75*w+.010*(g-101),IY-d,tz+.05*(1-w)+2.0*w)),tgt,0
def filmcam(g):
    global RX,RY
    cam.animation_data_clear(); cam.rotation_mode='QUATERNION'; top=False; cam.data.lens=88; cam.data.dof.aperture_fstop=.27-.08*gl((g-125)/45.)
    for i_ in (0,2,1):
        z=g+i_-1; z=max(z,186) if top else z; p_,t_,r_=pose(z); cam.location=p_; cam.rotation_quaternion=(t_-p_).to_track_quat('-Z','Y')@Matrix.Rotation(r_,4,'Z').to_quaternion(); cam.keyframe_insert('location',frame=i_); cam.keyframe_insert('rotation_quaternion',frame=i_)
        if i_==1: cam.data.dof.focus_distance=(Vector((IX,IY-.22-.55*gl((g-150)/25.),min(dropz(g),dropz(g)) if g<168 else Z0+.9))-p_).length
    bpy.context.scene.frame_set(1); bpy.context.scene.render.use_motion_blur=True; bpy.context.scene.render.motion_blur_shutter=.4
for f in fr:
    p=f'{a.out}/{f:04d}.exr'
    if a.film:
        F_=f; f=F_-152; m_=cam.matrix_world
        if False: _v=Vector((IX,IY+1.5,Z0+.55))-Vector((IX+.9,IY-9.2,Z0+10.3)); _q=_v.to_track_quat('-Z','Y').to_matrix(); RX=np.array(_q@Vector((1,0,0))); RY=np.array(_q@Vector((0,1,0)))
    if os.path.exists(p): continue
    t0=time.time()
    for o in live: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    live=[]; u=(f-HIT)/FPS; t=real(u); WR.outputs[0].default_value=-9 if u<0 else -.42+float(C.base(t))
    if u<0:
        o=W.mesh('drop',W.ico(5)[0]*RD*np.array([1.03,1.03,.95]),W.ico(5)[1],[M['water']]); live.append(o)
        if a.film: ws=.055*math.sin(F_*.62)*math.exp(-(F_-101)/70.); o.scale=(1+ws,1+ws,1-2*ws)
        for q in (0,1,2): o.location=(IX,IY,dropz(F_+q-1)) if a.film else (IX,IY,Z0+RD-C.V*real(min(0,u+(q-1)/FPS))); o.keyframe_insert('location',frame=q)
        bpy.context.scene.frame_set(1)
    else:
        v,F=C.water(max(t,2e-4)); live.append(W.mesh('water',v+[IX,IY,Z0],F,[M['water']])); d=droplets(t)
        if d: live.append(W.mesh('drops',*d,[M['water']]))
        z=puffs(u)
        if z: o=W.mesh('puff',z[0],z[1],[PM],attrs={'al':z[2],'rad':z[3]}); o.visible_shadow=False; o.visible_diffuse=False; live.append(o)
    bpy.context.scene.render.use_motion_blur=u<0; bpy.context.scene.render.motion_blur_shutter=.28
    live.append(W.grains(dust(max(t,0)),gs,M['earth'],'jump',2,1))
    s=u if u>0 else 0; k=.05*math.exp(-s*5)*(u>=0)
    if a.film: filmcam(F_)
    else: cam.location=CAM+Vector((k*math.sin(f*2.6)+.004*f,.012*f,k*math.cos(f*3.1)))
    bpy.context.scene.render.filepath=p; b=time.time()-t0; bpy.ops.render.render(write_still=True); print(f'FRAME {F_ if a.film else f} build {b:.0f}s total {time.time()-t0:.0f}s',flush=True)
