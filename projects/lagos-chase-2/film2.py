"""LAGOS CHASE, VERSION 2: the whole film as data. 148 BPM, 31 bars, 1206 frames, 50.3 s. SHOTS=film2. Distances in metres, times in seconds."""
import math, physics as F, wind as A, open_shot as O
from geo import B,Byaw,ZD,OTHER,ramp
from shots import ss,mix,mv,lane,nz,FPS,oo,od,bo,bd,rd,halt
from test_shots import spring
BAR=4*60/148*24; S=[]; con=lambda v:(lambda t:v); GO=[0]
def bars(n): a=round(GO[0]*BAR); GO[0]+=n; return round(GO[0]*BAR)-a
def shot(name,n,cars,cam,**k): S.append(dict(name=name,n=n,cars=cars,cam=cam,**k))
def body(kind,x,y,v,ln=None,sp=None,look=.62,hands=1.3): return F.Body(kind,x,y,v,ln or con(x),sp or con(v),look,hands)
def track(c,w,keys=None): return {k:F.track(b,w) for k,b in c.items()}
def sway(C,T):
    """parked or slow things keep what the physics gave them; nothing else needed"""
    return C
def chopper(T,want,aim,world=None,seed=1,ha=.055,e=.6,late=2.6,face=None,wind=1.):
    """flying machine plus the man on the lamp: he hunts, arrives late, overshoots"""
    H=F.Heli(want,T,face,seed,wind); op=spring(aim,T,late,.55,pre=2.); wd=world
    def beam(t):
        q=op(t); g=(wd(q[1],q[0],0) if wd else (q[0],q[1],0)); return (F.lamp_at(H.at(t),wd,Byaw),g,ha,e(t) if callable(e) else e)
    def hs(t): q=H.at(t); return (q[0],q[1],q[2],q[3],q[4],q[5]+(Byaw(q[1]) if wd else 0.))
    return dict(heli=1,hsim=hs,beam=beam),H
# 1 -------------------------------------------------- the opening, its own file
n=bars(6); o=dict(O.S[0]); assert o['n'] in(n,n+1,n-1),(o['n'],n); o['n']=n; S.append(o)
# 2 -------------------------------------------------- chase camera, weight moving between danfos
n=bars(2); T=n/FPS
c=dict(hero=body('hero',1.8,-250,31,lane((.10,1.8),(1.15,-1.75),(2.05,-1.75),(3.05,1.75)),lambda t:31 if t<.2 else 34 if t<1.25 else 29 if t<1.95 else 38,.52,1.45),danfo_1=body('van',2.2,-211,14.5,lane((1.25,2.2),(2.2,2.7)),lambda t:14.5 if t<1.3 else 9.),danfo_2=body('van',-2.1,-180,16),truck_1=body('van',5.4,-198,13),cop1=body('cop',-1.9,-272,33,lane((.6,-1.9),(1.8,.3)),lambda t:34.5),keke_1p=body('keke',-5.6,-170,10.5))
F.simulate(c,T); C=track(c,None); C.update(sedan_1=oo(-14,-120,13),danfo_3=oo(-10.6,-90,12)); h=C['hero']['sim']; tr=spring(lambda t:(h(t)[1]*.26+.25,h(t)[2]-(8.6+1.7*math.sin(t*1.1))),T,2.8,.85); ai=spring(lambda t:(h(t+.05)[1]*.50,h(t)[2]+3.),T,8.,.65)
def cam(t,tr=tr,ai=ai): p=tr(t); q=ai(t); return dict(p=(p[0],p[1],1.25+.05*nz(t*.9,4)),q=(q[0],q[1],1.9+.10*nz(t*.7,2)),lens=36,shake=.20,focus='hero')
shot('weave',n,C,cam,world='oshodi',dip=1,wet=.45,dmg=dict(hero=0))
# 3 -------------------------------------------------- the gap. Danfo and keke are shoved apart; camera runs ahead, he goes under it
n=bars(2); T=n/FPS; Y=60.; V=14.; HIT=1.05
c=dict(hero=body('hero',-.2,Y+(V-34)*HIT-3.4,34,lane((0,-.2),(.5,.10)),lambda t:34 if t<1.2 else 38,.55,1.3),danfo_1=body('van',2.18,Y,V,lane((1.0,2.18),(1.9,2.75)),lambda t:V if t<1.3 else 10.5,.9,.8),keke_1p=body('keke',-1.96,Y+1.4,V,lane((1.0,-1.96),(1.9,-2.6)),lambda t:V if t<1.25 else 8.5,.9,.8),cop1=body('cop',-5.0,Y+(V-34)*HIT-30,36,lane((.5,-5.0),(2.2,-5.2),(3.,-1.)),con(37)),cop2=body('cop',.3,Y+(V-34)*HIT-44,35,lane((.8,.3),(1.8,.1)),lambda t:36 if t<1.9 else 22),truck_1=body('van',5.4,Y-14,12))
EV=F.merge(F.simulate(c,T)); C=track(c,None); C.update(sedan_1=oo(-14,150,13),danfo_3=oo(-10.6,120,12)); h=C['hero']['sim']
k_=C['keke_1p']['sim']; TIP=next((t/100 for t in range(0,300) if h(t/100)[2]>k_(t/100)[2]-1.6),1.); C['keke_1p']['tip']=lambda t:(lambda u:0. if u<0 else .36*math.sin(math.pi*min(1,u/.98))**.85 if u<.98 else .05*math.exp(-(u-.98)*5)*abs(math.sin((u-.98)*15)))(t-TIP)      # left wheels lift? no: outward lean, right side up
C['keke_1p']['tip']=(lambda f:(lambda t:-f(t)))(C['keke_1p']['tip'])
SP=[];DB=[]
for m in EV:
    if m['a']<0 or 'hero' not in m['tag']: continue
    ot=[q for q in m['tag'] if q!='hero'][0]; sd=1 if C[ot]['sim'](m['a'])[1]>h(m['a'])[1] else -1; SP.append((m['a'],max(.12,m['b']-m['a']),(1.08*sd,max(-2,min(2,m['p'][1]-h(m['a'])[2])),.72),min(200,int(70+300*(m['b']-m['a']))),(0,-7,1.8),'hero'))
