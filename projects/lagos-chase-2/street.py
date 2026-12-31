"""Everything alive at the roadside in shots 1 and 2: the cast, their props, and what the wind moves. One call per frame: STREET.frame(shot,t)."""
import math, random, bpy, numpy as np
from mathutils import Vector, Matrix, Euler
import world2 as V, people as Q, wind as A, keke
from world2 import W, M, mat, MB, TB, light
ss=A.ss; mix=Q.mix_
class Street:
    def __init__(s,col):
        s.col=col; s.now=None; sx,sy=V.SUYA; s.g=(sx,sy)
        s.mallam=Q.Person('mallam',col,'m_work_mid',1.2); s.buyer=Q.Person('denim',col,'m_gestic_talk_relaxed_01',2.0); s.phone=Q.Person('afro',col,'m_cell_phone_textmessage',.6); s.driver=Q.Person('hood',col,'m_sit_chair_idle_look_around',.4); s.wait=Q.Person('hijab',col,'f_idle_look_around_01',1.); s.sell=Q.Seller(col)
        scr=mat('phoneS',(.1,.1,.1),.2,emit=(.62,.80,1),es=6); b=MB(); b.box(-.036,-.004,-.075,.036,.004,.075,M['black']); b.quad((.033,.0045,-.068),(-.033,.0045,-.068),(-.033,.0045,.068),(.033,.0045,.068),scr); s.ph=b.obj('phone',col); s.phL=light('AREA',(0,0,0),.16,(.62,.80,1),None,.12,col_=col); s.phL.visible_camera=False
        b=MB(); st=mat('raffia',(.20,.125,.045),.8,bump=.8,scale=60)     # woven hand fan
        for i in range(24): a,c=i*2*math.pi/24,(i+1)*2*math.pi/24; b.quad((0,.0,.20),(0,.0,.20),(.13*math.cos(c),.004,.20+.13*math.sin(c)),(.13*math.cos(a),.004,.20+.13*math.sin(a)),st); b.quad((0,-.003,.20),(0,-.003,.20),(.13*math.cos(a),0,.20+.13*math.sin(a)),(.13*math.cos(c),0,.20+.13*math.sin(c)),st)
        b.cyl((0,0,-.05),(0,0,.10),.010,.010,M['wood'],7); s.fan=b.obj('fan',col); s.fan.scale=(.8,.8,.8)
        b=MB(); b.quad((-.17,-.10,0),(.17,-.10,0),(.15,-.11,.30),(-.15,-.11,.30),M['um1']); b.quad((.17,.10,0),(-.17,.10,0),(-.15,.11,.30),(.15,.11,.30),M['um1']); b.quad((-.17,.10,0),(-.17,-.10,0),(-.15,-.11,.30),(-.15,.11,.30),M['um1']); b.quad((.17,-.10,0),(.17,.10,0),(.15,.11,.30),(.15,-.11,.30),M['um1']); s.bag=b.obj('bag',col)
        # market umbrella over the grill table, on a pole that rocks in its stand
        n=8; r=1.45; b=MB(); cl=(mat('umA',(.50,.035,.025),.7,bump=.15,scale=6),mat('umB',(.70,.68,.62),.7,bump=.15,scale=6))
        for i in range(n):
            a,c=i*2*math.pi/n,(i+1)*2*math.pi/n
            for k in range(6): u0,u1=k/6,(k+1)/6; f=lambda q,u,e=0:(r*u*math.cos(q),r*u*math.sin(q),2.62-.50*u**1.7); mid=(a+c)/2; g=lambda q,u:(lambda p:(p[0]*(1-.05*u),p[1]*(1-.05*u),p[2]-.045*u))(f(q,u)); b.quad(f(a,u0),g(mid,u0),g(mid,u1),f(a,u1),cl[i%2]); b.quad(g(mid,u0),f(c,u0),f(c,u1),g(mid,u1),cl[i%2])
            b.cyl((0,0,2.60),(r*math.cos(a),r*math.sin(a),2.105),.007,.007,M['steel'],4); q0=(r*math.cos(a),r*math.sin(a),2.115); q1=(r*math.cos(c),r*math.sin(c),2.115); m_=((q0[0]+q1[0])/2*.955,(q0[1]+q1[1])/2*.955,2.075); b.quad(q0,m_,(m_[0],m_[1],m_[2]-.13),(q0[0],q0[1],q0[2]-.13),cl[i%2]); b.quad(m_,q1,(q1[0],q1[1],q1[2]-.13),(m_[0],m_[1],m_[2]-.13),cl[i%2])
        b.cyl((0,0,0),(0,0,2.66),.022,.018,M['steel'],8); s.umb=keke.weld(b.obj('umbrella',col)); s.umb.location=(sx+1.35,sy+1.5,.1)
        # litter
        R=random.Random(3); ny=[]
        for nm,c,tr in (('nyB',(.02,.02,.025),.0),('nyW',(.70,.72,.74),.35),('nyP',(.10,.20,.55),.2)): m,N,L,p=W.new(nm); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.25; p.inputs['Alpha'].default_value=.80 if tr else .96; ny.append(m)
        K=dict(nylon=ny,paper=[M['paper'],mat('news',(.36,.35,.32),.85)],sachet=[M['pure']],leaf=[mat('lf1',(.10,.085,.02),.6),mat('lf2',(.055,.07,.015),.6)],dust=[M['paper'],mat('lf3',(.09,.06,.03),.8)]); s.lm={}
        for k,ms in K.items():
            for j,m in enumerate(ms):
                b=MB(); n=5; cr=dict(nylon=.45,paper=.16,sachet=.12,leaf=.25,dust=.1)[k]; H=[[R.uniform(-1,1)*cr for _ in range(n+1)] for _ in range(n+1)]; asp=dict(nylon=.9,paper=.7,sachet=.7,leaf=.42,dust=.8)[k]; P=lambda i,l:((i/n*2-1)*(1-.4*(k=='leaf')*abs(l/n*2-1)),(l/n*2-1)*asp,H[i][l]*(1-.0))
                for i in range(n):
                    for l in range(n): b.quad(P(i,l),P(i+1,l),P(i+1,l+1),P(i,l+1),m)
                o=keke.weld(b.obj('lit',col)); s.lm.setdefault(k,[]).append(o.data); bpy.data.objects.remove(o)
        s.lit=[bpy.data.objects.new('lit',s.lm['leaf'][0]) for _ in range(460)]; [col.objects.link(o) for o in s.lit]
        s.wires=[o for o in bpy.data.objects if o.name.startswith('bulbspan')]
        # slack nylon over the back of a stall and kaftan hem use the same idea: a sheet pushed by the gust
        s.kaf=s.kaftan(s.mallam)
    def kaftan(s,p):
        """lower half of the long shirt can billow: a push to one side plus moving folds"""
        c=(np.array(p.arm.matrix_basis)@p.co.T).T[:,:3]; m=(c[:,2]>.40)&(c[:,2]<.95)&(abs(c[:,0])<.36); w=np.clip((.95-c[:,2])/.5,0,1)**1.4*m; a=np.arctan2(c[:,1],c[:,0]); inv=np.linalg.inv(np.array(p.arm.matrix_basis))[:3,:3]
        side=np.zeros((len(c),4)); side[:,:3]=(np.array([[-1.,0,.15]])*w[:,None])@inv.T; f=np.zeros((len(c),4)); f[:,:3]=(np.c_[np.cos(a),np.sin(a),0*a]*w[:,None])@inv.T; return side,f,a*5+c[:,2]*9
    def setup(s,sh):
        T=sh['n']/24*sh.get('rate',1)+.2; s.now=sh['name']; w=s.w=A.Wind(sh['cars']); s.L=A.Litter(w,T,n=len(s.lit)); sx,sy=s.g
        s.su=A.Swing(w,T,(sx+1.35,sy+1.5,2.4),(0,1),.030,.9,.16,.30); s.su2=A.Swing(w,T,(sx+1.35,sy+1.5,2.4),(1,0),.030,.9,.16,.25); s.sw=[A.Swing(w,T,tuple(o.location),(math.cos(o['ang']),math.sin(o['ang'])),.055,.8,.10,.9) for o in s.wires]
        s.body=A.Swing(w,T,(sx-.8,sy,1.2),(0,1),.05,1.1,.5,.6); s.sb=A.Swing(w,T,(7.8,18.5,1.2),(0,1),.05,1.1,.5,.8)
        for i,(o,p) in enumerate(zip(s.lit,s.L.P)): o.data=s.lm[p['k']][p['m']%len(s.lm[p['k']])]
    def frame(s,sh,t,dt,cars,key,MV):
        if s.now!=sh['name']: s.setup(sh)
        sx,sy=s.g; w=s.w; hero=sh['cars']['hero']['p']; react=sh.get('react',99.); hero=sh['cars'][sh['second'][1]]['p'] if t>sh.get('second',(99,))[0] else hero; hx,hy,_=hero(t+.06); alarm=ss(react,react+.45,t); ev=Vector((hx,hy,1.0)); g=s.body.at(t); tm=sh.get('clock',0.)+t
        # mallam: one hand fans the coals, one turns a stick; looks up when the noise comes
        bl=w.at(sx+.68,sy,.7,t); sd,fo,ph=s.kaf; s.mallam.blow=sd*max(-.06,min(.20,bl[1]*.016))+fo*(np.sin(ph+tm*17)*min(.05,.004+math.hypot(*bl[:2])*.006))[:,None]
        p=s.mallam; p.place((sx+.68,sy-.02,.1),math.pi/2+.08); f=math.sin(tm*2*math.pi*2.3)*(1-.9*alarm); hr=(sx+.22,sy+.30+.05*f,1.22+.05*f); hl=(sx+.12+.02*math.sin(tm*2),sy-.24,1.12); p.pose(tm,hands={'R':hr,'L':hl},look=(ev,.75*alarm) if alarm>.02 else ((sx,sy,1.0),.55),add={'Spine1':(5-5*alarm,0,0)}); h=p.at('R Hand'); s.fan.location=h+Vector((-.05,0,.0)); s.fan.rotation_euler=(0,math.radians(-105+16*f),.25)
        # buyer: mid conversation, turns, leans back from the gust
        p=s.buyer; p.place((sx-.92,sy-.10,.1),-math.pi/2+.10+.35*alarm); p.pose(tm,look=(ev,.9*alarm) if alarm>.02 else ((sx+.7,sy,1.62),.8),add={'Spine1':(-22*g,8*g,0),'Spine2':(-8*g,0,0)})
        # man on his phone by the generator
        p=s.phone; p.place((9.05,16.6,.1),.25); p.pose(tm,look=(ev,.95*ss(react+.10,react+.6,t)) if t>react+.10 else None,add={'Spine1':(-10*g,0,0)}); h=p.at('R Hand'); hd=p.at('Head'); d=(hd+Vector((0,0,.08))-h).normalized(); s.ph.location=h+d*.05+Vector((0,0,.05)); s.ph.rotation_euler=d.to_track_quat('Y','Z').to_euler(); s.phL.location=s.ph.location+d*.03; s.phL.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        # woman waiting for transport with a bag
        p=s.wait; p.place((9.55,13.4,.1),.35); p.pose(tm,look=(ev,.8*alarm) if alarm>.02 else ((6.2,21.,1.2),.5),hands={'L':(9.55-.30,13.4+.06,.86)},add={'Spine1':(-9*s.sb.at(t),0,0)}); s.bag.location=p.at('L Hand')-Vector((0,0,.36)); s.bag.rotation_euler=(.35*s.sb.at(t),0,.35)
        # water seller: walks along the kerb, stops, holds her basin with both hands
        y0=sh.get('sell',16.4); v=.62; ts=react+.15; y=y0+v*(t if t<ts else ts+(1-math.exp(-(t-ts)*4))/4); wk=1-ss(ts,ts+.5,t); wd=w.at(7.95,y,.6,t); s.sell.pose(min(tm,sh.get('clock',0.)+ts+.35*(1-math.exp(-max(0,t-ts)*3))) if t>ts else tm,(7.98,y,.1),-.10+.45*ss(ts,ts+.6,t),wind=wd,duck=ss(ts,ts+.35,t),walk=wk,sway=.10*s.sb.at(t))
        # keke driver sits on the real seat and holds the real handlebar
        k=cars.get('keke_1p')
        if k and 'keke_1p' in sh['cars']:
            mw=k.root.matrix_basis@k.body.matrix_basis; on=lambda v:mw@Vector(v); y_=mw.to_euler().z; p=s.driver; p.place(on((0,.05,.0)),mw.to_euler()); p.pose(tm,seat=on((0,.05,.83)),hands={'L':on((-.35,.45,1.02)),'R':on((.35,.45,1.02))},look=(ev if t<sh.get('passed',9) else (hx,hy,1.),.85*alarm) if alarm>.02 else (on((.2,6,1.0)),.6),elbow={'L':(-.7,-.2,-1),'R':(.7,-.2,-1)})
        # things without a will of their own
        s.umb.rotation_euler=(-s.su.at(t)*1.0,s.su2.at(t),0)
        for o,q in zip(s.wires,s.sw):
            for j in (0,1,2): a=q.at(t+(j-1)*dt)+.03*math.sin(tm*1.3+o['ang']); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Matrix.Rotation(a,3,Vector(o['axis'])).to_quaternion(); o.keyframe_insert('rotation_quaternion',frame=j)
            MV.append(o)
        for o,p in zip(s.lit,s.L.P):
            for j in (0,1,2): x,y,z,a,b,c=s.L.at(p,t+(j-1)*dt); key(o,j,(x,y,z),(a,b,c))
            o.scale=(p['size'],)*3; MV.append(o)

