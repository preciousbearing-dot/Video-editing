"""render.py --frames 0-47 | --list 3,60 [--scale 50] [--samples 48] [--out dir]   -> one HDR .exr per frame (colour + depth)"""
import bpy, sys, os, math, argparse, random, time
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix, Euler, Quaternion
import world2 as V, keke, damage, heli, street, wind as AIR, geo as G, importlib
X=importlib.import_module(os.environ.get('SHOTS','shots'))
from world2 import W
a=argparse.ArgumentParser(); a.add_argument('--frames'); a.add_argument('--list'); a.add_argument('--scale',type=int,default=100); a.add_argument('--samples',type=int,default=48); a.add_argument('--out',default='out'); a.add_argument('--every',default='0/1'); a.add_argument('--hide',default=''); a=a.parse_args()
a.out=os.path.abspath(a.out)   # Blender on Windows sends relative paths to the root of the drive
fr=[int(x) for x in a.list.split(',')] if a.list else list(range(int(a.frames.split('-')[0]),int(a.frames.split('-')[1])+1)) if a.frames else list(range(X.TOTAL))
i,n=map(int,a.every.split('/')); fr=fr[i::n]; os.makedirs(a.out,exist_ok=True); fr=[f for f in fr if not os.path.exists(f'{a.out}/{f:04d}.exr')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; V.materials2(); W.load_car()
C={}
for n in ('oshodi','bridge','cars','fx','cock','heli'): C[n]=bpy.data.collections.new(n); sc.collection.children.link(C[n])
if os.environ.get('NEE','0')=='1':     # lamps, bulbs and boards are aimed at directly: far steadier shine on wet ground
    for n_ in ('lampO','lampW','wbulb','ad1','ad2','bulb','lens'): 
        if n_ in W.M: W.M[n_].cycles.emission_sampling='FRONT'
need={q['world'] for q in X.S if any(q['f0']<=f<q['f0']+q['n'] for f in fr)}; T0=time.time()   # only build what this job needs
CARS={k:W.Car('cop' if k.startswith('cop') else k,C['cars']) for k in sorted({n for q in X.S if any(q['f0']<=f<q['f0']+q['n'] for f in fr) for n in q['cars']}|{'hero'})}
for k_,lv in (('hero',(1,2)),('cop1',(1,))):
    if k_ in CARS: damage.install(CARS[k_],lv,C['cars'])
if 'oshodi' in need: V.oshodi(C['oshodi'],C['cars'])
if 'bridge' in need: V.bridge(C['bridge'])
HP=heli.helicopter(C['heli']); HELI,ROTOR=HP['root'],HP['rotor']; BEAM,BL=V.beam(C['fx']); COCK,STEER=V.cockpit(C['cock']) if any(q.get('cockpit') and any(q['f0']<=f<q['f0']+q['n'] for f in fr) for q in X.S) else (None,None)
SKID=[]; STR=None; DRV=street.Driver(C['cock']) if COCK and os.environ.get('HANDS','1')=='1' else None; C['street']=bpy.data.collections.new('street'); sc.collection.children.link(C['street'])
if any(q.get('street') and any(q['f0']<=f<q['f0']+q['n'] for f in fr) for q in X.S): STR=street.Street(C['street'])
if 'bridge' in need:
    dry=W.mat('dry',(.002,.002,.002),.9,bump=.3,scale=9)
    for i in range(30):
        b=W.MB(); s1=X.C-1.3-i*.8; s0=s1-.8
        for q in (-.88,.88): x=lambda s:.4+q+.05*math.sin(s*.5); b.quad(G.B(s0,x(s0)-.21,.012),G.B(s0,x(s0)+.21,.012),G.B(s1,x(s1)+.21,.012),G.B(s1,x(s1)-.21,.012),dry)
        SKID.append((s1,b.obj('skid',C['fx'])))
print('built in',round(time.time()-T0,1),'s, faces',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),flush=True)
def pool(n,mk):
    o0=mk(); L=[o0]+[bpy.data.objects.new('p',o0.data) for _ in range(n-1)]; [C['fx'].objects.link(o) for o in L[1:]]; return L
def puffmesh():
    b=W.MB(); b.quad((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),W.M['puff']); return b.obj('puff',C['fx'])
