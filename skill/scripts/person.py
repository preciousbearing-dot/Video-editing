"""Split a person from their background, clip-wide. Usage: person.py clip.mp4 job/ [--size 1080x1920] [--fps 30] [--grade 1.0] [--from s --to s]
job/person/NNNN.webp  graded person, clean edge, transparent background
job/real/NNNN.webp    the REAL graded background, faded out towards the video edge (put it between plate and text: it hides cutout flaws)
job/plate.jpg         empty background without the person, for areas beyond the edge of the video"""
import sys,os,argparse,subprocess as sp,numpy as np,cv2,onnxruntime as ort
p=argparse.ArgumentParser();p.add_argument("clip");p.add_argument("job");p.add_argument("--size");p.add_argument("--fps",type=float,default=30);p.add_argument("--grade",type=float,default=1.);p.add_argument("--from",dest="a",type=float,default=0);p.add_argument("--to",dest="b",type=float);o=p.parse_args()
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import quick_cut as q
W,H,D=q.probe(o.clip)
if o.size: W,H=map(int,o.size.split("x"))
W-=W%2;H-=H%2;M=os.environ.get("VE_MODELS",os.path.expanduser("~/ve-models"));u=max(W,H)/1920.
for d in("person","real"): os.makedirs(f"{o.job}/{d}",exist_ok=True)
S=ort.InferenceSession(M+"/rvm.onnx",providers=["CPUExecutionProvider"]);LW=np.array([.2126,.7152,.0722],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
feather=ss(np.minimum(xx,W-1-xx)/(170*u))*ss(yy/(200*u));vig=(1-.24*o.grade*np.clip((np.hypot((xx-W*.5)/W,(yy-H*.38)/H)-.35)/.5,0,1))[...,None]
odd=lambda v:max(1,int(v*u))|1
def grade(f):
    """gentle: less noise, open shadows, tame shine, richer contrast. Works for every skin tone because it only follows brightness."""
    x=cv2.bilateralFilter(f,5,10,5).astype(np.float32)/255;x=x+(x-cv2.GaussianBlur(x,(0,0),2.2*u))*.5;g=o.grade
    L=x@LW;b=cv2.GaussianBlur(L,(0,0),30*u);k=np.clip((L-.72)/.25,0,1)[...,None];x=x*(1-k*.18*g);x=x*(1+.26*g*np.clip(.40-b,0,.4)/.4)[...,None]
    x=np.clip(x,0,1);c=x*x*(3-2*x);x=x*(1-.35*g)+c*.35*g;l=(x@LW)[...,None];return np.clip((l+(x-l)*(1+.08*g))*vig,0,1)
def edge(x,a):
    """pull the edge in, then rebuild its colour from inside the person so no background tint is left"""
    a=np.clip((a-.5)/.42,0,1);m=(a>.5).astype(np.uint8);k=odd(23);m=cv2.morphologyEx(cv2.copyMakeBorder(m,k,k,k,k,cv2.BORDER_REPLICATE),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))[k:-k,k:-k]
    n,lab,st,_=cv2.connectedComponentsWithStats(m)      # drop floating bits, keep every real person
    if n>2:keep=np.where(st[1:,4]>.12*st[1:,4].max())[0]+1;m=np.isin(lab,keep).astype(np.uint8)
    a=np.minimum(a,np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),3*u)-.35)/.3,0,1));core=cv2.erode((a>.97).astype(np.uint8),np.ones((odd(11),)*2)).astype(np.float32)
    w=cv2.GaussianBlur(core,(0,0),8*u)[...,None]+1e-4;fill=cv2.GaussianBlur(x*core[...,None],(0,0),8*u)/w;b=np.clip(1-cv2.GaussianBlur(core,(0,0),3.2*u),0,1)[...,None]
    d=np.clip((x-fill).mean(2,keepdims=True),-.25,0)*.8;return np.clip(x*(1-b)+(fill+d)*b,0,1),a
c=["ffmpeg","-v","error","-ss",str(o.a)]+(["-to",str(o.b)] if o.b else [])+["-i",o.clip,"-vf",f"fps={o.fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"]
pr=sp.Popen(c,stdout=-1);r=[np.zeros((1,1,1,1),np.float32)]*4;i=0;sw,sh_=W//8,H//8;num=np.zeros((sh_,sw,3));den=np.zeros((sh_,sw,1));crop=[];ds=np.array([min(1,.4*1920/max(W,H))],np.float32)
while len(b:=pr.stdout.read(W*H*3))==W*H*3:
    f=np.frombuffer(b,np.uint8).reshape(H,W,3);t=(f.transpose(2,0,1)[None]/255).astype(np.float32)
    for _ in range(5 if i==0 else 1): z=S.run(None,dict(src=t,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=ds));r=z[2:6]
    a=z[1][0,0];g=grade(f);x,al=edge(g,a);out=lambda c_,m_:(np.dstack([c_[...,::-1],m_])*255).astype(np.uint8)
    cv2.imwrite(f"{o.job}/person/{i:04d}.webp",out(x,al),[cv2.IMWRITE_WEBP_QUALITY,92]);cv2.imwrite(f"{o.job}/real/{i:04d}.webp",out(g,feather),[cv2.IMWRITE_WEBP_QUALITY,88])
    if (al[2]>.5).sum()>.06*W:crop.append(round(o.a+i/o.fps,2))
    m=(cv2.dilate(a,np.ones((odd(61),)*2))<.02).astype(np.float32);num+=cv2.resize(g*m[...,None],(sw,sh_),interpolation=cv2.INTER_AREA);den+=cv2.resize(m,(sw,sh_),interpolation=cv2.INTER_AREA)[...,None];i+=1
s=np.zeros_like(num);d=np.zeros_like(den)
for sg,wt in((1.2,1),(5,.05),(20,.002),(70,1e-5)): s+=wt*cv2.GaussianBlur(num,(0,0),sg);d+=wt*cv2.GaussianBlur(den,(0,0),sg)[...,None]
cv2.imwrite(o.job+"/plate.jpg",np.clip(cv2.resize((s/(d+1e-9)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1]*255,0,255).astype(np.uint8),[1,95]);print(i,"frames",W,"x",H)

if crop:
    r=[[crop[0]]*2]
    for t in crop[1:]:
        if t-r[-1][1]<.25:r[-1][1]=t
        else:r.append([t,t])
    print("HEAD CROPPED by the camera (source seconds):",r,"-> see 'Cropped heads' in references/cutout.md before showing the person smaller here")