DB=[(TIP+.05,'danfo_1',-1,9,.9)]     # the danfo's mirror
def cam(t,V=V,Y=Y): return dict(p=(.35+.25*nz(t*.4,2),Y+13.2+V*t+.6*t,mix(.95,2.65,ss(HIT+.05,HIT+.62,t))),q=(mix(.15,.0,t/3),Y+1.0+V*t,mix(1.35,1.0,ss(1.0,1.8,t))),lens=mix(33,27,ss(.9,1.9,t)),shake=.17+.8*math.exp(-((t-HIT-.02)/.10)**2)+.9*math.exp(-((t-HIT-.70)/.10)**2),focus='danfo_1',fixed=12.,fstop=3.2)
shot('gap',n,C,cam,world='oshodi',dip=1,dmg=lambda t,TIP=TIP:dict(hero=1 if t>TIP+.12 else 0),sparks=SP,debris=DB); GAP=EV
# 4 -------------------------------------------------- the helicopter itself, hunting over the roofs. Water seller far below (look for her)
n=bars(2); T=n/FPS
c=dict(hero=body('hero',1.8,16,35,lane((0,1.8),(1.1,-1.8),(2.3,1.8))),cop1=body('cop',1.8,-4,35,lane((.4,1.8),(1.6,-1.7))),cop2=body('cop',-1.7,-17,35.5,lane((.6,-1.7),(1.8,2.))),danfo_1=body('van',5.3,46,13),danfo_2=body('van',-5.2,92,13),truck_1=body('van',5.3,120,12)); F.simulate(c,T); C=track(c,None); C.update(danfo_3=oo(-14,140,12),sedan_1=oo(-10.7,86,13),keke_1p=O.park(6.2,21.7,.10),keke_2=O.park(6.25,2.2,.03)); h=C['hero']['sim']
air,HL=chopper(T,lambda t:(-17+3.2*t+3*math.sin(t*.8),-34+27*t,36+.8*math.sin(t*.7)),lambda t:(h(t)[1]-8.5+6*ss(1.6,3.,t)+4*math.sin(t*2.1),h(t)[2]-5+10*math.sin(t*1.3)),None,2,.060,.9,3.,lambda t:-.32)
cp=spring(lambda t:(lambda q:(q[0]-4.0,q[1]-16.0,q[2]+4.4))(HL.at(t-.12)),T,2.2,.9); ct=spring(lambda t:(lambda q,g:(mix(q[0],g[1],.50),mix(q[1],g[2],.34),mix(q[2],0,.40)))(HL.at(t),h(t)),T,3.,.8)
shot('hunt',n,C,lambda t,cp=cp,ct=ct:dict(p=cp(t),q=ct(t),lens=25,shake=.12,roll=.05-.03*t,focus=None,fixed=26.,fstop=5.6),world='oshodi',street=1,clock=9.,react=-3.,sell=18.2,dmg=dict(hero=1),moon=.75,shaft=.12,**air)
# 5 -------------------------------------------------- front view: lit billboard behind, its picture sliding over the wet bonnet
n=bars(2); T=n/FPS
c=dict(hero=body('hero',1.8,308,34,lane((.2,1.8),(1.1,-1.4),(2.4,-.6),(3.4,1.4)),lambda t:34 if t<1.6 else 37),cop1=body('cop',-1.9,297,35.4,lane((.2,-1.9),(1.2,-4.6))),cop2=body('cop',2.8,291,35.2,lane((.5,2.8),(1.6,.6),(2.8,2.4))),cop3=body('cop',.2,281,35.6,lane((.5,.2),(1.8,-1.4))),danfo_1=body('van',4.6,330,14)); F.simulate(c,T); C=track(c,None); C.update(truck_1=od(5.4,372,11),sedan_1=oo(-10.7,430,13),danfo_2=oo(-14.2,392,12)); h=C['hero']['sim']
tr=spring(lambda t:(-.6+.42*h(t)[1],h(t)[2]+9.6-1.0*t),T,3.,.85); ai=spring(lambda t:(h(t)[1]*.88,h(t)[2]-1.5),T,7.,.6)
air,_=chopper(T,lambda t:(8-4*t,276+34*t,25+math.sin(t)),lambda t:(h(t)[1]-3+4*math.sin(t*1.9),h(t)[2]-13+4*math.sin(t*1.1)),None,3,.06,.55)
shot('front',n,C,lambda t,tr=tr,ai=ai:(lambda p,q:dict(p=(p[0],p[1],.72+.04*nz(t*.8,1)),q=(q[0],q[1],1.95+.06*nz(t*.6,5)),lens=30,shake=.24,focus='hero'))(tr(t),ai(t)),world='oshodi',dip=1,dmg=dict(hero=1),shaft=.12,**air)
# 6 -------------------------------------------------- ramps: police above, supercar underneath
n=bars(2); T=n/FPS; V=35.
c=dict(hero=body('hero',1.8,-330-V*1.55,V,lane((0,1.8),(1.9,-.6))),cop3=body('cop',-1.8,-330-V*1.55-27,V+.6)); F.simulate(c,T); C=track(c,B); h=C['hero']['sim']; C.update(cop1=rd(-V*1.42,V,-1.2),cop2=rd(-V*1.42-13,V+.4,1.4),danfo_1=bo(-250,13,1.8),truck_1=bo(-300,11,-1.8)); hp=C['hero']['p']
air,_=chopper(T,lambda t:(-34+3*t,-392+30*t,27),lambda t:(h(t)[1]-2+3*math.sin(t*1.7),h(t)[2]-7+5*math.sin(t*1.2)),B,4,.055,.8)
shot('ramps',n,C,lambda t,hp=hp:dict(p=B(-282+3*t,27,26-3*t),q=mv(B(-330,-4,8),(lambda q:(q[0],q[1],q[2]+1))(hp(t)),mix(.62,.90,ss(.2,2.4,t))),lens=mix(50,31,ss(.5,2.7,t)),shake=.11,roll=-.05,focus='hero'),world='bridge',moon=1.0,ev=1.4,dmg=dict(hero=1),shaft=.12,**air)
# 7 -------------------------------------------------- driver's view: hands on the wheel, first crack in the glass
n=bars(2); T=n/FPS
c=dict(hero=body('hero',1.8,60,36,lane((.5,1.8),(1.25,-1.8),(2.3,-1.8),(3.1,1.4)),lambda t:36 if t<1. else 38,.6,1.3),cop1=body('cop',2.6,48.5,36.6,lane((.2,2.6),(1.2,-.4))),cop2=body('cop',-1.6,42,36.8,lane((1,-1.6),(2.2,-3.6))),danfo_1=body('van',1.9,60+23*1.45,13),sedan_1=body('van',5.3,60+23*2.4,14)); F.simulate(c,T); C=track(c,B); C.update(truck_1=bo(330,11,-1.8),danfo_2=bo(235,13,1.8))
shot('driver',n,C,lambda t:dict(local=(-.36,-.26,.99),lq=(-.36+.25,3,.97),lens=25,shake=.10,fixed=9.,fstop=8),world='bridge',dip=1,cockpit=1,dmg=dict(hero=1))
# 8 -------------------------------------------------- the ram: lean, wall, scrape, brake, escape
n=bars(3); T=n/FPS
c=dict(hero=F.Body('hero',3.3,300,33,lambda t:3.3 if t<1.3 else 4.6 if t<2.7 else 1.2,lambda t:33 if t<1.25 else 34.5 if t<2.3 else 25 if t<3. else 31,.7,.9),cop1=F.Body('cop',-1.6,297.4,33.4,lambda t:-1.6 if t<.15 else .45 if t<.80 else 7.2 if t<2.35 else -.6,lambda t:33.6 if t<2. else 34.5,.52,1.45),cop2=F.Body('cop',-1.8,279,33,con(-1.6),con(33)))
RAM=F.merge(F.simulate(c,T,wall=6.98)); C=track(c,B); C['danfo_1']=bo(420,13,1.8); h=C['hero']['sim']; kk=C['cop1']['sim']; SP=[];DB=[]
for m in RAM:
    if m['a']<0 or m['peak']<.25: continue
    t=m['a']; b=m['tag'][0]; i=C[b]['sim'](t); w=m['tag'][1]=='wall'; SP.append((t,max(.10,m['b']-t),(1.08 if w else -1.08,max(-2.,min(2.,m['p'][1]-i[2])),.62),min(420,int(90+260*(m['b']-t))) if w else 90,(0,-9,1.8),b))
    if m['peak']>.8: DB.append((t,b,1 if w else -1,min(16,int(6+3*m['peak'])),max(-2.,min(2.,m['p'][1]-i[2]))))
