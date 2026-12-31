"""Real driving. Every car has mass, tyre grip on a wet road, steering that takes time, springs, and solid collisions with cars and the wall.
A 'driver' only gets wishes (which lane, what speed); the car does what physics allows. x = metres right, y = metres along the road, yaw anticlockwise."""
import math, bisect
G=9.81; DT=1/480
KIND=dict(hero=dict(m=1480,a=1.35,b=1.25,hw=1.06,hl=2.36,mu=1.02,roll=3.0,pitch=1.9,fr=1.75,power=5.6),
          cop=dict(m=1880,a=1.30,b=1.30,hw=1.06,hl=2.42,mu=.95,roll=4.6,pitch=2.8,fr=1.45,power=5.0),
          van=dict(m=1750,a=1.2,b=1.3,hw=.95,hl=2.36,mu=.75,roll=6.5,pitch=3.2,fr=1.15,power=2.5),
          keke=dict(m=450,a=1.0,b=.9,hw=.66,hl=1.34,mu=.62,roll=7.5,pitch=3.6,fr=1.05,power=2.0))
def pts(P):
    out=[]
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): u,v=sx*P.hw,sy*P.hl; out.append((P.x+P.c*u-P.s*v,P.y+P.s*u+P.c*v))
    return out
class Body:
    def __init__(s,kind,x,y,v,lane,speed,look=.75,hands=1.):
        s.k=KIND[kind]; s.hw,s.hl=s.k['hw'],s.k['hl']; s.x,s.y,s.vx,s.vy=x,y,0.,v; s.w=s.r=s.d=0.; s.ro=s.rov=s.pi=s.piv=0.; s.lane,s.speed,s.look,s.hands=lane,speed,look,hands; s.log=[]; s.fx=0.; s.c,s.s=1.,0.; s.ax=s.ay=0.; s.kick=0.
    def step(s,t):
        k=s.k; s.c,s.s=math.cos(s.w),math.sin(s.w); f=(-s.s,s.c); l=(-s.c,-s.s); vf=s.vx*f[0]+s.vy*f[1]; vl=s.vx*l[0]+s.vy*l[1]; sp=max(2.,math.hypot(s.vx,s.vy))
        # hands: look ahead, turn the wheel with a human delay, counter-steer when the tail goes
        T=s.look; aim=math.atan2(-(s.lane(t+T)-s.x),sp*T)-s.w; slip=math.atan2(vl,max(vf,2.)); want=1.9*2*2.6*math.sin(aim)/(sp*T)*s.hands+(.9*slip if abs(slip)>.03 else 0)-.035*s.r; want=max(-.5,min(.5,want)); s.d+=max(-3.2*DT,min(3.2*DT,(want-s.d)*14*DT))
        # feet
        e=s.speed(t)-vf; ac=max(-k['mu']*.86*G,min(k['power']*min(1,28/sp),2.6*e)); s.fx+=(ac-s.fx)*min(1,7*DT)
        L=k['a']+k['b']; h=.46; tr=s.fx*h/L; Nf=k['m']*(G*k['b']/L-tr); Nr=k['m']*(G*k['a']/L+tr); mu=k['mu']; Fx=k['m']*s.fx; Fr=Fx if Fx>0 else Fx*.36; Ff=0 if Fx>0 else Fx*.64
        af=math.atan2(vl+k['a']*s.r,max(vf,2.))-s.d; ar=math.atan2(vl-k['b']*s.r,max(vf,2.))
        lim=lambda N,F:math.sqrt(max(.05,1-min(.97,abs(F)/(mu*N+1))**2)); Yf=-mu*Nf*math.sin(1.35*math.atan(9.5*af))*lim(Nf,Ff); Yr=-mu*1.07*Nr*math.sin(1.35*math.atan(13.5*ar))*lim(Nr,Fr)
        FX=Ff*math.cos(s.d)-Yf*math.sin(s.d)+Fr-.42*sp*sp*.9; FY=Yf*math.cos(s.d)+Ff*math.sin(s.d)+Yr; ax=(FX*f[0]+FY*l[0])/k['m']; ay=(FX*f[1]+FY*l[1])/k['m']
        s.vx+=ax*DT; s.vy+=ay*DT; s.r+=(k['a']*(Yf*math.cos(s.d)+Ff*math.sin(s.d))-k['b']*Yr)/(k['m']*1.75)*DT; s.x+=s.vx*DT; s.y+=s.vy*DT; s.w+=s.r*DT
        # springs: body leans out of the bend, dives under braking, and takes a moment to settle
        o=2*math.pi*k['fr']; lat=FY/k['m']/G+s.kick; lon=FX/k['m']/G; s.kick*=math.exp(-DT*16)
        s.rov+=(o*o*(math.radians(k['roll'])*lat-s.ro)-2*.30*o*s.rov)*DT; s.ro+=s.rov*DT; o*=1.1; s.piv+=(o*o*(math.radians(k['pitch'])*lon-s.pi)-2*.34*o*s.piv)*DT; s.pi+=s.piv*DT; s.lat,s.lon=lat,lon
