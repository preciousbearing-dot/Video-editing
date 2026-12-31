"""Real people: Microsoft Rocketbox avatars (MIT) with recorded movement. Run people_fetch.py first.
Cast(...) loads one person; pose(t) sets the body for that moment, with hands pulled to props (IK), head turns and a flinch on top."""
import os, math, bpy, numpy as np, random
from mathutils import Matrix, Vector, Quaternion, Euler
from world2 import M, mat, MB, light, TB
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','people'); TX=D+'/tex'
WHO=dict(mallam='Male_Adult_15',denim='Male_Adult_12',afro='Male_Adult_04',hood='Male_Adult_18',hawker='Female_Adult_17',hijab='Female_Adult_06')
SKIN=dict(mallam=(.105,.050,.029),denim=(.088,.043,.026),afro=(.115,.057,.034),hood=(.080,.038,.023),hawker=(.120,.060,.036),hijab=(.13,.068,.042))   # target skin colour, linear
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
def textures(who):
    """darker skin, eyes and teeth left alone; the skin mask goes into alpha so clothes can be tinted alone"""
    import cv2; from PIL import Image; os.makedirs(TX,exist_ok=True); out={}; pre=f'{D}/{WHO[who]}__'; fs=[f for f in os.listdir(D) if f.startswith(WHO[who]+'__') and f.endswith('.tga')]
    for part in ('body','head','opacity'):
        f=next((f for f in fs if f.endswith(part+'_color.tga')),None)
        if not f: continue
        o=f'{TX}/{who}_{part}.png'; out[part]=o; nf=next((g for g in fs if g.endswith(part+'_normal.tga')),None); out[part+'_n']=D+'/'+nf if nf else None
        if os.path.exists(o): continue
        rd=lambda g:(lambda q:q[...,[2,1,0]+([3] if q.shape[2]==4 else [])])(np.asarray(Image.open(D+'/'+g))); a=rd(f)
        if part=='opacity': cv2.imwrite(o,a); continue
        rgb=a[...,2::-1].astype(np.float32)/255; h=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV); H,S,V_=h[...,0],h[...,1],h[...,2]; m=((H<33)|(H>348))&(S>.20)&(S<.82)&(V_>.10); m=cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))).astype(np.float32),(0,0),2.2)
        L=lin(rgb); 
        if part=='head': k=m>.9; REF[who]=lit(L[k])
        ref=lit(L[m>.9]) if part=='body' and who=='afro' else REF.get(who)
        if ref is None: hf=next(g for g in fs if g.endswith('head_color.tga')); b=rd(hf)[...,2::-1].astype(np.float32)/255; hh=cv2.cvtColor(b,cv2.COLOR_RGB2HSV); kk=((hh[...,0]<33)|(hh[...,0]>348))&(hh[...,1]>.2)&(hh[...,1]<.82)&(hh[...,2]>.1); ref=REF[who]=lit(lin(b[kk]))
        hair=np.clip((V_-.10)/.14,0,1); q=np.array(SKIN[who])*(np.clip(L/ref,0,6)**1.12); L=L*(1-m[...,None])+q*m[...,None]; r=(np.clip(srgb(L),0,1)*255).astype(np.uint8); cv2.imwrite(o,np.dstack([r[...,::-1],(m*hair*255).astype(np.uint8)]))
    return out
REF={}; PREP=0
def lit(P):
    """typical well-lit skin: ignores beard, hair edges and shadow"""
    y=P@np.array([.2126,.7152,.0722]); a,b=np.percentile(y,(62,92)); return P[(y>a)&(y<b)].mean(0)