HW=next(m['a'] for m in RAM if m['tag']==('hero','wall') and m['a']>0 and m['peak']>.5); HC=next(m['a'] for m in RAM if set(m['tag'])=={'hero','cop1'} and m['a']>0 and m['peak']>.4)
tr=spring(lambda t:(1.0+.25*h(t)[1],h(t)[2]+12.4-.9*t),T,2.4,.85); ai=spring(lambda t:(.74*h(t)[1]+.26*kk(t)[1],h(t)[2]),T,6.,.6)
def cam(t,tr=tr,ai=ai): p=tr(t); q=ai(t); s=.18+sum(.9*min(1,m['peak']*.5)*math.exp(-max(0,t-m['a'])*7)*(t>m['a']) for m in RAM if m['a']>0 and m['peak']>.8); return dict(p=B(p[1],p[0],1.0+.04*nz(t*.8,1)),q=B(q[1],q[0],1.25+.06*nz(t*.7,5)),lens=40,shake=min(1.1,s),focus='hero')
shot('ram',n,C,cam,world='bridge',sparks=SP,debris=DB,dmg=lambda t:dict(hero=2 if t>HW+.09 else 1,cop1=1 if t>HC+.09 else 0))
# 9 -------------------------------------------------- lagoon, skimming the water: the damage shows
n=bars(1); T=n/FPS
c=dict(hero=body('hero',4.6,505,37,lane((.3,4.6),(1.5,3.4))),cop1=body('cop',1.8,491,37.4),cop2=body('cop',4.6,480,37.6)); F.simulate(c,T); C=track(c,B); C['danfo_1']=bo(600,13,1.8); h=C['hero']['sim']; hp=C['hero']['p']
air,_=chopper(T,lambda t:(-17+3*t,470+37*t,17),lambda t:(h(t)[1]-1+1.5*math.sin(t*3),h(t)[2]-7+4*t),B,5,.06,.7)
shot('lagoon',n,C,lambda t,h=h:dict(p=B(h(t)[2]+mix(5.0,7.2,ss(0,1.3,t)),mix(13.5,8.75,ss(-.2,.95,t)),mix(1.15,2.05,ss(-.1,.5,t))),q=B(h(t)[2]+.6,h(t)[1]+.2,mix(1.0,.75,t/1.6)),lens=27,shake=.16,focus='hero'),world='bridge',dip=.25,moon=1.1,ev=1.3,dmg=dict(hero=2,cop1=1),shaft=.16,**air)
# 10 ------------------------------------------------- found: whole curve, light locks on, roadblock ahead
n=bars(2); T=n/FPS
c=dict(hero=body('hero',1.8,330,36,lane((0,1.8),(1.2,-1.8),(2.6,1.2)))
      ,cop1=body('cop',-1.8,313,36.5),cop2=body('cop',2.,303,36.7)); F.simulate(c,T); C=track(c,B); h=C['hero']['sim']; hp=C['hero']['p']; C.update(cop3=halt(745,0,1,-3.6,1.1),cop4=halt(746,0,1,3.4,-1.2),truck_1=bo(560,11,-1.8),sedan_1=bo(480,13,1.8))
