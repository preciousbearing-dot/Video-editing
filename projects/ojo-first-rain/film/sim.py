"""Real physics of one raindrop landing. MLS-MPM on CPU: water (pressure from density + surface tension) and loose soil (Drucker-Prager sand).
sim.py --case soil|film --dx .04 --out dir [--ms 30] [--frames 50] [--v 550] [--film .06]    units: cm, s, g"""
import taichi as ti, numpy as np, argparse, time, os, math
a=argparse.ArgumentParser(); a.add_argument('--case',default='soil'); a.add_argument('--dx',type=float,default=.04); a.add_argument('--out',default='sim'); a.add_argument('--ms',type=float,default=30); a.add_argument('--frames',type=int,default=50); a.add_argument('--v',type=float,default=550); a.add_argument('--film',type=float,default=.06); a.add_argument('--mach',type=float,default=6); a.add_argument('--sigma',type=float,default=72); a.add_argument('--w',type=float,default=4.4); a.add_argument('--h',type=float,default=2.4); a.add_argument('--r',type=float,default=.3); a.add_argument('--bed',type=float,default=.32); a=a.parse_args()
ti.init(offline_cache=True,arch=ti.cpu,default_fp=ti.f32,fast_math=True); os.makedirs(a.out,exist_ok=True)
dx=a.dx; inv=1/dx; nx=int(a.w/dx); nz=int(a.h/dx); soil=a.case=='soil'; FL=3*dx; top=FL+(a.bed if soil else a.film); c0=a.mach*a.v; dt=.32*dx/(c0+a.v); G=981.
R=np.random.RandomState(0); sw=dx/2
def lattice(lo,hi,s): g=np.stack(np.meshgrid(*[np.arange(l+s/2,h,s) for l,h in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3); return g+R.uniform(-.3,.3,g.shape)*s
C=a.w/2; d=lattice((-a.r,)*3,(a.r,)*3,sw); d=d[(d**2).sum(1)<a.r**2]; wob=1+.03*np.sin(3*np.arctan2(d[:,1],d[:,0]))[:,None]; d=d*np.array([1.05,1.05,.92])*wob+[C,C,top+a.r+2*dx]
x0=[d]; v0=[np.tile([0,0,-a.v],(len(d),1))]; mt=[np.zeros(len(d),int)]
if soil:
    b=lattice((0,0,FL),(a.w,a.w,top),sw); q=np.hypot(b[:,0]-C,b[:,1]-C); b=b[q<a.w/2-4*dx]; h=top-.05*R.rand()*0; b=b[b[:,2]<top-.02*(1+np.sin(b[:,0]*23)*np.cos(b[:,1]*19))]; x0.append(b); v0.append(np.zeros_like(b)); mt.append(np.ones(len(b),int))
elif a.film>0:
    b=lattice((3*dx,3*dx,FL),(a.w-3*dx,a.w-3*dx,top),sw); q=np.hypot(b[:,0]-C,b[:,1]-C); b=b[q<a.w*.42]; x0.append(b); v0.append(np.zeros_like(b)); mt.append(np.zeros(len(b),int))
x0=np.concatenate(x0).astype(np.float32); v0=np.concatenate(v0).astype(np.float32); mt=np.concatenate(mt).astype(np.int32); n=len(x0); print('particles',n,'cells',nx*nx*nz,'dt',dt,'steps',int(a.ms/1000/dt),flush=True)
x=ti.Vector.field(3,ti.f32,n); v=ti.Vector.field(3,ti.f32,n); B=ti.Matrix.field(3,3,ti.f32,n); F=ti.Matrix.field(3,3,ti.f32,n); rho=ti.field(ti.f32,n); m=ti.field(ti.i32,n); vc=ti.field(ti.f32,n)
gv=ti.Vector.field(3,ti.f32,(nx,nx,nz)); gm=ti.field(ti.f32,(nx,nx,nz)); gw=ti.field(ti.f32,(nx,nx,nz)); gs=ti.field(ti.f32,(nx,nx,nz)); gn=ti.Vector.field(3,ti.f32,(nx,nx,nz))
x.from_numpy(x0); v.from_numpy(v0); m.from_numpy(mt); vol=sw**3; RS=1.5; Kw=c0*c0/7; Es=RS*(c0*.30)**2; nu=.25; mu=Es/(2*(1+nu)); lam=Es*nu/((1+nu)*(1-2*nu)); phi=math.radians(36); al=math.sqrt(2/3)*2*math.sin(phi)/(3-math.sin(phi))
@ti.kernel
def init():
    for p in range(n): F[p]=ti.Matrix.identity(ti.f32,3); rho[p]=1.
@ti.func
def wts(fx): return ti.Matrix.rows([.5*(1.5-fx)**2,.75-(fx-1)**2,.5*(fx-.5)**2])
@ti.kernel
def p2g(dt:ti.f32):
    for I in ti.grouped(gm): gv[I]=ti.Vector.zero(ti.f32,3); gm[I]=0; gw[I]=0
    for p in range(n):
        base=(x[p]*inv-.5).cast(int); fx=x[p]*inv-base.cast(ti.f32); w=wts(fx); st=ti.Matrix.zero(ti.f32,3,3); ma=vol
        if m[p]==0:
            pr=ti.max(0.,Kw*(ti.min(rho[p],1.6)**7-1)); st=-pr*vol/ti.max(rho[p],.2)*ti.Matrix.identity(ti.f32,3)
        else:
            ma=vol*RS; U,S,V=ti.svd(F[p]); e=ti.Vector([ti.log(ti.max(S[i,i],.05)) for i in range(3)]); T=ti.Matrix.zero(ti.f32,3,3)
            for i in ti.static(range(3)): T[i,i]=2*mu*e[i]+lam*e.sum()
            st=U@T@U.transpose()*vol
        A=-dt*4*inv*inv*st+ma*B[p]
        for i,j,k in ti.ndrange(3,3,3):
            o=ti.Vector([i,j,k]); dp=(o.cast(ti.f32)-fx)*dx; q=w[i,0]*w[j,1]*w[k,2]; gv[base+o]+=q*(ma*v[p]+A@dp); gm[base+o]+=q*ma
            if m[p]==0: gw[base+o]+=q*ma
@ti.kernel
def tension():
    for I in ti.grouped(gs):
        gs[I]=0; gn[I]=ti.Vector.zero(ti.f32,3)
        if 1<I[0]<nx-2 and 1<I[1]<nx-2 and 1<I[2]<nz-2:
            s=2*gw[I]
            for d in ti.static(range(3)): e=ti.Vector.unit(3,d); s+=gw[I+e]+gw[I-e]
            gs[I]=ti.min(s/8*inv**3,1.)
    for I in ti.grouped(gn):
        if 2<I[0]<nx-3 and 2<I[1]<nx-3 and 2<I[2]<nz-3 and gm[I]>0:
            for d in ti.static(range(3)): e=ti.Vector.unit(3,d); gn[I][d]=(gs[I+e]-gs[I-e])*.5*inv
@ti.kernel
def grid(dt:ti.f32,sg:ti.f32):
    for I in ti.grouped(gm):
        if gm[I]>0:
            u=gv[I]/gm[I]; u[2]-=dt*G
            if 4<I[0]<nx-5 and 4<I[1]<nx-5 and 4<I[2]<nz-5:
                g=gn[I]; gl=g.norm()
                if gl>.12*inv:
                    dv=0.
                    for d in ti.static(range(3)): e=ti.Vector.unit(3,d); p1=gn[I+e]; p2=gn[I-e]; dv+=(p1[d]/(p1.norm()+.05*inv)-p2[d]/(p2.norm()+.05*inv))*.5*inv
                    k=ti.max(-1.2*inv,ti.min(1.2*inv,-dv)); r=ti.max(gm[I]*inv**3,.35); f=dt*sg*k/r*g; fl=f.norm(); u+=f*ti.min(1.,.02*dx/dt/(fl+1e-9))
            if I[2]<=3:
                if u[2]<0: u[2]=0
                u[0]*=1-ti.min(1.,dt*FR[None]); u[1]*=1-ti.min(1.,dt*FR[None])
            for d in ti.static(range(2)):
                if I[d]<3 or I[d]>nx-4: 
                    if m0[None]==1: u=ti.Vector.zero(ti.f32,3)
            if I[2]>nz-3: u[2]=ti.min(u[2],0.)*0+u[2]
            gv[I]=u
FR=ti.field(ti.f32,()); FR[None]=2e5 if soil else 60.; m0=ti.field(ti.i32,()); m0[None]=int(soil)
@ti.kernel
def g2p(dt:ti.f32):
    for p in range(n):
        base=(x[p]*inv-.5).cast(int); fx=x[p]*inv-base.cast(ti.f32); w=wts(fx); nv=ti.Vector.zero(ti.f32,3); nb=ti.Matrix.zero(ti.f32,3,3); r=0.
        for i,j,k in ti.ndrange(3,3,3):
            o=ti.Vector([i,j,k]); q=w[i,0]*w[j,1]*w[k,2]; g=gv[base+o]; nv+=q*g; nb+=4*inv*q*g.outer_product(o.cast(ti.f32)-fx); r+=q*gm[base+o]
        v[p]=nv; B[p]=nb; x[p]+=dt*nv; rho[p]=r*inv**3
        for d in ti.static(range(3)):
            hi=(nx if d<2 else nz)*dx-2.1*dx
            if x[p][d]<2.1*dx: x[p][d]=2.1*dx
            if x[p][d]>hi: x[p][d]=hi; v[p]*=0
        if m[p]==1:
            Fn=(ti.Matrix.identity(ti.f32,3)+dt*nb)@F[p]; U,S,V=ti.svd(Fn); e=ti.Vector([ti.log(ti.max(S[i,i],.05)) for i in range(3)])+vc[p]/3; tr=e.sum(); eh=e-tr/3; en=eh.norm()+1e-12; ne=e
            if tr>=0: ne=ti.Vector.zero(ti.f32,3); vc[p]=ti.min(vc[p]+0*tr,.0)
            else:
                dg=en+(3*lam+2*mu)/(2*mu)*tr*al
                if dg>0: ne=e-dg/en*eh
            Sg=ti.Matrix.zero(ti.f32,3,3)
            for i in ti.static(range(3)): Sg[i,i]=ti.exp(ne[i])
            F[p]=U@Sg@V.transpose()
init(); t0=time.time(); st=0; per=a.ms/1000/a.frames; np.savez_compressed(f'{a.out}/meta.npz',mat=mt,top=top,C=C,dx=dx,per=per,sw=sw,init=x0.astype(np.float32))
for f in range(a.frames+1):
    X=x.to_numpy(); V=v.to_numpy(); np.savez_compressed(f'{a.out}/{f:03d}.npz',x=X.astype(np.float16) if 0 else X); w=mt==0; print(f'SIM {f} {time.time()-t0:.0f}s water top {X[w,2].max()-top:.2f} width {np.percentile(np.hypot(X[w,0]-C,X[w,1]-C),99):.2f} vmax {np.linalg.norm(V,axis=1).max():.0f}'+(f' soil top {X[~w,2].max()-top:.2f}' if soil else '')+(' NAN' if np.isnan(X).any() else ''),flush=True)
    if f==a.frames: break
    k=int(math.ceil(per/dt)); h=per/k
    for _ in range(k): p2g(h); tension(); grid(h,a.sigma); g2p(h)