class Driver:
    """the driver's own arms, seen from his eyes: grey sleeves, hands on the moving wheel. Only forearms and hands exist"""
    def __init__(s,col):
        s.p=p=Q.Person('hood',col,'m_sit_chair_idle_neutral_01',.5); keep=[i for i,n in enumerate(p.names) if any(k in n for k in ('Forearm','Hand','Finger'))]; w=np.isin(p.wi,keep)*p.ww; ok=w.sum(1)>.35; me=p.mesh.data; import bmesh; b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[f for f in b.faces if not all(ok[v.index] for v in f.verts)],context='FACES_ONLY'); b.to_mesh(me); b.free()
    def frame(s,mw,turn_,t):
        """mw: car matrix, turn_: how far the wheel is turned"""
        p=s.p; on=lambda v:mw@Vector(v); e=mw.to_euler(); p.place(on((-.36,-.36,-.10)),e); c=Vector((-.36,.33,.60)); Rx=Matrix.Rotation(math.radians(66),3,'X'); H={};G={}
        for sd,a0 in (('R',.62),('L',math.pi-.62)):
            a=a0+turn_; rim=Rx@Vector((.168*math.cos(a),.168*math.sin(a),0)); out=Rx@Vector((math.cos(a),math.sin(a),0)); tan=Rx@Vector((-math.sin(a),math.cos(a),0))*(1 if sd=='R' else -1); back=Rx@Vector((0,0,1)); q=1 if sd=='R' else -1
            H[sd]=on(c+rim+out*.030+back*.040-tan*.045); G[sd]=(tuple(tan*.55-back*.75+out*.10),tuple(-out*.9-back*.3),(38,52,34),(18,20,10))
        p.pose(t,seat=on((-.36,-.40,.30)),hands=H,elbow={'L':(-.8,-.5,-.9),'R':(.8,-.5,-.9)},grip=G)