lk=lambda t:ss(1.35,1.9,t); air,HF=chopper(T,lambda t:(-15+2*t,262+25*t,64),lambda t:(mix(-19+13*ss(0,1.4,t)+5*math.sin(t*2.6),h(t)[1],lk(t)),mix(h(t)[2]-34+16*ss(0,1.5,t)+9*math.sin(t*1.9),h(t)[2],lk(t))),B,6,.046,1.,4.5)
shot('found',n,C,lambda t,hp=hp:dict(p=B(204+10*t,31-5*t,80-4*t),q=mv(B(740,-55,0),(lambda q:q)(hp(t)),mix(.12,1,ss(1.3,2.15,t))),lens=mix(25,150,ss(1.45,2.55,t)),shake=.10+.4*math.exp(-((t-1.8)/.12)**2),roll=.05*(1-ss(1.5,2.5,t)),focus='hero'),world='bridge',moon=.45,dmg=dict(hero=2,cop1=1),**air)
# 11 ------------------------------------------------- the light slams down on the scarred car
n=bars(1); T=n/FPS; BS=B(566+27*0,0,0); p11=lambda t:566+27*t-6.2*t*t*(t>0); h=dict(p=lambda t:B(p11(t),.6-.4*t),slip=None,s=p11)
air,_=chopper(T,lambda t:(2.2-1.*t,p11(t)-15,11.6),lambda t:(mix(-8,.4,ss(.18,.42,t)),mix(p11(t)-12,p11(t),ss(.18,.42,t))),B,7,.075,lambda t:.32*ss(.15,.36,t),14.)
shot('caught',n,dict(hero=h,cop1=dict(p=lambda t:B(551+27*t-5.2*t*t,-3.6),slip=None),cop2=dict(p=lambda t:B(544+27*t-4.8*t*t,4.0),slip=None)),lambda t:dict(p=B(p11(t)+8.4-1.3*t,1.45,.46),q=B(p11(t)-2,.35,mix(2.7,3.2,t)),lens=21,shake=.16+.9*math.exp(-((t-.38)/.08)**2),focus='hero'),world='bridge',brake=1,wash=1,ev=1.1,bounce=1300,shaft=.30,dmg=dict(hero=2,cop1=1),**air)
# 12 ------------------------------------------------- gone. One unbroken shot; only a keke rolls by
n=bars(6); T=n/FPS; C0=640.; C_=C0; DARK=2.45; BACK=3.80; K0=4.70; LAST=T-.62; h=halt(C0,15,1.0,.4)
wave=lambda s:min(1,abs(s-C0)/750.)**.62
def lamps(s,t):
    off=1.28*(1-wave(s)); on=DARK+.05+1.25*(1-wave(s)); q=1-ss(off,off+.07,t)
    if t>=on: u=t-on; q=1. if u>.16 else (.55 if u<.05 else .12 if u<.10 else .8)
    ks=kq(t)[1]
    if t>LAST-.6: q*=1-math.exp(-((s-C0-35)/12.)**2)*ss(LAST-.34,LAST-.12,t)*(1-.90*ss(LAST+.16,LAST+.34,t))      # the lamp ahead of the keke dips, the way lamps dipped for the supercar
    return q
