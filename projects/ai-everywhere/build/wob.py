import cv2,numpy as np
cols=[40,130,220,330,880,980,1080,1180,1290,1380];T=[]
for i in range(606):
    a=cv2.imread(f"x/{i:03d}.webp",-1)[...,3]>127;P=np.load("lm.npy")[i] if i==0 else P0[i]
    if i==0:P0=np.load("lm.npy")
    y0=int(P0[i][29][1]+340);T.append([ (lambda r:r[0]+y0 if len(r) else np.nan)(np.where(a[y0:,c])[0]) for c in cols])
T=np.array(T,float);d=np.abs(T[1:-1]-(T[:-2]+T[2:])/2)
for k,c in enumerate(cols): print(c,"median",np.nanmedian(d[:,k]).round(1),"p95",np.nanpercentile(d[:,k],95).round(1),"worst",[(int(j+1),int(d[j,k])) for j in np.argsort(-np.nan_to_num(d[:,k]))[:7]])