PM=[]
for k in range(4):
    b=W.MB(); u=(k%2)/2; v=(k//2)/2; b.quad((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),W.M['puff'],((u,v),(u+.5,v),(u+.5,v+.5),(u,v+.5))); o=b.obj('puff',C['fx']); PM.append(o.data); bpy.data.objects.remove(o)
PUFF=[bpy.data.objects.new('p',PM[k%4]) for k in range(620)]; [C['fx'].objects.link(o) for o in PUFF]
for o in PUFF: o.visible_shadow=False; o.visible_diffuse=False
def ico(m,r):
    b=W.MB(); b.cyl((0,0,-r),(0,0,r),r*.8,r*.5,m,5); return b.obj('d',C['fx'])
DROP=pool(2600,lambda:ico(W.M['drop'],.015)); SPARK=pool(430,lambda:ico(W.M['spark'],.022))
BN=W.light('AREA',(0,0,-60),0,(.85,.93,1),size=2.2,col_=C['fx']); BN.visible_camera=False; BN.visible_glossy=False; SUN=W.light('SUN',(0,0,50),.085,(.62,.75,1),(math.radians(28),math.radians(18),0),size=.3); CHIP=[]
for k in range(40):
    b=W.MB(); R_=random.Random(k); a_=[R_.uniform(.02,.11) for _ in range(3)]; b.box(-a_[0],-a_[1],-.012,a_[0],a_[1],.012,W.M[R_.choice(['black','black','redw','whitew','glassd','dark'])]); o=b.obj('chip',C['fx']); o.hide_render=True; CHIP.append(o)
SL=W.light('POINT',(0,0,-50),0,(1,.5,.15),size=.2,col_=C['fx'])
# sky: dark blue above, sodium glow near the horizon, faint cloud
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; Lk=w.node_tree.links; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); sep=N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'],sep.inputs[0]); rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.0; e[0].color=(.060,.030,.016,1); e[1].position=.50; e[1].color=(.0012,.0028,.0085,1); m=e.new(.13); m.color=(.012,.010,.016,1); Lk.new(sep.outputs[2],rp.inputs[0])
nt=N.new('ShaderNodeTexNoise'); nt.inputs['Scale'].default_value=3; nt.inputs['Detail'].default_value=7; Lk.new(tc.outputs['Generated'],nt.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); Lk.new(nt.outputs['Fac'],mr.inputs['Value']); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.55; mr.inputs['To Max'].default_value=1.9; vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; Lk.new(rp.outputs[0],vm.inputs[0]); Lk.new(mr.outputs[0],vm.inputs['Scale']); Lk.new(vm.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.dof.use_dof=True; cd.clip_end=9000; cd.clip_start=.03
r=sc.render; r.engine='CYCLES'; cy=sc.cycles; cy.samples=a.samples; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_prefilter='ACCURATE'; cy.max_bounces=4; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transmission_bounces=2; cy.transparent_max_bounces=128; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=0; cy.blur_glossy=.4; cy.use_light_tree=os.environ.get('TREE','1')=='1'; cy.sample_clamp_direct=float(os.environ.get('CLD','15')); cy.use_adaptive_sampling=os.environ.get('AD','1')=='1'
r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=a.scale; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=bool(int(os.environ.get('PERSIST','0'))); r.fps=24
vl=sc.view_layers[0]; av=vl.aovs.add(); av.name='puff'; av.type='VALUE'; pt_=W.M['puff'].node_tree; ao=pt_.nodes.new('ShaderNodeOutputAOV'); ao.aov_name='puff'; pt_.links.new(next(l.from_socket for l in pt_.links if l.to_node.type=='MIX_SHADER' and l.to_socket==l.to_node.inputs[0]),ao.inputs['Value']); vl.use_pass_z=True; vl.use_pass_mist=True; w.mist_settings.start=0; w.mist_settings.depth=4000; w.mist_settings.falloff='LINEAR'; f=r.image_settings
try: f.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='16'; f.exr_codec='DWAA'
RN=lambda s:random.Random(s)
R0_=lambda j:random.Random(j*5+1).uniform(.2,1.6)
def pose(c,t):
    """position, matrix and body attitude from the path itself, so weight transfer is always consistent"""
    if c.get('sim'):   # physics decides everything
        L_=c['sim'](t); w0=G.Byaw(L_[2]) if c['p'](t)[0]>3000 else 0.; a_=c['p'](t); b_=c['p'](t+.02); v=(Vector(b_)-Vector(a_))/.02; return Vector(a_),w0+L_[3],0.,-L_[9]*9.81,L_[10]*9.81,v,v.length
    p=lambda q:Vector(c['p'](q)); e=.03; v0=p(t-e); v1=p(t); v2=p(t+e); v=(v2-v0)/(2*e); ac=(v2-2*v1+v0)/(e*e)
    if v.length<.4: v=(p(t+.2)-p(t-1.2)) if (p(t+.2)-p(t-1.2)).length>.01 else Vector((0,1,0))
    yaw=math.atan2(-v.x,v.y); 
    if c.get('yaw'): yaw=c['yaw'](t)
    if c.get('slip'): yaw-=c['slip'](t)
    pit=math.atan2(v.z,math.hypot(v.x,v.y)) if v.length>1 else 0
    if c.get('air') and c['air'](t): pit=pit*.75+math.radians(1.5)
    f=Vector((-math.sin(yaw),math.cos(yaw),0)); s=Vector((f.y,-f.x,0)); sp=(p(t+e)-p(t-e)).length/(2*e)
    lat=0;lon=0
    for q in (-.09,-.045,0,.045,.09): b=(p(t+q+.05)-2*p(t+q)+p(t+q-.05))/.0025; b.z=0; lat+=b.dot(s)/5; lon+=b.dot(f)/5
    return v1,yaw,pit,max(-22,min(22,lat)),max(-14,min(10,lon)),v,sp
def dist(c,t): return (Vector(c['p'](t))-Vector(c['p'](-3))).length
MV=[]
def key(o,k,loc=None,rot=None,scale=None):
    """k=0,1,2 : before, at and after the frame, so the renderer can blur the movement"""
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=k)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=k)
    if scale is not None: o.scale=scale; o.keyframe_insert('scale',frame=k)
