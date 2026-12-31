"""Water of one raindrop splash. Every piece of water flies on its own true path (launch speeds measured from sim.py, real gravity),
surface tension pulls the rim back (Taylor-Culick), the rim gathers into jets, the jets snap into drops. cm and seconds, real time."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, gaussian_filter, binary_dilation
from skimage.measure import marching_cubes
D,V,G,SR=.50,600.,981.,72.; T=D/V; c,t0,a,b,e,g_=.846,.69,.335,.405,.226,.474; TB=.30
Rg=np.random.RandomState(12); NP=1440; PH=np.arange(NP)*2*np.pi/NP
def ring(sig,seed): x=gaussian_filter1d(np.random.RandomState(seed).randn(NP),sig,mode='wrap'); return x/abs(x).max()
K=1+.11*ring(110,3)+.05*ring(34,4)          # uneven push around the ring, from a drop that is never perfectly round
KZ=1+.13*ring(90,8)+.06*ring(30,9)
def base(s): return D*c*np.sqrt(s/T+t0)*(1-.10*np.clip(s/T/22,0,1)**2)
def path(s,t,k=1.,kz=1.):
    """where the water that left the ground at time s is at time t -> radius, height"""
    f=t-s; x=s/T+.4; return base(s)*(1+(k-1)*.35)+V*a*x**-b*f*k*np.exp(-f/.050),V*e*x**-g_*f*kz-.5*G*f*f
def vel(s,t,k,kz): h=1e-5; r1,z1=path(s,t,k,kz); r0,z0=path(s,t-h,k,kz); return (r1-r0)/h,(z1-z0)/h
# rim: which piece of water is the edge at time t
DT=5e-5; TT=np.arange(0,.045,DT); SRIM=np.zeros(len(TT)); s=.02*T
for i,t in enumerate(TT):
    if t<=s+2e-6: SRIM[i]=min(s,t*.5); continue
    h=max(1e-7,.02*T); p1=path(min(s+h,t),t); p0=path(s,t); L=np.hypot(p1[0]-p0[0],p1[1]-p0[1])/h; th=.030+.030*np.clip(t/.03,0,1); vc=np.sqrt(2*SR/th)*np.clip(t/.004,0,1)
    s=min(s+vc/max(L,20)*DT,t-1.5e-6) if t>1e-5 else s; SRIM[i]=s
srim=lambda t:np.interp(t,TT,SRIM)
# jets and the drops they shed
NF=21; FA=(np.arange(NF)+Rg.uniform(-.36,.36,NF))*2*np.pi/NF; FS=np.clip(Rg.normal(1,.28,NF),.5,1.6); idx=lambda q:int((q%(2*np.pi))/(2*np.pi)*NP)%NP
wr=lambda d:(d+np.pi)%(2*np.pi)-np.pi
CUSP=np.max([FS[i]*np.exp(-abs(wr(PH-FA[i]))/.085) for i in range(NF)],0)
def rimP(ph,t): i=idx(ph); return path(srim(t)*(1-.16*CUSP[i]),t,K[i],KZ[i])
TIPS=[[] for _ in range(NF)]; DROPS=[]
for i in range(NF):
    t=T*Rg.uniform(.5,1.6); q=idx(FA[i]); lim=.20*FS[i]*Rg.uniform(.8,1.3); swirl=Rg.uniform(-.05,.05)
    while t<.044:
        s0=srim(t)*(1-.16*CUSP[q]); r0,z0=path(s0,t,K[q],KZ[q]); vr,vz=vel(s0,t,K[q],KZ[q]); vr*=.97; vz*=.97; tp=None
        for tt in np.arange(t,.046,1e-4):
            f=tt-t; R=(r0+vr*f,z0+vz*f-.5*G*f*f); B=rimP(FA[i],tt)
            if np.hypot(R[0]-B[0],R[1]-B[1])>lim: tp=tt; break
        TIPS[i].append((t,tp or .05,r0,z0,vr,vz,FA[i],swirl)); 
        if tp is None: break
        f=tp-t; rad=.038*FS[i]**.5*(1+.5*np.clip(tp/.02,0,1)); d=lambda ph:np.array([np.cos(ph),np.sin(ph)])
        B=rimP(FA[i],tp); vb=vel(srim(tp),tp,K[q],KZ[q]); n=1+(Rg.rand()<.65)+(Rg.rand()<.2)
        for j in range(n):
            w=1-j*.42; ph=FA[i]+swirl*w; P=np.array([*(d(ph)*(B[0]+(r0+vr*f-B[0])*w)),B[1]+(z0+vz*f-.5*G*f*f-B[1])*w]); vv=np.array([*(d(ph)*(vb[0]*(1-w)+vr*w)),vb[1]*(1-w)+(vz-G*f)*w])+Rg.normal(0,3.5,3); DROPS.append((tp,P,vv,rad*(1 if j==0 else Rg.uniform(.35,.65)),Rg.uniform(0,6.28)))
        t=tp; lim=.20*FS[i]*Rg.uniform(.8,1.5)*(1+tp/.03)
for _ in range(70):   # fine early spray, thrown at the first instant
    ph=Rg.uniform(0,6.283); el=Rg.uniform(.25,.95); sp=V*Rg.uniform(.22,.62); t=T*Rg.uniform(.15,1.0); DROPS.append((t,np.array([np.cos(ph)*base(t),np.sin(ph)*base(t),.02]),np.array([np.cos(ph)*np.cos(el),np.sin(ph)*np.cos(el),np.sin(el)])*sp,Rg.uniform(.005,.017),0.))
def droplets(t):
    o=[]
    for t1,P,v,r,h in DROPS:
        f=t-t1
        if f<0: continue
        k=.25 if r<.02 else .02; fd=(1-np.exp(-f*k*60))/(k*60); p=P+v*fd-np.array([0,0,.5*G*f*f])   # small drops feel the air
        if p[2]>-.01: o.append((p,r,.22*np.exp(-f*170)*np.cos(f*np.sqrt(8*SR/r**3)+h) if r>.014 else 0.))
    return o
def tip(i,t):
    for t1,t2,r0,z0,vr,vz,ph,sw in TIPS[i]:
        if t1<=t<t2: f=t-t1; return np.array([(r0+vr*f)*np.cos(ph+sw*f/.01*.3),(r0+vr*f)*np.sin(ph+sw*f/.01*.3),z0+vz*f-.5*G*f*f]),f/(t2-t1)
VX=.015
def water(t):
    """closed water surface at real time t after touch-down"""
    Pt=[];Rd=[]; pol=lambda r,z,ph:np.stack([r*np.cos(ph),r*np.sin(ph),z],-1); W=.042
    se=np.minimum(srim(t)*(1-.16*CUSP),t*.98); u=np.linspace(0,1,330)[:,None]; S=se+(t-se)*u**1.7; r,z=path(S,t,K[None],KZ[None]); ripple=.0009*np.sin(S/T*9+4*ring(60,5)[None])
    th=.021+.050*np.exp(-z/.10)+.004*ring(20,6)[None]+ripple; Pt.append(pol(r,z,PH[None]).reshape(-1,3)); Rd.append(np.broadcast_to(np.maximum(th,.0185),r.shape).ravel())
    m=np.clip(t/.012,0,1); rr=(.023+.022*m)*(1+.65*CUSP)+.003*ring(12,7); Pt.append(pol(r[0],z[0],PH)); Rd.append(rr)
    for i in range(NF):
        q=tip(i,t)
        if q is None: continue
        P,ph=q; B=rimP(FA[i],t); B=np.array([B[0]*np.cos(FA[i]),B[0]*np.sin(FA[i]),B[1]]); n=60; w=np.linspace(0,1,n)[:,None]; L=np.linalg.norm(P-B); rl=.029*FS[i]**.5*(1+.5*m); neck=1-.62*ph**3*np.exp(-((w[:,0]-.72)/.16)**2); Pt.append(B+(P-B)*w); Rd.append(rl*(1.35-.45*w[:,0])*neck*min(1,L/.05+.4)); Pt.append(P[None]); Rd.append([rl*(1.15+.55*ph)*min(1,t/.002)])
    if t<1.25*T:   # what is left of the drop, still sinking into its own sheet
        h=D/2-V*t; g=np.linspace(0,np.pi,60)[:,None]; Pt.append(np.stack([D/2*np.sin(g)*np.cos(PH[::10]),D/2*np.sin(g)*np.sin(PH[::10]),h+D/2*np.cos(g)*np.ones(NP//10)],-1).reshape(-1,3)); Rd.append(np.full(60*(NP//10),.02))
    rb=base(t); q=np.arange(-rb-.2,rb+.2,.011); X,Y=np.meshgrid(q,q); R=np.hypot(X,Y); k=R<rb*(1+.03*np.interp(np.arctan2(Y,X)%(2*np.pi),PH,K-1)); Zf=.012+.010*np.cos((rb-R)*17)*np.exp(-(rb-R)*2.2); Pt.append(np.stack([X[k],Y[k],Zf[k]],-1)); Rd.append(np.full(k.sum(),.016))
    P=np.concatenate(Pt).astype(np.float32); Rr=np.concatenate(Rd).astype(np.float32); k=P[:,2]>-.06; P=P[k]; Rr=Rr[k]; lo=P.min(0)-.12; n=np.ceil((P.max(0)+.12-lo)/VX).astype(int)+1; occ=np.zeros(n,bool); occ[tuple(((P-lo)/VX+.5).astype(int).T)]=1; occ=binary_dilation(occ,iterations=6); I=np.argwhere(occ); d,j=cKDTree(P).query(I*VX+lo,k=6,workers=-1); sd=d-Rr[j]; sd=-.004*np.log(np.exp(-(sd-sd.min(1,keepdims=True))/.004).sum(1))+sd.min(1)+.004*np.log(2.5)
    F=np.full(n,.06,np.float32); F[tuple(I.T)]=np.minimum(sd,.06); F=gaussian_filter(F,.8); F[:,:,0]=.06; v,f,_,_=marching_cubes(F,.003,spacing=(VX,)*3); return v+lo,f[:,::-1]
if __name__=='__main__':
    for t in (.001,.003,.005,.008,.011,.014,.018,.022,.027,.032): s=srim(t); r,z=path(s,t); print(f'{t*1000:.0f} ms base {base(t):.2f} rim r {r:.2f} z {z:.2f} drops {len(droplets(t))}')
