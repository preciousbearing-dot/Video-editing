"""shoulders: true shirt line by colour, and rigid fabric beyond the edge of the video (no stretching)"""
import cv2,numpy as np,os
H,W=1920,1080;P=np.load("lm.npy")
def raw(i): return cv2.imread(f"raw/{i:03d}.jpg")
def shoulder_right(img,L):
    """y of the shirt top for each column right of the neck; wall is orange, shirt is green"""
    f=cv2.GaussianBlur(img.astype(np.float32),(0,0),3);d=f[...,2]-f[...,1]
    x0=int(min(max(L[19][0]+10,560),W-160));y0=int(max(L[28][1],300));y1=min(int(L[0][1]+260),H-60)
    wall=np.median(d[y0:y0+60,min(x0+150,W-60):W-10]);shirt=np.median(d[y1-120:y1,x0+60:W-10]);th=shirt+.5*(wall-shirt)
    ys=np.full(W,np.nan)
    for x in range(x0,W-4,3):
        c=d[y0:y1,x]<th;r=np.where(~c)[0]
        # lowest wall pixel above solid shirt
        k=len(c)-1
        n=0;y=k
        while y>0:
            if not c[y]: n+=1
            else: n=0
            if n>8: break
            y-=1
        ys[x]=y0+y+n if y>0 else np.nan
    v=np.where(~np.isnan(ys))[0]
    if len(v)<30: return None
    yy=ys[v];yy=np.array([np.median(yy[max(0,k-6):k+7]) for k in range(len(yy))]);full=np.interp(np.arange(W),v,yy);full=cv2.GaussianBlur(full[None].astype(np.float32),(0,0),7,borderType=cv2.BORDER_REPLICATE)[0]
    # a shoulder is one smooth curve: fit it, ignoring outliers, then continue it up to the neck
    s=v[0];lo=int(np.argmin(np.where((np.arange(W)>=s)&(np.arange(W)<s+170),full,1e9)));x=np.arange(lo,W-4);y=full[lo:W-4];wt=np.ones(len(x));u=(x-lo)/300.
    for _ in range(12):
        c=np.polyfit(u,y,3,w=wt);r=np.abs(y-np.polyval(c,u));wt=1/(1+(r/6.)**2)
    fit=np.polyval(c,(np.arange(W)-lo)/300.);sl=float(np.clip((np.polyval(c,.25)-np.polyval(c,0))/75.,.03,.30))
    left=np.arange(W)<lo;fit[left]=np.polyval(c,0)-sl*(lo-np.arange(W)[left]);return fit.astype(np.float32)
def shoulder_matte(i):
    a=cv2.imread(f"f/{i:03d}.webp",-1)[...,3];y1=1560;xs=np.arange(W-7,520,-3);t=[]
    for x in xs:
        c=np.where(a[600:y1,x]<150)[0];t.append(600+c[-1]+1 if len(c) else 600)
    t=np.array(t,float);k=1
    while k<len(t) and abs(t[k]-t[k-1])<13 and t[k]>P[i][28][1]: k+=1
    x,y=xs[:k][::-1],t[:k][::-1]-3
    if len(x)<25: return np.full(W,np.nan)
    y=np.array([np.median(y[max(0,q-3):q+4]) for q in range(len(y))]);f=np.interp(np.arange(W),x,y);f=cv2.GaussianBlur(f[None].astype(np.float32),(0,0),8,borderType=cv2.BORDER_REPLICATE)[0]
    s=x[0]+12;l=np.arange(W)<s;f[l]=f[s]-.17*(s-np.arange(W)[l]);return f
def sheet():
    if os.path.exists("fabric.npy"): return np.load("fabric.npy")
    rng=np.random.default_rng(3);src=[]
    for i in (90,140,400,470,541):
        g=cv2.imread(f"f/{i:03d}.webp",-1)[...,:3].astype(np.float32);p=g[1330:1900,770:1070];src.append(p-cv2.GaussianBlur(p,(0,0),16))
    S=2400;o=np.zeros((S,S,3),np.float32);w=np.zeros((S,S,1),np.float32);b=170;f=np.clip(np.minimum(np.arange(b),np.arange(b)[::-1])/45.,0.01,1);f=(f[:,None]*f[None])[...,None]
    for y in range(-60,S,110):
        for x in range(-60,S,110):
            p=src[rng.integers(len(src))];a,c=rng.integers(20,p.shape[0]-b-20),rng.integers(15,p.shape[1]-b-15);q=p[a:a+b,c:c+b]
            y0,x0=max(y,0),max(x,0);y1,x1=min(y+b,S),min(x+b,S);o[y0:y1,x0:x1]+=(q*f)[y0-y:y1-y,x0-x:x1-x];w[y0:y1,x0:x1]+=(f*f)[y0-y:y1-y,x0-x:x1-x]
    o/=np.sqrt(w+1e-6);np.save("fabric.npy",o);return o
