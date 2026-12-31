"""Police helicopter (invented, no real force). Origin = centre of the cabin, nose +Y, metres. Returns parts that move on their own."""
import math, bpy
from mathutils import Vector
from keke import grid, weld, tube, mix, kmats
from world2 import W, M, mat, light, MB
PI=math.pi
ST=[(3.02,.03,-.22,-.28),(2.90,.30,-.02,-.55),(2.60,.56,.22,-.78),(2.15,.76,.56,-.95),(1.55,.89,.90,-1.03),(.9,.94,1.06,-1.05),(-.2,.95,1.10,-1.04),(-1.1,.90,1.10,-.98),(-1.8,.76,1.08,-.76),(-2.4,.54,1.04,-.34),(-3.0,.34,1.00,.14),(-3.6,.25,.96,.38),(-5.4,.19,.92,.52),(-7.5,.13,.88,.62)]
def sec(y):
    for a,b in zip(ST,ST[1:]):
        if y>=b[0]: u=(a[0]-y)/(a[0]-b[0]); return [mix(p,q,u) for p,q in zip(a[1:],b[1:])]
    return ST[-1][1:]
def skin(y,a,o=0.):
    w,t,b=sec(y); c,s=math.cos(a),math.sin(a); e=.80; h=(t-b)/2; return ((w+o)*math.copysign(abs(c)**e,c),y,(t+b)/2+(h+o)*math.copysign(abs(s)**e,s))