kb=body('keke',2.35,C0-46,10.2,lane((.5,2.35),(1.8,.35),(3.,.35),(4.2,1.7)),lambda t:10.2 if t<1. else 9.6,.9,.9); F.simulate(dict(k=kb),T+.3,pre=0.); KY=kb.log
def kq(t): i=max(0,min(len(KY)-1,int((t-K0-KY[0][0])/(KY[1][0]-KY[0][0])))) if t>K0 else 0; q=KY[i]; return q[1],q[2]
kt=F.track(kb,B); keke=dict(p=lambda t:kt['p'](max(0,t-K0)) if t>K0 else B(C0-400,2.3),slip=None,sim=lambda t:kt['sim'](max(0,t-K0)),s=lambda t:kq(t)[1])
def beam(t):
    e=1. if t<1.46 else .25 if t<1.50 else .7 if t<1.54 else 0.
    if t>BACK: e=1. if t>BACK+.10 or int(t*48)%2 else .2
    return (F.lamp_at(HG.at(t),B,Byaw),B(h['s'](min(t,1.0))-1.2+.25*nz(t*.5,2),-.5+.25*nz(t*.4,6),0),.050,e*.30)
HG=F.Heli(lambda t:(-52+2*math.sin(t*.5),C0+44,60+math.sin(t*.4)),T,lambda t:2.0,8,.8); hsg=lambda t:(lambda q:(*q[:5],q[5]+Byaw(q[1])))(HG.at(t))
dn=lambda t:ss(BACK+.75,BACK+3.7,t)       # the framing holds through the dark, then the camera sinks to the road
def cam(t):
    f=dn(t); ks=kq(t)[1]; back=min(ks-4.6,C0+1.5); s=mix(C0-46+1.0*min(t,BACK),max(C0-21,min(back,C0-6.5)),f); return dict(p=B(s,mix(21,1.15,f),mix(35-.6*min(t,BACK),1.55,f**.9)),q=mv(B(C0+13,-4.5,0),B(max(C0+2,ks+4),mix(.8,kq(t)[0]*.8,.6),1.75),f),lens=mix(27,29,f),shake=mix(.07,.12,f),focus=None,fixed=mix(62.,9.,f),fstop=mix(8,4,f))
