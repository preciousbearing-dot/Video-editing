"""The opening, one unbroken shot of 9.7 s (6 bars). Calm street > supercar passes, camera jerks after it late > swings back: police coming > tracks it past >
in its blur the camera leaves the ground and becomes a drone chasing both. SHOTS=open_shot"""
import math, physics as F, wind as A
from shots import ss,mix,lane,nz,FPS,oo,od
from test_shots import spring
N=234; T=N/FPS; PASS=2.60; COP=4.95; V0=35.; VC=39.; con=lambda v:(lambda t:v); CX,CY=8.3,30.4
park=lambda x,y,yaw,z=0:dict(p=lambda t:(x,y,z),slip=None,yaw=lambda t:yaw)
c=dict(hero=F.Body('hero',1.4,21-V0*PASS,V0,lane((.2,1.4),(1.7,3.35),(2.7,3.35),(3.9,.2),(7.6,.2),(8.6,-1.7)),lambda t:V0 if t<3.6 else 29 if t<8.4 else 34,.7,1.2),
       cop1=F.Body('cop',.6,21-VC*COP,VC,lane((2.5,.6),(4.5,2.7),(5.3,2.7),(6.8,.9)),con(VC+.6)),cop2=F.Body('cop',-1.6,21-VC*(COP+1.55),VC,lane((4,-1.6),(6,1.0),(7.2,1.0),(8.4,-1.7)),con(VC+6.5)))
F.simulate(c,T+.5); C={k:F.track(b,None) for k,b in c.items()}
C.update(keke_1p=park(6.2,21.7,.10),keke_2=park(6.25,2.2,.03),danfo_1=oo(-10.7,175,13),sedan_1=oo(-14.2,120,15),danfo_2=od(5.35,31,13.5),danfo_3=od(-5.3,84,12.5),truck_1=od(5.3,118,11.5),sedan_2=oo(-10.7,300,14)); h=C['hero']['p']; k1=C['cop1']['p']
W=A.Wind(C); r1=A.Swing(W,T,(6.2,21.7,1.2),(1,0),.030,1.35,.13,.13); r2=A.Swing(W,T,(6.2,21.7,1.2),(0,1),.012,1.6,.15,.06); C['keke_1p']['rock']=lambda t:(r1.at(t),-r2.at(t))
# ---- where the camera is: a man on the shoulder, then (hidden in the police car's blur) a drone
OFF=COP+.40; H=1/240; yd=CY; v=0.; YD=[]
for i in range(int((T+.3)/H)):
    t=i*H; want=VC*ss(OFF,OFF+1.15,t) if t<OFF+1.15 else VC+1.5*max(-3,min(6,(k1(t)[1]-15.5)-yd)); v+=max(-60*H,min(60*H,(want-v)*9*H)); yd+=v*H; YD.append(yd)
Yd=lambda t:YD[max(0,min(len(YD)-1,int(t/H)))]
fly=lambda t:ss(OFF,OFF+1.6,t)
def P(t): f=fly(t); return (mix(CX+.05*math.sin(t*.5),.55*k1(t)[0]+1.2,f),Yd(t),mix(1.10+.03*nz(t*.5,3),4.9+.35*math.sin(t*.9),ss(OFF+.05,OFF+1.5,t)))
def un(a): return a if a<0.3 else a-2*math.pi          # turning always goes past the road, never through the stalls
def to(q,t): p=P(t); return un(math.atan2(q[1]-p[1],q[0]-p[0]))
BASE=math.atan2(20-CY,7.8-CX)
def yaw(t):
    if t<3.48: return mix(BASE,to(h(t-.05),t),ss(1.75,2.55,t))      # he reacts late
    a=mix(to(h(t),t),to(k1(t),t),ss(3.48,4.12,t))                                                    # he hears the second one: straight back to it
    if t<OFF: return a
    q=k1(t); g=h(t); return mix(a,to((mix(q[0],g[0],.3),mix(q[1],g[1],.35)),t),ss(OFF+.2,OFF+1.2,t))
def up(t):
    z=mix(.170,.055,ss(1.9,2.6,t)); z=mix(z,.105,ss(3.6,4.1,t)); z=mix(z,.045,ss(4.4,5.0,t)); return mix(z,-.085,ss(OFF+.1,OFF+1.5,t))
sp=spring(lambda t:(up(t),yaw(t)),T,9.5,.86); up_=spring(lambda t:(0.,up(t)),T,6.,.8)
def cam(t):
    a=sp(t)[1]; e=up_(t)[1]; p=P(t); f=fly(t); g=W.at(CX,CY,1.1,t); k=min(1,math.hypot(g[0]+.7,g[1]-.25)/9)*(1-f); r=10.
    hit=lambda m,w:math.exp(-((t-m)/w)**2); return dict(p=p,q=(p[0]+r*math.cos(a),p[1]+r*math.sin(a),p[2]+r*math.tan(e)+.05*nz(t*.6,5)*(1-f)),lens=mix(26.5,23,f),shake=mix(.13,.10,f)+.75*k+1.05*hit(PASS+.30,.13)+.45*hit(PASS+.62,.22)+.85*hit(COP+.30,.13)+.25*hit(3.75,.15),roll=-.10*math.sin(max(0,t-OFF)*1.5)*ss(OFF,OFF+1,t)*(1-ss(OFF+2,OFF+4,t)),fixed=mix(8.,16.,f),fstop=mix(3.2,4.5,f))
S=[dict(name='open',n=N,world='oshodi',street=1,clock=1.0,react=PASS-.75,passed=PASS+.1,second=(3.75,'cop1'),sell=16.6,dip=1,cars=C,cam=cam,splash=[('hero',1,5.,27.5,1900),('cop1',1,5.,26.,1300)],lensdrops=(PASS+.34,OFF+.25),smokes=[((10.3,20.9,1.25),70,3.6,.40,.085,(.60,.58,.56),(-.9,-.3))],f0=0)]
TOTAL=N; BACK=9e9; C_=C; C=640.
if __name__=='__main__':
    for i in range(0,N,9): t=i/24; q=cam(t); print(round(t,2),'cam',[round(v,1) for v in q['p']],'deg',round(math.degrees(sp(t)[1])),'hero',round(math.degrees(to(h(t),t))),round(h(t)[1]),'| cop1',round(math.degrees(to(k1(t),t))),round(k1(t)[1]),'cop2',round(C_['cop2']['p'](t)[1]),'x',[round(C_[n]['p'](t)[0],1) for n in('hero','cop1','cop2')])
