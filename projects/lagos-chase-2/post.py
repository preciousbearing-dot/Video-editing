"""post.py in.exr... --out dir : lens and film finish. Fog from depth, bloom, streaks, filmic curve, grade, fringing, grain."""
import OpenEXR, numpy as np, sys, os, cv2, argparse
import importlib
X=importlib.import_module(os.environ.get('SHOTS','shots'))
READ={}
def read(p):
    with OpenEXR.File(p) as f:
        ch={k:v for p in f.parts for k,v in p.channels.items()}; g=lambda *n:next(ch[k] for k in ch if any(k.endswith(x) for x in n)).pixels
        k=next(k for k in ch if 'Combined' in k); c=ch[k].pixels; c=c[...,:3] if c.ndim==3 else np.stack([g('Combined.'+q) for q in 'RGB'],-1)
        z=next(ch[k].pixels for k in ch if 'Mist' in k)
    pf=next((ch[k].pixels for k in ch if 'puff' in k),None); pf=np.zeros(c.shape[:2],np.float32) if pf is None else np.nan_to_num((pf if pf.ndim==2 else pf[...,0]).astype(np.float32)); READ['p']=pf
    return np.nan_to_num(c.astype(np.float32),posinf=1e3),(z if z.ndim==2 else z[...,0]).astype(np.float32)
def whip(sh,f):
    """how fast the camera turns, 0 calm to 1 whip: then depth is smeared too and must be smoothed everywhere"""
    t=(f-sh['f0'])/24*sh.get('rate',1); v=[]
    for u in (t-.02,t+.02):
        c=sh['cam'](u)
        if not c.get('p'): return 0.
        d=np.subtract(c['q'],c['p']); v.append(d/np.linalg.norm(d))
    return float(np.clip((np.degrees(np.arccos(np.clip(np.dot(*v),-1,1)))-1.2)/2.,0,1))
def clean(z,p,k=0.):
    """depth is only noisy where spray or smoke drifts in front (pass 'puff'): smooth it there, keep everything else sharp"""
    m=cv2.medianBlur(z.astype(np.float32),5); m=cv2.GaussianBlur(cv2.medianBlur(m,5),(0,0),5*z.shape[0]/1920+1); w=np.clip(cv2.GaussianBlur(cv2.dilate(p,np.ones((3,3))),(0,0),2.)*45,0,1); w=np.maximum(w,k); return z*(1-w)+m*w
def haze(z,k,s):
    """fog per pixel. At an outline the depth is an average of the thing and the far sky behind it: work out how much of each, and fog them separately, or thin things turn jagged and vanish"""
    f=lambda q:1-np.exp(-q*k); K=lambda r:np.ones((r,r),np.uint8); lo=cv2.erode(z,K(5)); hi=cv2.dilate(z,K(5)); W=max(9,int(96*s))|1; wd=cv2.erode(z,K(W)); wh=cv2.dilate(z,K(W))
    hi=np.where((wh>.97)&(hi-lo>.004)&(lo<.97),np.maximum(hi,wh),hi); lo=np.where((lo>.10)&(wd<.16)&(hi-lo>.004),wd,lo); u=np.clip((hi-z)/np.maximum(hi-lo,1e-5),0,1); m=u*f(lo)+(1-u)*f(hi); w=np.clip((hi-lo-.004)/.01,0,1)
    return f(z)*(1-w)+m*w
GRADE=dict(exp=1.0)
def drops(c,t,t0,t1):
    """road water that lands on the glass: each drop is a tiny out-of-focus lens showing the scene upside down; they creep down and dry off"""
    if not t0<=t<=t1: return c
    h,w=c.shape[:2]; R=np.random.RandomState(5); y,x=np.mgrid[0:h,0:w].astype(np.float32); o=c.copy(); lo=cv2.GaussianBlur(np.minimum(c,30),(0,0),h*.006)
    for i in range(17):
        a=t0+R.uniform(0,.22)**1; r=h*R.choice([.0045,.006,.008,.012,.017],p=[.3,.28,.22,.14,.06]); cx,cy=R.uniform(.03,.97)*w,(R.uniform(.12,.95))*h; life=R.uniform(.9,2.6); sp=h*.012*r/(h*.01); q=R.uniform(.8,1.0)
        if t<a or t>a+life: continue
        u=t-a; cy+=sp*u*u*.5; k=1-np.clip((u-life*.6)/(life*.4),0,1); dx,dy=(x-cx)/(r*q),(y-cy)/r; d=np.sqrt(np.maximum(0,dx*dx+dy*dy+.12*dx*dx*dy)); m=np.clip((1-d)*r/1.6/(h/1920*2+.6),0,1)*k
        if m.max()<=0: continue
        y0,y1,x0,x1=max(0,int(cy-r*1.3)),min(h,int(cy+r*1.3)+1),max(0,int(cx-r*1.3)),min(w,int(cx+r*1.3)+1)
        if y1<=y0 or x1<=x0: continue
        g=np.s_[y0:y1,x0:x1]; sx=np.clip(cx-dx[g]*r*7,0,w-1).astype(np.float32); sy=np.clip(cy-dy[g]*r*7,0,h-1).astype(np.float32); im=cv2.remap(lo,sx,sy,cv2.INTER_LINEAR)*(1.12-.55*np.clip(d[g],0,1)**4)[...,None]; o[g]=o[g]*(1-m[g][...,None]*.86)+im*m[g][...,None]*.86
    return o