def motion():
    """how the shirt near each edge moves, frame to frame, accumulated"""
    if os.path.exists("motion.npy"): return np.load("motion.npy")
    N=len(P);M=np.zeros((N,2,3));M[0]=[[0,0,1],[0,0,1]];g0=cv2.cvtColor(raw(0),6)
    clahe=cv2.createCLAHE(3,(8,8));g0=clahe.apply(g0)
    for i in range(1,N):
        g1=clahe.apply(cv2.cvtColor(raw(i),6));yb=int(min(P[i-1][0][1]+60,1500))
        for s,(a,b) in enumerate(((0,300),(780,1080))):
            m=np.zeros_like(g0);m[yb:H-20,a+(6 if s==0 else 0):b-(6 if s else 0)]=255
            p=cv2.goodFeaturesToTrack(g0,220,.01,9,mask=m);dx=dy=0.;k=1.
            if p is not None and len(p)>12:
                q,st,_=cv2.calcOpticalFlowPyrLK(g0,g1,p,None,winSize=(41,41),maxLevel=4);r,st2,_=cv2.calcOpticalFlowPyrLK(g1,g0,q,None,winSize=(41,41),maxLevel=4)
                ok=(st[:,0]>0)&(st2[:,0]>0)&(np.linalg.norm((p-r)[:,0],axis=1)<1.5)
                if ok.sum()>10:
                    A,_=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=3)
                    if A is not None:
                        k=float(np.clip(np.hypot(A[0,0],A[1,0]),.93,1.07));ax=0 if s==0 else W;c=np.array([ax,1500.]);mv=A@np.array([ax,1500.,1])-c;dx,dy=mv
            x,y,z=M[i-1,s];M[i,s]=[k*(x-0)+dx,k*(y-0)+dy,np.clip((z*k)**.985,.75,1.35)]
        g0=g1
    np.save("motion.npy",M);return M
def edge_line(ysfull,side):
    x=np.arange(20,170) if side==0 else np.arange(W-170,W-20);y=ysfull[x]
    if np.isnan(y).any(): return None
    a,b=np.polyfit(x,y,1);return a,b
def extend(full,i,EX,TP,ys_side,F,M):
    """full: (H+TP, W+2EX, 4). Fill both side strips with fabric that travels with the body."""
    out=full.copy();Y=np.arange(H+TP)-TP
    for s in(0,1):
        ed=EX if s==0 else EX+W-1;ye,sl=ys_side[s]
        inn=slice(EX+4,EX+90) if s==0 else slice(EX+W-90,EX+W-4)
        col=full[:,inn,:3];al=full[:,inn,3:]/255;base=(col*al).sum(1)/np.maximum(al.sum(1),1e-3)
        t0=int(ye+TP+14);t0=min(max(t0,0),H+TP-60);base[:t0]=base[t0:t0+12].mean(0);base=cv2.copyMakeBorder(base[:,None].astype(np.float32),60,60,0,0,cv2.BORDER_REPLICATE);base=cv2.GaussianBlur(base,(1,133),sigmaX=0.1,sigmaY=22)[60:-60].reshape(-1,3)
        hf=col[t0+20:t0+420]-cv2.GaussianBlur(col[t0+20:t0+420],(0,0),16);amp=np.clip(hf.std()/max(F.std(),1e-3),.15,1.2)
        fe=70;x0,x1=(0,EX+fe) if s==0 else (EX+W-fe,W+2*EX);X=np.arange(x0,x1);dist=(ed-X) if s==0 else (X-ed)
        tx,ty,z=M[i,s];ax=EX if s==0 else EX+W
        gx=((X-ax-tx)/z+1200)%2400;gy=((Y-1500-ty)/z+1200)%2400
        mx,my=np.meshgrid(gx.astype(np.float32),gy.astype(np.float32));tex=cv2.remap(F,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*amp
        shade=(1-.10*np.clip(dist/170.,0,1))[None,:,None];c=(base[:,None]+tex)*shade
        d=np.clip(dist,0,None);line=ye+sl*d+.00055*d*d   # the shoulder falls away gently
        a=np.clip((Y[:,None]-line[None])/3.+.5,0,1)*255
        k=np.clip((dist+fe)/float(fe),0,1);k=(k*k*(3-2*k))[None,:,None];new=np.dstack([np.clip(c,0,255),a])
        old=full[:,x0:x1].copy();ko=k.copy();ka=np.clip((dist+22)/22.,0,1)[None,:]
        # colour blends over a wide band, outline over a narrow one; only below the shoulder
        zone=np.clip((Y-(ye-70))/20.,0,1)[:,None]
        rgb=old[...,:3]*(1-ko)+new[...,:3]*ko;al_=old[...,3]*(1-ka)+new[...,3]*ka
        out[:,x0:x1,:3]=np.where((zone>0)[...,None],rgb,old[...,:3]);out[:,x0:x1,3]=old[...,3]*(1-zone)+al_*zone
    return out
