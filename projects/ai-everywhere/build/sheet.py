import cv2,numpy as np,sys
def sheet(ids,out,s=.2,crop=(0,1560,0,1420),cols=8):
    o=[]
    for i in ids:
        c=cv2.imread(f"x/{int(i):03d}.webp",-1).astype(float);a=c[...,3:]/255;k=(c[...,:3]*a+np.array([120,230,120])*(1-a))[crop[0]:crop[1],crop[2]:crop[3]].astype(np.uint8);k=cv2.resize(k,None,fx=s,fy=s,interpolation=3);cv2.putText(k,str(i),(5,22),0,.6,(0,0,255),2);o.append(k)
    while len(o)%cols:o.append(np.zeros_like(o[0]))
    cv2.imwrite(out,np.vstack([np.hstack(o[j:j+cols]) for j in range(0,len(o),cols)]))
if __name__=="__main__": sheet(sys.argv[1].split(","),"sh.png")
