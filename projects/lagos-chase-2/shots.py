"""Lagos chase 2, twelve shots as data. Seconds, metres. 24 fps, 10 frames a beat. No Blender needed here."""
import math
from geo import B,Byaw,ramp,OTHER
FPS=24
def ss(a,b,x): u=max(0,min(1,(x-a)/(b-a))); return u*u*(3-2*u)
def mix(a,b,u): return a+(b-a)*u
def mv(a,b,u): return tuple(mix(p,q,u) for p,q in zip(a,b))
def nz(t,s=0): return (math.sin(t*5.1+s)+.6*math.sin(t*11.3+s*2.1+1)+.35*math.sin(t*23.7+s*3.7))/1.95
def lane(*k):
    def f(t):
        v=k[0][1]
        for (a,xa),(b,xb) in zip(k,k[1:]): v+=(xb-xa)*ss(a,b,t)
        return v
    return f
fx=lambda x:(x if callable(x) else (lambda t:x))
def od(x,y0,v,slip=None): x=fx(x); return dict(p=lambda t:(x(t),y0+v*t,0),slip=slip,s=lambda t:y0+v*t)                 # Oshodi, our way
def oo(x,y0,v): return dict(p=lambda t:(x,y0-v*t,0),slip=None,rev=1)                                                    # Oshodi, oncoming side
def bd(s0,v,x,slip=None): x=fx(x); return dict(p=lambda t:B(s0+v*t,x(t)),slip=slip,s=lambda t:s0+v*t)                   # bridge, our way
def bo(s0,v,x): return dict(p=lambda t:B(s0-v*t,OTHER+x),slip=None,rev=1)
def rd(u0,v,x): x=fx(x); return dict(p=lambda t:ramp(u0+v*t,x(t)),slip=None)
def halt(s1,v,T0,x,yaw=0,x1=None):
    """Brakes to a stop at s1 after T0 seconds, turning by yaw."""
    f=lambda t:s1-v*T0/2*max(0,1-t/T0)**2; x1=x if x1 is None else x1
    return dict(p=lambda t:B(f(t),mix(x,x1,ss(0,T0,t))),slip=None,s=f,yaw=lambda t:Byaw(f(t))+yaw*ss(T0*.25,T0,t))
S=[]
def shot(name,n,cars,cam,**k): S.append(dict(name=name,n=n,cars=cars,cam=cam,**k))
P=lambda c,t:c['p'](t)

# 1 under the footbridge, straight at the lens, whip round as it passes
T1=.64; h=od(lane((0,-.3),(.5,1.0),(1,.7)),40-41*T1,41); c1=od(lane((.2,-1.9),(1.3,.3)),40-41*T1-17,41.5); c2=od(lane((.2,-3.6),(1.1,-1.2)),40-41*T1-27,42)
def cam(t,h=h):
    u=ss(T1-.10,T1+.26,t); a=mix(-math.pi/2-.16,-math.pi*1.5+.12,u); return dict(p=(3.0,40,.40),q=(3.0+18*math.cos(a),40+18*math.sin(a),mix(4.6,2.6,u)),lens=mix(29,27,u),shake=.10+.75*math.exp(-((t-T1)/.10)**2)+.5*math.exp(-((t-1.05)/.10)**2),focus='hero')