def helicopter(col):
    K=kmats(); root=bpy.data.objects.new('heli',None); col.objects.link(root); P=W.paint('heliP',(.010,.022,.060),.15,.26,False); WH=W.paint('heliW',(.62,.63,.64),0,.3,False); GL=K['glass']; DK=M['dark']; b=MB()
    ys=[mix(3.02,2.4,(i/12)**1.3) for i in range(12)]+[mix(2.4,-3.0,i/54) for i in range(54)]+[mix(-3.0,-7.5,i/16) for i in range(17)]; n=56
    def m(y,a):
        d=math.degrees(a)%360; d=180-d if 90<d<270 else d-360 if d>=270 else d; x,_,z=skin(y,a)   # d: -90 belly .. 90 roof, both sides alike
        if 1.02<y<2.86 and -6<d<74 and abs(x)>.035 and not(1.55<y<1.62 and d<34): return GL           # windscreen, split by a centre post
        if 1.75<y<2.72 and -58<d<-20 and abs(x)>.10: return GL                                      # chin windows
        if -.98<y<.90 and -4<d<44 and not(-.10<y<-.02): return GL                                    # doors
        if -1.75<y<-1.10 and 2<d<38: return GL
        if y<2.3 and -.36<z<-.24 and y>-2.2: return WH
        if y<-3.2 and .66<z<.76: return WH
        return P
    for y0,y1 in zip(ys,ys[1:]):
        for i in range(n): a,c=i*2*PI/n,(i+1)*2*PI/n; b.quad(skin(y0,a),skin(y0,c),skin(y1,c),skin(y1,a),m((y0+y1)/2,(a+c)/2))
    # engine housing, exhausts, mast
    H=[(1.0,.10,1.10),(.6,.40,1.34),(-.1,.52,1.56),(-1.2,.52,1.58),(-2.0,.40,1.44),(-2.7,.16,1.12)]
    for (y0,w0,z0),(y1,w1,z1) in zip(H,H[1:]):
        for i in range(16): f=lambda y,w,z,q:(w*math.cos(q),y,.95+(z-.95)*math.sin(q)**.7 if math.sin(q)>0 else .95); a,c=PI*i/16,PI*(i+1)/16; b.quad(f(y0,w0,z0,a),f(y0,w0,z0,c),f(y1,w1,z1,c),f(y1,w1,z1,a),P)
    for q in (-1,1): b.cyl((q*.34,-1.7,1.28),(q*.52,-2.25,1.36),.13,.15,M['steel'],16); b.cyl((q*.52,-2.24,1.36),(q*.34,-1.8,1.29),.14,.10,M['black'],16); b.box(q*.50,-.6,1.18,q*.545,.1,1.42,M['black'])
    b.cyl((0,0,1.5),(0,0,2.0),.10,.075,M['steel'],14); b.cyl((0,0,1.60),(0,0,1.66),.24,.24,DK,18); [b.cyl((.2*math.cos(a),.2*math.sin(a),1.64),(.13*math.cos(a+.3),.13*math.sin(a+.3),1.94),.014,.014,M['steel'],6) for a in (0,PI/2,PI,PI*1.5)]
    # tail: fin, tailplane with end plates
    def fin(x,pts,t=.05): b.quad(*[(x-t,*p) for p in pts],P); b.quad(*[(x+t,*p) for p in pts[::-1]],P); [b.quad((x-t,*p),(x+t,*p),(x+t,*q),(x-t,*q),P) for p,q in zip(pts,pts[1:]+pts[:1])]
    fin(0,[(-6.9,.86),(-7.7,.80),(-8.35,2.25),(-7.95,2.25)]); fin(0,[(-7.0,.62),(-7.5,.62),(-7.9,.02),(-7.7,.02)],.035); b.box(-1.25,-6.55,.70,1.25,-6.10,.745,P); [fin(q*1.25,[(-6.0,.40),(-6.62,.34),(-6.75,1.15),(-6.35,1.15)],.025) for q in (-1,1)]
    # skids
    for q in (-1,1):
        tube(b,[(q*1.12,2.25,-1.42),(q*1.12,1.95,-1.60),(q*1.12,1.6,-1.66),(q*1.12,-1.75,-1.66)],.045,DK,10); b.box(q*1.02,-.7,-1.50,q*1.22,.9,-1.47,DK)
        for y in (1.05,-1.0): tube(b,[(0,y,-1.02),(q*.45,y,-1.08),(q*.88,y,-1.32),(q*1.12,y,-1.64)],.038,DK,9)
    for y,h in ((-2.2,.0),(.2,-.28)): b.quad((0,y,-.98 if y>0 else -.6),(0,y-.16,-.98 if y>0 else -.6),(0,y-.22,-1.24 if y>0 else -.84),(0,y-.12,-1.24 if y>0 else -.84),WH)
    # cabin: floor, panel, two crew shapes, seats; seen through the glass
    b.box(-.72,-1.0,-.80,.72,2.2,-.74,DK); b.box(-.62,1.72,-.74,.62,2.02,.10,DK); pn=mat('hpanel',(.02,.02,.02),.4,emit=(.25,.95,.62),es=1.6); [b.box(-.55+i*.29,1.700,-.12+(i%2)*.03,-.34+i*.29,1.715,.06,pn) for i in range(4)]; b.box(-.62,-1.02,-.74,.62,-.96,.95,DK)
    for q in (-1,1):
        b.box(q*.18,.72,-.74,q*.62,1.2,-.36,DK); b.box(q*.18,.62,-.36,q*.62,.74,.42,DK); b.cyl((q*.40,.90,-.36),(q*.40,.86,.24),.20,.17,K['shirt'],12); b.cyl((q*.40,.88,.22),(q*.40,.90,.32),.06,.06,M['skin'],8)
        for z0,z1,r0,r1 in ((.30,.36,.08,.125),(.36,.50,.125,.13),(.50,.57,.13,.08),(.57,.60,.08,0)): b.cyl((q*.40,.90,z0),(q*.40,.90,z1),r0,r1,WH,14)
        b.cyl((q*.38,.98,.10),(q*.34,1.42,-.14),.05,.04,K['shirt'],8)
    # lights on the body
    red=mat('hred',(.3,0,0),.3,emit=(1,.02,.01),es=60); grn=mat('hgrn',(0,.3,.02),.3,emit=(.03,1,.18),es=45); wht=mat('hwht',(1,1,1),.3,emit=(1,.97,.9),es=40); bea=mat('hbeacon',(.3,0,0),.3,emit=(1,.03,.01),es=1)
    b.cyl((-1.27,-6.05,.72),(-1.27,-5.98,.72),.04,.04,red,8); b.cyl((1.27,-6.05,.72),(1.27,-5.98,.72),.04,.04,grn,8); b.box(-.05,-8.38,2.18,.05,-8.33,2.28,wht); b.cyl((0,-1.35,1.57),(0,-1.35,1.70),.07,.05,bea,12); b.cyl((0,-.2,-1.04),(0,-.2,-1.16),.06,.07,bea,12)
    b.cyl((-.42,2.35,-.78),(-.42,2.45,-.98),.13,.15,M['black'],18); b.cyl((-.42,2.45,-.98),(-.42,2.45,-1.10),.15,.09,M['glassd'],18)          # camera ball
    o=weld(b.obj('heliB',col)); o.parent=root
    BU=light('POINT',(0,-1.35,1.95),1,(1,.03,.015),size=.08,parent=root,col_=col); BD=light('POINT',(0,-.2,-1.45),1,(1,.03,.015),size=.08,parent=root,col_=col); c=light('AREA',(0,1.55,.02),1.6,(.35,1,.7),(math.radians(-70),0,0),.7,parent=root,col_=col); c.visible_camera=False; c.visible_glossy=False; c=light('POINT',(0,-.4,.8),1.2,(1,.25,.12),size=.1,parent=root,col_=col); c.visible_glossy=False
    # main rotor: four real blades (blurred by the shutter) and a faint swept disc that catches light
    ro=bpy.data.objects.new('rotor',None); ro.parent=root; ro.location=(0,0,1.95); ro.rotation_euler=(math.radians(-3),0,0); col.objects.link(ro); r=MB(); r.cyl((0,0,-.08),(0,0,.10),.17,.13,M['steel'],14); tip=mat('btip',(.75,.45,.02),.5)
    for k in range(4):
        a=k*PI/2; f=lambda u,v,z:(math.cos(a)*u-math.sin(a)*v,math.sin(a)*u+math.cos(a)*v,z+.035*u-.0012*u*u); r.cyl(f(.1,0,0),f(.75,0,0),.055,.05,M['steel'],8)
        for u0,u1,mt in ((.7,4.75,DK),(4.75,5.15,tip)): r.quad(f(u0,-.15,.0),f(u1,-.15,.0),f(u1,.15,.03),f(u0,.15,.03),mt)
    o=r.obj('blades',col); o.parent=ro
    d,N,L,p=W.new('hdisc'); N.remove(p); tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.86,.87,.88,1); g=N.new('ShaderNodeBsdfDiffuse'); g.inputs[0].default_value=(.34,.35,.37,1); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.16; L.new(tr.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs['Surface']); e=MB()
    for i in range(64): a,c=i*2*PI/64,(i+1)*2*PI/64; z=lambda u:.035*u-.0012*u*u+.012; [e.quad((u0*math.cos(a),u0*math.sin(a),z(u0)),(u1*math.cos(a),u1*math.sin(a),z(u1)),(u1*math.cos(c),u1*math.sin(c),z(u1)),(u0*math.cos(c),u0*math.sin(c),z(u0)),d) for u0,u1 in ((.7,2.5),(2.5,5.14))]
    o=e.obj('disc',col,True); o.parent=ro; o.visible_shadow=False
    tl=bpy.data.objects.new('trotor',None); tl.parent=root; tl.location=(.24,-7.95,1.55); col.objects.link(tl); r=MB(); r.cyl((-.2,0,0),(.05,0,0),.06,.05,M['steel'],10)
    for k in range(4): a=k*PI/2; f=lambda u,v:(.03,math.cos(a)*u-math.sin(a)*v,math.sin(a)*u+math.cos(a)*v); r.quad(f(.08,-.06),f(.92,-.06),f(.92,.06),f(.08,.06),DK)
    for i in range(32): a,c=i*2*PI/32,(i+1)*2*PI/32; r.quad((.02,0,0),(.02,0,0),(.02,.95*math.cos(c),.95*math.sin(c)),(.02,.95*math.cos(a),.95*math.sin(a)),d)
    o=r.obj('tblades',col); o.parent=tl; o.visible_shadow=False
    # searchlight on its own mount: always points where the beam goes. Beam leaves from the glass
    gm=bpy.data.objects.new('gimbal',None); gm.parent=root; gm.location=GIM; gm.rotation_mode='QUATERNION'; col.objects.link(gm); r=MB(); r.cyl((0,0,.34),(0,0,-.16),.17,.235,M['black'],28); r.cyl((0,0,-.16),(0,0,-.20),.235,.225,M['steel'],28); r.cyl((0,0,-.185),(0,0,-.186),.215,.0,mat('hlens',(1,1,1),.4,emit=(.86,.94,1),es=520),28); r.cyl((0,0,.34),(0,0,.36),.17,.0,M['black'],28); [r.box(q*.24,-.03,-.02,q*.28,.03,.40,DK) for q in (-1,1)]; o=r.obj('lampH',col); o.parent=gm
    return dict(root=root,rotor=ro,tail=tl,gimbal=gm,up=BU,down=BD)
GIM=(.42,2.2,-1.28)
