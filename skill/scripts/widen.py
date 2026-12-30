"""Continue clothing past the edge of the video so a person can be shown smaller. Usage: widen.py job/ [--by 0.18]
Reads job/person, writes job/wide (canvas wider by that share of the width on each side). Nothing is stretched or mirrored:
fabric texture is laid down and moves with the tracked clothing, on a shoulder line that gently falls away. Set widen:0.18 in the scene."""
import sys,glob,os,cv2,numpy as np;from scipy.signal import medfilt
job=sys.argv[1];by=float(sys.argv[sys.argv.index("--by")+1]) if "--by" in sys.argv else .18
F=sorted(glob.glob(job+"/person/*.webp"));n=len(F);H,W=cv2.imread(F[0],-1).shape[:2];EX=int(W*by);os.makedirs(job+"/wide",exist_ok=True);u=max(H,W)/1920.
cols=[np.unique(np.linspace(.015*W,.085*W,12).astype(int)),np.unique(np.linspace(.915*W,.985*W,12).astype(int))]
g8=lambda im:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(im[...,:3],6))
def tops(a,c):
    r=[]
    for x in c:
        z=np.where(a[:,x]<128)[0];y=z[-1]+1 if len(z) else 0;r.append(y if y<H-.05*H else np.nan)      # lowest solid run that reaches the bottom
    return r