def finish(c,z,f):
    h,w=c.shape[:2]; s=h/1920; sh=next(q for q in X.S if q['f0']<=f<q['f0']+q['n']); br=sh.get('world')=='bridge'
    if sh.get('lensdrops'): c=drops(c,(f-sh['f0'])/24,*sh['lensdrops'])
    c=np.clip(c,0,400)
    z=np.clip(z,0,1); k=sh.get('fog',{'hunt':.0016,'found':.00055,'gone':.0007,'ramps':.0011,'lagoon':.0011}.get(sh['name'],.0022 if br else .0052)); fog=haze(z,k*4000,s); gd=(np.log1p(150*np.minimum(c,12))/7.5).astype(np.float32); fog=np.clip(cv2.ximgproc.guidedFilter(gd,fog.astype(np.float32),max(1,round(2*s)),3e-5),0,1)      # fog follows the clean outlines of the picture, not the grain of the depth
    lp=cv2.GaussianBlur(cv2.resize(np.minimum(c,6),(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),26*s); lp=cv2.resize(lp,(w,h),interpolation=cv2.INTER_CUBIC)
    fc=lp*.62+np.array([.020,.022,.030],np.float32); c=c*(1-fog[...,None]*.78)+fc*fog[...,None]*.78
    hot=np.maximum(c-1.0,0); hot=hot/(1+hot*.012); bl=0
    for sg,wt,dv in ((3,.10,1),(9,.055,2),(28,.032,4),(80,.022,8),(190,.012,16)):
        q=cv2.resize(hot,(w//dv,h//dv),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),max(.6,sg*s/dv)); bl=bl+cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR)*wt
    st=cv2.resize(np.maximum(c-9,0),(w//4,h//4),interpolation=cv2.INTER_AREA); st=np.minimum(st,60); st=cv2.GaussianBlur(st,(0,0),sigmaX=95*s,sigmaY=.7); st=cv2.resize(st,(w,h))*np.array([.35,.6,1.2],np.float32)*.022*{'hunt':.15,'found':.22,'gone':.22,'ramps':.4}.get(sh['name'],1)
    c=c+bl*np.array([1.08,1,.96],np.float32)+st
    c*=1.55*GRADE['exp']*sh.get('ev',1)
    # filmic curve (ACES fit, applied after a slight desaturating matrix so hot lights go to white like film)
    A=np.array([[.76,.17,.07],[.08,.84,.08],[.05,.13,.82]],np.float32); c=c@A.T; c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14); B=np.linalg.inv(A).astype(np.float32); c=np.clip(c@(np.eye(3,dtype=np.float32)*.35+B*.65).T,0,1)
    c=c**(1/2.2); l=c.mean(-1,keepdims=True)
    c=c+(1-l)**3*np.array([-.012,.004,.020],np.float32)+l**2*np.array([.018,.004,-.016],np.float32); c=l+(c-l)*1.13
    y,x=np.mgrid[0:h,0:w].astype(np.float32); u=(x-w/2)/(h/2); v=(y-h/2)/(h/2); r2=u*u+v*v
    for ch,q in ((0,.0016),(2,-.0016)): c[...,ch]=cv2.remap(c[...,ch],x+(x-w/2)*q*r2,y+(y-h/2)*q*r2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    c*=(1-.30*np.clip(r2-.15,0,2))[...,None]
    sf=cv2.GaussianBlur(c,(0,0),1.1*s+.2); c=c+(c-sf)*.35
    R=np.random.RandomState(f); g=cv2.GaussianBlur(R.randn(h,w).astype(np.float32),(0,0),.75)*1.5; l=np.clip(c.mean(-1),0,1); c=c+(g*.017*(.35+1.3*np.sqrt(l)*(1-l)))[...,None]
    return (np.clip(c,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('i',nargs='+'); a.add_argument('--out',default='png'); a.add_argument('--w',type=int,default=0); a.add_argument('--steady',type=int,default=3); a=a.parse_args(); os.makedirs(a.out,exist_ok=True)
    import steady; D_=os.path.dirname(a.i[0]); K={}
    def get(f):
        if f not in K:
            p=f'{D_}/{f:04d}.exr'
            if not os.path.exists(p): K[f]=None
            else: c,z=read(p); K[f]=(np.clip(c,0,400),clean(z,READ['p'],whip(next(q for q in X.S if q['f0']<=f<q['f0']+q['n']),f)))
            for q in [q for q in K if q<f-8]: del K[q]
        return K[f]
    for p in sorted(a.i):
        f=int(os.path.basename(p)[:4]); c,z=get(f); sh=next(q for q in X.S if q['f0']<=f<q['f0']+q['n']); nb=[get(f+k) for q in range(1,a.steady+1) for k in (-q,q) if sh['f0']<=f+k<sh['f0']+sh['n']]; c=steady.blend(c,[n[0] for n in nb if n],.35)
        if a.w: k=(a.w,a.w*16//9); c=np.maximum(cv2.resize(np.minimum(c,400),k,interpolation=cv2.INTER_CUBIC),0); z=cv2.resize(z,k,interpolation=cv2.INTER_LINEAR)
        cv2.imwrite(f'{a.out}/{f:04d}.png',finish(c,z,f)[...,::-1])