def material(who,part,tx,tint=None):
    m=bpy.data.materials.new(f'{who}_{part}'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; p=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tx[part],check_existing=True); t.image.alpha_mode='CHANNEL_PACKED'; m.cycles.emission_sampling='NONE'
    if part=='opacity':
        L.new(t.outputs['Color'],p.inputs['Base Color']); L.new(t.outputs['Alpha'],p.inputs['Alpha']); p.inputs['Roughness'].default_value=.5; return m
    g=N.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; L.new(t.outputs['Color'],g.inputs[6])
    if tint: g.inputs[7].default_value=(*tint,1)
    else: oi=N.new('ShaderNodeObjectInfo'); L.new(oi.outputs['Color'],g.inputs[7])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(t.outputs['Alpha'],x.inputs[0]); L.new(g.outputs[2],x.inputs[6]); L.new(t.outputs['Color'],x.inputs[7]); L.new(x.outputs[2],p.inputs['Base Color'])
    r=N.new('ShaderNodeMix'); L.new(t.outputs['Alpha'],r.inputs[0]); r.inputs[2].default_value=.86; r.inputs[3].default_value=.43; L.new(r.outputs[0],p.inputs['Roughness'])     # damp Lagos skin shines, cloth does not
    s=N.new('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=.10; L.new(t.outputs['Alpha'],s.inputs[0]); L.new(s.outputs[0],p.inputs['Subsurface Weight']); p.inputs['Subsurface Radius'].default_value=(.010,.004,.002); p.inputs['Subsurface Scale'].default_value=1.
    if tx.get(part+'_n'): i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(tx[part+'_n'],check_existing=True); i.image.colorspace_settings.name='Non-Color'; n=N.new('ShaderNodeNormalMap'); n.inputs[0].default_value=1.1; L.new(i.outputs['Color'],n.inputs['Color']); L.new(n.outputs[0],p.inputs['Normal'])
    return m
CLIP={}
def clip(name):
    """recorded movement as plain numbers: rotation of every bone in the skeleton's own space, 30 a second"""
    if name in CLIP: return CLIP[name]
    c=f'{D}/{name}.npz'
    if os.path.exists(c): z=np.load(c,allow_pickle=True); CLIP[name]=(list(z['n']),z['q'],z['p']); return CLIP[name]
    old=set(bpy.data.objects); acts=set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=f'{D}/{name}.max.fbx'); new_=[o for o in bpy.data.objects if o not in old]; a=next(o for o in new_ if o.type=='ARMATURE'); s=bpy.context.scene; f0,f1=map(int,a.animation_data.action.frame_range); f1=min(f1,f0+420); B=[b.name for b in a.pose.bones]; Q=[];P=[]
    for f in range(f0,f1+1):
        s.frame_set(f); mw=a.matrix_world.copy(); Q.append([tuple(b.matrix.to_quaternion()) for b in a.pose.bones]); P.append(tuple(a.matrix_world.translation)+tuple(a.matrix_world.to_quaternion())+tuple(mw@a.pose.bones[0].head))
    for o in new_: bpy.data.objects.remove(o)
    for x in set(bpy.data.actions)-acts: bpy.data.actions.remove(x)
    np.savez(c,n=np.array(B),q=np.array(Q,np.float32),p=np.array(P,np.float32)); CLIP[name]=(B,np.array(Q,np.float32),np.array(P,np.float32)); return CLIP[name]
def sample(name,t,loop=True):
    B,Q,P=clip(name); n=len(Q); u=t*30
    if loop: u=u%(2*(n-1)); u=2*(n-1)-u if u>n-1 else u      # there and back, so it never jumps
    u=max(0,min(n-1.001,u)); i=int(u); f=u-i; q0,q1=Q[i],Q[i+1]; s=np.sign((q0*q1).sum(1,keepdims=True)); q=q0*(1-f)+q1*s*f; q/=np.linalg.norm(q,axis=1,keepdims=True); return {b:Quaternion(q[k]) for k,b in enumerate(B)},P[i]*(1-f)+P[i+1]*f
