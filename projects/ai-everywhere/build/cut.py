import sys;sys.argv=["x"];exec(open("grade.py").read().split("for n,t in")[0])
def run(t):
    F=frame(t);r=[np.zeros((1,1,1,1),np.float32)]*4
    for f in F:
        o=S.run(None,dict(src=(f.transpose(2,0,1)[None]/255).astype(np.float32),r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.4],np.float32)));r=o[2:6]
    return F[-1],o[1][0,0]
from pymatting import estimate_foreground_ml
def clean(f,a):
    # pull the edge in a touch, harden it, then rebuild edge colour from inside her, not from the wall
    a=cv2.erode(a,np.ones((3,3))); a=np.clip((cv2.GaussianBlur(a,(0,0),1.2)-.32)/.56,0,1); a=a*a*(3-2*a)
    core=(a>.97).astype(np.uint8); core=cv2.erode(core,np.ones((9,9))).astype(np.float32)
    x=f.astype(np.float32)/255; w=cv2.GaussianBlur(core,(0,0),7)[...,None]+1e-4; fill=cv2.GaussianBlur(x*core[...,None],(0,0),7)/w
    band=cv2.GaussianBlur(1-core,(0,0),3)[...,None]; lum=x.mean(2,keepdims=True)-fill.mean(2,keepdims=True)
    y=fill+np.minimum(lum,0)*.8+0*x; return np.clip(x*(1-band)+y*band,0,1),a
if __name__=="__main__":
    out=[]
    for t,(X,Y) in [(9.0,(150,150)),(4.7,(0,0)),(15.3,(560,120))]:
        f,a=run(t);g,b=clean(f,a);bg=np.array([255,244,230.])/255
        for G,A in((f/255.,a),(g,b)): o=G*A[...,None]+bg*(1-A[...,None]);out.append(o[Y:Y+520,X:X+520,::-1]*255)
    cv2.imwrite("edge2.png",np.hstack(out).astype(np.uint8))
