import cv2,numpy as np,json,glob,os
os.makedirs("x",exist_ok=True);z=np.load("wall.npz");num,den=z["num"],z["den"]
s=np.zeros_like(num);d=np.zeros((240,135,1))
for sg,wt in((4,1),(14,.05),(45,.002),(110,1e-5)): s+=wt*cv2.GaussianBlur(num,(0,0),sg);d+=wt*cv2.GaussianBlur(den,(0,0),sg)[...,None]
w=(s/(d+1e-9))[...,::-1];w=cv2.GaussianBlur(cv2.resize(w.astype(np.float32),(1080,1920),interpolation=cv2.INTER_CUBIC),(0,0),18)
g=np.random.default_rng(1).normal(0,.006,(1920,1080,1));cv2.imwrite("wall.jpg",(np.clip(w*.94+g,0,1)*255).astype(np.uint8),[1,95])
EX,TP=170,100
xs=np.concatenate([np.linspace(0,70,EX+70,endpoint=False),np.arange(70,1010),1010+np.linspace(0,69.9,EX+70)]).astype(np.float32)
import sys
n0,k=int(sys.argv[1]),int(sys.argv[2])
for p in sorted(glob.glob("f/*.webp"))[n0::k]:
    im=cv2.imread(p,-1);H,W=im.shape[:2]
    my=np.repeat(np.arange(-TP,H,dtype=np.float32)[:,None],W,1);mx=np.repeat(np.arange(W,dtype=np.float32)[None],H+TP,0)
    row=np.where(im[3,:,3]>127)[0];lim=np.zeros(W)
    if len(row)>30:
        a,b=row[0],row[-1];c=(b-a)/2;u=(np.arange(W)-(a+b)/2)/c;R=430.;h=np.where(abs(u)<1,np.sqrt(np.maximum(R*R-(u*c)**2,0))-np.sqrt(R*R-c*c),0);D=70.
        # the phone cropped the very top of her hair: continue the strands into a round outline
        yy=my;m=(yy<D);my=np.where(m&(h[None]>0),2+(yy+h[None])*(D-2)/(D+h[None]),yy);lim=h
    o=cv2.remap(im,mx,my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);Y=np.arange(-TP,H)[:,None]
    al=np.clip(Y+lim[None]+.5,0,1);o[...,3]=(o[...,3]*al).astype(np.uint8)
    o=cv2.remap(o,np.repeat(xs[None],H+TP,0),np.repeat(np.arange(H+TP,dtype=np.float32)[:,None],len(xs),1),cv2.INTER_LINEAR)
    X=np.arange(len(xs));out_=np.clip(np.maximum(EX-X,X-(EX+1079))/5.,0,1)[None];up=np.clip((TP+1010-np.arange(H+TP))/60.,0,1)[:,None];o[...,3]=(o[...,3]*(1-out_*up)).astype(np.uint8)
    cv2.imwrite("x/"+os.path.basename(p),o,[cv2.IMWRITE_WEBP_QUALITY,92])
