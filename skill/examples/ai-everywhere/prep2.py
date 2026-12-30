"""clean silhouette (no wall patches) + full head rebuilt from her own hair in frames where the phone cropped it"""
import body
import cv2,numpy as np,glob,os,sys,json
from concurrent.futures import ThreadPoolExecutor
P=np.load("lm.npy");k=np.array([1,4,6,4,1.])/16
Ps=np.stack([np.stack([np.convolve(np.pad(P[:,i,j],2,mode="edge"),k,"valid") for j in(0,1)],-1) for i in range(106)],1)
ID=[35,39,89,93,72,73,74,86,1,9,10,17,25,26,75,81]
EX,TP=170,340;H,W=1920,1080
def silh(a,i):
    a=np.clip((a-.5)/.42,0,1);A_=a;a=cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA);r_=silh2(a,i);return np.minimum(A_,cv2.resize(r_,(W,H),interpolation=cv2.INTER_LINEAR))
def silh2(a,i):
    """a: alpha 0..1. Remove thin tufts that stick out of the smooth head outline."""
    L=Ps[i]/2;fw=np.linalg.norm(L[93]-L[35]);r=int(fw*.16);cy=int(L[13][1]);cx=int(L[72][0])
    m=(a>.5).astype(np.uint8);pad=2*r+4
    q=cv2.copyMakeBorder(m,pad,0,0,0,cv2.BORDER_REPLICATE);q=cv2.copyMakeBorder(q,0,0,pad,pad,cv2.BORDER_CONSTANT,value=0)
    o=cv2.morphologyEx(q,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))[pad:,pad:-pad]
    n,lab,st,_=cv2.connectedComponentsWithStats(o); 
    if n>2: o=(lab==1+st[1:,4].argmax()).astype(np.uint8)
    # smooth outline along the edge so it doesn't shimmer
    s=cv2.GaussianBlur(cv2.copyMakeBorder(o.astype(np.float32),40,0,0,0,cv2.BORDER_REPLICATE),(0,0),3.5)[40:];s=np.clip((s-.42)/.22,0,1)
    w=np.clip((cy-np.arange(H//2))/40.,0,1)[:,None]*np.clip((cx-np.arange(W//2))/30.,0,1)[None]
    w2=np.clip((cy-np.arange(H//2))/40.,0,1)[:,None]*(1-np.clip((cx-np.arange(W//2))/30.,0,1)[None])
    # right side (braided bun): only light clean-up
    r2=max(3,int(fw*.035));o2=cv2.morphologyEx(cv2.copyMakeBorder(m,pad,0,0,0,cv2.BORDER_REPLICATE),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r2+1,2*r2+1)))[pad:]
    s2=np.clip((cv2.GaussianBlur(o2.astype(np.float32),(0,0),2)-.4)/.25,0,1)
    q3=cv2.copyMakeBorder(m,30,30,30,30,cv2.BORDER_REPLICATE);o3=cv2.morphologyEx(q3,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))[30:-30,30:-30]
    s3=np.clip((cv2.GaussianBlur(o3.astype(np.float32),(0,0),2)-.35)/.3,0,1)
    return np.minimum((1-w-w2)+s*w+s2*w2,s3)
def hairline(img,a,i):
    """left side above the ear: her dark hairline is the true edge; whatever sits left of it is wall"""
    L=Ps[i];fw=np.linalg.norm(L[93]-L[35]);yb=int(L[43][1]-.02*fw);band=int(fw*.26)
    g=cv2.GaussianBlur(img.mean(2),(0,0),2.5);RB=cv2.GaussianBlur(img[...,2]-img[...,0],(0,0),2.5);cut=np.full(H,np.nan)
    for y in range(0,max(yb,0)):
        x=np.where(a[y]>.5)[0]
        if len(x)<50: continue
        e=x[0];seg=g[y,e:e+band]
        if len(seg)<10: continue
        rb=RB[y,e:e+band];wallish=(rb>20)&(seg>34)
        if wallish[:max(4,int(fw*.02))].mean()<.5: cut[y]=e;continue
        d=np.where((rb<15)|(seg<30))[0]          # first really dark/neutral pixel = hair
        if len(d): cut[y]=e+max(d[0]-3,0)
        else:
            v=int(seg.argmin());hi=seg[:v+1].max() if v>3 else 0
            cut[y]=e+max(v-4,0) if hi-seg[v]>12 and v<band-3 else e
    return cut,yb
CUT={};SR={}
def cuts():
    if os.path.exists("cut.npy"): return np.load("cut.npy")
    def one(i):
        im=cv2.imread(f"f/{i:03d}.webp",-1).astype(np.float32);a=silh(im[...,3]/255,i);c,yb=hairline(im[...,:3],a,i)
        off=np.full(700,np.nan);r=np.arange(yb-700,yb);ok=r>=0;off[ok]=c[r[ok]]-Ps[i][43][0];return off
    C=np.array(list(ThreadPoolExecutor(2).map(one,range(len(P)))))
    # steady over height and over time, measured relative to her brow so it moves with her
    import warnings;warnings.filterwarnings("ignore");D=np.full_like(C,np.nan)
    for i in range(len(C)): D[i]=np.nanmedian(C[max(0,i-1):i+2],0)
    for i in range(len(D)):
        v=~np.isnan(D[i])
        if v.sum()<30: continue
        f=np.interp(np.arange(700),np.where(v)[0],D[i][v]);f=np.array([np.median(f[max(0,k-20):k+21]) for k in range(700)]);D[i]=cv2.GaussianBlur(f[None].astype(np.float32),(0,0),9)[0]
    np.save("cut.npy",D);return D
def load(i):
    im=cv2.imread(f"f/{i:03d}.webp",-1).astype(np.float32);a=silh(im[...,3]/255,i)
    D=CUT["d"][i];yb=int(Ps[i][43][1]-.02*np.linalg.norm(Ps[i][93]-Ps[i][35]))
    if not np.isnan(D).all():
        ys=np.arange(H);k=ys-(yb-700);e=np.where((k>=0)&(k<700),D[np.clip(k,0,699)],-1e4)+Ps[i][43][0]
        last=e[max(yb-6,0)] if yb>0 else -1e4;below=(ys-yb)/130.;e=np.where(ys<yb-5,e,np.where(below<1,last-75*np.clip(below,0,1)**1.4,-1e4))
        a=np.minimum(a,np.clip((np.arange(W)[None]-e[:,None]+1.5)/3.,0,1))
    L=Ps[i];j=L[[17,25,26,27,28,29,30,31,32,18,19,20,21,22]];ys=np.arange(H);lim=np.interp(ys,j[:,1],j[:,0],left=1e5)+.05*np.linalg.norm(L[93]-L[35])
    lim=cv2.GaussianBlur(np.where(lim>5e4,W+200,lim)[None].astype(np.float32),(0,0),6)[0]
    sr=np.load('sr.npy',mmap_mode='r')[i];SR[i]=sr
    if sr is not None:
        X=np.arange(W);G=ys[:,None];shirt=np.clip((G-sr[None])/3.+.5,0,1)            # true shirt line
        k2=np.clip((ys-L[27][1])/40.,0,1)[:,None];right=np.clip((X[None]-lim[:,None])/5.+.5,0,1)*k2
        a=np.minimum(a,1-right*(1-shirt));near=np.clip((X[None]-lim[:,None]+45)/20.,0,1)*(ys[:,None]>L[28][1]);add=shirt*near
        # where the old cutout had dropped shirt pixels, bring the real ones back with the same grade
        rw=body.raw(i).astype(np.float32);y5=int(min(sr[900]+60,H-300));A5=im[y5:y5+220,820:1050,:3].reshape(-1,3).mean(0)/np.maximum(rw[y5:y5+220,820:1050].reshape(-1,3).mean(0),1)
        miss=(np.clip((.96-a)/.3,0,1)*(add>.01))[...,None];im[...,:3]=im[...,:3]*(1-miss)+np.clip(rw*A5,0,255)*miss;a=np.maximum(a,add)
    # rebuild colour near the new edge from inside her
    core=cv2.erode((a>.98).astype(np.uint8),np.ones((11,11))).astype(np.float32);w=cv2.GaussianBlur(core,(0,0),9)[...,None]+1e-4
    fill=cv2.GaussianBlur(im[...,:3]*core[...,None],(0,0),9)/w;b=np.clip(1-cv2.GaussianBlur(core,(0,0),3.5),0,1)[...,None]
    d=(im[...,:3]-fill).mean(2,keepdims=True);im[...,:3]=im[...,:3]*(1-b)+np.clip(fill+np.clip(d,-60,0)*.8,0,255)*b
    return im[...,:3],a
def edges(row):
    x=np.where(row>.5)[0];return (x[0],x[-1]) if len(x)>40 else None
def plan():
    top=np.array([silhtop(i) for i in range(len(P))]);return top
def silhtop(i):
    a=cv2.imread(f"f/{i:03d}.webp",cv2.IMREAD_UNCHANGED)[...,3];return int((a[12]>127).sum())
def sim(a,b):
    M,_=cv2.estimateAffinePartial2D(a.astype(np.float32),b.astype(np.float32),method=cv2.LMEDS)
    ca,cb=a.mean(0),b.mean(0);A,B=a-ca,b-cb;z=(A[:,0]*B[:,0]+A[:,1]*B[:,1]).sum(),(A[:,0]*B[:,1]-A[:,1]*B[:,0]).sum();n=(A**2).sum();c,s=z[0]/n,z[1]/n
    R=np.array([[c,-s],[s,c]]);t=cb-R@ca;return np.hstack([R,t[:,None]]),np.sqrt((((a@R.T+t)-b)**2).sum(1).mean())/np.linalg.norm(b[3]-b[0])
def build(refs,top):
    crop=[i for i in range(len(P)) if top[i]>0];runs=[]
    for i in crop:
        if runs and i-runs[-1][-1]<=2: runs[-1].append(i)
        else: runs.append([i])
    use={}
    for r in runs:
        # cheapest reference path with few switches
        C=np.array([[sim(Ps[j][ID],Ps[i][ID])[1] for j in refs] for i in r]);D=C.copy();B=np.zeros_like(C,int)
        for t in range(1,len(r)):
            m=D[t-1].min()+.25;k_=D[t-1].argmin();stay=D[t-1]<=m;D[t]=C[t]+np.where(stay,D[t-1],m);B[t]=np.where(stay,np.arange(len(refs)),k_)
        s=int(D[-1].argmin())
        for t in range(len(r)-1,-1,-1): use[r[t]]=refs[s];s=B[t][s]
    return use
xs=np.concatenate([np.linspace(0,70,EX+70,endpoint=False),np.arange(70,1010),1010+np.linspace(0,69.9,EX+70)]).astype(np.float32)
CACHE={}
def refimg(j):
    if j not in CACHE: CACHE[j]=load(j)
    return CACHE[j]
def make(i,use):
    c,a=load(i);O=np.zeros((H+TP,W+2*EX,4),np.float32)
    C=np.zeros((H+TP,W+2*EX,3),np.float32);A=np.zeros((H+TP,W+2*EX),np.float32);C[TP:,EX:EX+W]=c;A[TP:,EX:EX+W]=a
    if i in use:
        rc,ra=refimg(use[i]);M,_=sim(Ps[use[i]][ID],Ps[i][ID]);M=M.copy();M[0,2]+=EX;M[1,2]+=TP;S=(W+2*EX,H+TP)
        wa=cv2.warpAffine(ra,M,S,flags=cv2.INTER_LINEAR);wc=cv2.warpAffine(np.where(ra[...,None]>.02,rc,0),M,S,flags=cv2.INTER_LINEAR);wc=wc/np.maximum(cv2.warpAffine((ra>.02).astype(np.float32),M,S)[...,None],.05)
        yb_=TP+16;e1=edges(A[yb_]);rw=np.where((wa>.5).sum(1)>12)[0]
        if e1 and len(rw):
            hw=np.linalg.norm(Ps[i][25]-Ps[i][9])*.575;hc=(e1[1]-e1[0])/2;xc=(e1[0]+e1[1])/2;R_=max(hw,hc*1.02)
            m_=np.clip((hc/hw-.62)/.2,0,1);m_=m_*m_*(3-2*m_);sag=R_-np.sqrt(R_*R_-hc*hc);top_=int((yb_-sag)*(1-m_)+min(rw[0],yb_-sag*.8)*m_)
            top_=min(max(top_,2),yb_-6);yy=np.arange(top_,yb_+75);u=(yb_-yy)/max(yb_-top_,1)
            ws=yb_-u*(yb_-rw[0]);wl=np.zeros(len(yy));wr=np.zeros(len(yy))
            for q,y in enumerate(ws):
                e=edges(wa[int(np.clip(y,0,H+TP-1))]) or (wl[q-1],wr[q-1]) if q else (edges(wa[int(max(y,rw[0]+3))]) or (xc-20,xc+20));wl[q],wr[q]=e
            d_=np.clip(yb_-yy,0,None);yc=yb_+np.sqrt(R_*R_-hc*hc);cw=np.sqrt(np.maximum(R_*R_-(yc-yy)**2,0));cl_,cr_=xc-cw,xc+cw
            b0=edges(wa[int(yb_)]) or e1;f1=(e1[1]-e1[0])/max(b0[1]-b0[0],1);al,ar=e1[0]+(wl-b0[0])*f1,e1[1]+(wr-b0[1])*f1
            l_=cl_*(1-m_)+al*m_;r_=cr_*(1-m_)+ar*m_
            below=yy>=yb_
            for q in np.where(below)[0]: l_[q],r_[q]=edges(A[yy[q]]) or (l_[q],r_[q])
            l_=cv2.GaussianBlur(l_[None].astype(np.float32),(0,0),3,borderType=cv2.BORDER_REPLICATE)[0];r_=cv2.GaussianBlur(r_[None].astype(np.float32),(0,0),3,borderType=cv2.BORDER_REPLICATE)[0]
            X=np.arange(W+2*EX)[None];gx=(X-l_[:,None])/np.maximum(r_-l_,1)[:,None]*(wr-wl)[:,None]*.97+wl[:,None]+(wr-wl)[:,None]*.015;gy=np.repeat(np.maximum(ws,rw[0]+5)[:,None],W+2*EX,1)
            nc=cv2.remap(wc,gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);na=np.clip((X-l_[:,None])/2.5+.5,0,1)*np.clip((r_[:,None]-X)/2.5+.5,0,1)
            wa=np.zeros_like(wa);wa[top_:yb_+75]=na;wa[max(0,top_-1):top_+5]*=np.linspace(0,1,6+(top_>0))[-(top_+5-max(0,top_-1)):,None];wc=np.zeros_like(wc);wc[top_:yb_+75]=nc
        else: wa=np.zeros_like(wa)
        B=slice(TP+4,TP+70);m=(A[B]>.95)&(wa[B]>.95)
        if m.sum()>500: g=np.clip((C[B][m].mean()+4)/(wc[B][m].mean()+4),.6,1.6);wc=wc*g
        k_=np.clip((np.arange(H+TP)-(TP+10))/55.,0,1);k_=(k_*k_*(3-2*k_))[:,None]
        A2=wa*(1-k_)+A*k_;C=C*k_[...,None]+wc*(1-k_[...,None]);A=A2
    # widen the shirt only, never the head
    full=np.dstack([np.clip(C,0,255),A*255]).astype(np.float32);sd=[]
    q_=np.load("sl.npy")[i];sd=[(float(q_[0]),float(q_[1])),(float(SR[i][W-6]) if i in SR else float(np.load("sr.npy",mmap_mode="r")[i][W-6]),float(np.load("rsl.npy")[i]))]
    res=body.extend(full,i,EX,TP,sd,CUT["F"],CUT["M"])
    cv2.imwrite(f"x/{i:03d}.webp",res.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93])
if __name__=="__main__":
    CUT["d"]=cuts();CUT["F"]=body.sheet();CUT["M"]=body.motion()
    if not os.path.exists("top.npy"): np.save("top.npy",np.array(list(ThreadPoolExecutor(2).map(silhtop,range(len(P))))))
    top=np.load("top.npy");free=[i for i in range(len(P)) if top[i]==0]
    rows=[]
    good=[i for i in free if min(top[max(0,i-1)],top[min(len(P)-1,i+1)])==0]
    # sharp frames only, thinned out
    q={i:cv2.Laplacian(cv2.imread(f"f/{i:03d}.webp")[:700],cv2.CV_32F).var() for i in good[::2]};med=np.median(list(q.values()));refs=[i for i in q if q[i]>med*.9]
    use=build(refs,top);json.dump({str(a):b for a,b in use.items()},open("use.json","w"));print(len(refs),"refs;",sorted(set(use.values())),len(use))
    L=[int(x) for x in sys.argv[2].split(",")] if sys.argv[1]=="t" else list(range(int(sys.argv[1]),len(P),int(sys.argv[2])))
    for i in L: make(i,use)