shot('hook',40,dict(hero=h,cop1=c1,cop2=c2,danfo_1=od(-5.2,8,11),danfo_2=od(5.35,-4,12),sedan_1=oo(-14.0,58,13),truck_1=oo(-17.5,20,11),danfo_3=oo(-10.6,34,12)),cam,world='oshodi',dip=1)
# 2 behind it, threading danfos, sign overhead
h=od(lane((0,1.9),(.12,1.9),(.60,-1.8),(.92,-1.8),(1.42,1.9)),-216,43)
def cam(t,h=h): x,y,_=P(h,t-.10); return dict(p=(x*.72+.35,y-3.9+.3*t,1.0),q=(P(h,t)[0]*.9,y+11,2.6),lens=23,shake=.34,focus='hero')
shot('weave',40,dict(hero=h,danfo_1=od(1.9,-216+30*.70,13),danfo_2=od(-1.75,-216+32*1.38,11),truck_1=od(5.3,-216+32*1.05,11),danfo_3=od(-5.3,-216+31*.5,12),sedan_1=oo(-14,-130,13),sedan_2=oo(-10.6,-100,14)),cam,world='oshodi',dip=1,heli=1,shaft=.14,beam=lambda t:((-9+7*t,-128+38*t,33),(-16+15*t+4*math.sin(t*4),-108+40*t,0),.055,.5))
# 3 the squeeze
R3=.72; h=od(lane((0,.25),(.5,.02)),-52,37); d=15.
def cam(t,h=h): return dict(p=(.75,-26.5+d*t+1.4*t,.80),q=(mix(.0,.25,t),-38+d*t,1.55),lens=30,shake=.18+.9*math.exp(-((t-.62)/.09)**2),focus='hero',fstop=2.8)
shot('squeeze',30,dict(hero=h,danfo_1=od(-2.10,-37.5,d),danfo_2=od(2.16,-36.0,d),cop1=od(.4,-72,37.5),sedan_1=oo(-14,0,13)),cam,world='oshodi',rate=R3,sparks=[(.50,.24,(-1.10,.6,.80),190,(0,-6,1.8),'hero'),(.53,.24,(1.12,.4,.80),190,(0,-6,1.8),'hero')])
# 4 the hunt from above, the light misses by one lane
h=od(lane((0,1.8),(.8,-1.8),(1.6,1.8)),6,43); c1=od(lane((.2,1.8),(1.0,-1.7)),-10,43); c2=od(lane((.3,-1.7),(1.2,2)),-19,43.5)
def cam(t): return dict(p=(-46+9*t,-78+24*t,76-5*t),q=(12+2*t,62+30*t,0),lens=25,shake=.13,roll=.10-.07*t,focus='hero')
shot('hunt',45,dict(hero=h,cop1=c1,cop2=c2,danfo_1=od(5.3,40,12),danfo_2=od(-5.2,78,12),truck_1=od(5.3,92,11),danfo_3=oo(-14,120,12),sedan_1=oo(-10.7,86,13),sedan_2=oo(-17.5,60,13)),cam,world='oshodi',
     beam=lambda t:((-16,-40+24*t,82),(-42+30*t+5*math.sin(t*3),6+41*t+7*math.sin(t*2.2),0),.052,1.),moon=.9)
# 5 running backwards in front
h=od(lane((0,1.8),(.16,1.8),(.56,-1.5),(1.6,-1.0)),322,42); c1=od(lane((.0,-1.9),(.6,-4.7)),322-9,43.6); c2=od(lane((.2,2.6),(.80,.2)),322-13,43.4); c3=od(lane((.3,0),(1.2,.4)),322-19,43)
def cam(t,h=h): x,y,_=P(h,t-.06); return dict(p=(-.9+.35*x,y+11-1.4*t,.62),q=(P(h,t)[0]*.8,P(h,t)[1]-1.5,2.2),lens=28,shake=.32,focus='hero')
shot('front',35,dict(hero=h,cop1=c1,cop2=c2,cop3=c3,danfo_1=od(2.95,322+29*.60+1,13),truck_1=od(5.4,358,11),sedan_1=oo(-10.7,410,13),danfo_2=oo(-14.2,372,12)),cam,world='oshodi',dip=1,heli=1,shaft=.14,beam=lambda t:((5-4*t,283+43*t,25),(-7+8*t+3*math.sin(t*4),304+42*t,0),.055,.5))
# 6 the ramps: police above, supercar underneath
h=bd(-330-41*.92,41,lane((0,1.8),(1.5,-.5))); c1=rd(-41*.80,41,-1.2); c2=rd(-41*.80-12,41,1.4); c3=bd(-330-41*.92-24,42,-1.8)
def cam(t,h=h): x,y,z=P(h,t); return dict(p=B(-262-5*t,30,33-4*t),q=mv(B(-330,0,5),(x,y,z+1),.45),lens=28,shake=.10,roll=-.05,focus='hero')
shot('ramps',45,dict(hero=h,cop1=c1,cop2=c2,cop3=c3,danfo_1=bo(-250,13,1.8),truck_1=bo(-300,11,-1.8)),cam,world='bridge',moon=1.0,ev=1.4)
# 7 driver's view
h=bd(60,43,lane((0,1.8),(.7,1.8),(1.3,-1.8),(2.1,-1.8))); 
shot('driver',50,dict(hero=h,cop1=bd(60-11,43.2,lane((0,3.0),(.9,.2),(1.7,-.6))),cop2=bd(60-17,43.4,lane((0,-1.6),(1.4,-3.8))),danfo_1=bd(60+30*1.25,13,1.9),sedan_1=bd(60+29*1.95,14,5.3),truck_1=bo(330,11,-1.8),danfo_2=bo(235,13,1.8)),
     lambda t:dict(local=(-.36,-.24,.985),lq=(-.36+.27,3,1.0),lens=26,shake=.10,fixed=9.,fstop=8),world='bridge',dip=1,cockpit=1)