class Person:
    def __init__(s,who,col,anim,phase=0.,tint=None,sub=1):
        s.who,s.anim,s.phase=who,anim,phase
        if not PREP: s.load(col); return
        old=set(bpy.data.objects); acts=set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=f'{D}/{WHO[who]}__{WHO[who]}.fbx',use_anim=False); nw=[o for o in bpy.data.objects if o not in old]; tx=textures(who)
        s.arm=next(o for o in nw if o.type=='ARMATURE'); ms=[o for o in nw if o.type=='MESH']; s.mesh=max(ms,key=lambda o:len(o.data.polygons)); s.root=bpy.data.objects.new(who+'_root',None); col.objects.link(s.root)
        for o in nw:
            if o not in (s.arm,s.mesh): bpy.data.objects.remove(o); continue
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
        s.arm.parent=s.root; s.arm.hide_render=True; s.arm.rotation_mode='XYZ'; s.arm.rotation_euler[2]+=math.pi; s.base=s.arm.matrix_world.copy()
        for i,m in enumerate(s.mesh.data.materials):
            q='opacity' if 'opacity' in m.name else 'head' if 'head' in m.name else 'body'; s.mesh.data.materials[i]=material(who,q,tx,tint)
        [setattr(p,'use_smooth',True) for p in s.mesh.data.polygons]
        cut=[i for i,m in enumerate(s.mesh.data.materials) if m.name.split('.')[0].endswith('_opacity')] if who in('afro','hawker') else []
        if cut:     # low-cut hair instead of hair cards
            import bmesh; q=bmesh.new(); q.from_mesh(s.mesh.data); bmesh.ops.delete(q,geom=[f for f in q.faces if f.material_index in cut],context='FACES'); q.to_mesh(s.mesh.data); q.free()
        if cut: s.lowcut(1.10 if who=='afro' else 1.0)
        if sub: k=s.mesh.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=sub
        s.bones()
    def bones(s):
        s.mesh.color=(1,1,1,1); s.order=[b for b in s.arm.data.bones]; s.rest={b.name:b.matrix_local.copy() for b in s.order}; s.par={b.name:b.parent.name if b.parent else None for b in s.order}; s.names=[b.name for b in s.order]; s.kids={}
        for b in s.order: s.par[b.name] and s.kids.setdefault(s.par[b.name],[]).append(b.name)
    def load(s,col):
        """body as plain numbers (made once by running this file): points, faces, weights and joints. No Blender skeleton: it crashes in a big scene"""
        z=np.load(f'{D}/{s.who}_body.npz',allow_pickle=True); s.root=bpy.data.objects.new(s.who+'_root',None); col.objects.link(s.root); s.arm=bpy.data.objects.new(s.who+'_arm',None); col.objects.link(s.arm); s.arm.parent=s.root; s.arm.matrix_basis=Matrix(z['arm'].tolist())
        me=mesh_from(z,s.who); tx=textures(s.who); [me.materials.append(material(s.who,str(q),tx)) for q in z['mats']]; me.polygons.foreach_set('material_index',z['mi']); me.update(); s.mesh=bpy.data.objects.new(s.who+'_mesh',me); col.objects.link(s.mesh); s.mesh.parent=s.arm; s.mesh.color=(1,1,1,1)
        s.co=np.c_[z['co'],np.ones(len(z['co']))]; s.wi,s.ww=z['wi'],z['ww']; s.names=[str(n) for n in z['names']]; s.rest={n:Matrix(m.tolist()) for n,m in zip(s.names,z['rest'])}; s.par={n:(str(p) or None) for n,p in zip(s.names,z['par'])}; s.rinv=np.array([np.array(s.rest[n].inverted()) for n in s.names]); s.kids={}
        for n in s.names: s.par[n] and s.kids.setdefault(s.par[n],[]).append(n)
        s.blow=None
    def skin(s,P):
        T=np.array([np.array(P[n]) for n in s.names])@s.rinv; c=s.co if s.blow is None else s.co+s.blow; v=np.zeros((len(c),3))
        for k in range(4): v+=s.ww[:,k,None]*np.einsum('nij,nj->ni',T[s.wi[:,k],:3],c)
        s.mesh.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); s.mesh.data.update()
    def lowcut(s,k):
        """pulls the bulky hair shape down to a close cut that follows the skull"""
        bpy.context.view_layer.update(); mw=s.mesh.matrix_world.copy(); im=mw.inverted(); hd=(s.arm.matrix_world@s.arm.data.bones['Bip01 Head'].matrix_local).translation; c=hd+Vector((0,.030,.085)); rx,ry,rz=.079*k,.103*k,.118*k; n=0
        for v in s.mesh.data.vertices:
            p=mw@v.co; d=p-c
            if p.z<hd.z-.10 or abs(d.x)>.4: continue
            e=math.sqrt((d.x/rx)**2+(d.y/ry)**2+(d.z/rz)**2)
            if e>1.0 and (d.z>.062+.25*max(0,d.y) or d.y<-.012 or (abs(d.x)>.092 and d.y<.05)) and p.z>hd.z-.06: v.co=im@(c+d/e*(1+.02*math.sin(v.index*7.7))); n+=1
        print(s.who,'hair points moved',n)
    def pose(s,t,hands=None,look=None,add=None,elbow=None,still=1.,curl=None,seat=None,calm=None,grip=None):
        """hands={'L':world point,'R':..} look=world point the eyes go to (with a weight) add={bone:(x,y,z degrees in body space)}"""
        rot,_=sample(s.anim,s.phase+t*still)
        if calm:      # shorter steps: legs mixed with a standing pose
            r2,_=sample(calm[0],t)
            for n in rot:
                if any(k in n for k in ('Thigh','Calf','Foot','Pelvis')) and n in r2: rot[n]=rot[n].slerp(r2[n],calm[1])
        W=s.arm.matrix_world.copy() if PREP else s.RW@s.arm.matrix_basis; Wi=W.inverted(); P={}; body=s.RW.to_3x3()
        Wr=W.to_3x3().normalized(); loc=lambda q:Wr.inverted()@q@Wr     # a turn given in world space, brought into the skeleton
        def fk():
            for n in s.names:
                p=s.par[n]
                if p: L=s.rest[p].inverted()@s.rest[n]; h=P[p]@L.translation
                else: h=s.rest[n].translation+off[0]
                r=rot.get(n) or (P[p].to_quaternion()@L.to_quaternion() if p else s.rest[n].to_quaternion()); P[n]=Matrix.Translation(h)@r.to_matrix().to_4x4()
        def ground():     # feet stay on the floor, or the hips on a given seat point
            if seat: off[0]+=Wi@Vector(seat)-P['Bip01 Pelvis'].translation; fk(); return
            low=lambda Z:min((W@(Z[n].translation)).z for n in ('Bip01 L Toe0','Bip01 R Toe0')); lf=lambda Z:min((W@(Z[n].translation)).z for n in ('Bip01 L Foot','Bip01 R Foot')); d=max(low(s.rest)-low(P),lf(s.rest)-lf(P)) if 0 else min(max(low(s.rest)-low(P),lf(s.rest)-lf(P)),.35); off[0]+=Wi.to_3x3()@Vector((0,0,d)); fk()
        off=[Vector((0,0,0))]
        def down(n):
            out=[n]; [out.extend(down(k)) for k in s.kids.get(n,[])]; return out
        def turn(n,q):     # q in skeleton space, carries everything below it
            for k in down(n):
                if k in rot: rot[k]=q@rot[k]
        for n,e in (add or {}).items(): R=body.normalized()@Euler([math.radians(v) for v in e]).to_matrix()@body.normalized().inverted(); turn('Bip01 '+n,loc(R).to_quaternion())
        fk(); ground()
        if look:
            tg,wt=look; h=P['Bip01 Head'].translation; fwd=(Wi.to_3x3()@(body@Vector((0,1,0)))).normalized(); d=(Wi@Vector(tg)-h).normalized(); face=(P['Bip01 Head'].to_3x3()@s.rest['Bip01 Head'].to_3x3().inverted()@(s.fw if hasattr(s,'fw') else fwd)).normalized(); q=face.rotation_difference(d); ax,an=q.to_axis_angle(); an=max(-1.05,min(1.05,an))*wt
            for n,k in (('Bip01 Spine2',.18),('Bip01 Neck',.35),('Bip01 Head',.47)): turn(n,Quaternion(ax,an*k))
            fk()
        for sd,tg in (hands or {}).items():
            a,b,c=(f'Bip01 {sd} {x}' for x in ('UpperArm','Forearm','Hand')); T=Wi@Vector(tg); A=P[a].translation; B_=P[b].translation; C=P[c].translation; la,lb=(B_-A).length,(C-B_).length; d=T-A; L_=min(d.length,(la+lb)*.995); dn=d.normalized(); ca=(la*la+L_*L_-lb*lb)/(2*la*L_); pole=Wi.to_3x3()@(body@Vector((elbow or {}).get(sd,(-.5 if sd=='L' else .5,-.3,-1)))); pn=(pole-dn*pole.dot(dn)).normalized(); E=A+dn*la*ca+pn*la*math.sqrt(max(0,1-ca*ca))
            turn(a,(B_-A).rotation_difference(E-A)); fk(); B_=P[b].translation; C=P[c].translation; turn(b,(C-B_).rotation_difference(A+dn*L_-B_)); fk()
        for sd,(dr,nm,cu,th) in (grip or {}).items():     # a hand that holds: which way the fingers point, which way the palm faces, how far each joint closes
            h=f'Bip01 {sd} Hand'; J=lambda x:P[f'Bip01 {sd} {x}'].translation; Rw=Wi.to_3x3().normalized()@body.normalized(); dr,nm=(Rw@Vector(dr)).normalized(),(Rw@Vector(nm)).normalized()
            turn(h,(J('Finger2')-J('Hand')).rotation_difference(dr)); fk(); k=(J('Finger1')-J('Finger4')).normalized(); f=(J('Finger2')-J('Hand')).normalized(); pn=f.cross(k)*(-1 if sd=='R' else 1); w=nm-dr*nm.dot(dr); an=pn.angle(w); an*=1 if pn.cross(w).dot(dr)>0 else -1; turn(h,Quaternion(dr,an)); fk()
            for f in '1234':
                for j,a in zip(('','1','2'),cu): k=(J('Finger1')-J('Finger4')).normalized()*(-1 if sd=='R' else 1); turn(f'Bip01 {sd} Finger{f}{j}',Quaternion(k,-math.radians(a+(int(f)-1)*3))); fk()
            for j,a in zip(('','1','2'),th): k=(J('Finger1')-J('Hand')).normalized(); turn(f'Bip01 {sd} Finger0{j}',Quaternion(k,math.radians(a)*(1 if sd=='R' else -1))); fk()
        for sd,k in (curl or {}).items():      # close the fingers round something
            ax=None
            for f in '1234':
                for j in ('','1','2'):
                    n=f'Bip01 {sd} Finger{f}{j}'
                    if n in rot: q=Quaternion(P[n].to_3x3()@Vector((0,0,1)),math.radians(k)); turn(n,q); fk()
        s.P=P; s.W=W
        if not PREP: s.skin(P); return
        for b in s.order:
            n=b.name; pb=s.arm.pose.bones[n]; pb.rotation_mode='QUATERNION'; p=s.par[n]
            pb.matrix_basis=b.convert_local_to_pose(P[n],s.rest[n],parent_matrix=P[p],parent_matrix_local=s.rest[p],invert=True) if p else b.convert_local_to_pose(P[n],s.rest[n],invert=True)
    def at(s,bone): return s.W@s.P['Bip01 '+bone].translation
    def place(s,loc,yaw=0):
        s.root.location=loc; s.root.rotation_euler=yaw if hasattr(yaw,'to_matrix') else (0,0,yaw); s.RW=Matrix.Translation(Vector(loc))@s.root.rotation_euler.to_matrix().to_4x4()
        if PREP: bpy.context.view_layer.update()      # never during a film render: Blender 5.3 writes into freed memory here and crashes at random

