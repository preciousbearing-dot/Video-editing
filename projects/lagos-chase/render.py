"""render.py --frames 0-47 | --list 3,60 [--scale 50] [--samples 48] [--out dir]   -> one HDR .exr per frame (colour + depth)"""
import bpy, sys, os, math, argparse, random, time
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix, Euler, Quaternion
import world as W, shots as X
a=argparse.ArgumentParser(); a.add_argument('--frames'); a.add_argument('--list'); a.add_argument('--scale',type=int,default=100); a.add_argument('--samples',type=int,default=48); a.add_argument('--out',default='out'); a.add_argument('--every',default='0/1'); a=a.parse_args()
a.out=os.path.abspath(a.out)   # Blender on Windows sends relative paths to the root of the drive
fr=[int(x) for x in a.list.split(',')] if a.list else list(range(int(a.frames.split('-')[0]),int(a.frames.split('-')[1])+1)) if a.frames else list(range(X.TOTAL))
i,n=map(int,a.every.split('/')); fr=fr[i::n]; os.makedirs(a.out,exist_ok=True); fr=[f for f in fr if not os.path.exists(f'{a.out}/{f:04d}.exr')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; W.materials(); W.load_car()
C={}
for n in ('avenue','bridge','cars','fx'): C[n]=bpy.data.collections.new(n); sc.collection.children.link(C[n])
W.avenue(C['avenue']); W.bridge(C['bridge'])
CARS={k:W.Car('cop' if k.startswith('cop') else k,C['cars']) for k in ('hero','cop1','cop2','danfo_1','danfo_2','sedan_1','sedan_2','truck_1')}
# gate arms that shatter
gate=[]
for k in range(14):
    b=W.MB(); b.box(-.5,-.04,-.07,.5,.04,.07,W.M['redw' if k%2 else 'whitew']); o=b.obj('gate',C['fx']); gate.append(o)
b=W.MB()
for s in(-1,1): b.box(s*7.3-.2,-.2,0,s*7.3+.2,.2,1.3,W.M['whitew']); b.box(s*7.3-.13,-.25,1.35,s*7.3+.13,.25,1.65,W.M['red'])
GP=b.obj('gatepost',C['fx'])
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
DROP=pool(620,lambda:ico(W.M['drop'],.015)); SPARK=pool(430,lambda:ico(W.M['spark'],.010))
SL=W.light('POINT',(0,0,-50),0,(1,.5,.15),size=.2,col_=C['fx'])
# sky: dark blue above, sodium glow near the horizon, faint cloud
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; Lk=w.node_tree.links; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); sep=N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'],sep.inputs[0]); rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.0; e[0].color=(.075,.045,.032,1); e[1].position=.55; e[1].color=(.004,.007,.016,1); m=e.new(.16); m.color=(.026,.022,.030,1); Lk.new(sep.outputs[2],rp.inputs[0])
nt=N.new('ShaderNodeTexNoise'); nt.inputs['Scale'].default_value=3; nt.inputs['Detail'].default_value=7; Lk.new(tc.outputs['Generated'],nt.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); Lk.new(nt.outputs['Fac'],mr.inputs['Value']); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.55; mr.inputs['To Max'].default_value=1.9; vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; Lk.new(rp.outputs[0],vm.inputs[0]); Lk.new(mr.outputs[0],vm.inputs['Scale']); Lk.new(vm.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.dof.use_dof=True; cd.clip_end=2000; cd.clip_start=.03
r=sc.render; r.engine='CYCLES'; cy=sc.cycles; cy.samples=a.samples; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=4; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transmission_bounces=2; cy.transparent_max_bounces=24; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=0; cy.blur_glossy=.4; cy.use_light_tree=True
r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=a.scale; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=bool(int(os.environ.get('PERSIST','0'))); r.fps=24
vl=sc.view_layers[0]; vl.use_pass_z=True; vl.use_pass_mist=True; w.mist_settings.start=0; w.mist_settings.depth=600; w.mist_settings.falloff='LINEAR'; f=r.image_settings
try: f.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='16'; f.exr_codec='DWAA'
RN=lambda s:random.Random(s)
def pose(c,t):
    """position, matrix and body attitude from the path itself, so weight transfer is always consistent"""
    p=lambda q:Vector(c['p'](q)); e=.03; v0=p(t-e); v1=p(t); v2=p(t+e); v=(v2-v0)/(2*e); ac=(v2-2*v1+v0)/(e*e)
    if v.length<.4: v=(p(t+.2)-p(t-1.2)) if (p(t+.2)-p(t-1.2)).length>.01 else Vector((0,1,0))
    yaw=math.atan2(-v.x,v.y); 
    if v.y>0 and abs(v.x)<abs(v.y)*.25 and not c.get('bridge'): yaw*=.8   # only for cars going our way, oncoming ones face pi
    if c.get('slip'): yaw-=c['slip'](t)
    pit=math.atan2(v.z,math.hypot(v.x,v.y)) if c.get('bridge') else 0
    if c.get('air') and c['air'](t): pit=pit*.75+math.radians(1.5)
    f=Vector((-math.sin(yaw),math.cos(yaw),0)); s=Vector((f.y,-f.x,0)); sp=(p(t+e)-p(t-e)).length/(2*e)
    lat=0;lon=0
    for q in (-.09,-.045,0,.045,.09): b=(p(t+q+.05)-2*p(t+q)+p(t+q-.05))/.0025; b.z=0; lat+=b.dot(s)/5; lon+=b.dot(f)/5
    return v1,yaw,pit,max(-22,min(22,lat)),max(-14,min(10,lon)),v,sp
def dist(c,t):
    return Vector(c['p'](t)).dot(Vector((.4,1,0))) if 'slip' in c else 0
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
    key(car.root,k,p,(pit,0,yaw)); key(car.body,k,(0,0,bz+drop),(max(-.035,min(.035,lon*.0028))+.004*nzz(t*2.6,s+2)*b*vb+pp,-lat*.0030*-1+br,0))
    d=dist(c,t) if not c.get('rev') else abs(c['p'](t)[1]-c['p'](0)[1]); st=0
    q=.12; y0=pose(c,t-q)[1]; y1=pose(c,t+q)[1]; st=max(-.5,min(.5,(y1-y0)*1.1))
    if c.get('slip'): st=max(-.55,min(.55,st*.4+c['slip'](t)*.8))
    lock=name.startswith('cop') and shot['name'] in('edge',)
    for h,w,front in car.wheels:
        ext=-.07 if air else 0
        key(h,k,(h['x'],h['y'],h['z']+ext),(0,0,st if front else 0)); key(w,k,None,(-(d*(1.0) if not lock else 0)/car.r,0,0))
for c in CARS.values():
    for h,w,_ in c.wheels: h['x'],h['y'],h['z']=h.location
def nzz(t,s): return X.nz(t,s)
def ground(shot): return (lambda x,y:W.deck(y)) if shot.get('world')=='bridge' else (lambda x,y:0.)
def frame(f):
    sh=next(s for s in X.S if s['f0']<=f<s['f0']+s['n']); rt=sh.get('rate',1); t=(f-sh['f0'])/X.FPS*rt; dt=rt/X.FPS; br=sh.get('world')=='bridge'
    C['avenue'].hide_render=br; C['bridge'].hide_render=not br
    for o in MV: o.animation_data_clear()
    MV.clear(); on=set()
    for n,car in CARS.items():
        car.hide(n not in sh['cars'])
        if n not in sh['cars']: continue
        for k in (0,1,2): placecar(car,sh['cars'][n],t+(k-1)*dt,k,n,sh)
        MV.extend(car.movers)
        if n.startswith('cop'):
            q=(f/X.FPS*3.1+(.35 if n=='cop2' else 0))%1; q2=(q*4)%1<.62; R_=q<.5 and q2; B_=q>=.5 and q2
            for m,v in ((car.fr,R_),(car.fb,B_)): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=95 if v else .5
            car.Lr.data.energy=2600 if R_ else 0; car.Lb.data.energy=3400 if B_ else 0
        if n=='hero': brk=sh['name']=='drift' and t<1.0; car.tail.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=80 if brk else 30
    # camera
    for k in (0,1,2):
        u=t+(k-1)*dt; c=sh['cam'](u); s=c.get('shake',.1); g=f+(k-1); a_=g*.9
        p=Vector(c['p'])+Vector((.030*nzz(a_*.21,3),.03*nzz(a_*.19,9),.034*nzz(a_*.24,14)))*s*1.6; q=Vector(c['q']); d=q-p; R=d.to_track_quat('-Z','Y').to_matrix()@Euler((.0105*s*nzz(a_*.26,1),.0105*s*nzz(a_*.23,7),c.get('roll',0)+.014*s*nzz(a_*.17,11))).to_matrix()
        cam.rotation_mode='QUATERNION'; qn=R.to_quaternion()
        if k and qn.dot(pq)<0: qn.negate()
        pq=qn; cam.location=p; cam.rotation_quaternion=qn; cam.keyframe_insert('location',frame=k); cam.keyframe_insert('rotation_quaternion',frame=k)
        if k==1:
            cd.lens=c['lens']; F=c.get('focus'); cp=p.copy(); cR=R
            if isinstance(F,str): x=Vector(sh['cars'][F]['p'](u))+Vector((0,0,.6)); fd=max(.8,(x-p).dot(R@Vector((0,0,-1)))-1.2)
            else: x=Vector(sh['cars']['hero']['p'](u))+Vector(F); fd=(x-p).length
            cd.dof.focus_distance=fd; cd.dof.aperture_fstop=c.get('fstop',3.2 if c['lens']>40 else 4)
    MV.append(cam)
    r.motion_blur_shutter=sh.get('shutter',.5)
    # gate
    vis=sh.get('gate') is not None; GP.hide_render=not vis; GP.location=(W.BX,-38,W.ZD)
    for i,o in enumerate(gate):
        o.hide_render=not vis
        if not vis: continue
        R=RN(i); x0=W.BX-6.5+i; hx=sh['cars']['hero']['p'](sh['gate'])[0]; near=math.exp(-((x0-hx)/2.0)**2); v=Vector(((x0-hx)*3.5*R.uniform(.6,1.4),R.uniform(14,34)*near+R.uniform(1,4),R.uniform(3,7.5)*(.3+near))); sp=[R.uniform(-13,13) for _ in range(3)]
        for k in (0,1,2):
            u=max(0,t+(k-1)*dt-sh['gate']); z=max(.07,1.02+v.z*u-4.9*u*u); key(o,k,(x0+v.x*u,-38+v.y*u,W.ZD+z),(sp[0]*u,sp[1]*u,sp[2]*u))
        MV.append(o)
    # water spray, tyre smoke
    ip=iu=0; gr=ground(sh); inv=cR.transposed(); face=cR.to_euler()
    for n,c in sh['cars'].items():
        if n.startswith(('sedan','truck','danfo')): rate=16; ln=.4
        else: rate=(95 if sh.get('smoke',{}).get(n) else 60) if n=='hero' else 40; ln=.8
        if sh['name'] in('drone',): rate=int(rate*.7)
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
                isS=isS_; dr=(1-math.exp(-age*2.6))/2.6; size=(.20+age*(3.3 if isS else 1.55))*R.uniform(.7,1.3); al=(1.0*smk if isS else .62*wet*min(1,sp/36))*min(1,.25+age*12)*(1-age/ln)**1.25*R.uniform(.6,1.2)
                al*=X.ss(1.2,5.5,(q0+vel*dr-cp).length)
                if al<.012: continue
                o=PUFF[iu]; iu+=1; o.hide_render=False; o.color=(.62,.63,.65,al) if isS else (.52,.56,.62,al)
                rl=R.uniform(0,6.28)+age*R.uniform(-2,2); R3=cR@Euler((0,0,rl)).to_matrix()
                for k in (0,1,2):
                    g=max(0,age+(k-1)*dt); dr=(1-math.exp(-g*2.6))/2.6; x=q0+vel*dr; x.z=max(gr(x.x,x.y)+size*.35,x.z); key(o,k,x,R3.to_euler(),(size,)*3)
                MV.append(o)
    for o in PUFF[iu:]: o.hide_render=True
    # droplets
    for n in ('hero','cop1'):
        c=sh['cars'].get(n)
        if not c or sh['name'] in('drone','edge'): continue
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
    for o in DROP[ip:]: o.hide_render=True
    # sparks
    isp=0; SL.data.energy=0
    for (t0,dur,off,cnt,vb,who) in sh.get('sparks',[]):
        c=sh['cars'][who]
        if t0<=t<t0+dur+.1: p,yaw,*_=pose(c,t); SL.location=p+Matrix.Rotation(yaw,3,'Z')@Vector(off)+Vector((0,-.3,.25)); SL.data.energy=1500*math.exp(-(t-t0)*4.5)
        for j in range(cnt):
            R=RN(j*17+3); tb=t0+dur*R.random()**1.7; age=t-tb; life=R.uniform(.18,.65)
            if age<0 or age>life: continue
            p,yaw,pit,_,_,v,sp=pose(c,tb); q0=p+Matrix.Rotation(yaw,3,'Z')@(Vector(off)+Vector((R.uniform(-.75,.75) if sh['name']=='land' else R.uniform(-.05,.05),R.uniform(-.5,.3),0))); vel=v*R.uniform(.45,1.0)+Vector((R.gauss(0,3.0),R.gauss(0,2.5)+vb[1]*.4,abs(R.gauss(0,2.4))+vb[2]*.5)); o=SPARK[isp]; isp+=1; o.hide_render=False; sz=R.uniform(.5,1.4)*(1-age/life*.7)
            for k in (0,1,2):
                g=max(0,age+(k-1)*dt); x=q0+vel*g+Vector((0,0,-4.9*g*g)); gz=gr(x.x,x.y)
                if x.z<gz+.01: x.z=gz+.01+(gz-x.z)*.35
                key(o,k,x,None,(sz,)*3)
            MV.append(o)
    for o in SPARK[isp:]: o.hide_render=True
    r.filepath=f'{a.out}/{f:04d}.tmp.exr'; sc.frame_set(1); cy.seed=f; print('CAM',[round(q,2) for q in cam.matrix_world.translation],[round(q,2) for q in cam.matrix_world.to_quaternion()],round(cd.lens,1),round(cd.dof.focus_distance,2)); T0=time.time(); bpy.ops.render.render(write_still=True); os.rename(r.filepath,f'{a.out}/{f:04d}.exr'); print('FRAME',f,sh['name'],round(time.time()-T0,1),'s puffs',iu,'drops',ip,'sparks',isp,flush=True)
for f in fr: frame(f)
