import sys,cv2,numpy as np;k,n=int(sys.argv[1]),int(sys.argv[2])
src=open("grade.py").read();exec("import cv2,numpy as np\n"+src[src.index("def grade"):src.index("for n,t in")])
S=np.load("sr.npy");L=np.load("sl.npy");H,W=1920,1080;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
edge=sm(np.minimum(xx,W-1-xx)/170)*sm(yy/200)
for i in range(k,606,n):
    f=cv2.imread(f"raw/{i:03d}.jpg")[...,::-1];g=grade(f,np.zeros((H,W),np.float32))
    line=np.minimum(np.nan_to_num(S[i],nan=1200),L[i][0]+200).max()+60
    m=edge*sm((line-yy)/40)
    cv2.imwrite(f"rw/{i:03d}.webp",np.dstack([g[...,::-1]*255,m*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