# ---------------------------------------------------------------- props that belong to people
def cloth(name,cols,seed):
    """printed wrapper cloth: rings and leaves, our own pattern"""
    import cv2; os.makedirs(TX,exist_ok=True); f=f'{TX}/{name}.png'
    if not os.path.exists(f):
        n=1024; R=random.Random(seed); im=np.full((n,n,3),cols[0],np.uint8)
        for gx in range(5):
            for gy in range(5):
                x=int((gx+.5*(gy%2)+.25)*n/5)%n; y=int((gy+.5)*n/5)
                for dx in (-n,0,n):
                    for q,cc,w in ((88,cols[1],16),(62,cols[2],-1),(40,cols[0],-1),(18,cols[3],-1)): cv2.circle(im,(x+dx,y),q,cc[::-1] if 0 else cc,w,cv2.LINE_AA)
                    for a in range(0,360,30): cv2.ellipse(im,(int(x+dx+51*math.cos(math.radians(a))),int(y+51*math.sin(math.radians(a)))),(13,5),a,0,360,cols[3],-1,cv2.LINE_AA)
        cv2.imwrite(f,im)
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; p=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); L.new(t.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.8; p.inputs['Sheen Weight'].default_value=.25
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; c=N.new('ShaderNodeTexCoord'); L.new(c.outputs['Object'],n.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.4; b.inputs['Distance'].default_value=.03; L.new(n.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); return m
class Seller:
    """water seller: wrapper that follows the legs and the wind, head-tie, basin of sachet water held with one hand"""
    def __init__(s,col,anim='f_walk_slow_01',phase=.3):
        s.p=Person('hawker',col,anim,phase); s.col=col; cl=cloth('ankara',((24,60,150),(30,170,235),(150,60,20),(235,235,225)),3); s.cl=cl; M.setdefault('pure',mat('pure',(.55,.68,.75),.12,coat=1))
        s.nu,s.nv=48,20; b=MB(); [b.quad(*[(0,0,0)]*4,cl,((i/s.nu*2,j/s.nv),((i+1)/s.nu*2,j/s.nv),((i+1)/s.nu*2,(j+1)/s.nv),(i/s.nu*2,(j+1)/s.nv))) for i in range(s.nu) for j in range(s.nv)]; s.sk=b.obj('wrapper',col,True)
        # head-tie: wound band with a knot; basin on a cloth ring
        h=MB(); n=36; T=[(-.045,.100,.122),(-.02,.110,.132),(.02,.112,.133),(.055,.105,.124),(.090,.090,.105),(.118,.062,.075),(.130,.0,.0)]
        for (z0,a0,b0),(z1,a1,b1) in zip(T,T[1:]):
            for i in range(n): f=lambda q,a,b_,z:(a*(1+.035*math.sin(q*3+z*60))*math.cos(q),b_*(1+.035*math.sin(q*3+z*60))*math.sin(q),z+.035*math.sin(q)*(z<.05)+.010*math.sin(q*2)); u,v=i*2*math.pi/n,(i+1)*2*math.pi/n; h.quad(f(u,a0,b0,z0),f(v,a0,b0,z0),f(v,a1,b1,z1),f(u,a1,b1,z1),cl,((i/n*2,z0*4),((i+1)/n*2,z0*4),((i+1)/n*2,z1*4),(i/n*2,z1*4)))
        from keke import weld
        for i in range(14):
            u,v=i*2*math.pi/14,(i+1)*2*math.pi/14; h.cyl((.075*math.cos(u),.075*math.sin(u),.135),(.075*math.cos(v),.075*math.sin(v),.135),.028,.028,cl,9)
        s.tie=weld(h.obj('headtie',col)); k=MB(); R=random.Random(9); n=40; bm=mat('basinm',(.02,.09,.30),.22,coat=.5); Z=[(.155,.0),(.155,.17),(.165,.20),(.27,.300),(.275,.318),(.268,.318),(.25,.29),(.18,.19)]
        for (z0,r0),(z1,r1) in zip(Z,Z[1:]):
            for i in range(n): u,v=i*2*math.pi/n,(i+1)*2*math.pi/n; k.quad((r0*math.cos(u),r0*math.sin(u),z0),(r0*math.cos(v),r0*math.sin(v),z0),(r1*math.cos(v),r1*math.sin(v),z1),(r1*math.cos(u),r1*math.sin(u),z1),bm)
        s.bas=weld(k.obj('basin',col)); w=TB()
        for j in range(60):    # pillow-shaped water sachets
            a,r_=R.random()*6.28,R.random()**.5*.225; z=.235+.11*(1-(r_/.25)**2)+R.uniform(-.01,.03); w.at(r_*math.cos(a),r_*math.sin(a),z,R.random()*6.28); g=[(-1,0),(-.6,.8),(0,1),(.6,.8),(1,0)]
            for (x0,h0),(x1,h1) in zip(g,g[1:]):
                for q0,q1 in ((-1,-.5),(-.5,.5),(.5,1)): e=lambda x,hh,q:(x*.062,q*.042,(hh*.018)*(1-q*q)+x*.012*math.sin(j)); w.quad(e(x0,h0,q0),e(x1,h1,q0),e(x1,h1,q1),e(x0,h0,q1),M['pure'])
        w.X=None; s.sac=weld(w.obj('sachets',col)); s.sac.parent=s.bas
    def pose(s,t,loc,yaw,wind=(0,0,0),duck=0.,walk=1.,look=None,sway=0.):
        p=s.p; p.place(loc,yaw); top=Vector(loc)+Vector((0,0,1.70)); R=Matrix.Rotation(yaw,3,'Z'); add={'Spine1':(6*duck,0,0),'Neck':(-4*duck,0,0)}; still=dict(still=1.,calm=('f_idle_neutral_01',mix_(1.,.48,walk)))
        p.pose(t,add=add,**still); hd=p.at('Head'); hq=(p.W.to_3x3().normalized()@p.P['Bip01 Head'].to_3x3()@p.rest['Bip01 Head'].to_3x3().inverted()@p.W.to_3x3().normalized().inverted()); c=hd+Vector((0,0,.115))+R@Vector((0,.028,0))
        rim=lambda sd,k=.285:c+R@Vector((sd*k,.03,.262-.03*duck)); H={'R':rim(1)}
        if duck>.15: H['L']=rim(-1)
        p.pose(t,hands=H,elbow={'R':(1,.25,.1),'L':(-1,.25,.1)},add=add,**still)
        tilt=Euler((.03*math.sin(t*3.1)+.06*duck,.03*math.sin(t*2.3+1)+sway,yaw)); s.tie.location=c-Vector((0,0,.0)); s.tie.rotation_euler=(hq.to_euler().x*.6,0,yaw); s.bas.location=c; s.bas.rotation_euler=tilt
        # wrapper: at every height it goes round both legs, hem lags with the wind
        g=lambda n:p.at(n); hipL,hipR,knL,knR,anL,anR=[g(x) for x in ('L Thigh','R Thigh','L Calf','R Calf','L Foot','R Foot')]; rx=R@Vector((1,0,0)); ry=R@Vector((0,1,0)); V_=np.zeros((s.nu*s.nv*4,3),np.float32); W_=Vector(wind); L_=[]
        for j in range(s.nv+1):
            u=j/s.nv; zt=hipL.z*.5+hipR.z*.5+.12; z=zt-u*(zt-loc[2]-.125)
            def leg(h,k,a):     # where this leg is at height z
                for p0,p1 in ((h,k),(k,a)):
                    if z>=min(p0.z,p1.z) or p1 is a: v=max(0,min(1,(p0.z-z)/max(.03,p0.z-p1.z))); return p0.lerp(p1,v)
            a,b_=leg(hipL,knL,anL),leg(hipR,knR,anR); m=(a+b_)/2; m.z=z; dx=abs((a-b_).dot(rx))/2; dy=abs((a-b_).dot(ry))/2; th=.105-.035*min(1,u*1.2); tp=min(1,u*5); w0=max(.140+.028*tp,dx+th*tp); d0=max(.108+.022*tp,dy*1.02+th*tp); m+=W_*.028*u*u*(1+.25*math.sin(t*11+u*4)); ring=[]
            for i in range(s.nu+1):
                an=i*2*math.pi/s.nu; f=1+u*(.045*math.sin(an*5+.6)+.03*math.sin(an*9+t*1.3))+u*u*min(.10,W_.length*.012)*math.sin(an*4+t*17); ring.append(m+rx*w0*f*math.cos(an)+ry*d0*f*math.sin(an))
            L_.append(ring)
        k=0
        for i in range(s.nu):
            for j in range(s.nv): V_[k]=L_[j][i]; V_[k+1]=L_[j][i+1]; V_[k+2]=L_[j+1][i+1]; V_[k+3]=L_[j+1][i]; k+=4
        s.sk.data.vertices.foreach_set('co',V_.ravel()); N_=np.zeros_like(V_)     # smooth normals by hand: outwards
        for q in range(0,len(V_),4): pass
        s.sk.data.update()
        if not s.sk.modifiers: w=s.sk.modifiers.new('w','WELD'); w.merge_threshold=.0004; z=s.sk.modifiers.new('z','SOLIDIFY'); z.thickness=.004
BAKED=[]
mix_=lambda a,b,u:a+(b-a)*u
def under(p):
    """nothing of the trousers is left under the wrapper, so nothing can poke through"""
    import bmesh; bpy.context.view_layer.update(); mw=p.mesh.matrix_world; q=bmesh.new(); q.from_mesh(p.mesh.data); bmesh.ops.delete(q,geom=[f for f in q.faces if (lambda c:abs(c.x)<.36 and .155<c.z<.90)(mw@f.calc_center_median())],context='FACES'); q.to_mesh(p.mesh.data); q.free()
def mesh_from(z,name):
    b=bpy.data.meshes.new(name); q=z['fs']; st=np.r_[0,np.cumsum(q)]; fi=z['fi'].tolist(); b.from_pydata(z['co'].tolist(),[],[fi[st[k]:st[k+1]] for k in range(len(q))]); b.polygons.foreach_set('use_smooth',[True]*len(q)); u=b.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',z['uv'].ravel()); return b
def numbers(a,M_=None):
    """a mesh as arrays"""
    if M_ is not None: a.transform(M_)
    co=np.empty(len(a.vertices)*3,np.float32); a.vertices.foreach_get('co',co); uv=np.empty(len(a.loops)*2,np.float32); a.uv_layers.active.data.foreach_get('uv',uv); fi=np.empty(len(a.loops),np.int32); a.loops.foreach_get('vertex_index',fi); fs=np.empty(len(a.polygons),np.int32); a.polygons.foreach_get('loop_total',fs); mi=np.empty(len(a.polygons),np.int32); a.polygons.foreach_get('material_index',mi); mt=[m.name.split('.')[0].split('_')[-1] for m in a.materials]
    return dict(co=co.reshape(-1,3),uv=uv,fi=fi,fs=fs,mi=mi,mats=np.array(mt))
def save_body(p):
    """rest shape (smoothed once), the four strongest joints of every point, and the joints themselves"""
    for m in p.mesh.modifiers: m.show_viewport=m.type=='SUBSURF'
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); a=bpy.data.meshes.new_from_object(p.mesh.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); g={v.index:v.name for v in p.mesh.vertex_groups}; nm=p.names; z=numbers(a,p.arm.matrix_world.inverted()@p.mesh.matrix_world); n=len(z['co']); wi=np.zeros((n,4),np.int32); ww=np.zeros((n,4))
    for v in a.vertices:
        q=sorted(((x.weight,nm.index(g[x.group])) for x in v.groups if g.get(x.group) in nm),reverse=True)[:4]
        for k,(w,b) in enumerate(q): wi[v.index,k]=b; ww[v.index,k]=w
    ww/=ww.sum(1,keepdims=True)+1e-9; np.savez(f'{D}/{p.who}_body.npz',**z,wi=wi,ww=ww,names=np.array(nm),rest=np.array([np.array(p.rest[k]) for k in nm]),par=np.array([p.par[k] or '' for k in nm]),arm=np.array(p.arm.matrix_basis)); print(p.who,n,'points')
def bake():
    """freezes the background people once, in a clean process, into crowd.blend"""
    col=bpy.context.scene.collection
    for who,an in (('mallam','m_idle_neutral_01'),('mallam','m_gestic_talk_relaxed_01'),('denim','m_idle_look_around_01'),('denim','m_walk_slow_01'),('afro','m_gestic_listen_relaxed_01'),('afro','m_walk_slow_01'),('hood','m_cell_phone_textmessage'),('hood','m_walk_slow_01'),('hijab','f_gestic_talk_relaxed_01'),('hijab','f_walk_slow_01'),('denim','m_gestic_talk_relaxed_01'),('hijab','f_idle_neutral_01')):
        p=Person(who,col,an,phase=1.7+len(BAKED)*.37,sub=0); p.place((0,0,0),0); p.pose(0); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=p.mesh.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,depsgraph=dg); np.savez(f'{D}/crowd{len(BAKED)}.npz',who=who,**numbers(me,p.mesh.matrix_world)); BAKED.append(me)
    print('crowd',len(BAKED))