def placecar(car,c,t,k,name,shot):
    p,yaw,pit,lat,lon,v,sp=pose(c,t); s=sum(map(ord,name)); air=c.get('air') and c['air'](t); land=shot.get('land')
    if c.get('rev'): pass
    b=0 if air else 1; vb=min(1,sp/30)
    bz=.010*nzz(t*2.2,s)*vb*b; br=.006*nzz(t*1.9,s+5)*vb*b; drop=0;pp=0
    if land and t>land and name=='hero': u=t-land; drop=-.11*math.exp(-u*7)*math.cos(u*22); pp=.035*math.exp(-u*6)*math.cos(u*20)
    if air: drop=.05
    key(car.root,k,p,(pit,0,yaw)); key(car.body,k,(0,0,bz+drop),(max(-.035,min(.035,lon*.0028))+.004*nzz(t*2.6,s+2)*b*vb+pp,-lat*.0030+br,0))
    if c.get('sim'): L_=c['sim'](t); key(car.body,k,(0,0,bz*1.5+drop-.02*abs(L_[9])),(L_[5]+.004*nzz(t*2.6,s+2)*vb,L_[4]+br,0))
    if c.get('tip'):      # up on two wheels: the whole vehicle turns about the wheels that stay down
        a_=c['tip'](t); pv=Vector((-.555 if a_<0 else .555,0,0)); Rz=Matrix.Rotation(yaw,3,'Z'); key(car.root,k,p+Rz@(pv-Matrix.Rotation(a_,3,'Y')@pv),(Rz@Matrix.Rotation(a_,3,'Y')).to_euler())
    if c.get('rock'): r_=c['rock'](t); key(car.body,k,(0,0,.008*abs(r_[0])),(r_[1]+.0012*nzz(t*9,s),r_[0]+.0010*nzz(t*11,s+3),0))     # standing vehicle: idling engine, pushed by the gust
    d=dist(c,t) if not c.get('rev') else -dist(c,-t); st=0
    q=.12; y0=pose(c,t-q)[1]; y1=pose(c,t+q)[1]; st=max(-.5,min(.5,(y1-y0)*1.1))
    if c.get('slip'): st=max(-.55,min(.55,st*.4+c['slip'](t)*.8))
    if c.get('sim'): st=c['sim'](t)[6]
    lock=False
    for h,w,front in car.wheels:
        ext=-.07 if air else 0
        key(h,k,(h['x'],h['y'],h['z']+ext),(0,0,st if front else 0)); key(w,k,None,(-(d*(1.0) if not lock else 0)/car.r,0,0))
for c in CARS.values():
    for h,w,_ in c.wheels: h['x'],h['y'],h['z']=h.location
def nzz(t,s): return X.nz(t,s)
def ground(shot): return lambda x,y:G.ZD if shot['world']=='bridge' else 0.
def PL(sh,u,q): p,yaw,pit,lat,*_=pose(sh['cars']['hero'],u); return p+Vector((0,0,.007*nzz(u*2.0,4)))+(Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(lat*.0024,3,'Y'))@Vector(q)
def set_lamps(sh,t,hs):
    for l in V.LAMPS:
        if l['set']!=sh['world']: continue
        k=sh['lamps'](l['s'],t) if sh.get('lamps') else 1.
        if sh.get('dip') and l.get('tag')!='r': k*=1-.86*sh['dip']*math.exp(-((l['s']-hs-2)/11.)**2)
        l['g'].color=(k,k,k,1)
        for q in l['L']: q.data.energy=l['e']*k