# 8 skimming the lagoon
h=bd(505,44,4.9); c1=bd(505-15,44,2.0); c2=bd(505-23,44.4,5.0)
def cam(t,h=h): return dict(p=B(516+34*t,21,5.6-1.0*t),q=mv(P(h,t),B(524+33*t,0,0),.25)[:2]+(13.6,),lens=30,shake=.12,focus='hero')
shot('lagoon',35,dict(hero=h,cop1=c1,cop2=c2,danfo_1=bo(600,13,1.8)),cam,world='bridge',dip=.25,moon=1.1,ev=1.3,heli=1,shaft=.16,beam=lambda t,h=h:(B(h['s'](t)+1+3*t,-22,17+math.sin(t*3)),B(h['s'](t)-9+6*t,-1+2*math.sin(t*5),0),.06,.5))
# 9 the ram along the parapet
h=bd(300,41,lane((0,1.9),(.42,2.0),(.64,5.75),(1.3,5.0)),slip=lambda t:.10*math.exp(-max(0,t-.62)*5)*(t>.60)); c1=bd(299.6,41,lane((0,-1.9),(.18,-1.9),(.50,-.45),(.66,3.30),(1.2,1.2)))
def cam(t,h=h): s=h['s'](t); return dict(p=B(s+8.6-1.2*t,mix(.6,2.0,ss(.4,.8,t)),.80),q=B(s,mix(1.2,5.3,ss(.35,.72,t)),1.6),lens=25,shake=.28+1.3*math.exp(-((t-.50)/.09)**2)+1.0*math.exp(-((t-.68)/.09)**2),focus='hero')
shot('ram',30,dict(hero=h,cop1=c1,cop2=bd(300-14,41.5,-1.),danfo_1=bo(395,13,1.8)),cam,world='bridge',sparks=[(.47,.12,(-1.05,.8,.55),120,(0,-6,1.5),'hero'),(.65,.45,(1.12,.7,.72),310,(0,-9,1.8),'hero')])
# 10 found: the whole curve, then the light locks on
h=bd(330,40,lane((0,1.8),(1,-1.8),(2,1.2)))
def cam(t,h=h): u=ss(1.25,2.0,t); s=h['s'](t); return dict(p=B(200+10*t,34-6*t,80-5*t),q=mv(B(760,-60,0),B(s+4,0,0),mix(.10,1,u)),lens=mix(23,64,u),shake=.10+.5*math.exp(-((t-1.5)/.12)**2),roll=.05*(1-u),focus='hero')
def bm(t,h=h):
    a=B(250+190*ss(0,1.45,t),mix(-75,1,ss(0,1.4,t))+16*math.sin(t*3.2)*(1-ss(.9,1.4,t)),0); return (B(255+22*t,-20,68),mv(a,P(h,t),ss(1.05,1.45,t)),.045,1.)