def hit(A,B,p,n,pen,e,mu,events,t,tag):
    """impulse at point p; n points from A to B; B None = wall"""
    ra=(p[0]-A.x,p[1]-A.y); va=(A.vx-A.r*ra[1],A.vy+A.r*ra[0]); ia=1/A.k['m']; Ia=1/(A.k['m']*1.75); ib=Ib=0.; rb=(0,0); vb=(0,0)
    if B: rb=(p[0]-B.x,p[1]-B.y); vb=(B.vx-B.r*rb[1],B.vy+B.r*rb[0]); ib=1/B.k['m']; Ib=1/(B.k['m']*1.75)
    rel=(vb[0]-va[0],vb[1]-va[1]); vn=rel[0]*n[0]+rel[1]*n[1]; cr=lambda r,q:r[0]*q[1]-r[1]*q[0]; j=0
    if vn<0:
        j=-(1+e)*vn/(ia+ib+cr(ra,n)**2*Ia+cr(rb,n)**2*Ib); tg=(-n[1],n[0]); vt=rel[0]*tg[0]+rel[1]*tg[1]; jt=-vt/(ia+ib+cr(ra,tg)**2*Ia+cr(rb,tg)**2*Ib); jt=max(-mu*j,min(mu*j,jt)); J=(j*n[0]+jt*tg[0],j*n[1]+jt*tg[1])
        A.vx-=J[0]*ia; A.vy-=J[1]*ia; A.r-=cr(ra,J)*Ia; dl=(J[0]*A.c)*ia; A.kick+=max(-1.2,min(1.2,dl*.55))
        if B: B.vx+=J[0]*ib; B.vy+=J[1]*ib; B.r+=cr(rb,J)*Ib; B.kick-=max(-1.2,min(1.2,J[0]*ib*.55))
        events.append((t,tag,p,j/1000.,abs(vt)))
    q=max(0,pen-.004)*.12*(1 if not B else .5); A.x-=n[0]*q; A.y-=n[1]*q
    if B: B.x+=n[0]*q; B.y+=n[1]*q
def collide(A,B,events,t,tag):
    if abs(A.x-B.x)>3 or abs(A.y-B.y)>6: return
    P,Q=pts(A),pts(B); best=None
    for U in(P,Q):
        for i in(0,1):
            ax=(U[i+1][0]-U[i][0],U[i+1][1]-U[i][1]); l=math.hypot(*ax); ax=(ax[0]/l,ax[1]/l); a=[q[0]*ax[0]+q[1]*ax[1] for q in P]; b=[q[0]*ax[0]+q[1]*ax[1] for q in Q]; d1=max(a)-min(b); d2=max(b)-min(a); d=min(d1,d2)
            if d<=0: return
            if best is None or d<best[0]: best=(d,ax if d1<d2 else (-ax[0],-ax[1]))
    d,n=best; inside=[]
    for U,C in((P,B),(Q,A)):
        for q in U:
            dx,dy=q[0]-C.x,q[1]-C.y
            if abs(C.c*dx+C.s*dy)<=C.hw+.02 and abs(-C.s*dx+C.c*dy)<=C.hl+.02: inside.append(q)
    if not inside: inside=[((A.x+B.x)/2,(A.y+B.y)/2)]
    hit(A,B,(sum(q[0] for q in inside)/len(inside),sum(q[1] for q in inside)/len(inside)),n,d,.12,.35,events,t,tag)
def air(H,B,t):
    """a fast car squeezing past: its nose shoves the neighbour outwards, its tail sucks it back in. Light bodies feel it most"""
    b=H.y-B.y; dv=math.hypot(H.vx,H.vy)-math.hypot(B.vx,B.vy); gap=abs(B.x-H.x)-H.hw-B.hw
    if dv<6 or abs(b)>9 or gap>2.6: return
    q=1 if B.x>H.x else -1; f=(dv/19.)**2*(1750/B.k['m'])**.55/(1+max(0,gap)*1.6); p=math.exp(-((b+1.2)/1.7)**2)-.62*math.exp(-((b-3.4)/1.9)**2); acc=6.6*f*p*q
    B.vx+=acc*DT; B.r-=acc*.055*DT*(1 if b<0 else -1)*4; B.kick+=acc/G*3.0*DT*16      # sideways push, a twist, and the body heels over
def simulate(cars,T,wall=None,pre=1.5):
    for c in cars.values(): c.y-=c.vy*pre      # positions are given for t=0; the run-up settles the car first
    ev=[]; N=list(cars); n=int((T+pre+1.)/DT)
    for i in range(n):
        t=-pre+i*DT
        for k in N: cars[k].step(t)
        if 'hero' in cars:
            for k in N:
                if cars[k].k['m'] in (450,1750): air(cars['hero'],cars[k],t)
        for a in range(len(N)):
            for b in range(a+1,len(N)): collide(cars[N[a]],cars[N[b]],ev,t,(N[a],N[b]))
            if wall:
                A=cars[N[a]]
                for q in pts(A):
                    if q[0]>wall: hit(A,None,q,(1.,0.),q[0]-wall,.08,.22,ev,t,(N[a],'wall'))
        if i%4==0:
            for k in N: c=cars[k]; c.log.append((t,c.x,c.y,c.w,c.ro,c.pi,c.d,c.vx,c.vy,c.lat,c.lon))
    return ev
