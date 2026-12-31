"""HDR frame -> finished frame: haze glow, bloom, filmic curve, warm grade, fringing, grain."""
import numpy as np, OpenEXR, sys
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
def load(p):
    c=OpenEXR.File(p).channels(); k=[x for x in c if x in('RGB','RGBA')]; return np.asarray((c[k[0]].pixels if k else np.stack([c[x].pixels for x in 'RGB'],-1))[...,:3],np.float32)
def finish(x,seed=0,exp=1.,size=(1080,1920)):
    if x.shape[1]!=size[0]: x=np.stack([np.asarray(Image.fromarray(np.log1p(np.maximum(x[...,k],0))).resize(size,Image.LANCZOS)) for k in range(3)],-1); x=np.expm1(x)
    x=np.maximum(x,0)*exp; H,W=x.shape[:2]; b=0; s=x[::4,::4]; s=np.minimum(s,14)
    for sg,w in ((3,.05),(10,.04),(32,.035),(80,.03)): b=b+w*np.stack([gaussian_filter(s[...,k],sg) for k in range(3)],-1)
    b=np.stack([np.asarray(Image.fromarray(b[...,k].astype(np.float32)).resize((W,H),Image.BICUBIC)) for k in range(3)],-1); x=x*.86+b*np.array([1.1,.95,.8])
    a,bb,c,d,e=2.51,.03,2.43,.59,.14; y=x*.62; lum=y.mean(-1,keepdims=True); y=y*.94+lum*.06; y=np.clip(y*(a*y+bb)/(y*(c*y+d)+e),0,1)**(1/2.2)
    l=y.mean(-1,keepdims=True); y=y+(1-ssm(l))*np.array([-.006,.004,.012])+ssm(l)*np.array([.012,.0,-.012]); y=y+.10*(y-.5)*(1-abs(2*y-1))
    yy,xx=np.mgrid[0:H,0:W]; v=1-.20*(((xx/W-.5)*1.5)**2+((yy/H-.5)*1.5)**2)[...,None]; y=y*v
    u=gaussian_filter(y,(1.1,1.1,0)); y=y+.35*(y-u); r=np.random.RandomState(seed); g=gaussian_filter(r.randn(H,W),.6)[...,None]*1.6; y=y+g*.008*(1-.6*l)
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
ssm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
if __name__=='__main__': Image.fromarray(finish(load(sys.argv[1]),0,float(sys.argv[3]) if len(sys.argv)>3 else 1.,tuple(map(int,sys.argv[4].split('x'))) if len(sys.argv)>4 else (1080,1920))).save(sys.argv[2])