P=dict(hero=h,cop1=halt(C0-11.5,17,1.05,-3.8,-.50),cop2=halt(C0-13.5,17,1.15,5.4,.30),cop3=halt(C0+13,0,1,-3.5,2.45),cop4=halt(C0+14,0,1,5.2,-2.75),keke_1p=keke,sedan_1=dict(p=lambda t:B(C0+34,OTHER+1.8),slip=None,yaw=lambda t:Byaw(C0+34)+math.pi),danfo_1=dict(p=lambda t:B(C0-2,OTHER-1.8),slip=None,yaw=lambda t:Byaw(C0)+math.pi),truck_1=dict(p=lambda t:B(C0+62,OTHER-1.7),slip=None,yaw=lambda t:Byaw(C0+62)+math.pi))
shot('gone',n,P,cam,world='bridge',beam=beam,heli=1,hsim=hsg,lamps=lamps,power=lambda t:dict(hero=1. if t<1.36 else 0.,cars=1. if t<1.52 or t>BACK+.12 else 0.),moon=.16,vanish=1.95,board=lambda t:lamps(712,t),skid=1,brake=1,dmg=dict(hero=2,cop1=1),nokick=1)
a=0
for s in S: s['f0']=a; a+=s['n']
TOTAL=a; C=C0
if __name__=='__main__':
    print(TOTAL,round(TOTAL/FPS,2),[(s['name'],s['f0'],s['n']) for s in S]); print('gap: tip at',TIP,[(m['tag'],round(m['a'],2),round(m['peak'],2)) for m in GAP if m['a']>-.2]); print('ram contacts',round(HC,2),round(HW,2)); print('keke y',[round(kq(t)[1]-C0,1) for t in (5.1,6,7,8,9,9.6)],'cam s',[round(cam(t)['p'][2]-ZD,1) for t in (3.8,5,6,7,8,9)])
    g=S[2]['cars']
    for q in ('danfo_1','keke_1p'): print(q,'x',[round(g[q]['sim'](t/4)[1],2) for t in range(0,13)],'roll',[round(math.degrees(g[q]['sim'](t/4)[4]),1) for t in range(0,13)])
