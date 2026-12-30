import numpy as np,cv2,body
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import medfilt
P=body.P;N=len(P)
S=list(ThreadPoolExecutor(2).map(lambda i:body.shoulder_matte(i),range(N)))
S=np.array([s if s is not None else np.full(1080,np.nan) for s in S])
def top(i):
    a=cv2.imread(f"x/{i:03d}.webp",-1)[...,3]>127;y0=int(P[i][13][1])+340
    return [(lambda r:r[0]+y0-340 if len(r) else np.nan)(np.where(a[y0:,170+x])[0]) for x in range(26,92,6)]
L=np.array(list(ThreadPoolExecutor(2).map(top,range(N))),float)
def smooth(A,m=7,s=1.3):
    A=A.copy();t=np.arange(N)
    for c in range(A.shape[1]):
        v=~np.isnan(A[:,c]);q=np.interp(t,t[v],A[v,c]);md=medfilt(np.pad(q,m,mode="edge"),m)[m:-m];r=np.abs(q-md);q=np.where(r>5,md,q);A[:,c]=cv2.GaussianBlur(q[None].astype(np.float32),(0,0),s,borderType=cv2.BORDER_REPLICATE)[0]
    return A
np.save("sr.npy",smooth(S));L=smooth(L);x=np.arange(26,92,6)
sl=np.array([np.polyfit(x,l,1)[0] for l in L]);np.save("sl.npy",np.stack([L[:,0],np.clip(-sl,.02,.22)],1))
R=np.load("sr.npy");rs=np.array([np.polyfit(np.arange(930,1070),r[930:1070],1)[0] for r in R])
g=lambda v,s:cv2.GaussianBlur(v[None].astype(np.float32),(0,0),s,borderType=cv2.BORDER_REPLICATE)[0]
q=np.load("sl.npy");q[:,1]=g(q[:,1],4);np.save("sl.npy",q);np.save("rsl.npy",g(np.clip(rs,.02,.22),4))