shot('found',60,dict(hero=h,cop1=bd(330-17,40.3,-1.8),cop2=bd(330-27,40.5,2),cop3=halt(735,0,1,-3.6,1.1),cop4=halt(736,0,1,3.4,-1.2),truck_1=bo(560,11,-1.8),sedan_1=bo(480,13,1.8)),cam,world='bridge',beam=bm,moon=.45)
# 11 the light slams down
h=dict(p=lambda t:B(575+27*t-6.5*t*t,.6-.4*t),slip=None,s=lambda t:575+27*t-6.5*t*t)
def cam(t,h=h): s=h['s'](t); return dict(p=B(s+8.6-1.6*t,-1.15,.42),q=B(s-2,.5,mix(3.0,3.6,t)),lens=20,shake=.16+.9*math.exp(-((t-.21)/.08)**2),focus='hero')
shot('caught',30,dict(hero=h,cop1=dict(p=lambda t:B(560+27*t-5.5*t*t,-3.6),slip=None),cop2=dict(p=lambda t:B(553+27*t-5*t*t,4.0),slip=None)),cam,world='bridge',brake=1,wash=1,heli=1,shaft=.30,ev=1.1,bounce=1300,beam=lambda t,h=h:(B(h['s'](t)-15,2.4-1.2*t,11.5),mv(B(h['s'](t)-12,-7,0),P(h,t),ss(.08,.21,t)),.075,.32*ss(.05,.21,t)))
# 12 gone: one unbroken shot
C=640.; h=halt(C,15,1.0,.4); DARK=55/24; BACK=85/24; END=140/24
def cam(t): return dict(p=B(C-46+1.2*t,21,35-.7*t),q=B(C+13,-4.5,0),lens=27,shake=.07,focus=None,fixed=62.,fstop=8)
def wave(s): return min(1,abs(s-C)/750.)**.62
def power12(s,t):
    """Lamps die from both ends towards the car, come back the same way."""
    off=1.22*(1-wave(s)); on=DARK+1.22*(1-wave(s)); q=1-ss(off,off+.07,t)
    if t>=on: u=t-on; q=1. if u>.16 else (.55 if u<.05 else .12 if u<.10 else .8)
    if abs(s-C)<30 and t>END-.42: q*=1-.88*math.exp(-((t-(END-.22))/.07)**2)
    return q
def beam12(t,h=h):
    e=1. if t<1.40 else .25 if t<1.44 else .7 if t<1.48 else 0.
    if t>BACK: e=1. if t>BACK+.10 or int(t*48)%2 else .2
    return (B(C+42,-62,74),B(h['s'](min(t,1.0))-1.2,-.5,0),.050,e*.30)
shot('gone',140,dict(hero=h,cop1=halt(C-11.5,17,1.05,-3.8,-.50),cop2=halt(C-13.5,17,1.15,4.2,.42),cop3=halt(C+13,0,1,-3.5,2.45),cop4=halt(C+14,0,1,3.9,-2.55),sedan_1=dict(p=lambda t:B(C+34,OTHER+1.8),slip=None,yaw=lambda t:Byaw(C+34)+math.pi),danfo_1=dict(p=lambda t:B(C-2,OTHER-1.8),slip=None,yaw=lambda t:Byaw(C)+math.pi),truck_1=dict(p=lambda t:B(C+62,OTHER-1.7),slip=None,yaw=lambda t:Byaw(C+62)+math.pi)),cam,world='bridge',
     beam=beam12,lamps=power12,power=lambda t:dict(hero=1. if t<1.30 else 0.,cars=1. if t<1.46 or t>BACK+.12 else 0.),moon=.16,vanish=45/24,skid=1,brake=1)
a=0
for s in S: s['f0']=a; a+=s['n']
TOTAL=a
if __name__=='__main__': print(TOTAL,TOTAL/FPS,[(s['name'],s['f0'],round(s['f0']/FPS,2)) for s in S])