def crowd(places,col):
    """everyone in the background: the same real bodies in different recorded poses, shirts in different colours"""
    if not BAKED:
        MT={}
        for i in range(12):
            z=np.load(f'{D}/crowd{i}.npz',allow_pickle=True); w=str(z['who']); me=mesh_from(z,'crowd%d'%i)
            for q in z['mats']:
                if (w,str(q)) not in MT: MT[w,str(q)]=material(w,str(q),textures(w))
                me.materials.append(MT[w,str(q)])
            me.polygons.foreach_set('material_index',z['mi']); me.update(); BAKED.append(me)
    T=[(1,1,1),(1,.55,.45),(.5,.65,1),(.95,.85,.4),(.5,.9,.55),(.35,.35,.38),(.9,.6,.85),(.75,.72,.65)]
    for i,(x,y,z,yaw,sc) in enumerate(places):
        o=bpy.data.objects.new('bg',BAKED[(i*7+int(x*3))%len(BAKED)]); o.location=(x,y,z); o.rotation_euler=(0,0,yaw); o.scale=(sc,)*3; o.color=(*T[(i*5+int(y))%len(T)],1); col.objects.link(o)
if __name__=='__main__':     # run once after people_fetch.py: turns movements and textures into small ready files
    PREP=1; bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in sorted(os.listdir(D)):
        if f.endswith('.max.fbx'): n=f[:-8]; q=clip(n)[1]; print(n,q.shape)
    for w in WHO: textures(w)
    bake()
    for w in WHO:
        p=Person(w,bpy.context.scene.collection,'m_idle_neutral_01')
        if w=='hawker': under(p)
        save_body(p)
    print('people ready',flush=True); os._exit(0)
