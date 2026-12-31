"""Air. Every car that passes pushes the air aside and drags a gust behind it. Puddles, litter, smoke, cloth, wires and people all read the same wind,
so they all move for the same reason at the same moment."""
import math, random
def ss(a,b,x): u=max(0,min(1,(x-a)/(b-a))); return u*u*(3-2*u)
class Wind:
    def __init__(s,cars,base=(-.7,.25)): s.c=[c for n,c in cars.items() if not n.startswith('keke') and not c.get('rev')]; s.k={}; s.base=base; s.kind=[1. if n=='hero' else .85 if n[:3]=='cop' else .5 for n in cars if not n.startswith('keke') and not cars[n].get('rev')]
    def state(s,t):
        q=round(t*240)
        if q not in s.k:
            L=[]
            for c,w in zip(s.c,s.kind): a,b=c['p'](t),c['p'](t+.01); vx,vy=(b[0]-a[0])/.01,(b[1]-a[1])/.01; v=math.hypot(vx,vy); L.append((a[0],a[1],vx/max(v,.1),vy/max(v,.1),v,w))
            s.k[q]=L
        return s.k[q]
    def at(s,x,y,z,t):
        """metres a second at one point"""
        gx,gy=s.base[0]*(1+.4*math.sin(t*1.7+y*.2)),s.base[1]; gz=0.
        for cx,cy,dx,dy,v,w in s.state(t):
            if v<8: continue
            rx,ry=x-cx,y-cy; b=-(rx*dx+ry*dy); q=rx*dy-ry*dx     # b metres behind the car, q metres to its right
            if b<-7 or b>170 or abs(q)>16: continue
            sd=1 if q>0 else -1; ox,oy=dy*sd,-dx*sd; f=w*max(.25,1-z/7.)
            push=v*.32*math.exp(-((b+1.0)/2.4)**2)/(1+(q/2.6)**2)*f; wake=v*.86*ss(-1,4,b)*math.exp(-max(0,b)/(v*1.25))/(1+(q/3.1)**2)*f
            n=.55*wake; k=t*13+y*1.1+x*.7; gx+=ox*push+dx*wake-ox*.22*wake+n*.7*math.sin(k*1.3+z*2); gy+=oy*push+dy*wake+n*.6*math.sin(k+2.1); gz+=.10*push+n*.55*(math.sin(k*.9+1)+.35)
        return gx,gy,gz
class Litter:
    """nylon bags, sachets, paper, leaves: lie still until the gust is strong enough, then lift, tumble, and settle somewhere else"""
    KIND=dict(nylon=(1.25,2.0,.13),paper=(2.0,3.2,.095),sachet=(2.8,4.4,.07),leaf=(1.7,2.6,.045),dust=(1.0,1.8,.012))     # falling speed, wind needed to lift, size
    def __init__(s,wind,T,area=(7.5,13.2,-34.,42.),n=150,seed=5,road=True,ground=lambda x:.1 if x>7.35 else .22 if x>7 else 0.):
        R=random.Random(seed); s.P=[]; dt=1/96; s.dt=dt; s.ground=ground
        for i in range(n):
            k=R.choices(('nylon','paper','sachet','leaf','dust'),(10,16,24,34,30))[0]; x,y=(R.uniform(area[0],area[1]),R.uniform(area[2],area[3])) if (not road or R.random()<.72) else (R.uniform(4.6,7.),R.uniform(area[2]-6,area[3])); s.P.append(dict(k=k,x=x,y=y,z=ground(x)+.006,v=[0,0,0],r=[0,0,R.uniform(0,6.28)],w=[R.uniform(-1,1) for _ in range(3)],size=s.KIND[k][2]*R.uniform(.7,1.3),m=R.randrange(4),up=0,L=[],s=R.random()))
        for i in range(int((T+.6)/dt)):
            t=-.5+i*dt
            for p in s.P:
                vt,lift,_=s.KIND[p['k']]; w=wind.at(p['x'],p['y'],p['z'],t); g=ground(p['x'])+.006; sp=math.hypot(w[0],w[1]); fl=p['z']<=g+.004; v=p['v']
                if fl and sp<lift*(.8+.5*p['s']): f=math.exp(-9*dt); v[0]*=f; v[1]*=f; v[2]=0; p['z']=g; p['up']*=math.exp(-10*dt)
                else:
                    if fl: v[2]=max(v[2],.10*sp+.9*p['s'])
                    d=9.81/vt; v[0]+=(w[0]-v[0])*min(1,d*dt); v[1]+=(w[1]-v[1])*min(1,d*dt); v[2]+=((w[2]+.10*sp-v[2])*d-9.81)*dt if not fl else 0; p['up']+=(1-p['up'])*min(1,12*dt)
                p['x']+=v[0]*dt; p['y']+=v[1]*dt; p['z']=max(g,p['z']+v[2]*dt); rs=math.hypot(v[0]-w[0],v[1]-w[1],v[2])*1.6*p['up']+math.hypot(v[0],v[1])*1.2*p['up']
                for a in range(3): p['r'][a]+=p['w'][a]*rs*dt*2.2
                if p['up']<.5:
                    for a in(0,1): e=round(p['r'][a]/math.pi)*math.pi; p['r'][a]+=(e-p['r'][a])*min(1,9*dt)
                p['L'].append((p['x'],p['y'],p['z']+p['size']*.35*p['up'],*p['r']))
    def at(s,p,t): u=max(0,min(len(p['L'])-1.001,(t+.5)/s.dt)); i=int(u); f=u-i; return [a+(b-a)*f for a,b in zip(p['L'][i],p['L'][i+1])]
class Swing:
    """something hanging or standing that the gust sets rocking: wires, umbrella, keke on its springs"""
    def __init__(s,wind,T,pos,axis,gain,freq,damp,limit=1.):
        o=2*math.pi*freq; x=v=0.; s.L=[]; s.dt=1/120
        for i in range(int((T+1.1)/s.dt)):
            t=-1+i*s.dt; w=wind.at(*pos,t); f=w[0]*axis[0]+w[1]*axis[1]; f=f*abs(f)*.12+f*.3; v+=(o*o*(gain*f-x)-2*damp*o*v)*s.dt; x=max(-limit,min(limit,x+v*s.dt)); s.L.append(x)
    def at(s,t): u=max(0,min(len(s.L)-1.001,(t+1)/s.dt)); i=int(u); f=u-i; return s.L[i]*(1-f)+s.L[i+1]*f
