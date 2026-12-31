"""Three physics test shots. Same format as shots.py."""
import math, physics as F
from geo import B,Byaw,ZD
from shots import ss,mix,lane,nz,FPS,oo,bo
S=[]
def spring(target,T,w=5.,z=.75,pre=1.2,h=1/240):
    """A human operator: follows with weight, arrives late, overshoots a touch. target(t)->tuple"""
    x=list(target(-pre)); v=[(b-a)/.05 for a,b in zip(target(-pre-.05),target(-pre))]; L=[]
    for i in range(int((T+pre+.3)/h)):
        t=-pre+i*h; q=target(t); q0=target(t-.02)
        for k in range(len(x)): dv=(q[k]-q0[k])/.02; v[k]+=(w*w*(q[k]-x[k])+2*z*w*(dv-v[k]))*h if k else (w*w*(q[k]-x[k])-2*z*w*v[k])*h; x[k]+=v[k]*h
        L.append(tuple(x))
    def at(t): u=(t+pre)/h; i=max(0,min(len(L)-2,int(u))); f=u-i; return tuple(a+(b-a)*f for a,b in zip(L[i],L[i+1]))
    return at
con=lambda v:(lambda t:v)
def contacts(ev,hero): return ev
# A: chase car behind, long enough to feel the weight move
N1=96; T1=N1/FPS
c=dict(hero=F.Body('hero',1.8,-250,31,lane((.10,1.8),(1.20,-1.75),(2.15,-1.75),(3.25,1.75)),lambda t:31 if t<.2 else 34 if t<1.25 else 29 if t<1.95 else 38,.52,1.45),
       danfo_1=F.Body('van',2.2,-250+39,14.5,con(2.2),con(14.5)),danfo_2=F.Body('van',-2.1,-250+70,16,con(-2.1),con(16)),truck_1=F.Body('van',5.4,-250+52,13,con(5.4),con(13)),cop1=F.Body('cop',-1.9,-276,32,lane((.6,-1.9),(1.6,-1.9)),lambda t:33.5))
EVA=F.simulate(c,T1); C1={k:F.track(b,None) for k,b in c.items() if k!='cop1'}; C1['sedan_1']=oo(-14,-120,13); C1['danfo_3']=oo(-10.6,-90,12)
h=C1['hero']['sim']; tr=spring(lambda t:(h(t)[1]*.45+.5,h(t)[2]-(9.5+1.6*math.sin(t*1.1))),T1,2.6,.8); ai=spring(lambda t:(h(t+.06)[1],h(t)[2]+3.),T1,7.5,.55)
def cam(t): p=tr(t); q=ai(t); return dict(p=(p[0],p[1],1.25+.05*nz(t*.9,4)),q=(q[0],q[1],1.9+.10*nz(t*.7,2)),lens=38,shake=.20,focus='hero')
S.append(dict(name='weave',n=N1,cars=C1,cam=cam,world='oshodi',dip=1))
# B: long lens from the roadside, the camera fights to keep the car in frame
N2=66; T2=N2/FPS
c=dict(hero=F.Body('hero',1.0,-52,34,lane((.2,1.0),(1.3,-1.6)),lambda t:34 if t<1.0 else 38),cop1=F.Body('cop',2.6,-71,35.5,lane((.5,2.6),(1.6,.2)),con(36.5)),cop2=F.Body('cop',-2.2,-83,35.5,lane((.9,-2.2),(2.,-1.2)),con(36.5)))
F.simulate(c,T2); C2={k:F.track(b,None) for k,b in c.items()}; C2['danfo_1']=F.track(F.Body('van',5.35,0,0,con(5.35),con(12)),None) if 0 else oo(-10.7,40,13); h2=C2['hero']['sim']
an=spring(lambda t:(math.atan2(h2(t)[1]-9.2,abs(h2(t)[2]-34)) if 0 else math.atan2(h2(t)[2]-34,h2(t)[1]-10.4),0.),T2,6.5,.6)
def cam(t):
    a=math.atan2(h2(t-.05)[2]-34,h2(t-.05)[1]-9.0); return dict(p=(9.0,34,.95),q=(9.0+20*math.cos(a+.012*nz(t*.8,6)),34+20*math.sin(a),2.7+.10*nz(t*.6,3)),lens=mix(62,30,ss(1.0,2.0,t)),shake=.16,focus='hero',fstop=2.8)
