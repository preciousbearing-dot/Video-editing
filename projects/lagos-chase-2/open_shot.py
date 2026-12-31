"""Shot 1+2 joined: one unbroken 6.5 s opening. Calm street, lamps dip, heads turn, supercar and police tear past, the air comes after them. SHOTS=open_shot"""
import math, physics as F, wind as A
from shots import ss,mix,lane,nz,FPS,oo
from test_shots import spring
N=156; T=N/FPS; PASS=3.40; V0=35.; con=lambda v:(lambda t:v)
park=lambda x,y,yaw,z=0:dict(p=lambda t:(x,y,z),slip=None,yaw=lambda t:yaw)
c=dict(hero=F.Body('hero',1.4,21-V0*PASS,V0,lane((1.0,1.4),(2.5,3.35),(3.5,3.35),(4.6,.6)),lambda t:V0 if t<3.5 else 39,.7,1.2),cop1=F.Body('cop',-1.6,21-V0*PASS-24,V0+.8,lane((1.5,-1.6),(3.2,1.2),(5,.2)),con(V0+1)),cop2=F.Body('cop',1.9,21-V0*PASS-39,V0+.6,lane((2.,1.9),(3.6,2.7),(5.4,1.8)),con(V0+1)))
F.simulate(c,T); C={k:F.track(b,None) for k,b in c.items()}
C.update(keke_1p=park(6.2,21.7,.10),keke_2=park(6.25,2.2,.03),danfo_1=oo(-10.7,190,13),sedan_1=oo(-14.2,120,15)); h=C['hero']['p']
W=A.Wind(C); r1=A.Swing(W,T,(6.2,21.7,1.2),(1,0),.030,1.35,.13,.16); r2=A.Swing(W,T,(6.2,21.7,1.2),(0,1),.012,1.6,.15,.06)
C['keke_1p']['rock']=lambda t:(r1.at(t),-r2.at(t))
CX,CY=8.3,30.4; base=lambda t:math.atan2(20-CY,mix(7.8,8.25,ss(3.8,5.2,t))-CX)
def ang(t):
    x,y,_=h(t+.03); a=math.atan2(y-CY,x-CX); b=base(t); d=(a-b+math.pi)%(2*math.pi)-math.pi; w=.86*ss(2.2,3.15,t)*(1-ss(3.55,4.05,t)); d=max(-1.15,min(1.15,d)); return b+d*w     # follows late, then lets it go and stays with the people
sp=spring(lambda t:(0.,ang(t),mix(2.45,1.75,ss(2.6,4.6,t))),T,9.,.62)
def cam(t):
    _,a,z=sp(t); g=W.at(CX,CY,1.1,t); k=min(1,math.hypot(g[0]+.7,g[1]-.25)/9); r=10.4
    return dict(p=(CX+.05*math.sin(t*.5),CY-.16*t,1.10+.03*nz(t*.5,3)),q=(CX+r*math.cos(a),CY+r*math.sin(a),z+.05*nz(t*.6,5)),lens=27,shake=.13+.62*k+.5*math.exp(-((t-PASS-.25)/.16)**2),fixed=mix(7.6,8.8,ss(3.8,4.8,t)),fstop=3.2)
S=[dict(name='open',n=N,world='oshodi',street=1,clock=1.0,react=PASS-.85,passed=PASS+.1,sell=16.6,dip=1,cars=C,cam=cam,splash=[('hero',1,5.,20.,1900)],smokes=[((10.3,20.9,1.25),70,3.6,.40,.085,(.60,.58,.56),(-.9,-.3))],f0=0)]
TOTAL=N; BACK=9e9; C_=C; C=640.
if __name__=='__main__':
    for t in (2.9,3.2,3.4,3.6,3.9,4.4): print(t,'hero',[round(v,1) for v in h(t)],'cam deg',round(math.degrees(sp(t)[1])),'keke rock',round(math.degrees(r1.at(t)),1),'cops',[round(C_[k]['p'](t)[1]) for k in('cop1','cop2')])
