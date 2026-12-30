"""Judge a cutout over the WHOLE clip. Usage: check_cutout.py job/ [folder=person]
Writes job/cutout.png (bright green, evenly spaced frames) and prints how much the outline jumps between frames."""
import sys,glob,cv2,numpy as np
job=sys.argv[1];F=sorted(glob.glob(f"{job}/{sys.argv[2] if len(sys.argv)>2 else 'person'}/*.webp"));n=len(F);S=[];C=12;T=[]
pick=set(np.linspace(0,n-1,min(n,48)).astype(int).tolist())
for i,p in enumerate(F):
    im=cv2.imread(p,-1);a=im[...,3]
    m=cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)>127;cols=np.linspace(2,m.shape[1]-3,14).astype(int);T.append([(np.where(m[:,c])[0][0]*4 if m[:,c].any() else np.nan) for c in cols])
    if i in pick:
        k=(im[...,:3]*(a[...,None]/255.)+np.array([120,230,120])*(1-a[...,None]/255.)).astype(np.uint8);k=cv2.resize(k,None,fx=190/im.shape[1],fy=190/im.shape[1],interpolation=cv2.INTER_AREA);cv2.putText(k,str(i),(4,20),0,.6,(0,0,255),2);S.append(k)
while len(S)%C:S.append(S[-1]*0)
cv2.imwrite(job+"/cutout.png",np.vstack([np.hstack(S[j:j+C]) for j in range(0,len(S),C)]))
T=np.array(T,float)
if n>2:
    d=np.abs(T[1:-1]-(T[:-2]+T[2:])/2);d[d>60*im.shape[0]/1920]=np.nan;q=np.nanmax(np.where(np.isnan(d),0,d),1);print(f"{n} frames | outline jump: typical {np.nanmedian(d):.1f}px, bad moments (>12px) at frames {[int(x+1) for x in np.where(q>12)[0]][:40]}")
