import sys,numpy as np,cv2,onnxruntime as ort,subprocess
def frame(t):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(max(0,t-.4)),"-i","orig.mp4","-vf","scale=1080:1920:flags=lanczos","-frames:v","12","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,1920,1080,3)
S=ort.InferenceSession(__import__("os").path.expanduser("~/ve-models/rvm.onnx"),providers=["CPUExecutionProvider"])
def matte(F):
    r=[np.zeros((1,1,1,1),np.float32)]*4
    for f in F:
        o=S.run(None,dict(src=(f.transpose(2,0,1)[None]/255).astype(np.float32),r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.3],np.float32))); r=o[2:6]
    return o[1][0,0]
def grade(f,a):
    x=cv2.bilateralFilter(f,7,14,7).astype(np.float32)/255          # remove phone noise, keep edges
    d=x-cv2.GaussianBlur(x,(0,0),2.2); x=x+d*.55                     # crisp
    L=x@np.array([.2126,.7152,.0722],np.float32); Lb=cv2.GaussianBlur(L,(0,0),30)
    sh=np.clip((L-.52)/.35,0,1)[...,None]; x=x*(1-sh*.26)+sh*.26*x*np.array([.93,.80,.68])   # tame grey shine into warm highlight
    x=x*(1+.30*np.clip(.42-Lb,0,.42)/.42)[...,None]                  # lift face shadows
    x=np.clip(x,0,1); c=x*x*(3-2*x); x=x*.55+c*.45                   # contrast curve
    g=(x@np.array([.2126,.7152,.0722]))[...,None]; x=g+(x-g)*1.08; x*=np.array([1.05,1.045,1.02])
    H,W=a.shape; yy,xx=np.mgrid[0:H,0:W]; k=1-.28*np.clip((np.hypot((xx-W*.5)/W,(yy-H*.36)/H*1.1)-.33)/.5,0,1)
    return np.clip(x*k[...,None],0,1)
for n,t in [l.split("=") for l in sys.argv[1:]]:
    F=frame(float(t)); a=matte(F); f=F[-1]; g=grade(f,a)
    cv2.imwrite(n+"_raw.png",f[...,::-1]); cv2.imwrite(n+"_g.png",(g[...,::-1]*255).astype(np.uint8))
    cv2.imwrite(n+"_c.png",np.dstack([(g[...,::-1]*255),a*255]).astype(np.uint8))