def frame(f):
    sh=next(s for s in X.S if s['f0']<=f<s['f0']+s['n']); rt=sh.get('rate',1); t=(f-sh['f0'])/X.FPS*rt; dt=rt/X.FPS; br=sh['world']=='bridge'; pw=sh['power'](t) if sh.get('power') else dict(hero=1.,cars=1.); hs=sh['cars']['hero'].get('s',lambda q:0)(t)
    C['oshodi'].hide_render=br; C['bridge'].hide_render=not br; C['cock'].hide_render=not sh.get('cockpit'); C['heli'].hide_render=not sh.get('heli'); set_lamps(sh,t,hs)
    for o in MV: o.animation_data_clear()
    MV.clear(); on=set()
    for n,car in CARS.items():
        car.hide(n not in sh['cars'] or (n=='hero' and t>sh.get('vanish',1e9)))
        n in sh['cars'] and not(n=='hero' and t>sh.get('vanish',1e9)) and damage.show(car,(sh['dmg'](t) if callable(sh.get('dmg')) else sh.get('dmg',{})).get(n,0)); k_=pw['hero' if n=='hero' else 'cars']
        if 'tl_' not in car.__dict__: car.tl_=1; car.lights+=[o for o in car.root.children_recursive if o.type=='LIGHT' and o.data.type=='AREA']
        for l in car.lights:
            l['e0']=l.get('e0',l.data.energy); l.data.energy=l['e0']*k_*(0 if getattr(car,'dead',False) and l is car.lights[1] else 1)
        if n not in sh['cars']: continue
        for k in (0,1,2): placecar(car,sh['cars'][n],t+(k-1)*dt,k,n,sh)
        MV.extend(car.movers)
        if n.startswith('cop'):
            q=(f/X.FPS*3.1+{'cop1':0,'cop2':.35,'cop3':.62,'cop4':.18}[n])%1; q2=(q*4)%1<.62 and k_>0; R_=q<.5 and q2; B_=q>=.5 and q2
            for m,v in ((car.fr,R_),(car.fb,B_)): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=95 if v else .5*k_
            ck=.12 if sh.get('cockpit') else 1; car.Lr.data.energy=2600*ck if R_ else 0; car.Lb.data.energy=3400*ck if B_ else 0
        if n=='hero': brk=sh.get('brake') and t<1.1; car.tail.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(80 if brk else 30)*k_
    for nm,e0 in (('hlhero',60),('hlcop',60),('tlcop',26),('whiteL',30),('redL',22),('amberL',30)):   # head and tail lamps follow the power
        for m in [q for q in bpy.data.materials if q.name.split('.')[0]==nm]: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=e0*pw['hero' if nm=='hlhero' else 'cars']
    if sh.get('cockpit'):
        for o in CARS['hero'].root.children_recursive:
            if o.type=='MESH' or (o.type=='LIGHT' and o.data.type=='AREA'): o.hide_render=True
        for k in (0,1,2):
            p,yaw,pit,lat,lon,v,sp=pose(sh['cars']['hero'],t+(k-1)*dt); u=t+(k-1)*dt; y0=pose(sh['cars']['hero'],u-.12)[1]; y1=pose(sh['cars']['hero'],u+.12)[1]
            key(COCK,k,p+Vector((0,0,.008*nzz(u*2.2,3))),(.003*nzz(u*2.6,2),lat*.003+.004*nzz(u*1.9,5),yaw)); key(STEER,k,None,(math.radians(66),0,max(-.6,min(.6,(y1-y0-.0103)*9))+.02*nzz(u*3,1)))
            if DRV and k==1: DM=Matrix.Translation(COCK.location)@COCK.rotation_euler.to_matrix().to_4x4(); DRV.frame(DM,STEER.rotation_euler.z,t); DL=DM.inverted()@DRV.p.RW
            TR_=TR_+[Matrix.Translation(COCK.location)@COCK.rotation_euler.to_matrix().to_4x4()] if k else [Matrix.Translation(COCK.location)@COCK.rotation_euler.to_matrix().to_4x4()]
        if DRV:
            for k in (0,1,2): m_=TR_[k]@DL; key(DRV.p.root,k,m_.translation,m_.to_euler())
            MV.append(DRV.p.root)
        MV.extend([COCK,STEER])
    for o in CHIP: o.hide_render=True
    ic=0
    for (t0,who,side,cnt,dy) in sh.get('debris',[]):     # broken trim, glass and mirror pieces: thrown, bouncing, left behind
        if t<t0: continue
        p0,y0,_,_,_,v0,_=pose(sh['cars'][who],t0); MR=Matrix.Rotation(y0,3,'Z')
        for j in range(cnt):
            if ic>=len(CHIP): break
            R=RN(j*71+int(t0*100)); o=CHIP[ic]; ic+=1; q0=p0+MR@Vector((side*1.1,dy+R.uniform(-.5,.5),R.uniform(.35,.85))); vv=v0*R.uniform(.55,.95)+MR@Vector((-side*R.uniform(.3,4),R.uniform(-3,2),R.uniform(1,4.5))); sp_=[R.uniform(-22,22) for _ in range(3)]; o.hide_render=False; ks=R.uniform(.5,1.5)*(1.9 if j==0 else 1)
            for k in (0,1,2):
                u=max(0,t+(k-1)*dt-t0); z=q0.z; vz=vv.z; left=u; fr_=1.
                for _ in range(5):
                    T_=(vz+math.sqrt(vz*vz+2*9.81*max(0,z-p0.z-.03)))/9.81
                    if left<T_: z=z+vz*left-4.905*left*left; break
                    left-=T_; vz=(9.81*T_-vz)*.38; z=p0.z+.03
                else: z=p0.z+.03
                g_=(1-math.exp(-u*.9))/.9; key(o,k,(q0.x+vv.x*g_,q0.y+vv.y*g_,z),(sp_[0]*g_,sp_[1]*g_,sp_[2]*g_),(ks,)*3)
            MV.append(o)
    C['street'].hide_render=not sh.get('street')
    if sh.get('street'): STR.frame(sh,t,dt,CARS,key,MV)
    V.set_gust([(*c_['p'](t)[:2],w_) for n_,c_,w_ in ((n_,sh['cars'].get(n_),w_) for n_,w_ in (('hero',1.),('cop1',.8),('cop2',.8))) if c_] if not br else [],t,sh.get('clock',0)+t)
    bk=sh['board'](t) if sh.get('board') else 1.; W.M['ad1'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=3.2*bk
    for o in C['bridge'].objects:
        if o.name.startswith('boardL'): o.data.energy=900*bk
    # helicopter and searchlight
    BM=sh.get('beam'); BEAM.hide_render=BL.hide_render=not BM
    if BM:
        for k in (0,1,2):
            q0,q1,ha,e=BM(t+(k-1)*dt); q0=Vector(q0); q1=Vector(q1); d=q1-q0; R0=(-d).to_track_quat('Z','Y').to_euler(); L_=d.length*1.0; key(BEAM,k,q0,R0,(L_*math.tan(ha),L_*math.tan(ha),L_)); key(BL,k,q0,R0)
            if k==1: BL.data.spot_size=2*ha; BL.data.energy=e*1.5e6*(d.length/60)**2; BEAM.color=(1,1,1,min(1,e*4)*sh.get('shaft',.075)); BEAM.hide_render=BEAM.hide_render or e<=0
            if sh.get('heli'):     # the lamp mount turns with the beam; the machine hangs from its own flight path
                u=t+(k-1)*dt; hs_=sh.get('hsim'); at_=hs_(u)[3:6] if hs_ else (math.radians(-6)+.012*nzz(u*.7,3),.035*nzz(u*.45,8),(G.Byaw(hs) if br else 0.)+.03*nzz(u*.3,5)); E_=Euler(at_,'YXZ'); RM=E_.to_matrix(); rp_=q0-RM@Vector(heli.GIM); key(HELI,k,rp_,RM.to_euler('XYZ')); key(ROTOR,k,None,(math.radians(-3),0,u*41)); key(HP['tail'],k,None,(u*190,0,0)); g_=HP['gimbal']; g_.rotation_quaternion=(RM.inverted()@(-d).to_track_quat('Z','Y').to_matrix()).to_quaternion(); g_.keyframe_insert('rotation_quaternion',frame=k)
                if k==1: fl=(f/X.FPS*1.1)%1; HP['up'].data.energy=900 if fl<.12 else 0; HP['down'].data.energy=1100 if .5<fl<.62 else 0; bpy.data.materials['hbeacon'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=260 if fl<.12 or .5<fl<.62 else 1
        MV.extend([BEAM,BL]+([HELI,ROTOR,HP['tail'],HP['gimbal']] if sh.get('heli') else []))
    BN.data.energy=sh.get('bounce',0)*(BM(t)[3] if BM else 0)
    if BN.data.energy: BN.location=G.B(hs+6.5,-3.2,2.6); BN.rotation_euler=(Vector(sh['cars']['hero']['p'](t))+Vector((0,0,.5))-BN.location).to_track_quat('-Z','Y').to_euler()
    SUN.data.energy=sh.get('moon',.10)
    for s1,o in SKID: o.hide_render=not(sh.get('skid') and hs>=s1)
    # camera
    for k in (0,1,2):
        u=t+(k-1)*dt; c=sh['cam'](u); s=c.get('shake',.1); g=f+(k-1); a_=g*.9
        p=(PL(sh,u,c['local']) if c.get('local') else Vector(c['p']))+Vector((.030*nzz(a_*.21,3),.03*nzz(a_*.19,9),.034*nzz(a_*.24,14)))*s*1.6; q=PL(sh,u,c['lq']) if c.get('local') else Vector(c['q']); d=q-p; R=d.to_track_quat('-Z','Y').to_matrix()@Euler((.0105*s*nzz(a_*.26,1),.0105*s*nzz(a_*.23,7),c.get('roll',0)+.014*s*nzz(a_*.17,11))).to_matrix()
        cam.rotation_mode='QUATERNION'; qn=R.to_quaternion()
        if k and qn.dot(pq)<0: qn.negate()
        pq=qn; cam.location=p; cam.rotation_quaternion=qn; cam.keyframe_insert('location',frame=k); cam.keyframe_insert('rotation_quaternion',frame=k)
        if k==1:
            cd.lens=c['lens']; F=c.get('focus'); cp=p.copy(); cR=R
            if c.get('fixed'): fd=c['fixed']
            elif isinstance(F,str): x=Vector(sh['cars'][F]['p'](u))+Vector((0,0,.6)); fd=max(.8,(x-p).dot(R@Vector((0,0,-1)))-1.2)
            else: x=Vector(sh['cars']['hero']['p'](u))+Vector(F); fd=(x-p).length
            cd.dof.focus_distance=fd; cd.dof.aperture_fstop=c.get('fstop',3.2 if c['lens']>40 else 4)
    MV.append(cam)
    r.motion_blur_shutter=sh.get('shutter',.5)
    # water spray, tyre smoke
    ip=iu=0; gr=ground(sh); inv=cR.transposed(); face=cR.to_euler()
    for n,c in sh['cars'].items():
        if n.startswith(('sedan','truck','danfo')): rate=16; ln=.4
        else: rate=(95 if sh.get('smoke',{}).get(n) else 60) if n=='hero' else 40; ln=.8
        if sh['name'] in('hunt','found','lagoon','ramps'): rate=int(rate*.7)
        car=CARS[n]; smk=sh.get('smoke',{}).get(n,0); wet=sh.get('wet',1); rx=car.half[0]*.82; ry=car.half[1]*.55
        nb=int((t+0.001)*rate); 
        for j in range(int(math.floor((t-ln)*rate)),int(math.floor(t*rate))+1):
            tb=j/rate; age=t-tb
            if age<0 or age>ln: continue
            if c.get('air') and c['air'](tb): continue
            p,yaw,pit,lat,lon,v,sp=pose(c,tb)
            if sp<4: continue
            for side in (-1,1):
                if iu>=len(PUFF): break
                R=RN(j*7+side*3+len(n)*101+ord(n[-1])*977); isS_=smk and R.random()<.62*smk+.25; fw=Vector((-math.sin(yaw),math.cos(yaw),0)); rt_=Vector((fw.y,-fw.x,0)); q0=p+rt_*side*rx-fw*ry+Vector((0,0,.16)); vel=v*R.uniform(.30,.80)*(.45 if isS_ else 1)+rt_*side*R.uniform(.3,2.2)+Vector((0,0,R.uniform(.7,2.2)))
                isS=isS_; dr=(1-math.exp(-age*2.6))/2.6; size=(.42+age*(3.3 if isS else 1.9))*R.uniform(.8,1.25); al=(1.0*smk if isS else .30*wet*min(1,sp/36))*min(1,.25+age*12)*(1-age/ln)**1.25*R.uniform(.6,1.2)
                al*=(.4 if n.startswith('keke') else 1)*X.ss(1.2,5.5,(q0+vel*dr-cp).length)*(0 if sh.get('vanish') and t>sh['vanish'] and n=='hero' else 1)
                if al<.012: continue
                o=PUFF[iu]; iu+=1; o.hide_render=False; o.color=(.62,.63,.65,al) if isS else (.52,.56,.62,al)
                rl=R.uniform(0,6.28)+age*R.uniform(-2,2); vs=cR.transposed()@(vel+Vector((0,0,-1.5*age))); st_=0 if isS else min(1,vel.length/9)*(1-.5*age/ln); rl=math.atan2(vs.y,vs.x)+R.uniform(-.18,.18) if st_>.2 else rl; R3=cR@Euler((0,0,rl)).to_matrix(); sc3=(size*(1+1.5*st_),size*(1-.52*st_),size)
                for k in (0,1,2):
                    g=max(0,age+(k-1)*dt); dr=(1-math.exp(-g*2.6))/2.6; x=q0+vel*dr; x.z=max(p.z+size*.35,x.z); key(o,k,x,R3.to_euler(),sc3)
                MV.append(o)
    if sh.get('skid') and X.BACK<t<X.BACK+4.2:   # thin steam off the hot tyre marks: low wisps along their whole length, gone before the keke arrives
        fade=(1-X.ss(1.6,4.0,t-X.BACK))
        for j in range(44):
            R=RN(j*53+2); ph=(t*.42+R.random())%1; o=PUFF[iu]; iu+=1; o.hide_render=False; size=.16+.34*ph; o.color=(.62,.66,.72,.060*fade*math.sin(math.pi*ph)*R.uniform(.5,1.2)); s_=X.C-1.5-R.random()**1.4*17; q=G.B(s_,.4+.05*math.sin(s_*.5)+R.choice((-.88,.88))+R.uniform(-.16,.16)+.45*ph,.06+.75*ph)
            for k in (0,1,2): key(o,k,q,(cR@Euler((0,0,R0_(j))).to_matrix()).to_euler(),(size*1.9,size*.8,size))
            MV.append(o)
    if sh.get('wash'):   # rotor wash lifts the water off the road in the beam
        hp=Vector(sh['cars']['hero']['p'](t))
        for j in range(150):
            R=RN(j*31+9); tb=t-R.random()*.9; age=t-tb; a0=R.uniform(0,6.28); rr=R.uniform(1.8,5)
            if iu>=len(PUFF): break
            o=PUFF[iu]; iu+=1; o.hide_render=False; size=.5+age*1.5; al=.012*X.ss(.15,.5,t)*math.sin(math.pi*min(1,age/.9)); o.color=(.7,.76,.85,al)
            for k in (0,1,2): g=age+(k-1)*dt; r_=rr+7*g; key(o,k,hp+Vector((math.cos(a0+g)*r_,math.sin(a0+g)*r_,.3+1.2*g*R0_(j))),(cR@Euler((0,0,a0)).to_matrix()).to_euler(),(size,)*3)
            MV.append(o)
    for (sp_,cnt,ri,sz0,al0,cl,wd) in sh.get('smokes',[]):     # grill or exhaust smoke: rises, spreads, drifts with the wind
        GP=lambda g:Vector((0,0,0))
        if sh.get('street'):     # the gust bends the smoke column over: add up the push each puff has felt since it left the fire
            hist=[(STR.w.at(sp_[0],sp_[1],sp_[2]+1.0,t-i_*.06)) for i_ in range(26)]; GP=lambda g:sum((Vector(h_)-Vector((STR.w.base[0],STR.w.base[1],0)) for i_,h_ in enumerate(hist) if i_*.06<g/.22),Vector((0,0,0)))*.06*.55
        for j in range(cnt):
            if iu>=len(PUFF): break
            R=RN(j*37+5+int(sp_[0]*10)); ph=(t*.22+j/cnt+R.random()*.03)%1; o=PUFF[iu]; iu+=1; o.hide_render=False; o.color=(*cl,al0*math.sin(math.pi*min(1,ph*1.04+.03))*(1-ph)**.6*R.uniform(.6,1.3))
            for k in (0,1,2):
                g=max(0,ph+(k-1)*dt*.22); sw=.35*g*math.sin(g*7+j*.8+t*.6); key(o,k,Vector(sp_)+GP(g)+Vector((wd[0]*g+sw+R.uniform(-.12,.12),wd[1]*g+R.uniform(-.3,.3)*(1+g),ri*g**.8)),(cR@Euler((0,0,j*1.7+g*2)).to_matrix()).to_euler(),(sz0*(.35+2.4*g),)*3)
            MV.append(o)
    for o in PUFF[iu:]: o.hide_render=True
    # droplets
    for n in ('hero','cop1'):
        c=sh['cars'].get(n)
        if not c or sh['name'] in('hunt','found','lagoon','ramps','gone','driver'): continue
        rate=230 if n=='hero' else 90; ln=.5; car=CARS[n]
        if sh.get('air'): ln=1.0; rate=330
        for j in range(int((t-ln)*rate),int(t*rate)+1):
            tb=j/rate; age=t-tb
            if age<0 or ip>=len(DROP): continue
            R=RN(j*13+ord(n[-1])); fly=c.get('air') and c['air'](tb)
            if fly and (R.random()>.55*math.exp(-tb*1.0)): continue
            p,yaw,pit,_,_,v,sp=pose(c,tb)
            if sp<6: continue
            fw=Vector((-math.sin(yaw),math.cos(yaw),0)); rr=Vector((fw.y,-fw.x,0)); side=R.choice((-1,1)); fr_=R.random()<.35; q0=p+rr*side*.98+fw*(1.45 if fr_ else -1.4)+Vector((0,0,R.uniform(.05,.35)))
            vel=v*R.uniform(.35,.95)+rr*side*abs(R.gauss(0,1.6))+Vector((0,0,abs(R.gauss(0,2.2))+.3)); o=DROP[ip]; ip+=1; o.hide_render=False; sz=R.uniform(.4,1.7)**1.5
            for k in (0,1,2):
                g=max(0,age+(k-1)*dt); x=q0+vel*g+Vector((0,0,-4.9*g*g)); key(o,k,x,None,(sz,)*3)
            if x.z<gr(x.x,x.y)-.02: o.hide_render=True
            MV.append(o)
    for (who,side,y0,y1,cnt) in sh.get('splash',[]):     # tyre through standing water: a sheet thrown sideways and up, breaking into drops
        c=sh['cars'][who]
        for j in range(cnt):
            if ip>=len(DROP): break
            R=RN(j*19+7); yb=y0+(y1-y0)*(j+R.random())/cnt; a_,b_=-1.,sh['n']/X.FPS+1
            for _ in range(22): m_=(a_+b_)/2; a_,b_=(m_,b_) if c['p'](m_)[1]<yb else (a_,m_)
            age=t-a_
            if age<-dt or age>1.15: continue
            p,yaw,*_r=pose(c,a_); v=_r[3]; f_=R.random()**.6; o=DROP[ip]; ip+=1; q0=p+Vector((side*1.0,R.uniform(-.3,.3)+1.4,.04)); vel=Vector((side*(1.2+6.2*f_)*R.uniform(.8,1.15),v.y*R.uniform(.12,.42),(1.0+3.1*f_*(1-.35*f_))*R.uniform(.75,1.2))); sz=R.uniform(.5,1.6)**1.6; o.hide_render=age<0
            for k in (0,1,2):
                g=max(0,age+(k-1)*dt); e_=(1-math.exp(-g*1.1))/1.1; key(o,k,q0+Vector((vel.x*e_,vel.y*e_,vel.z*g-4.9*g*g)),None,(sz,)*3)
            if q0.z+vel.z*age-4.9*age*age<(.1 if q0.x+vel.x*age>7.3 else 0): o.hide_render=True
            MV.append(o)
            if j%16==0 and iu<len(PUFF):     # the fine mist inside the sheet
                o=PUFF[iu]; iu+=1; o.hide_render=False; al=.34*math.exp(-age*3.2)*min(1,max(0,age)*22); sz=.28+1.5*max(0,age); vs=cR.transposed()@vel; o.color=(.56,.58,.60,al)
                for k in (0,1,2): g=max(0,age+(k-1)*dt); e_=(1-math.exp(-g*2.4))/2.4; key(o,k,q0+Vector((vel.x*e_,vel.y*e_,max(.1,vel.z*e_-1.2*g*g))),(cR@Euler((0,0,math.atan2(vs.y,vs.x))).to_matrix()).to_euler(),(sz*1.7,sz*.7,sz))
                MV.append(o)
    for o in DROP[ip:]: o.hide_render=True
    # sparks
    isp=0; SL.data.energy=0
    for (t0,dur,off,cnt,vb,who) in sh.get('sparks',[]):
        c=sh['cars'][who]
        if t0<=t<t0+dur+.1: p,yaw,*_=pose(c,t); SL.location=p+Matrix.Rotation(yaw,3,'Z')@Vector(off)+Vector((0,-.3,.25)); SL.data.energy=1500*math.exp(-(t-t0)*4.5)
        for j in range(cnt):
            R=RN(j*17+3); tb=t0+dur*R.random()**1.7; age=t-tb; life=R.uniform(.18,.65)
            if age<0 or age>life: continue
            p,yaw,pit,_,_,v,sp=pose(c,tb); q0=p+Matrix.Rotation(yaw,3,'Z')@(Vector(off)+Vector((R.uniform(-.75,.75) if False else R.uniform(-.05,.05),R.uniform(-.5,.3),0))); vel=v*R.uniform(.45,1.0)+Vector((R.gauss(0,3.0),R.gauss(0,2.5)+vb[1]*.4,abs(R.gauss(0,2.4))+vb[2]*.5)); o=SPARK[isp]; isp+=1; o.hide_render=False; sz=R.uniform(.5,1.4)*(1-age/life*.7)
            for k in (0,1,2):
                g=max(0,age+(k-1)*dt); x=q0+vel*g+Vector((0,0,-4.9*g*g)); gz=gr(x.x,x.y)
                if x.z<gz+.01: x.z=gz+.01+(gz-x.z)*.35
                key(o,k,x,None,(sz,)*3)
            MV.append(o)
    for o in SPARK[isp:]: o.hide_render=True
    r.filepath=f'{a.out}/{f:04d}.tmp.exr'; sc.frame_set(1); cy.seed=f+100003*int(os.environ.get('SEED','0')); print('CAM',[round(q,2) for q in cam.matrix_world.translation],[round(q,2) for q in cam.matrix_world.to_quaternion()],round(cd.lens,1),round(cd.dof.focus_distance,2)); T0=time.time(); bpy.ops.render.render(write_still=True); os.rename(r.filepath,f'{a.out}/{f:04d}.exr'); print('FRAME',f,sh['name'],round(time.time()-T0,1),'s puffs',iu,'drops',ip,'sparks',isp,flush=True)
for f in fr: frame(f)