S.append(dict(name='pass',n=N2,cars=C2,cam=cam,world='oshodi',dip=1))
# C: the ram. The police car leans on him, the wall does the rest
N3=108; T3=N3/FPS
c=dict(hero=F.Body('hero',3.3,300,33,lambda t:3.3 if t<1.3 else 4.6 if t<2.7 else 1.2,lambda t:33 if t<1.25 else 34.5 if t<2.3 else 25 if t<3. else 30,.7,.9),
       cop1=F.Body('cop',-1.6,297.4,33.4,lambda t:-1.6 if t<.15 else .45 if t<.80 else 7.2 if t<2.35 else -.6,lambda t:33.6 if t<2. else 34.5,.52,1.45),cop2=F.Body('cop',-1.8,279,33,con(-1.6),con(33)))
EV=F.simulate(c,T3,wall=6.98); M3=F.merge(EV); C3={k:F.track(b,B) for k,b in c.items()}; C3['danfo_1']=bo(420,13,1.8); h3=C3['hero']['sim']; k3=C3['cop1']['sim']
SP=[];DB=[]
for m in M3:
    if m['a']<0 or m['peak']<.25: continue
    t=m['a']; b=c[m['tag'][0]]; i=C3[m['tag'][0]]['sim'](t); w=m['tag'][1]=='wall'; SP.append((t,max(.10,m['b']-t),(1.08 if w else -1.08,max(-2.,min(2.,m['p'][1]-i[2])),.62),min(420,int(90+260*(m['b']-t))) if w else 90,(0,-9,1.8),m['tag'][0]))
    if m['peak']>.8: DB.append((t,m['tag'][0],1 if w else -1,min(16,int(6+3*m['peak'])),max(-2.,min(2.,m['p'][1]-i[2]))))
tr3=spring(lambda t:(1.0+.25*h3(t)[1],h3(t)[2]+12.6-.9*t),T3,2.2,.85); ai3=spring(lambda t:(.72*h3(t)[1]+.28*k3(t)[1],h3(t)[2]),T3,6.,.55)
def cam(t):
    p=tr3(t); q=ai3(t); s=.18+sum(.9*min(1,m['peak']*.5)*math.exp(-max(0,t-m['a'])*7)*(t>m['a']) for m in M3 if m['a']>0 and m['peak']>.8); return dict(p=B(p[1],p[0],1.0+.04*nz(t*.8,1)),q=B(q[1],q[0],1.25+.06*nz(t*.7,5)),lens=40,shake=min(1.1,s),focus='hero')
S.append(dict(name='ram',n=N3,cars=C3,cam=cam,world='bridge',sparks=SP,debris=DB))
a=0
for s in S: s['f0']=a; a+=s['n']
TOTAL=a; BACK=9e9; C=640.
if __name__=='__main__':
    for s in S:
        print(s['name'],s['n'])
        for n,q in s['cars'].items():
            if 'sim' in q and n[:3] in('her','cop'):
                L=[q['sim'](i/24) for i in range(s['n'])]; print(' ',n,'x',[round(v[1],1) for v in L[::8]],'km/h',[round(math.hypot(v[7],v[8])*3.6) for v in L[::16]],'yaw°',[round(math.degrees(v[3]),1) for v in L[::8]],'max g',round(max(abs(v[9]) for v in L),2),'roll°',round(max(abs(math.degrees(v[4])) for v in L),1),'gap',[round(v[2]-s['cars']['hero']['sim'](i*8/24)[2],1) for i,v in enumerate(L[::8])])
    print('weave contacts',[(m['tag'],round(m['a'],2),round(m['peak'],2)) for m in F.merge(EVA)])
    print([(m['tag'],round(m['a'],2),round(m['b'],2),round(m['peak'],1),round(m['sum'],1)) for m in M3])