T=np.full((n,2,12),np.nan);M=np.zeros((n,2,3));M[:,:,2]=1;P=[];old=None;rng=np.random.default_rng(1);b=int(100*u)+40
for i,f in enumerate(F):
    im=cv2.imread(f,-1);a=im[...,3]
    for s in(0,1):v=tops(a,cols[s]);T[i,s,:len(v)]=v
    g=g8(im)
    for s in(0,1):
        if i==0:continue
        M[i,s]=M[i-1,s];t=np.nanmedian(T[i,s])
        if np.isnan(t):continue
        m=np.zeros_like(g);y0=min(int(t+.03*H),H-10);x0,x1=(4,int(.26*W)) if s==0 else (int(.74*W),W-4);m[y0:H-4,x0:x1]=(a[y0:H-4,x0:x1]>250)*255;p=cv2.goodFeaturesToTrack(old,200,.01,8,mask=m)
        if p is None or len(p)<10:continue
        q,o1,_=cv2.calcOpticalFlowPyrLK(old,g,p,None,winSize=(35,35),maxLevel=4);r,o2,_=cv2.calcOpticalFlowPyrLK(g,old,q,None,winSize=(35,35),maxLevel=4);k=(o1[:,0]>0)&(o2[:,0]>0)&(np.linalg.norm((p-r)[:,0],axis=1)<1.5)
        if k.sum()<9:continue
        A,_=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=3)
        if A is None:continue
        z=float(np.clip(np.hypot(A[0,0],A[1,0]),.93,1.07));c=np.array([0 if s==0 else W,.8*H]);d=A@np.array([c[0],c[1],1])-c;x,y,w=M[i-1,s];M[i,s]=[z*x+d[0],z*y+d[1],np.clip((w*z)**.985,.75,1.35)]
    old=g
    if i%max(1,n//24)==0:
        x=im[...,:3].astype(np.float32);hf=x-cv2.GaussianBlur(x,(0,0),16*u);er=cv2.erode((a>250).astype(np.uint8),np.ones((25,25)))
        for _ in range(30):
            s=rng.integers(2);t=np.nanmedian(T[i,s])
            if np.isnan(t) or t+.05*H>H-b-2:continue
            y=rng.integers(int(t+.04*H),H-b);xx=rng.integers(2,max(3,int(.26*W)-b)) if s==0 else rng.integers(int(.74*W),max(int(.74*W)+1,W-b-2))
            if xx+b<=W and er[y:y+b,xx:xx+b].mean()>.98:P.append(hf[y:y+b,xx:xx+b])
t=np.arange(n);L=np.full((n,2,2),np.nan)
for s in(0,1):
    v=~np.isnan(T[:,s]).all(1)
    if v.mean()<.25 or not P:print(["left","right"][s],"side: clothing does not reach the edge, left as is");continue
    sm=lambda q,k:cv2.GaussianBlur(np.pad(medfilt(np.pad(q,7,mode="edge"),7)[7:-7],0)[None].astype(np.float32),(0,0),k,borderType=cv2.BORDER_REPLICATE)[0]
    near=np.interp(t,t[v],np.nanmedian(T[v][:,s,:3] if s==0 else T[v][:,s,-3:],1) if True else 0);far=np.interp(t,t[v],np.nanmedian(T[v][:,s,-3:] if s==0 else T[v][:,s,:3],1));near=np.where(np.isnan(near),far,near)
    L[:,s,0]=sm(near,1.3);L[:,s,1]=np.clip(sm((near-far)/(.055*W),4),.02,.22)
if P:
    q=[np.abs(cv2.GaussianBlur(x,(0,0),3*u)).max() for x in P];P=[x for x,z in zip(P,q) if z<=np.percentile(q,45)]      # no creases, seams or jewellery
S=1800;tex=np.zeros((S,S,3),np.float32);w=np.zeros((S,S,1),np.float32);r=np.minimum(np.arange(b),np.arange(b)[::-1])/(b*.27);r=np.clip(r,.01,1);r=(r[:,None]*r[None]).astype(np.float32)[...,None]
if P:
    for y in range(0,S,int(b*.65)):
        for x in range(0,S,int(b*.65)):
            q=P[rng.integers(len(P))];yi,xi=np.ix_(np.arange(y,y+b)%S,np.arange(x,x+b)%S);tex[yi,xi]+=q*r;w[yi,xi]+=r*r
    tex/=np.sqrt(w+1e-6)
fe=int(.065*W);Y=np.arange(H)
for i,f in enumerate(F):
    im=cv2.imread(f,-1).astype(np.float32);o=np.zeros((H,W+2*EX,4),np.float32);o[:,EX:EX+W]=im
    for s in(0,1):
        if np.isnan(L[i,s,0]):continue
        ye,sl=L[i,s];ed=EX if s==0 else EX+W-1;inn=slice(3,int(.08*W)) if s==0 else slice(W-int(.08*W),W-3);al=im[:,inn,3:]/255;base=(im[:,inn,:3]*al).sum(1)/np.maximum(al.sum(1),1e-3);t0=int(np.clip(ye+.012*H,0,H-30));base[:t0]=base[t0:t0+10].mean(0)
        base=cv2.GaussianBlur(cv2.copyMakeBorder(base[:,None].astype(np.float32),60,60,0,0,cv2.BORDER_REPLICATE),(1,121),sigmaX=.1,sigmaY=22*u)[60:-60].reshape(-1,3);z=im[t0+10:t0+10+int(.2*H),inn,:3]
        amp=np.clip((z-cv2.GaussianBlur(z,(0,0),16*u)).std()/max(tex.std(),1e-3),.15,1.2) if len(z)>20 else .6;x0,x1=(0,EX+fe) if s==0 else (EX+W-fe,W+2*EX);X=np.arange(x0,x1);D=(ed-X) if s==0 else (X-ed);tx,ty,zz=M[i,s];ax=EX if s==0 else EX+W
        mx,my=np.meshgrid((((X-ax-tx)/zz+900)%S).astype(np.float32),(((Y-.8*H-ty)/zz+900)%S).astype(np.float32));c=(base[:,None]+cv2.remap(tex,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*amp)*(1-.10*np.clip(D/max(EX,1),0,1))[None,:,None]
        d=np.clip(D,0,None);A=np.clip((Y[:,None]-(ye+sl*d+.00055/u*d*d)[None])/3.+.5,0,1)*255;k=np.clip((D+fe)/fe,0,1);k=(k*k*(3-2*k))[None,:,None];ka=np.clip((D+22*u)/(22*u),0,1)[None];zo=np.clip((Y-(ye-70*u))/(20*u),0,1)[:,None];e=o[:,x0:x1].copy()
        o[:,x0:x1,:3]=np.where((zo>0)[...,None],e[...,:3]*(1-k)+np.clip(c,0,255)*k,e[...,:3]);o[:,x0:x1,3]=e[...,3]*(1-zo)+(e[...,3]*(1-ka)+A*ka)*zo
    cv2.imwrite(job+"/wide/"+os.path.basename(f),np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92])
print(n,"frames widened by",by,"| safe down to zoom",round(1/(1+2*by),2))