def track(c,world):
    """Makes a shot-list car out of a simulated one. world(s,x)->(x,y,z), or None for the straight road."""
    L=c.log; T0=L[0][0]; h=L[1][0]-T0
    def at(t):
        u=(t-T0)/h; i=max(0,min(len(L)-2,int(u))); f=u-i; return [a+(b-a)*f for a,b in zip(L[i],L[i+1])]      # runs on in a straight line outside the simulated time
    P=(lambda t:(lambda q:(q[1],q[2],0))(at(t))) if world is None else (lambda t:(lambda q:world(q[2],q[1]))(at(t)))
    return dict(p=P,slip=None,s=lambda t:at(t)[2],sim=at)
class Heli:
    """2.6 tonnes hanging under a rotor. It can only accelerate where it leans, so it leans first, moves after, overshoots a little, and the air never lets it sit still.
    want(t)->(x,y,z) in road metres. at(t)->(x,y,z,pitch,roll,yaw)"""
    def __init__(s,want,T,face=None,seed=1,wind=1.,w=1.05,pre=6.):
        h=1/120; p=list(want(-pre)); v=[(b-a)/.1 for a,b in zip(want(-pre-.1),want(-pre))]; tx=ty=dx=dy=0.; ya=0.; yr=0.; s.L=[]; s.h=h; s.pre=pre; n=lambda t,k:(math.sin(t*.63+k)+.6*math.sin(t*1.31+2*k)+.35*math.sin(t*2.7+k*3))/1.95
        for i in range(int((T+pre+.5)/h)):
            t=-pre+i*h; q=want(t); q1=want(t+.05); vt=[(b-a)/.05 for a,b in zip(q,q1)]; g=[wind*1.5*n(t,seed),wind*1.2*n(t,seed+2.),wind*.5*n(t,seed+4.)]      # gusts
            c=[max(-4.6,min(4.6,w*w*(q[k]-p[k])+1.7*w*(vt[k]-v[k]))) for k in(0,1)]; ax,ay=math.atan2(c[0],G),math.atan2(c[1],G)                                    # the pilot asks for a lean
            dx+=((ax-tx)*22-dx*7.2)*h; dy+=((ay-ty)*22-dy*7.2)*h; tx+=dx*h; ty+=dy*h                                                                                    # the lean arrives late
            a=[G*math.tan(tx)+g[0]-.02*v[0]*abs(v[0])*.05,G*math.tan(ty)+g[1],1.6*(q[2]-p[2])+2.1*(vt[2]-v[2])+g[2]]
            for k in(0,1,2): v[k]+=a[k]*h; p[k]+=v[k]*h
            f=face(t) if face else math.atan2(-v[0],max(1e-3,v[1])) if math.hypot(v[0],v[1])>3 else ya; f+=.05*n(t*.8,seed+7)+.22*tx; yr+=((f-ya)*3.2-yr*2.3)*h; ya+=yr*h                 # tail swings after the nose
            cy,sy=math.cos(ya),math.sin(ya); fw=-tx*sy+ty*cy; rt=tx*cy+ty*sy; s.L.append((*p,-fw+.012*n(t*3,3),rt+.010*n(t*2.6,5),ya))
    def at(s,t): u=(t+s.pre)/s.h; i=max(0,min(len(s.L)-2,int(u))); f=u-i; return tuple(a+(b-a)*f for a,b in zip(s.L[i],s.L[i+1]))
GIM=(.42,2.2,-1.28)
def lamp_at(q,world=None,byaw=lambda s:0.):
    """where the searchlight sits for a helicopter state, in the world"""
    x,y,z,pt,rl,ya=q; vx,vy,vz=GIM; cr,sr=math.cos(rl),math.sin(rl); vx,vz=cr*vx+sr*vz,-sr*vx+cr*vz; cp,sp=math.cos(pt),math.sin(pt); vy,vz=cp*vy-sp*vz,sp*vy+cp*vz; b=byaw(y) if world else 0.; ya+=b; cy,sy=math.cos(ya),math.sin(ya); o=(cy*vx-sy*vy,sy*vx+cy*vy,vz); w=world(y,x,z) if world else (x,y,z); return tuple(a+c for a,c in zip(w,o))
def merge(ev,gap=.10):
    """Groups the raw contact steps into scrapes: (start,end,who,first point,peak kN*s,total)"""
    out=[]
    for t,tag,p,j,v in ev:
        for o in out[::-1]:
            if o['tag']==tag and t-o['b']<gap: o['b']=t; o['sum']+=j; o['peak']=max(o['peak'],j); break
        else: out.append(dict(tag=tag,a=t,b=t,p=p,sum=j,peak=j))
    return out
